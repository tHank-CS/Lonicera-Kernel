#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Write the commits on top of the pinned upstream as patches.

  export.py WORKSPACE

Regenerates patches/<name>/*.patch and the expected trees in
manifest/patched.json. Commit identities are left out on purpose.
"""
import json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TREES = {'common': 'common', 'build/kernel': 'build-kernel'}
CERT = 'pkx110-oem-gki.pem'
ENV = dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)


def git(d, *a):
    return subprocess.run(['git', '-C', str(d), *a], check=True, capture_output=True, env=ENV).stdout


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        raise SystemExit(__doc__)
    ws = Path(sys.argv[1]).resolve()
    pins = {p['path']: p for p in json.loads((ROOT / 'manifest/upstream.json').read_text())['projects']}
    out = {}
    for path, name in TREES.items():
        d, pin = ws / path, pins[path]['commit']
        if git(d, 'status', '--porcelain').strip():
            raise SystemExit(f'{d} has uncommitted changes')
        if CERT.encode() in git(d, 'ls-files'):
            raise SystemExit(f'{CERT} must not be committed')
        commits = git(d, 'rev-list', '--reverse', '--first-parent', f'{pin}..HEAD').decode().split()
        dest = ROOT / 'patches' / name
        dest.mkdir(parents=True, exist_ok=True)
        for old in dest.glob('*.patch'):
            old.unlink()
        for n, c in enumerate(commits, 1):
            msg = git(d, 'log', '-1', '--format=%B', c).strip()
            slug = re.sub(rb'[^a-z0-9.]+', b'-', msg.split(b'\n')[0].lower()).strip(b'-')[:60].strip(b'-').decode()
            diff = git(d, 'diff', '--binary', '--full-index', '--no-renames', '--no-ext-diff', c + '^', c)
            (dest / f'{n:04d}-{slug}.patch').write_bytes(msg + b'\n---\n' + diff)
        out[path] = dict(patches=name, base=pin, count=len(commits), tree=git(d, 'rev-parse', 'HEAD^{tree}').decode().strip())
        print(path, len(commits), out[path]['tree'])
    (ROOT / 'manifest/patched.json').write_text(json.dumps(out, indent=1) + '\n', newline='\n')


if __name__ == '__main__':
    main()
