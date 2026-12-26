#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Full three-system AK3 tests. Enter through test_zip.sh, not as host root."""
import io
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
from typing import NamedTuple
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
from pack_boot import SIZE, PAGE, SYSTEMS, find_cert, identify, pack, sha
from pack_ak3 import FINGERPRINT, BUSYBOX_SHA256

# Same KernelSU revision as the arm64 binary in the distribution ZIP.
HOST_BB = '060844b0769f7a50262854af027c4d6076a212d160a51309b53057cfb7122900'
ENTRY = 'META-INF/com/google/android/update-binary'
PINNED = {
    ENTRY: 'cf3ebe7183d5e3f25e9215cde7ef9dd956e836232a70f2a671891ab4889c7e7d',
    'META-INF/com/google/android/updater-script': '32973f7f95a7ca60e4be7b740f05d5faa394c7a9cddea23fd3cf636cabb43711',
    'LICENSE': 'df6f65da47d459fdf2a2ef0eadb34f37d838befc91352b64a84f35507bea95cd',
    'tools/ak3-core.sh': '0544478d92865e2f16aab00676de475af8bbbb0abecea738716f4aea3f484c9b',
    'tools/busybox': BUSYBOX_SHA256,
}
EXECUTABLE = {ENTRY, 'tools/ak3-core.sh', 'tools/busybox', 'anykernel.sh'}
MEMBERS = set(PINNED) | {
    'NOTICE.txt', 'anykernel.sh', 'expected.sh', 'Image', 'part-head', 'part-foot',
    'meta-104', 'meta-201', 'meta-300', 'cert-104', 'cert-201',
}


class Case(NamedTuple):
    name: str
    fw: str
    keys: str
    result: str
    message: str
    warnings: int = 0


# U/D = press, u/d = release, r = held, t = touch, end of stream = silence.
CASES = [
    Case('install-300', '300', '', 'new', '回读一致'),
    Case('again-300', '300', '', 'same', '无需写入'),
    Case('install-201', '201', 'UuUu', 'new', '回读一致', 2),
    Case('again-201', '201', '', 'same', '无需写入'),
    Case('install-104', '104', 'ttUutU', 'new', '回读一致', 2),
    Case('cancel-first', '201', 'Dd', 'stop', '已取消。未写入', 1),
    Case('cancel-second', '201', 'UuDd', 'stop', '已取消。未写入', 2),
    Case('timeout-first', '201', '', 'stop', '已自动取消。未写入', 1),
    Case('timeout-second', '104', 'Uu', 'stop', '已自动取消。未写入', 2),
    Case('held-key', '201', 'Urrrru', 'stop', '已自动取消。未写入', 2),
    Case('touch-only', '201', 'tttttt', 'stop', '已自动取消。未写入', 1),
    Case('no-getevent', '201', '', 'stop', '无法读取音量键'),
    Case('unknown-system', '300', '', 'stop', '不在支持范围内'),
    Case('wrong-vendor', '201', '', 'stop', 'vendor 指纹不符'),
    Case('wrong-device', '300', '', 'stop', 'Unsupported device'),
    Case('locked', '300', '', 'stop', '未确认 Bootloader'),
    Case('damaged-zip', '201', 'UuUu', 'stop', '镜像哈希不符', 2),
    Case('write-error', '201', 'UuUu', 'restore', '已恢复原来的 boot', 2),
    Case('restore-fails', '201', 'UuUu', 'alarm', '不要重启手机', 2),
    Case('again-104', '104', '', 'same', '无需写入'),
    Case('unreadable-old', '300', '', 'stop', '无法读取当前 boot'),
    Case('short-backup', '300', '', 'stop', '无法备份或验证'),
    Case('bad-backup-hash', '300', '', 'stop', '无法备份或验证'),
    Case('restore-unreadable', '300', '', 'unverified', '不要重启手机'),
]
REAL_TIMEOUT = Case('timeout-30', '201', '', 'stop', '已自动取消。未写入', 1)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read_file(path, limit):
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= limit, f'invalid file: {path.name}')
    return path.read_bytes()


