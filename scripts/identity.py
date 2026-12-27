# SPDX-License-Identifier: GPL-2.0-only
"""Shared source, build and package identity checks. No device access."""
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parent.parent
GNU_NOTE = struct.pack('<III', 4, 20, 3) + b'GNU\0'
VERSION = r'F[0-9]+(?:\.[0-9]+)+(?:[A-Za-z0-9_-]+)?'
KSU = rb'KSU_VERSION_FULL := v([0-9.]+)@A43-(' + VERSION.encode() + rb')'
SUSFS = rb'#define SUSFS_VERSION "v([0-9.]+)"'


def need(ok, what):
    if not ok:
        raise SystemExit('refused: ' + what)


def run(main):
    try:
        main()
    except (OSError, ValueError, struct.error, subprocess.CalledProcessError, zipfile.BadZipFile) as e:
        raise SystemExit(f'refused: {e}') from None
    except (KeyError, TypeError, IndexError) as e:
        raise SystemExit(f'refused: invalid or incomplete metadata ({e})') from None


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    try:
        data = json.loads(path.read_bytes())
    except ValueError as e:
        raise SystemExit(f'refused: {path}: {e}') from None
    need(isinstance(data, dict), f'{path}: expected an object')
    return data


def definitions(data):
    def match(pattern, name):
        values = re.findall(b'^' + pattern + b'$', data, re.M)
        need(len(values) == 1, f'expected one pinned {name} definition')
        return values[0]
    finasu, version = match(KSU, 'KSU_VERSION_FULL')
    return dict(version=version.decode(), finasu=finasu.decode(), susfs=match(SUSFS, 'SUSFS_VERSION').decode())


def update_pins(pins, patch):
    # A later exported commit can replace a definition added by an earlier patch.
    paths = (b'drivers/kernelsu/Kbuild', b'include/linux/susfs.h')
    for diff in patch.split(b'\ndiff --git ')[1:]:
        if diff.split(b'\n', 1)[0] not in [b'a/' + p + b' b/' + p for p in paths]:
            continue
        for op, line in re.findall(rb'^([+-])((?:KSU_VERSION_FULL|#define SUSFS_VERSION) .*)$', diff, re.M):
            if op == b'+':
                pins.append(line)
            else:
                need(line in pins, 'version change does not match an earlier definition')
                pins.remove(line)


def inputs():
    """Bind source definitions, the input manifests and the ordered patch series."""
    manifest = ROOT / 'manifest'
    patched = read_json(manifest / 'patched.json')
    need(set(patched) == {'common', 'build/kernel'}, 'unexpected patched projects')
    paths = [manifest / name for name in ('upstream.json', 'patched.json', 'targets.txt')]
    for project, directory in [('common', 'common'), ('build/kernel', 'build-kernel')]:
        entry = patched[project]
        files = sorted((ROOT / 'patches' / directory).glob('*.patch'))
        need(entry['patches'] == directory and len(files) == entry['count'] > 0,
             f'{project}: patch directory or count differs from patched.json')
        paths.extend(files)
    digests = []
    pins = []
    for path in paths:
        data = path.read_bytes()
        digests.append(sha(data) + '  ' + path.relative_to(ROOT).as_posix() + '\n')
        if path.parent.name == 'common':
            update_pins(pins, data)
    return dict(**definitions(b'\n'.join(pins)), inputs_sha256=sha(''.join(digests).encode()))


def baseline(version, release=None):
    need(re.fullmatch(VERSION, version), f'invalid version {version!r}')
    path = ROOT / 'baseline' / (version + '.json')
    raw = path.read_bytes()
    if release is not None:
        need(sha(raw) == release['baseline_sha256'], f'{path.name}: stale or modified baseline (SHA-256)')
    ref = json.loads(raw)
    need(ref['version'] == version, f'{path.name}: wrong baseline version')
    need(re.fullmatch('[0-9a-f]{40}', ref['gnu_build_id']), f'{path.name}: invalid GNU Build ID')
    files = {'Image', '.config', 'kernel.release', 'Module.symvers', 'modules.builtin',
             'modules.builtin.modinfo', 'abi_symbollist', 'gki_aarch64_protected_modules'}
    need(set(ref['sha256']) == files and all(re.fullmatch('[0-9a-f]{64}', h) for h in ref['sha256'].values()),
         f'{path.name}: missing or invalid baseline file hashes')
    return ref


def release_for(source):
    release = read_json(ROOT / 'manifest/release.json')
    need(release['version'] == source['version'], 'release version differs from KSU_VERSION_FULL')
    need(release['inputs_sha256'] == source['inputs_sha256'],
         'stale release: manifests or patches changed (inputs_sha256)')
    for key in ('baseline_sha256', 'system_map_sha256', 'vmlinux_sha256', 'normalized_image_sha256', 'installer_sha256'):
        need(re.fullmatch('[0-9a-f]{64}', release[key]), f'invalid release digest: {key}')
    return release


def check_image(image, version, kernel_release, build_id, offset, source=None):
    markers = re.findall(rb'\0v([0-9.]+)@A43-([A-Za-z0-9_.-]+)(?=\0)', image)
    need(len(markers) == 1 and markers[0][1] == version.encode(),
         f'Image: expected A43-{version} exactly once, found {markers!r}')
    if source:
        need(markers[0][0] == source['finasu'].encode(), 'Image: FinaSU version mismatch')
        need(b'\0v' + source['susfs'].encode() + b'\0' in image, 'Image: SUSFS version mismatch')
    need(isinstance(kernel_release, str) and kernel_release and
         b'Linux version ' + kernel_release.encode() + b' ' in image, 'Image: kernel.release mismatch')
    need(isinstance(offset, int) and len(GNU_NOTE) <= offset <= len(image) - 20 and
         re.fullmatch('[0-9a-f]{40}', build_id) and
         image[offset-len(GNU_NOTE):offset+20] == GNU_NOTE + bytes.fromhex(build_id),
         'Image: GNU Build ID mismatch at the kernel .notes offset')


def package_identity(image, development):
    """Check the bytes actually consumed, even when only Image was archived."""
    source = inputs()
    version = source['version']
    if development:
        ref = read_json(development)
        need(ref['source'] == source, 'development build record does not match current source inputs')
        release = None
    else:
        release = release_for(source)
        ref = baseline(version, release)
    check_image(image, version, ref['kernel_release'], ref['gnu_build_id'],
                (release or ref)['build_id_offset'], source)
    need(sha(image) == ref['sha256']['Image'], f'Image SHA-256 differs from {version} ' +
         ('development record' if development else 'release baseline'))
    title = "Lonicera {version} + FinaSU {finasu} + SUSFS {susfs}".format(**source)
    if development:
        title = 'DEV ' + title
    return title, ref, release


def write_checked(path, data):
    """Never replace a file. Remove only our newly created output on a failed write or readback."""
    stream = path.open('xb')
    try:
        with stream:
            stream.write(data)
        need(path.read_bytes() == data, f'{path}: read-back mismatch')
    except (OSError, SystemExit):
        path.unlink(missing_ok=True)
        raise
