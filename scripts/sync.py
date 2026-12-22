#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Fetch the pinned upstream projects into a new workspace.

  sync.py WORKSPACE [--mirror DIR] [--jobs N]

--mirror points at an existing repo-style checkout (a directory holding
.repo/projects). It is only read. Without it, everything comes from the URLs in
manifest/upstream.json. Every commit and tree id is checked after checkout.
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)


def git(d, *a, **k):
    return subprocess.run(['git', '-C', str(d), *a], check=True, capture_output=True, text=True, env=ENV, **k).stdout.strip()


def fetch(ws, p, mirror):
    d = ws / p['path']
    d.mkdir(parents=True)
    git(d, 'init', '-q', '-b', 'upstream')
    git(d, 'config', 'gc.auto', '0')
    git(d, 'remote', 'add', 'upstream', p['url'])
    src = p['url'] if mirror is None else (mirror / '.repo/projects' / (p['path'] + '.git')).resolve(strict=True).as_uri()
    git(d, 'fetch', '-q', '--depth=1', '--no-tags', src, p['commit'])
    git(d, 'checkout', '-q', '-B', 'upstream', p['commit'])
    got = git(d, 'rev-parse', 'HEAD', 'HEAD^{tree}').split()
    if got != [p['commit'], p['tree']]:
        raise SystemExit(f"{p['path']}: expected {p['commit']}, got {got}")
    print('ok', p['path'], p['commit'][:12], flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('workspace', type=Path)
    ap.add_argument('--mirror', type=Path)
    ap.add_argument('--jobs', type=int, default=4)
    a = ap.parse_args()
    if sys.platform == 'win32':
        raise SystemExit('Use a case-sensitive Linux filesystem (WSL ext4 works, /mnt/* does not).')
    m = json.loads((ROOT / 'manifest/upstream.json').read_text())
    ws = a.workspace.resolve()
    if ws.exists() and any(ws.iterdir()):
        raise SystemExit(f'{ws} is not empty')
    ws.mkdir(parents=True, exist_ok=True)
    # Shallow, nested paths never overlap in this manifest, so projects can be fetched in parallel.
    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(lambda p: fetch(ws, p, a.mirror and a.mirror.resolve()), m['projects']))
    for l in m['links']:
        dest = ws / l['path']
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.symlink_to(os.path.relpath(ws / l['target'], dest.parent))
    print('synced', len(m['projects']), 'projects into', ws)


if __name__ == '__main__':
    main()
