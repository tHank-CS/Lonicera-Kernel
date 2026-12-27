#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Pack a kernel Image into an AnyKernel3 ZIP that is installed from the running phone.

  pack_ak3.py --ak3 DIR --busybox FILE --stock BOOT_IMG ... [--development BUILD_JSON] IMAGE OUTPUT_ZIP

  --ak3      checkout of https://github.com/osm0sis/AnyKernel3 at the commit below
  --busybox  static arm64 busybox from the KernelSU source tree, see the hash below
  --stock    stock boot image of a system the ZIP should accept, 17.0.2.300 is required

The stock images are recognised by hash. The ZIP holds the Image and, for each system,
the metadata that follows the kernel in its stock boot image. On systems other than
17.0.2.300 the installer also swaps the stock module certificate inside the kernel and
asks twice before it writes. This script never talks to a device.
"""
import argparse, io, subprocess, zipfile
from pathlib import Path

from identity import ROOT, need, package_identity, run, sha, write_checked
from pack_boot import (CERT_SIZE, NATIVE, PAGE, SIZE, SYSTEMS, check_boot, find_cert,
                       identify, pack, package_args, stock_cert)

AK3_COMMIT = '41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1'
ENTRY = 'META-INF/com/google/android/'
AK3_SHA256 = {
    ENTRY + 'update-binary': 'cf3ebe7183d5e3f25e9215cde7ef9dd956e836232a70f2a671891ab4889c7e7d',
    ENTRY + 'updater-script': '32973f7f95a7ca60e4be7b740f05d5faa394c7a9cddea23fd3cf636cabb43711',
    'LICENSE': 'df6f65da47d459fdf2a2ef0eadb34f37d838befc91352b64a84f35507bea95cd',
    'tools/ak3-core.sh': '0544478d92865e2f16aab00676de475af8bbbb0abecea738716f4aea3f484c9b',
}
BUSYBOX_SHA256 = '4d60ab3f5a59ebb2ca863f2f514e6924401b581e9b64f602665c008177626651'
FINGERPRINT = 'OnePlus/PKX110/OP60F5L1:17/AP3A.240617.008/%s:user/release-keys'


def ak3_files(directory):
    def git(*args):
        return subprocess.run(['git', '--no-optional-locks', '-C', str(directory), *args],
                              check=True, stdout=subprocess.PIPE).stdout.strip()

    need(git('rev-parse', '--verify', 'HEAD') == AK3_COMMIT.encode(), 'AnyKernel3 is not at ' + AK3_COMMIT)
    need(not git('status', '--porcelain', '--untracked-files=all'), 'AnyKernel3 working tree or index is dirty')
    files = {}
    for name, digest in AK3_SHA256.items():
        path = directory / name
        need(path.is_file() and not path.is_symlink(), f'AnyKernel3: expected regular file {name}')
        data = path.read_bytes().replace(b'\r\n', b'\n')
        need(sha(data) == digest, f'AnyKernel3: {name} SHA-256 mismatch')
        files[name] = data
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--ak3', type=Path, required=True)
    ap.add_argument('--busybox', type=Path, required=True)
    ap.add_argument('--stock', type=Path, action='append', required=True)
    args = package_args(ap, 'zip')
    kernel = args.image.read_bytes()
    cert_at = PAGE + find_cert(kernel)
    title, ref, release = package_identity(kernel, args.development)
    script = (ROOT / 'installer/anykernel.sh').read_bytes()
    if release is not None:
        need(sha(script) == release['installer_sha256'], 'installer/anykernel.sh SHA-256 mismatch')
    need(script.count(b'@KERNEL@') == 1 and b'\nkernel.string=@KERNEL@\n' in script,
         'invalid installer title marker')
    ak3 = ak3_files(args.ak3)
    busybox = args.busybox.read_bytes()
    need(sha(busybox) == BUSYBOX_SHA256, 'unexpected busybox')

    stock = {}
    for path in args.stock:
        data = path.read_bytes()
        name = identify(data, path)
        need(name not in stock, 'duplicate stock image for ' + SYSTEMS[name][0])
        stock[name] = data
    need(NATIVE in stock, 'the stock boot image of 17.0.2.300 is required')
    stock = {name: stock[name] for name in SYSTEMS if name in stock}

    cert = {name: stock_cert(data, name) for name, data in stock.items()}
    boot = {name: pack(data, kernel) for name, data in stock.items()}

    # The images share their first and last page, so the ZIP only needs the parts in between.
    end, foot = 1 + (len(kernel) + PAGE - 1) // PAGE, SIZE // PAGE - 1
    first, last = boot[NATIVE][:PAGE], boot[NATIVE][foot * PAGE:]
    metas = {}
    for name, want in boot.items():
        check_boot(want, name, ref, release)
        meta = want[end * PAGE:foot * PAGE].rstrip(b'\0')
        metas[name] = meta = meta + bytes(-len(meta) % PAGE)
        new = bytearray(SIZE)
        for page, part in ((0, first), (1, kernel), (end, meta), (foot, last)):
            new[page * PAGE:page * PAGE + len(part)] = part
        if name != NATIVE:
            new[cert_at:cert_at + CERT_SIZE] = cert[name]
        need(bytes(new) == want, 'the parts do not rebuild the image for ' + SYSTEMS[name][0])

    expected = (f"SIZE={SIZE};\nMETA_PAGE={end};\nFOOT_PAGE={foot};\nCERT_AT={cert_at};\nWAIT=30;\n"
                f"SUPPORTED='{' / '.join(SYSTEMS[name][0] for name in stock)}';\n"
                "pick() { # <ro.build.display.id>\n  NATIVE=0; CERT=;\n  case \"$1\" in\n")
    for name in stock:
        version, build = SYSTEMS[name][:2]
        extra = 'NATIVE=1' if name == NATIVE else f'CERT=cert-{name}'
        expected += (f"    'PKX110_{version}(CN01)') SHORT={version}; META=meta-{name}; WANT_VENDOR='{FINGERPRINT % build}'; "
                     f"WANT_BOOT={sha(boot[name])}; {extra};;\n")
    expected += "    *) return 1;;\n  esac;\n}\n"

    linux = ref['kernel_release'].split('-')[0]
    notice = f"""{title}, kernel {linux}, for OnePlus 13T PKX110. Built for 17.0.2.300(CN01).
