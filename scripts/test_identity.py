#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Offline CLI regression with two real builds and a stock .300 boot image."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from compare import outputs
from identity import ROOT, baseline, inputs, need, release_for, run, sha
from pack_boot import CERT_SIZE, find_cert


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('original', type=Path, help='current release build directory or flat archive')
    ap.add_argument('other', type=Path, help='a different Lonicera build of the same kernel release')
    ap.add_argument('stock', type=Path, help='unmodified PKX110 17.0.2.300 boot')
    a = ap.parse_args()
    source = inputs()
    ref = baseline(source['version'], release_for(source))
    count = 0

    def check(script, *args, error=None):
        nonlocal count
        result = subprocess.run([sys.executable, '-B', ROOT / 'scripts' / script, *args],
                                capture_output=True, text=True)
        if error:
            need(result.returncode == 1 and error in result.stderr and 'Traceback' not in result.stderr,
                 f'expected {error}, got {result.returncode}: {result.stderr}')
            if script.startswith('pack_'):
                need(not args[-1].exists(), 'rejected package left an output')
        else:
            need(result.returncode == 0, f'{script}: {result.stderr}')
        count += 1
        print('ok', script, error or 'accepted')
        return result.stdout

    check('compare.py', a.original, '--strict', '--reference', a.original)
    check('compare.py', a.other, '--strict', error='expected A43-')
    check('compare.py', a.original, '--reference', a.other, error='expected A43-')
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp)
        boot = d / 'boot.img'
        check('pack_boot.py', a.stock, a.original / 'Image', boot)
        need(sha(boot.read_bytes()) == ref['boot_image']['sha256'], 'wrong boot digest')
        for name, path in outputs(a.original).items():
            shutil.copyfile(path, d / name)
        shutil.copyfile(a.original / 'System.map', d / 'System.map')
        image = (a.original / 'Image').read_bytes()
        elf = (a.original / 'vmlinux').read_bytes()
        cert = find_cert(image)
        rejected = d / 'rejected.img'
        zip_args = ['--ak3', d, '--busybox', d / 'unused', '--stock', a.stock]
        for bad, reason in (((a.other / 'Image').read_bytes(), 'expected A43-'),
                            (image[:-1] + bytes([image[-1] ^ 1]), 'Image SHA-256'),
                            (image[:cert] + bytes(CERT_SIZE) + image[cert+CERT_SIZE:], 'OEM module certificate'),
                            (image + image[cert:cert+CERT_SIZE], 'OEM module certificate')):
            (d / 'Image').write_bytes(bad)
            check('pack_boot.py', a.stock, d / 'Image', rejected, error=reason)
            check('pack_ak3.py', *zip_args, d / 'Image', d / 'rejected.zip', error=reason)

        # Simulate both allowed changes without generating keys or executing binaries.
        old = bytes.fromhex(ref['gnu_build_id'])
        new = bytes([old[0] ^ 1]) + old[1:]
        need(image.count(old) == elf.count(old) == 1, 'ambiguous ID in test inputs')
        changed = bytearray(image.replace(old, new))
        changed[cert - 1] ^= 1
        (d / 'Image').write_bytes(changed)
        (d / 'vmlinux').write_bytes(elf.replace(old, new))
        report = json.loads(check('compare.py', d))
        need(report['build_id']['new'] == new.hex(), 'picked an embedded Build ID')
        check('compare.py', d, '--strict', error='GNU Build ID')
        check('pack_boot.py', a.stock, d / 'Image', rejected, error='GNU Build ID')
        changed[4096] ^= 1
        (d / 'Image').write_bytes(changed)
        check('compare.py', d, error='Image outside GNU Build ID')
        (d / 'Image').write_bytes(image)
        check('compare.py', d, '--strict', error='.notes')
        (d / 'vmlinux').write_bytes(elf)
        with (d / 'System.map').open('ab') as f:
            f.write(b'\n')
        check('compare.py', d, '--strict', error='System.map')
    print(f'{count} identity checks passed')


if __name__ == '__main__':
    run(main)