def prepare(archive, host, stock_dir):
    """Only run the pinned AK3 shell and this checkout's installer. No ZIP binaries."""
    bb = read_file(host, 4 << 20)
    require(sha(bb) == HOST_BB, 'unexpected x86-64 BusyBox')
    raw_zip = read_file(archive, 64 << 20)
    print('ZIP SHA-256', sha(raw_zip), flush=True)
    with ZipFile(io.BytesIO(raw_zip)) as z:
        entries = z.infolist()
        require(len(entries) == len(MEMBERS) and set(z.namelist()) == MEMBERS,
                'expected exactly one copy of each three-system ZIP member')
        require(sum(i.file_size for i in entries) <= 64 << 20, 'oversized ZIP')
        for item in entries:
            mode = 0o100755 if item.filename in EXECUTABLE else 0o100644
            require(item.external_attr >> 16 == mode and item.compress_type == ZIP_DEFLATED
                    and not item.flag_bits & 1, 'unexpected ZIP attributes: ' + item.filename)
        files = {name: z.read(name) for name in MEMBERS}
    for name, digest in PINNED.items():
        require(sha(files[name]) == digest, 'unexpected ' + name)
    template = (HERE / 'anykernel.sh').read_bytes()
    normalized, count = re.subn(rb'(?m)^kernel\.string=[A-Za-z0-9 .+()_-]+$',
                                b'kernel.string=@KERNEL@', files['anykernel.sh'])
    require(count == 1 and normalized == template, 'installer differs from this checkout')

    # Derive both the expected digest and the "already installed" fixture from
    # the reference boot packer. Never source unvalidated shell from a ZIP.
    image = files['Image']
    expected = {}
    originals = {}
    for fw in SYSTEMS:
        raw = read_file(stock_dir / (fw + '.img'), SIZE)
        require(identify(raw) == fw, 'incorrect stock ' + fw)
        originals[fw] = raw
        expected[fw] = pack(raw, image)
    meta = 1 + (len(image) + PAGE - 1) // PAGE
    config = (f'SIZE={SIZE};\nMETA_PAGE={meta};\nFOOT_PAGE={SIZE // PAGE - 1};\n'
              f'CERT_AT={PAGE + find_cert(image)};\nWAIT=30;\n'
              "SUPPORTED='17.0.0.104 / 17.0.1.201 / 17.0.2.300';\n"
              'pick() { # <ro.build.display.id>\n  NATIVE=0; CERT=;\n  case "$1" in\n')
    for fw, boot in expected.items():
        ver, build = SYSTEMS[fw][:2]
        option = 'NATIVE=1' if fw == '300' else 'CERT=cert-' + fw
        config += (f"    'PKX110_{ver}(CN01)') SHORT={ver}; META=meta-{fw}; "
                   f"WANT_VENDOR='{FINGERPRINT % build}'; WANT_BOOT={sha(boot)}; {option};;\n")
    config += '    *) return 1;;\n  esac;\n}\n'
    require(config.encode() == files['expected.sh'], 'expected.sh conflicts with stock or Image')
    files['tools/busybox'] = bb
    return files, originals, expected


# Count actual write attempts even when a restore leaves the old bytes intact.
DD = r'''#!/bin/ash
case " $* " in
  *" of=/dev/block/"*)
    dest=
    for arg in "$@"; do case "$arg" in of=*) dest=${arg#of=};; esac; done
    echo "$dest" >> /writes || exit 93
    echo write >> /io
    /bin/busybox dd "$@" || exit 1
    case "$(cat /scenario)" in
      restore-fails) ;;
      write-error|restore-unreadable) [ "$(wc -l < /writes)" = 1 ] || exit 0;;
      *) exit 0;;
    esac
    echo X | /bin/busybox dd of="$dest" bs=1 count=1 conv=notrunc
    exit $?
    ;;
  *" if=/dev/block/"*)
    if [ "$(cat /scenario)" = short-backup ]; then
      exec /bin/busybox dd "$@" bs=4096 count=1
    fi;;
esac
exec /bin/busybox dd "$@"
'''
HASH = r'''#!/bin/ash
case "$1" in /dev/block/*) [ ! -s /writes ] || echo readback >> /io;; esac
case "$(cat /scenario):$1" in
  unreadable-old:/dev/block/*|bad-backup-hash:*/Download/*) touch /injected; exit 1;;
  restore-unreadable:/dev/block/*)
    if [ "$(wc -l < /writes)" = 2 ]; then touch /injected; exit 1; fi;;
esac
exec /bin/busybox sha256sum "$@"
'''
BLOCKDEV = r'''#!/bin/ash
[ -f "$2" ] || exit 1
case "$1" in
  --getsize64) wc -c < "$2";;
  --setrw) exit 0;;
  --flushbufs) [ ! -s /writes ] || echo flush >> /io;;
  *) exit 1;;
esac
'''
EVENT = r'''#!/bin/ash
[ "$*" = "-lqc 1" ] || { touch /badargs; exit 1; }
[ -e /first-key ] || cat /proc/uptime > /first-key
k=$(cut -c1 /keys); cut -c2- /keys > /next; mv /next /keys
case "$k" in
  U) echo 'EV_KEY KEY_VOLUMEUP DOWN';;
  u) echo 'EV_KEY KEY_VOLUMEUP UP';;
  r) echo 'EV_KEY KEY_VOLUMEUP REPEAT';;
  D) echo 'EV_KEY KEY_VOLUMEDOWN DOWN';;
  d) echo 'EV_KEY KEY_VOLUMEDOWN UP';;
  t) echo 'EV_ABS ABS_MT_POSITION_X 000004d2';;
  *) exec sleep 60;;
esac
'''
CHROOT = r'''
set -eu
mount -t proc -o ro,nosuid,nodev,noexec proc "$1/proc"
mount --bind "$1/cmdline" "$1/proc/cmdline"
exec env -i PATH=/bin:/usr/sbin chroot "$1" /bin/busybox ash /go > "$1/log" 2> "$1/errors"
'''
GO = r'''
/bin/busybox --install -s /bin || exit 91
ash /zygote &
cd /tmp || exit 92
unzip -oq /sdcard/test.zip META-INF/com/google/android/update-binary || exit 93
exec ash META-INF/com/google/android/update-binary 3 1 /sdcard/test.zip
'''


