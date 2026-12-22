#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Put a kernel Image into a copy of the stock boot image.

  pack_boot.py STOCK_BOOT_IMG IMAGE OUTPUT

Only for boot from PKX110_17.0.2.300(CN01). The stock header, command line and
AVB metadata are kept, but the metadata no longer matches the contents, so the
result only boots on an unlocked bootloader. This script never talks to a device.
"""
import hashlib, struct, sys
from pathlib import Path

STOCK_SHA256 = 'bc44548d67190bc2a37c8e5b8040c3b3d81a49b585c79ca17ef86ecb51e5eecc'
SIZE, PAGE = 100663296, 4096
STOCK_KERNEL = 37001728
SEG, META = 37007360, 37023744   # signature blocks after the stock kernel, vbmeta
END = SIZE - 64                  # AVB footer


def need(ok, what):
    if not ok:
        raise SystemExit('refused: ' + what)


def pack(stock, kernel):
    need(len(stock) == SIZE and hashlib.sha256(stock).hexdigest() == STOCK_SHA256, 'not the expected stock boot image')
    need(struct.unpack_from('<8s9I', stock) == (b'ANDROID!', STOCK_KERNEL, 0, 0, 1584, 0, 0, 0, 0, 4), 'boot header')
    need(struct.unpack_from('>4sIIQQQ', stock, END) == (b'AVBf', 1, 0, META, META, 2368), 'AVB footer')
    need(kernel[56:60] == b'ARM\x64' and struct.unpack_from('<Q', kernel, 24)[0] & 7 == 2, 'not an arm64 4K Image')
    kernel_end = PAGE + (len(kernel) + PAGE - 1) // PAGE * PAGE
    shift = kernel_end - SEG
    need(shift >= 0 and not any(stock[END - shift:END]), 'kernel size leaves no room for the metadata')
    out = bytearray(SIZE)
    out[:PAGE] = stock[:PAGE]
    out[PAGE:PAGE + len(kernel)] = kernel
    out[kernel_end:END] = stock[SEG:END - shift]
    out[END:] = stock[END:]
    struct.pack_into('<I', out, 8, len(kernel))
    struct.pack_into('>QQ', out, END + 12, META + shift, META + shift)
    return bytes(out)


def main():
    if len(sys.argv) != 4 or sys.argv[1] in ('-h', '--help'):
        raise SystemExit(__doc__)
    stock, image, output = map(Path, sys.argv[1:4])
    data = pack(stock.read_bytes(), image.read_bytes())
    with output.open('xb') as f:   # never overwrite
        f.write(data)
    need(output.read_bytes() == data, 'read-back mismatch')
    print(hashlib.sha256(data).hexdigest(), output)


if __name__ == '__main__':
    main()