17.0.0.104 and 17.0.1.201 are untested, the installer asks twice there. On those two the stock module certificate in the kernel is swapped for theirs.
AnyKernel3: https://github.com/osm0sis/AnyKernel3 {AK3_COMMIT} (see LICENSE)
busybox 1.36.1 (arm64, GPL-2.0): from https://github.com/tiann/KernelSU aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15
The stock 32-bit AnyKernel3 tools, including magiskboot, are left out and not used.
Image sha256 {sha(kernel)}
""" + ''.join(f'boot image for {SYSTEMS[name][0]} sha256 {sha(data)}\n' for name, data in boot.items())

    files = [(ENTRY + 'update-binary', ak3[ENTRY + 'update-binary'], 0o755),
             (ENTRY + 'updater-script', ak3[ENTRY + 'updater-script'], 0o644),
             ('LICENSE', ak3['LICENSE'], 0o644), ('NOTICE.txt', notice.encode(), 0o644),
             ('anykernel.sh', script.replace(b'@KERNEL@', title.encode()), 0o755), ('expected.sh', expected.encode(), 0o644),
             ('tools/ak3-core.sh', ak3['tools/ak3-core.sh'], 0o755), ('tools/busybox', busybox, 0o755),
             ('part-head', first, 0o644), *[('meta-' + name, data, 0o644) for name, data in metas.items()],
             *[('cert-' + name, cert[name], 0o644) for name in stock if name != NATIVE],
             ('part-foot', last, 0o644), ('Image', kernel, 0o644)]
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data, mode in files:
            info = zipfile.ZipInfo(name, (2026, 12, 23, 0, 0, 0))   # fixed date, repeatable output
            info.external_attr, info.create_system, info.compress_type = (0o100000 | mode) << 16, 3, zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    with zipfile.ZipFile(buffer) as z:
        need(z.namelist() == [name for name, _, _ in files] and
             all(z.read(name) == data for name, data, _ in files), 'ZIP contents mismatch')
        need(z.read('NOTICE.txt').startswith(title.encode() + b', kernel ') and
             b'\nkernel.string=' + title.encode() + b'\n' in z.read('anykernel.sh'), 'ZIP title mismatch')
    write_checked(args.output, buffer.getvalue())
    print(title, ref['gnu_build_id'])
    for name, data in boot.items():
        print(sha(data), 'boot image for', SYSTEMS[name][0])
    print(sha(buffer.getvalue()), args.output)


if __name__ == '__main__':
    run(main)
