#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare a build with the reference hashes of a version.

  compare.py BUILD_DIR [--version F1.3.2fix] [--reference DIR]

BUILD_DIR is the path printed by build.sh. Hashes come from
baseline/VERSION.json.
With --reference (a directory with the original Image, vmlinux and System.map)
the differing bytes of Image are also listed by symbol.

Every kernel build creates a new module signing key, so Image is not expected to
be byte-identical unless the same key is used. See docs/BUILD.md.
"""
import argparse, bisect, collections, hashlib, json, struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def outputs(d):
    common = d.parent
    return {
        'Image': d / 'Image',
        '.config': common / 'kernel_aarch64_config/out_dir/.config',
        'kernel.release': d / 'include/config/kernel.release',
        'Module.symvers': d / 'Module.symvers',
        'modules.builtin': d / 'modules.builtin',
        'modules.builtin.modinfo': d / 'modules.builtin.modinfo',
        'abi_symbollist': common / 'kernel_aarch64_kmi_symbol_list/abi_symbollist',
        'gki_aarch64_protected_modules': common / 'android/gki_aarch64_protected_modules',
    }


def build_id(vmlinux):
    # Read the .notes section only: other programs embedded in vmlinux have their own Build ID.
    data = vmlinux.read_bytes()
    shoff, = struct.unpack_from('<Q', data, 40)
    size, count, names = struct.unpack_from('<HHH', data, 58)
    rows = [struct.unpack_from('<IIQQQQ', data, shoff + i * size) for i in range(count)]
    strings = rows[names][4]
    notes = next(data[r[4]:r[4] + r[5]] for r in rows if data.startswith(b'.notes\0', strings + r[0]))
    at = notes.index(b'\x04\0\0\0\x14\0\0\0\x03\0\0\0GNU\0')
    return notes[at + 16:at + 36].hex()


def symbols(path):
    rows = sorted((int(a, 16), n) for a, t, n in (l.split() for l in path.read_text().splitlines()) if t not in 'aA')
    base = next(a for a, n in rows if n == '_text')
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
    ap.add_argument('--version', default='F1.3.2fix')
    ap.add_argument('--reference', type=Path)
    a = ap.parse_args()
    ref = json.loads((ROOT / f'baseline/{a.version}.json').read_text())
    result = dict(build_id=dict(new=build_id(a.build / 'vmlinux'), reference=ref['gnu_build_id']), files={})
    for name, p in outputs(a.build).items():
        h = sha(p)
        result['files'][name] = 'identical' if h == ref['sha256'][name] else 'different ' + h
    if a.reference and result['files']['Image'] != 'identical':
        result['image_diff'] = image_diff(a.build / 'Image', a.reference / 'Image', a.reference / 'System.map')
    print(json.dumps(result, indent=1))
    unexpected = [n for n, v in result['files'].items() if v != 'identical' and n != 'Image']
    raise SystemExit(1 if unexpected else 0)


if __name__ == '__main__':
    main()
