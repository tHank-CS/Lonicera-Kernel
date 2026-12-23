#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Put a kernel Image into a copy of the stock boot image.

  pack_boot.py STOCK_BOOT_IMG IMAGE OUTPUT

Accepts the stock boot image of PKX110 17.0.2.300, 17.0.1.201 and 17.0.0.104, which
is recognised by hash. The result is only for that system version. For the two older
versions the stock module certificate inside the kernel is swapped for theirs.

The stock header, command line and AVB metadata are kept, but the metadata no longer
matches the contents, so the result only boots on an unlocked bootloader. This script
never talks to a device.
"""
import hashlib, struct, sys
from pathlib import Path

NATIVE = '300'
# short name: version, vendor build, stock boot SHA-256, module certificate SHA-256
SYSTEMS = {
    '104': ('17.0.0.104', 'V.f7c25c_16dedc9_16ad148', '65310dde9cb71b4c3f433c80131c0d904461a26601d5e2ae6397dee8d972cb62',
            'af757bb05cef543bb9b8fb1886283d87a5968a785ac445c6f504fcf9a027438c'),
    '201': ('17.0.1.201', 'V.e4e36c_18a0cac_188d882', '276e3993508ffe5f6d4c45689491cb6f793ce303fc95d79170d5c347c2b6d071',
            '602c20a46b885716c1fd558b215499356005d8ee06e50a3169e96b8268824f1e'),
    '300': ('17.0.2.300', 'V.1f6d045_8059ff_7a9090', 'bc44548d67190bc2a37c8e5b8040c3b3d81a49b585c79ca17ef86ecb51e5eecc',
            '35d648a369442346eada75a775785b5adf900e17f490991a72d295e0912b0c77'),
}
SIZE, PAGE = 100663296, 4096
STOCK_KERNEL = 37001728
SEG, META = 37007360, 37023744       # signature blocks after the stock kernel, vbmeta
END = SIZE - 64                      # AVB footer
CERT_AT, CERT_SIZE = 0x2109b00, 1357  # module certificate inside each stock kernel

sha = lambda data: hashlib.sha256(data).hexdigest()


def need(ok, what):
    if not ok:
        raise SystemExit('refused: ' + what)


def identify(stock, source='input'):
    """Short name of the system this stock boot image belongs to."""
    digest = sha(stock)
    name = next((n for n, system in SYSTEMS.items() if system[2] == digest), None)
    need(name, f'{source} is not a known stock boot image')
    return name


def stock_cert(stock, name):
    cert = stock[PAGE + CERT_AT:PAGE + CERT_AT + CERT_SIZE]
    need(sha(cert) == SYSTEMS[name][3], 'module certificate of ' + SYSTEMS[name][0])
    return cert


def find_cert(kernel):
    """Offset of the 17.0.2.300 module certificate in a Lonicera Image."""
    head, found = b'\x30\x82' + (CERT_SIZE - 4).to_bytes(2, 'big'), []
    at = kernel.find(head)
    while at >= 0:
        if sha(kernel[at:at + CERT_SIZE]) == SYSTEMS[NATIVE][3]:
            found.append(at)
        at = kernel.find(head, at + 1)
    need(len(found) == 1, 'the Image does not contain the 17.0.2.300 module certificate exactly once')
    return found[0]


def pack(stock, kernel):
    """Boot image for the system of this stock image, with its own certificate and metadata."""
    name = identify(stock)
    need(struct.unpack_from('<8s9I', stock) == (b'ANDROID!', STOCK_KERNEL, 0, 0, 1584, 0, 0, 0, 0, 4), 'boot header')
    need(struct.unpack_from('>4sIIQQQ', stock, END) == (b'AVBf', 1, 0, META, META, 2368), 'AVB footer')
    need(kernel[56:60] == b'ARM\x64' and struct.unpack_from('<Q', kernel, 24)[0] & 7 == 2, 'not an arm64 4K Image')
    if name != NATIVE:
        at = find_cert(kernel)
        kernel = kernel[:at] + stock_cert(stock, name) + kernel[at + CERT_SIZE:]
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
    source, image, output = map(Path, sys.argv[1:4])
    stock = source.read_bytes()
    name = identify(stock, source)
    data = pack(stock, image.read_bytes())
    with output.open('xb') as f:   # never overwrite
        f.write(data)
    need(output.read_bytes() == data, 'read-back mismatch')
    print(sha(data), output, 'only for', SYSTEMS[name][0])


if __name__ == '__main__':
    main()
