#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Apply the patch series to a freshly synced workspace.

  apply.py WORKSPACE [--cert FILE]

Each patch becomes one commit on a local branch named "lonicera". The resulting
trees must match manifest/patched.json. The stock GKI module signing certificate
is copied in as an untracked file; it is not part of this repository
(see docs/BUILD.md).
"""
import argparse, hashlib, json, os, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CERT = 'pkx110-oem-gki.pem'
CERT_SHA256 = 'ac4a6e50990238456517f55ca5e0a7856e86edbf3975381d780b98abfbb37b82'
WHO = 'Lonicera apply'
ENV = dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
           GIT_AUTHOR_NAME=WHO, GIT_AUTHOR_EMAIL='apply@localhost',
           GIT_COMMITTER_NAME=WHO, GIT_COMMITTER_EMAIL='apply@localhost')


def git(d, *a, **k):
    return subprocess.run(['git', '-C', str(d), *a], check=True, stdout=subprocess.PIPE, env=ENV, **k).stdout.decode().strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('workspace', type=Path)
    ap.add_argument('--cert', type=Path, default=ROOT / 'local' / CERT)
    a = ap.parse_args()
    ws = a.workspace.resolve()
    cert = a.cert.read_bytes() if a.cert.is_file() else None
    if cert is None or hashlib.sha256(cert).hexdigest() != CERT_SHA256:
        raise SystemExit(f'{a.cert} is missing or is not the certificate this version was built with. See docs/BUILD.md.')
    for path, want in json.loads((ROOT / 'manifest/patched.json').read_text()).items():
        d = ws / path
        if git(d, 'rev-parse', 'HEAD') != want['base'] or git(d, 'status', '--porcelain'):
            raise SystemExit(f'{d} is not a clean checkout of {want["base"]}')
        git(d, 'checkout', '-q', '-b', 'lonicera')
        patches = sorted((ROOT / 'patches' / want['patches']).glob('*.patch'))
        if len(patches) != want['count']:
            raise SystemExit(f'expected {want["count"]} patches for {path}, found {len(patches)}')
        for p in patches:
            body = p.read_bytes()
            git(d, 'apply', '--index', '--whitespace=nowarn', '-', input=body)
            git(d, 'commit', '-q', '-F', '-', input=body.split(b'\n---\ndiff --git ', 1)[0] + b'\n')
        tree = git(d, 'rev-parse', 'HEAD^{tree}')
        if tree != want['tree'] or git(d, 'status', '--porcelain'):
            raise SystemExit(f'{path}: tree {tree}, expected {want["tree"]}')
        print('ok', path, len(patches), 'patches, tree', tree)
    (ws / 'common' / CERT).write_bytes(cert)
    exclude = ws / 'common/.git/info/exclude'
    exclude.write_text(exclude.read_text() + f'/{CERT}\n')


if __name__ == '__main__':
    main()
