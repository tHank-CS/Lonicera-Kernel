#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Extract the stock GKI module signing certificate from your own stock boot image.

  extract_cert.py STOCK_BOOT_IMG

Expects boot from PKX110_17.0.2.300(CN01). Writes local/pkx110-oem-gki.pem. The
certificate is public data found inside the stock kernel; no private key is
involved.
"""
import base64, hashlib, sys
from pathlib import Path

DER_SHA256 = '35d648a369442346eada75a775785b5adf900e17f490991a72d295e0912b0c77'
PEM_SHA256 = 'ac4a6e50990238456517f55ca5e0a7856e86edbf3975381d780b98abfbb37b82'
SIZE = 1357
HEAD = b'\x30\x82' + (SIZE - 4).to_bytes(2, 'big')


def find(data):
    at = data.find(HEAD)
    while at >= 0:
        der = data[at:at + SIZE]
        if hashlib.sha256(der).hexdigest() == DER_SHA256:
            return der
        at = data.find(HEAD, at + 1)
    raise SystemExit('Certificate not found. Is this the stock boot image of PKX110_17.0.2.300(CN01)?')


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        raise SystemExit(__doc__)
    text = base64.encodebytes(find(Path(sys.argv[1]).read_bytes())).decode().replace('\n', '')
    pem = '-----BEGIN CERTIFICATE-----\n' + '\n'.join(text[i:i + 64] for i in range(0, len(text), 64)) + '\n-----END CERTIFICATE-----\n'
    if hashlib.sha256(pem.encode()).hexdigest() != PEM_SHA256:
        raise SystemExit('PEM encoding differs from the one used for F1.3')
    out = Path(__file__).resolve().parent.parent / 'local/pkx110-oem-gki.pem'
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(pem.encode())
    print('wrote', out)


if __name__ == '__main__':
    main()
