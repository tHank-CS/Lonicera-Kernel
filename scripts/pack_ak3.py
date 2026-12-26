#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Pack a kernel Image into an AnyKernel3 ZIP that is installed from the running phone.

  pack_ak3.py --ak3 DIR --busybox FILE --stock BOOT_IMG [--stock BOOT_IMG ...] IMAGE OUTPUT_ZIP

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

from pack_boot import CERT_SIZE, NATIVE, PAGE, SIZE, SYSTEMS, find_cert, identify, need, pack, sha, stock_cert

ROOT = Path(__file__).resolve().parent.parent
TITLE = 'Lonicera F1.3.2fix + FinaSU 2.1.1 + SUSFS 2.4.0'
AK3_COMMIT = '41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1'
BUSYBOX_SHA256 = '4d60ab3f5a59ebb2ca863f2f514e6924401b581e9b64f602665c008177626651'
FINGERPRINT = 'OnePlus/PKX110/OP60F5L1:17/AP3A.240617.008/%s:user/release-keys'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--ak3', type=Path, required=True)
    ap.add_argument('--busybox', type=Path, required=True)
    ap.add_argument('--stock', type=Path, action='append', required=True)
    ap.add_argument('image', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()

    head = subprocess.run(['git', '-C', str(args.ak3), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    need(head == AK3_COMMIT, 'AnyKernel3 is not at ' + AK3_COMMIT)
    busybox = args.busybox.read_bytes()
    need(sha(busybox) == BUSYBOX_SHA256, 'unexpected busybox')
    text = lambda path: path.read_bytes().replace(b'\r\n', b'\n')

    stock = {}
    for path in args.stock:
        data = path.read_bytes()
        stock[identify(data, path)] = data
    need(NATIVE in stock, 'the stock boot image of 17.0.2.300 is required')
    stock = {name: stock[name] for name in SYSTEMS if name in stock}

    kernel = args.image.read_bytes()
    cert = {name: stock_cert(data, name) for name, data in stock.items()}
    cert_at = PAGE + find_cert(kernel)
    boot = {name: pack(data, kernel) for name, data in stock.items()}

    # The images share their first and last page, so the ZIP only needs the parts in between.
    end, foot = 1 + (len(kernel) + PAGE - 1) // PAGE, SIZE // PAGE - 1
    first, last = boot[NATIVE][:PAGE], boot[NATIVE][foot * PAGE:]
    metas = {}
    for name, want in boot.items():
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

    notice = f"""{TITLE}, kernel 6.6.118, for OnePlus 13T PKX110. Built for 17.0.2.300(CN01).
17.0.0.104 and 17.0.1.201 are untested, the installer asks twice there. On those two the stock module certificate in the kernel is swapped for theirs.
AnyKernel3: https://github.com/osm0sis/AnyKernel3 {AK3_COMMIT} (see LICENSE)
busybox 1.36.1 (arm64, GPL-2.0): from https://github.com/tiann/KernelSU aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15
The stock 32-bit AnyKernel3 tools, including magiskboot, are left out and not used.
Image sha256 {sha(kernel)}
""" + ''.join(f'boot image for {SYSTEMS[name][0]} sha256 {sha(data)}\n' for name, data in boot.items())

    script = text(ROOT / 'installer/anykernel.sh')
    need(script.count(b'@KERNEL@') == 1, 'installer/anykernel.sh has no title mark')
    binary = 'META-INF/com/google/android/'
    files = [(binary + 'update-binary', text(args.ak3 / binary / 'update-binary'), 0o755),
             (binary + 'updater-script', text(args.ak3 / binary / 'updater-script'), 0o644),
             ('LICENSE', text(args.ak3 / 'LICENSE'), 0o644), ('NOTICE.txt', notice.encode(), 0o644),
             ('anykernel.sh', script.replace(b'@KERNEL@', TITLE.encode()), 0o755), ('expected.sh', expected.encode(), 0o644),
             ('tools/ak3-core.sh', text(args.ak3 / 'tools/ak3-core.sh'), 0o755), ('tools/busybox', busybox, 0o755),
             ('part-head', first, 0o644), *[('meta-' + name, data, 0o644) for name, data in metas.items()],
             *[('cert-' + name, cert[name], 0o644) for name in stock if name != NATIVE],
             ('part-foot', last, 0o644), ('Image', kernel, 0o644)]
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data, mode in files:
            info = zipfile.ZipInfo(name, (2026, 12, 23, 0, 0, 0))   # fixed date, repeatable output
            info.external_attr, info.create_system, info.compress_type = (0o100000 | mode) << 16, 3, zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    with args.output.open('xb') as f:   # never overwrite
        f.write(buffer.getvalue())
    with zipfile.ZipFile(args.output) as z:
        need(z.testzip() is None and all(z.read(name) == data for name, data, _ in files), 'read-back mismatch')
    for name, data in boot.items():
        print(sha(data), 'boot image for', SYSTEMS[name][0])
    print(sha(args.output.read_bytes()), args.output)


if __name__ == '__main__':
    main()
