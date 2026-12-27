#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Put a kernel Image into a copy of the stock boot image.

  pack_boot.py [--development BUILD_JSON] STOCK_BOOT_IMG IMAGE OUTPUT

Accepts the stock boot image of PKX110 17.0.2.300, 17.0.1.201 and 17.0.0.104, which
is recognised by hash. The result is only for that system version. For the two older
versions the stock module certificate inside the kernel is swapped for theirs.

The stock header, command line and AVB metadata are kept, but the metadata no longer
matches the contents, so the result only boots on an unlocked bootloader. This script
never talks to a device.
"""
import argparse, struct
from pathlib import Path

from identity import need, package_identity, run, sha, write_checked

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


def find_cert(kernel, expected=NATIVE):
    """Require exactly one known OEM module certificate, for the expected system."""
    head, found = b'\x30\x82' + (CERT_SIZE - 4).to_bytes(2, 'big'), []
    known = {row[3] for row in SYSTEMS.values()}
    at = kernel.find(head)
    while at >= 0:
        digest = sha(kernel[at:at + CERT_SIZE])
        if digest in known:
            found.append((at, digest))
        at = kernel.find(head, at + 1)
    need(len(found) == 1 and found[0][1] == SYSTEMS[expected][3],
         f'Image: expected exactly one OEM module certificate for {SYSTEMS[expected][0]}')
    return found[0][0]


def pack(stock, kernel):
    """Boot image for the system of this stock image, with its own certificate and metadata."""
    name = identify(stock)
    need(struct.unpack_from('<8s9I', stock) == (b'ANDROID!', STOCK_KERNEL, 0, 0, 1584, 0, 0, 0, 0, 4), 'boot header')
    need(struct.unpack_from('>4sIIQQQ', stock, END) == (b'AVBf', 1, 0, META, META, 2368), 'AVB footer')
    need(kernel[56:60] == b'ARM\x64' and struct.unpack_from('<Q', kernel, 24)[0] & 7 == 2, 'not an arm64 4K Image')
    at = find_cert(kernel)
    cert = stock_cert(stock, name)
    if name != NATIVE:
        kernel = kernel[:at] + cert + kernel[at + CERT_SIZE:]
        need(find_cert(kernel, name) == at, 'target module certificate offset changed')
    kernel_end = PAGE + (len(kernel) + PAGE - 1) // PAGE * PAGE
    shift = kernel_end - SEG
    need(shift >= 0 and META + shift + 2368 <= END and not any(stock[END - shift:END]),
         'kernel size leaves no room for the metadata')
    out = bytearray(SIZE)
    out[:PAGE] = stock[:PAGE]
    out[PAGE:PAGE + len(kernel)] = kernel
    out[kernel_end:END] = stock[SEG:END - shift]
    out[END:] = stock[END:]
    struct.pack_into('<I', out, 8, len(kernel))
    struct.pack_into('>QQ', out, END + 12, META + shift, META + shift)
    return bytes(out)


def package_args(ap, suffix):
    ap.add_argument('--development', type=Path, metavar='BUILD_JSON',
                    help='use a local build record instead of the release baseline')
    ap.add_argument('image', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    if args.development:
        need(args.output.name.endswith('.dev.' + suffix), 'development output must end in .dev.' + suffix)
    return args


def check_boot(data, name, ref, release):
    if release is not None:
        expected = ref['boot_image']['sha256'] if name == NATIVE else release['legacy_boot_sha256'][name]
        need(len(data) == ref['boot_image']['bytes'] and sha(data) == expected,
             f'boot image for {SYSTEMS[name][0]} differs from the release digest or size')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('stock', type=Path)
    args = package_args(ap, 'img')
    kernel = args.image.read_bytes()
    find_cert(kernel)
    title, ref, release = package_identity(kernel, args.development)
    stock = args.stock.read_bytes()
    name = identify(stock, args.stock)
    data = pack(stock, kernel)
    check_boot(data, name, ref, release)
    write_checked(args.output, data)
    print(title, ref['gnu_build_id'])
    print(sha(data), args.output, 'only for', SYSTEMS[name][0])


if __name__ == '__main__':
    run(main)
