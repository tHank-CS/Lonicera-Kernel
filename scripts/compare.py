#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare a Bazel output directory or flat archive with baseline/VERSION.json.

Without --strict, allow a fresh module signing key and GNU Build ID.
--strict requires the exact current release. See docs/BUILD.md.
"""
import argparse, bisect, collections, json, re, struct
from pathlib import Path

from identity import GNU_NOTE, baseline, check_image, inputs, need, release_for, run, sha
from pack_boot import CERT_SIZE, find_cert


def outputs(d):
    common = d.parent
    paths = {
        '.config': common / 'kernel_aarch64_config/out_dir/.config',
        'kernel.release': d / 'include/config/kernel.release',
        'Module.symvers': d / 'Module.symvers',
        'modules.builtin': d / 'modules.builtin',
        'modules.builtin.modinfo': d / 'modules.builtin.modinfo',
        'abi_symbollist': common / 'kernel_aarch64_kmi_symbol_list/abi_symbollist',
        'gki_aarch64_protected_modules': common / 'android/gki_aarch64_protected_modules',
    }
    if (d / 'kernel.release').is_file() and not paths['kernel.release'].exists():
        paths = {name: d / name for name in paths}
        # The original F1.3 archive kept its protected list under source/.
        protected = 'gki_aarch64_protected_modules'
        if not paths[protected].exists() and (d / 'source' / protected).is_file():
            paths[protected] = d / 'source' / protected
    return paths


def elf_notes(data):
    # Read the .notes section only: other programs embedded in vmlinux have their own Build ID.
    need(data[:6] == b'\x7fELF\x02\x01', 'vmlinux: expected little-endian ELF64')
    shoff, = struct.unpack_from('<Q', data, 40)
    size, count, names = struct.unpack_from('<HHH', data, 58)
    need(size == 64 and names < count and shoff + count * size <= len(data), 'vmlinux: invalid section table')
    rows = [struct.unpack_from('<IIQQQQ', data, shoff + i * size) for i in range(count)]
    strings = rows[names][4]
    found = [r for r in rows if r[1] == 7 and data.startswith(b'.notes\0', strings + r[0])]
    need(len(found) == 1, 'vmlinux: expected one .notes section')
    offset, length = found[0][4:]
    notes = data[offset:offset + length]
    need(len(notes) == length and notes.count(GNU_NOTE) == 1, 'vmlinux: missing or ambiguous GNU Build ID')
    return notes


def inspect_kernel(d, version, kernel_release, source):
    """Use linker boundaries, never an untrusted search for arbitrary bytes to ignore."""
    image = (d / 'Image').read_bytes()
    smap = (d / 'System.map').read_bytes()
    elf = (d / 'vmlinux').read_bytes()
    notes = elf_notes(elf)
    matches = re.findall(rb'^([0-9a-f]+) . (_text|__start_notes|__stop_notes|system_certificate_list|'
                         rb'__module_cert_end|__cert_list_end)$', smap, re.M)
    addr = {name: int(value, 16) for value, name in matches}
    need(len(addr) == len(matches) == 6, 'System.map: missing or ambiguous note/certificate symbols')
    start, stop, cert, oem, end = [addr[name] - addr[b'_text'] for name in
        (b'__start_notes', b'__stop_notes', b'system_certificate_list', b'__module_cert_end', b'__cert_list_end')]
    need(0 <= start < stop <= cert < oem < end <= len(image), 'System.map: invalid Image offsets')
    need(image[start:stop] == notes, 'Image and vmlinux .notes / GNU Build ID differ')
    at = start + notes.index(GNU_NOTE) + len(GNU_NOTE)
    need(at + 20 <= stop, 'truncated GNU Build ID')
    build_id = image[at:at + 20].hex()
    need(oem == find_cert(image) and end - oem == CERT_SIZE and image[cert:cert+2] == b'\x30\x82' and
         int.from_bytes(image[cert+2:cert+4], 'big') + 4 == oem - cert, 'Image: invalid module certificate layout')
    check_image(image, version, kernel_release, build_id, at, source)
    # Retain the OEM certificate and every other byte, including the note header.
    normalized = bytearray(image)
    normalized[at:at+20] = bytes(20)
    normalized[cert:oem] = bytes(oem - cert)
    return dict(gnu_build_id=build_id, build_id_offset=at, normalized_image_sha256=sha(normalized),
                sha256={'Image': sha(image), 'System.map': sha(smap), 'vmlinux': sha(elf)})


def measure(d, version, source):
    hashes = {}
    for name, path in outputs(d).items():
        data = path.read_bytes()
        hashes[name] = sha(data)
        if name == 'kernel.release':
            kernel_release = data.decode('ascii').strip()
    record = inspect_kernel(d, version, kernel_release, source)
    record['sha256'].update(hashes)
    record['kernel_release'] = kernel_release
    return record


def symbols(path):
    rows = sorted((int(a, 16), n) for a, t, n in (l.split() for l in path.read_text().splitlines()) if t not in 'aA')
    base = next((a for a, n in rows if n == '_text'), None)
    need(base is not None, 'System.map: missing _text')
    rows = [(a - base, n) for a, n in rows if a >= base]
    return [a for a, _ in rows], [n for _, n in rows]


def image_diff(new, old, smap):
    a, b = new.read_bytes(), old.read_bytes()
    if len(a) != len(b):
        return dict(size_differs=[len(a), len(b)])
    at, names = symbols(smap)
    hits, total = collections.Counter(), 0
    for off in range(0, len(a), 4096):
        x, y = a[off:off + 4096], b[off:off + 4096]
        if x != y:
            for i, (p, q) in enumerate(zip(x, y)):
                if p != q:
                    total += 1
                    hits[names[bisect.bisect_right(at, off + i) - 1]] += 1
    return dict(bytes=total, of=len(a), by_symbol=dict(hits.most_common()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('build', type=Path)
    ap.add_argument('--version', help='default: pinned KSU_VERSION_FULL in the patch series')
    ap.add_argument('--strict', action='store_true', help='require the exact current release')
    ap.add_argument('--reference', type=Path, help='original Image, vmlinux and System.map for a symbol diff')
    a = ap.parse_args()
    source = inputs()
    version = a.version if a.version is not None else source['version']
    current = version == source['version']
    need(current or not a.strict, '--strict requires the current source version ' + source['version'])
    release = release_for(source) if current else None
    ref = baseline(version, release)
    expected = ref['sha256'].copy()
    if release:
        expected['System.map'] = release['system_map_sha256']
        expected['vmlinux'] = release['vmlinux_sha256']
    normalized = release['normalized_image_sha256'] if release else None
    if a.reference:
        original = inspect_kernel(a.reference, version, ref['kernel_release'], source if current else None)
        for name, digest in original['sha256'].items():
            if name in expected:
                need(digest == expected[name], f'--reference: {name} differs from {version}')
        need(original['gnu_build_id'] == ref['gnu_build_id'], '--reference: GNU Build ID mismatch')
        if release:
            need(normalized == original['normalized_image_sha256'], '--reference: normalized Image mismatch')
        else:
            expected.update(original['sha256'])
            normalized = original['normalized_image_sha256']

    got = measure(a.build, version, source if current else None)
    result = dict(version=version, mode='strict' if a.strict else 'rebuild',
                  build_id=dict(new=got['gnu_build_id'], reference=ref['gnu_build_id']), files={})
    unexpected = []
    for name, digest in expected.items():
        actual = got['sha256'][name]
        result['files'][name] = 'identical' if digest == actual else 'different ' + actual
        if digest != actual and (a.strict or name not in ('Image', 'vmlinux')):
            unexpected.append(name)
    if got['kernel_release'] != ref['kernel_release']:
        unexpected.append('kernel_release')
    if release and got['build_id_offset'] != release['build_id_offset']:
        unexpected.append('GNU Build ID offset')
    if a.strict and got['gnu_build_id'] != ref['gnu_build_id']:
        unexpected.append('GNU Build ID')
    if normalized and got['normalized_image_sha256'] != normalized:
        unexpected.append('Image outside GNU Build ID and generated certificate')
    if not normalized and result['files']['Image'] != 'identical':
        unexpected.append('historical rebuild needs --reference DIR')
    if a.reference and result['files']['Image'] != 'identical':
        result['image_diff'] = image_diff(a.build / 'Image', a.reference / 'Image', a.reference / 'System.map')
    result['unexpected'] = unexpected
    print(json.dumps(result, indent=1))
    need(not unexpected, f'{version} {result["mode"]} mismatch: ' + ', '.join(unexpected))


if __name__ == '__main__':
    run(main)