def test_copy(files, damaged, wait):
    parts = dict(files)
    parts['expected.sh'] = parts['expected.sh'].replace(b'WAIT=30;', f'WAIT={wait};'.encode())
    parts.update({'tools/dd': DD.encode(), 'tools/sha256sum': HASH.encode(),
                  'tools/blockdev': BLOCKDEV.encode(),
                  'tools/sync': b'#!/bin/ash\n[ ! -s /writes ] || echo sync >> /io\n'})
    if damaged:
        image = bytearray(parts['Image'])
        image[20_000_000] ^= 1
        parts['Image'] = image
    buf = io.BytesIO()
    with ZipFile(buf, 'w', ZIP_DEFLATED, compresslevel=1) as z:
        for name, data in parts.items():
            z.writestr(name, data)
    return buf.getvalue()


def run_case(root, case, slot, bb, archive, original, wanted, wait):
    for sub in ('bin', 'system/bin', 'dev/block/by-name', 'proc', 'tmp', 'sdcard/Download'):
        (root / sub).mkdir(parents=True)
    (root / 'bin/busybox').write_bytes(bb)
    (root / 'bin/busybox').chmod(0o755)
    (root / 'sdcard/test.zip').write_bytes(archive)
    # No real disks or host device nodes are mapped into the chroot.
    (root / 'dev/null').touch()
    with (root / 'dev/zero').open('xb') as f:
        f.truncate(SIZE)
    (root / 'writes').touch()
    (root / 'io').touch()
    (root / 'scenario').write_text(case.name)
    (root / 'keys').write_text(case.keys + '\n')
    (root / 'go').write_text(GO)
    (root / 'zygote').write_text('sleep 180\n')
    lock = 'green' if case.name == 'locked' else 'orange'
    (root / 'cmdline').write_text('oplusboot.verifiedbootstate=' + lock + '\n')
    dev = 'OP5913L1' if case.name == 'wrong-device' else 'OP60F5L1'
    version = '17.0.3.500' if case.name == 'unknown-system' else SYSTEMS[case.fw][0]
    vendor = FINGERPRINT % SYSTEMS['300' if case.name == 'wrong-vendor' else case.fw][1]
    prop = root / 'bin/getprop'
    prop.write_text(f'''#!/bin/ash
case "$1" in
  ro.product.device) echo {dev};;
  ro.build.display.id) echo 'PKX110_{version}(CN01)';;
  ro.boot.slot_suffix) echo _{slot};;
  ro.vendor.build.fingerprint) echo '{vendor}';;
esac
''')
    prop.chmod(0o755)
    if case.name != 'no-getevent':
        event = root / 'system/bin/getevent'
        event.write_text(EVENT)
        event.chmod(0o755)

    disks = root / 'dev/block/by-name'
    target = disks / ('boot_' + slot)
    old = wanted if case.result == 'same' else original
    target.write_bytes(old)
    others = {}
    for prefix in ('boot', 'init_boot', 'vendor_boot', 'recovery'):
        for side in ('a', 'b'):
            f = disks / f'{prefix}_{side}'
            if f != target:
                others[f] = original if prefix == 'boot' else f.name.encode()
                f.write_bytes(others[f])

    proc = subprocess.run(['unshare', '-mpf', '--propagation', 'private', '--kill-child',
                           'bash', '-c', CHROOT, 'lk-case', root], timeout=2 * wait + 45)
    log = (root / 'log').read_text(errors='replace')
    writes = (root / 'writes').read_text().splitlines()
    files = list((root / 'sdcard/Download').iterdir())
    expect_rc = 0 if case.result in ('same', 'new') else 1
    count = {'same': 0, 'stop': 0, 'new': 1, 'restore': 2, 'alarm': 2, 'unverified': 2}[case.result]
    actual = target.read_bytes()
    checks = {
        'exit': proc.returncode == expect_rc,
        'message': case.message in log,
        'confirmation': log.count('秒后自动取消') == case.warnings and not (root / 'badargs').exists(),
        'writes': writes == [f'/dev/block/by-name/boot_{slot}'] * count,
        'I/O order': (root / 'io').read_text().splitlines() == ['write', 'sync', 'flush', 'readback'] * count,
        'contents': actual == b'X' + old[1:] if case.result == 'alarm'
                    else actual == (wanted if case.result == 'new' else old),
        'non-targets': all(p.read_bytes() == body for p, body in others.items()),
        'restore claim': ('已恢复原来的 boot' in log) == (case.result == 'restore'),
        'success claim': ('写入完成，回读一致' in log) == (case.result == 'new'),
    }
    backup = root / 'sdcard/Download' / f'boot_{slot}-backup-{sha(old)[:12]}.img'
    if count or case.name == 'bad-backup-hash':
        checks['backup'] = files == [backup] and backup.read_bytes() == old
    elif case.name == 'short-backup':
        checks['truncated backup'] = files == [backup] and backup.read_bytes() == old[:PAGE]
    else:
        checks['no backup'] = not files
    if case.name in ('bad-backup-hash', 'unreadable-old', 'restore-unreadable'):
        checks['fault reached'] = (root / 'injected').exists()
    if not count:
        checks['no backup claim'] = '已备份当前 boot' not in log
    timing = ''
    if case.name in ('timeout-first', 'timeout-30'):
        start = float((root / 'first-key').read_text().split()[0])
        elapsed = float(Path('/proc/uptime').read_text().split()[0]) - start
        # The installer truncates uptime to whole seconds when setting the deadline.
        checks['timeout'] = elapsed >= wait - 1 and f'{wait} 秒后自动取消' in log
        timing = f' wait={wait}s observed={elapsed:.2f}s'
    failed = [name for name, value in checks.items() if not value]
    if failed:
        print(log[-800:], (root / 'errors').read_text(errors='replace')[-400:], file=sys.stderr)
        raise ValueError(f'rc={proc.returncode} writes={len(writes)} failed: {", ".join(failed)}')
    print(f'ok {case.name} slot={slot} exit={proc.returncode} writes={count} backups={len(files)}{timing}', flush=True)


