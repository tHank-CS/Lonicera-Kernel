#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Validate a synced, patched workspace before using any of its tools."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess

from apply import CERT, CERT_SHA256
from compare import measure
from identity import ROOT, definitions, inputs, need, read_json, run, sha


def git(path, *args):
    return subprocess.run(['git', '--no-optional-locks', '--no-replace-objects', '-C', str(path), *args],
                          stdout=subprocess.PIPE, check=True,
                          env=dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                                   GIT_TERMINAL_PROMPT='0')).stdout


def workspace(ws, targets):
    source = inputs()
    upstream = read_json(ROOT / 'manifest/upstream.json')
    patched = read_json(ROOT / 'manifest/patched.json')
    wanted = (ROOT / 'manifest/targets.txt').read_text().splitlines()
    need(wanted and all(re.fullmatch(r'//common:[a-z0-9_]+', t) for t in wanted)
         and len(wanted) == len(set(wanted)) and (targets is None or targets == wanted),
         'invalid or changed manifest/targets.txt')
    cert = ws / 'common' / CERT
    need(cert.is_file() and not cert.is_symlink() and sha(cert.read_bytes()) == CERT_SHA256,
         f'{cert}: missing or incorrect OEM certificate; check scripts/apply.py')
    projects = {}
    for pin in upstream['projects']:
        path = pin['path']
        d = ws / path
        need(d.resolve() == d and ws in d.parents and (d / '.git').is_dir() and path not in projects,
             f'{path}: missing, redirected or duplicate Git project')
        patch = patched.get(path)
        head, tree = git(d, 'rev-parse', 'HEAD', 'HEAD^{tree}').decode().splitlines()
        need(tree == (patch or pin)['tree'], f'{path}: wrong tree {tree}, check patched.json and upstream.json')
        if patch:
            need(patch['base'] == pin['commit'], f'{path}: patched base differs from upstream')
            base = git(d, 'rev-parse', '--verify', f"HEAD~{patch['count']}").decode().strip()
            need(base == pin['commit'], f'{path}: wrong base commit')
        else:
            need(head == pin['commit'], f'{path}: wrong upstream commit')
        status = git(d, 'status', '--porcelain=v1', '-z', '--untracked-files=all', '--ignored')
        allowed = [b'!! ' + CERT.encode()] if path == 'common' else []
        dirty = [s for s in status.split(b'\0') if s and s not in allowed]
        need(not dirty, f'{path}: dirty working tree or index {dirty[:3]!r}')
        projects[path] = dict(head=head, tree=tree)
    need(patched.keys() <= projects.keys() and 'prebuilts/clang/host/linux-x86' in projects,
         'missing patched project or compiler in upstream.json')
    required = {'tools/bazel', 'MODULE.bazel', 'WORKSPACE', 'WORKSPACE.bzlmod'}
    need({link['path'] for link in upstream['links']} == required and len(upstream['links']) == len(required),
         'incorrect workspace links in upstream.json')
    for link in upstream['links']:
        dest = ws / link['path']
        target = ws / link['target']
        need(dest.is_symlink() and os.readlink(dest) == os.path.relpath(target, dest.parent)
             and target.is_file(), f'{dest}: incorrect workspace link')
    actual = definitions((ws / 'common/drivers/kernelsu/Kbuild').read_bytes() + b'\n' +
                         (ws / 'common/include/linux/susfs.h').read_bytes())
    need(all(source[k] == v for k, v in actual.items()), 'Kbuild or SUSFS version differs from the patch series')
    return dict(source=source, projects=projects, links=upstream['links'], targets=wanted, certificate=CERT_SHA256)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('workspace', type=Path)
    ap.add_argument('--targets', nargs='+')
    ap.add_argument('--record', nargs=2, type=Path, metavar=('INPUTS_JSON', 'BUILD_DIR'))
    args = ap.parse_args()
    info = workspace(args.workspace.resolve(), args.targets)
    if args.record:
        before, directory = args.record
        need(info == read_json(before), 'workspace inputs changed during the build')
        info.update(measure(directory, info['source']['version'], info['source']))
    print(json.dumps(info, indent=1))


if __name__ == '__main__':
    run(main)
