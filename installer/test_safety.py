#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise installer safety checks with ordinary files and Bash, without a device.

Uses a synthetic 1 MiB image and stubs for AK3 setup and native firmware
selection. Use test_zip.sh for ZIP entry, device detection and key handling.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
# Review --show-fixture before updating this hash of the remapped test code.
# The Android installer itself must never be sourced on the host.
FIXTURE_SHA256 = 'f2b6d1998563c1fbdaec453a0e47927f3f7b8763609a0fa2a008e6aa7922dd2e'
PAGE = 4096
OLD = b'O' * (1 << 20)
NEW = b'H' * PAGE + b'I' * (2 * PAGE) + b'M' * PAGE + bytes(251 * PAGE) + b'F' * PAGE

# Expected outcome -> scenarios. Every scenario is independent on both slots.
GROUPS = {
    'install': 'clean reuse secondary cmdline',
    'skip': 'again',
    'reject': ('firmware vendor locked inactive wrong-slot wrong-size bad-image bad-expected '
               'no-dir stale truncated no-space short-copy late-copy-error sync-backup '
               'empty-old empty-backup bad-old bad-backup short-old wrong-name '
               'old-error backup-error image-error both-empty false-recovery '
               'size-error size-changed slot-changed changed setrw flush-before'),
    'recover': 'short-write readback sync-write flush-write',
    'block': 'restore-missing restore-modified restore-check restore-slot',
    'alarm': 'restore-corrupt restore-read restore-hash restore-sync restore-flush',
}
CASES = {name: goal for goal, names in GROUPS.items() for name in names.split()}
# Exit status, number of target writes, required message.
EXPECT = {
    'install': (0, 1, '写入完成，回读一致'),
    'skip': (0, 0, '无需写入'),
    'reject': (1, 0, '未写入'),
    'recover': (1, 2, '已恢复原来的 boot'),
    'block': (1, 1, '不要重启'),
    'alarm': (1, 2, '不要重启'),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fixture():
    source = (HERE / 'anykernel.sh').read_text(encoding='utf8')
    imports = '. tools/ak3-core.sh;\n. ./expected.sh;'
    if source.count(imports) != 1:
        raise ValueError('AK3 setup changed; review fixture boundaries')
    body = source.split(imports)[1]
    for path, local in {
        '/dev/block/': 'blocks/', '/dev/zero': 'zeros', '/dev/null': 'sink',
        '/proc/cmdline': 'cmdline', '/proc/uptime': 'uptime',
        '/system/bin/getevent': 'no-getevent', '/postinstall/tmp': 'postinstall',
        '/sdcard/Download': 'primary', '/data/media/0/Download': 'secondary',
    }.items():
        body = body.replace(path, local)
    return (HERE / 'test_stubs.sh').read_text(encoding='utf8') + '\n\n' + body


def shell():
    if os.name == 'nt':
        git = shutil.which('git')
        if git:
            for folder in Path(git).resolve().parents:
                bash = folder / 'bin/bash.exe'
                if bash.is_file() and (folder / 'usr/bin/sha256sum.exe').is_file():
                    return str(bash)
        raise OSError('Git for Windows with Bash must be on PATH')
    return shutil.which('bash') or '/bin/bash'


def run_case(bash, script, root, path, slot, name):
    goal = CASES[name]
    other = 'b' if slot == 'a' else 'a'
    original = NEW if goal == 'skip' else OLD[:-1] if name == 'wrong-size' else OLD
    files = {'zeros': bytes(len(OLD)), 'part-head': NEW[:PAGE], 'part-foot': NEW[-PAGE:],
             'Image': b'?' if name == 'bad-image' else NEW[PAGE:3*PAGE],
             'metadata': NEW[3*PAGE:4*PAGE], 'fixture.sh': script, 'events': b''}
    for filename, data in files.items():
        (path / filename).write_bytes(data)
    state = 'green' if name == 'locked' else 'orange'
    (path / 'cmdline').write_bytes(f'oplusboot.verifiedbootstate={state} androidboot.slot_suffix=_{slot}\n'.encode())
    blocks = path / 'blocks/by-name'
    blocks.mkdir(parents=True)
    target = blocks / f'boot_{slot}'
    target.write_bytes(original)
    others = {f'boot_{other}': b'B' * len(OLD), 'init_boot_a': b'A', 'init_boot_b': b'B'}
    for filename, data in others.items():
        (blocks / filename).write_bytes(data)

    if name not in ('no-dir', 'secondary'):
        (path / 'primary').mkdir()
    if name != 'no-dir':
        (path / 'secondary').mkdir()
    backup = path / ('secondary' if name == 'secondary' else 'primary') / f'boot_{slot}-backup-{sha(OLD)[:12]}.img'
    existing = {'reuse': OLD, 'stale': b'S' * len(OLD), 'truncated': b'S'}.get(name)
    if existing:
        backup.write_bytes(existing)

    env = {k: os.environ[k] for k in ('SystemRoot', 'WINDIR', 'ComSpec') if k in os.environ}
    env.update(PATH='/usr/bin:/bin', LC_ALL='C', HOME=str(path), TEMP=str(root), TMP=str(root),
               TMPDIR='.', CASE=name, SLOT='_'+slot, OTHER='_'+other,
               SLOT_SELECT='inactive' if name == 'inactive' else '',
               BUILD='other' if name == 'firmware' else 'native',
               VENDOR='other' if name == 'vendor' else 'vendor',
               OLD=sha(OLD), WANT_BOOT='' if name == 'bad-expected' else sha(NEW))
    result = subprocess.run([bash, '--noprofile', '--norc', 'fixture.sh'], cwd=path, env=env,
                            capture_output=True, encoding='utf8', timeout=30)
    events = (path / 'events').read_text(encoding='utf8').splitlines()
    writes = [e for e in events if e.startswith('write:')]
    rc, count, message = EXPECT[goal]
    actual = target.read_bytes()
    checks = {
        'exit': result.returncode == rc, 'stderr': not result.stderr,
        'message': message in result.stdout, 'destination': 'invalid-destination' not in events,
        'writes': writes == [f'write:blocks/by-name/boot_{slot}'] * count,
        'non-target': all((blocks / f).read_bytes() == data for f, data in others.items()),
        'restored': ('已恢复原来的 boot' in result.stdout) == (goal == 'recover'),
        'success': ('写入完成，回读一致' in result.stdout) == (goal == 'install'),
    }
    expected = NEW if goal in ('install', 'block') else original
    # The stub flips one byte on the first write and, for restore-corrupt,
    # again after rollback. A failed read can leave correct but unverified data.
    if goal == 'block' or name == 'restore-corrupt':
        expected = expected[:PAGE+1] + b'X' + expected[PAGE+2:]
    checks['content'] = actual == expected
    if goal in ('block', 'alarm'):
        checks['first-write-failed'] = 'corrupt:1' in events
    if existing:
        checks['preserved'] = backup.read_bytes() == existing and 'copy' not in events
    if writes and name not in ('restore-missing', 'restore-modified'):
        checks['backup'] = backup.read_bytes() == OLD
    if goal == 'recover':
        checks['verified'] = 'hash:boot:2' in events
    if name in ('empty-old', 'bad-old', 'short-old', 'old-error', 'wrong-name', 'both-empty', 'false-recovery'):
        checks['reject-before-backup'] = 'copy' not in events
    if name not in ('clean', 'again', 'reuse', 'secondary', 'cmdline', 'firmware', 'vendor', 'locked',
                    'inactive', 'wrong-slot', 'wrong-size', 'bad-image', 'bad-expected', 'no-dir', 'stale', 'truncated'):
        checks['fault-reached'] = any(e.startswith('fault:') for e in events)
    failed = [k for k, passed in checks.items() if not passed]
    if failed:
        raise ValueError(f'{failed}: rc={result.returncode}, events={events}, '
                         f'output={result.stdout[-180:]!r}, stderr={result.stderr[-180:]!r}')
    return len(writes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--slot', choices=('a', 'b', 'both'), default='both')
    parser.add_argument('--case', action='append', choices=sorted(CASES), help='exact name, repeatable')
    parser.add_argument('--list', action='store_true', help='list scenarios without executing')
    parser.add_argument('--show-fixture', action='store_true', help='print remapped shell and digest without executing')
    args = parser.parse_args()
    if not CASES or len(CASES) != sum(len(group.split()) for group in GROUPS.values()):
        parser.error('empty or duplicate safety case catalog')
    if args.list:
        print('\n'.join(CASES))
        return 0
    script = fixture().encode()
    if args.show_fixture:
        sys.stdout.buffer.write(script)
        print('Fixture SHA-256:', sha(script), file=sys.stderr)
        return 0
    if re.search(rb'/(dev|proc|sys|system|data|sdcard|postinstall)/', script) or sha(script) != FIXTURE_SHA256:
        parser.error('unreviewed fixture; inspect --show-fixture before updating FIXTURE_SHA256')
    slots = 'ab' if args.slot == 'both' else args.slot
    tasks = [(s, c) for s in slots for c in (args.case or CASES)]
    if not tasks or len(set(tasks)) != len(tasks):
        parser.error('expected at least one distinct case; remove duplicates')
    bash = shell()
    failed = 0
    with tempfile.TemporaryDirectory(prefix='ak3-test-') as tmp:
        root = Path(tmp).resolve()
        for slot, name in tasks:
            try:
                with tempfile.TemporaryDirectory(dir=root) as case:
                    writes = run_case(bash, script, root, Path(case), slot, name)
                print(f'PASS {slot} {name} writes={writes}', flush=True)
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                failed += 1
                print(f'FAIL {slot} {name}: {exc}', file=sys.stderr, flush=True)
    print(f'SAFETY discovered={2 * len(CASES)} selected={len(tasks)} executed={len(tasks)} '
          f'passed={len(tasks)-failed} failed={failed} skipped={2 * len(CASES)-len(tasks)}')
    return int(failed != 0)


if __name__ == '__main__':
    sys.exit(main())