def main():
    catalog = {c.name: c for c in CASES}
    require(len(catalog) == len(CASES) and catalog, 'empty or duplicate case catalog')
    if sys.argv[1:] == ['--list']:
        print(*catalog, sep='\n')
        return 0
    tmp, zip_path, bb_path, stock, delay, slots, discovered, *names = sys.argv[1:]
    require(os.geteuid() == 0 and os.path.ismount(tmp) and os.statvfs(tmp).f_flag & os.ST_NODEV,
            'run inside the test_zip.sh private mount')
    if int(discovered) == len(CASES) + 1:
        catalog[REAL_TIMEOUT.name] = REAL_TIMEOUT
        require(names == list(catalog) and slots == 'both', 'incomplete release plan')
    require(int(discovered) == len(catalog), 'unexpected case count')
    require(names and len(set(names)) == len(names) and all(n in catalog for n in names), 'invalid selection')
    plan = [(catalog[n], slot) for n in names for slot in ('ab' if slots == 'both' else slots)]
    require(slots in ('a', 'b', 'both') and 1 <= int(delay) <= 30, 'invalid slot or delay')
    total = int(discovered) * 2
    executed = passed = 0
    try:
        files, originals, expected = prepare(Path(zip_path), Path(bb_path), Path(stock))
        archives = {}
        for case, slot in plan:
            wait = 30 if case == REAL_TIMEOUT else int(delay)
            key = (case.name == 'damaged-zip', wait)
            if key not in archives:
                archives[key] = test_copy(files, *key)
            executed += 1
            try:
                with tempfile.TemporaryDirectory(dir=tmp) as work:
                    run_case(Path(work), case, slot, files['tools/busybox'], archives[key],
                             originals[case.fw], expected[case.fw], wait)
            except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
                print(f'FAIL {case.name} slot={slot}: {exc}', file=sys.stderr)
            else:
                passed += 1
    finally:
        print(f'ZIP discovered={total} selected={len(plan)} executed={executed} passed={passed} '
              f'failed={executed-passed} skipped={total-executed}', flush=True)
    if not (len(plan) == executed == passed > 0):
        return 1
    print('ZIP CASES PASSED' if total == passed else 'SELECTED ZIP CASES PASSED')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, BadZipFile) as error:
        sys.exit(f'ERROR: {error}')
