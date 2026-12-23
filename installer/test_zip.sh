#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Run an installer ZIP against fake partitions in an unprivileged chroot (WSL). No device involved.
# test_zip.sh ZIP X64_BUSYBOX DIR_WITH_104.img_201.img_300.img CASE_REGEX [SECONDS_TO_WAIT]
set -euo pipefail
zip=$1 bb=$2 st=$3 only=$4 wait=${5:-4}
top=$(mktemp -d); trap 'rm -rf "$top"' EXIT
h() { sha256sum "$1" | cut -d' ' -f1; }
python3 - "$zip" "$bb" "$top" "$wait" <<'P'
import sys,zipfile
src,bb,top,wait=sys.argv[1:]
z=zipfile.ZipFile(src);files={i.filename:z.read(i) for i in z.infolist()}
assert files['expected.sh'].count(b'WAIT=30;')==1
files['expected.sh']=files['expected.sh'].replace(b'WAIT=30;',b'WAIT=%s;'%wait.encode())   # shorter only in the test copy
files['tools/busybox']=open(bb,'rb').read()
files['tools/blockdev']=b'#!/bin/ash\ncase $1 in --getsize64) wc -c < "$2";; esac\n'   # the fake partition is a file
def put(p,f):
    with zipfile.ZipFile(f'{top}/{p}.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as o:
        for n,d in f.items():o.writestr(n,d)
put('test',files)
k=bytearray(files['Image']);k[20000000]^=1;put('bad',files|{'Image':bytes(k)})
# first write to the partition is damaged, later ones work; with /always every write is damaged
put('fail',files|{'tools/dd':b'''#!/bin/ash
/bin/busybox dd "$@"; r=$?
case "$*" in *of=/dev/block/*) if [ -f /always ] || [ ! -f /hit ]; then touch /hit; echo x | /bin/busybox dd of=/dev/block/by-name/boot_a seek=99 conv=notrunc 2>/dev/null; fi;; esac
exit $r
'''})
open(top+'/exp','wb').write(files['expected.sh'])
P
want() { grep "meta-$1;" "$top/exp" | grep -o "WANT_BOOT=[0-9a-f]*" | cut -d= -f2; }
declare -A VER=([104]=17.0.0.104 [201]=17.0.1.201 [300]=17.0.2.300 [999]=17.0.3.500) FP=([104]=V.f7c25c_16dedc9_16ad148 [201]=V.e4e36c_18a0cac_188d882 [300]=V.1f6d045_8059ff_7a9090 [999]=V.none)
bad=0
# name zip system keys expected(new|old|any) exit pattern [warnings shown] [device] [lock state] [vendor of system]
# keys: U/D press, u/d release, r repeat of a held key, t touch noise, . nothing for one read
run() {
    [[ "$1" =~ ^($only)$ ]] || return 0
    local name=$1 v=$3 keys=$4 warn=${8:-0} dev=${9:-OP60F5L1} lock=${10:-orange} fp=${FP[${11:-$3}]} r=$top/root src=$3
    [ "$v" != 999 ] || src=300
    rm -rf "$r"; mkdir -p "$r"/{bin,proc,dev/block/by-name,tmp,sdcard/Download,system/bin}
    cp "$bb" "$r/bin/busybox"; chmod 755 "$r/bin/busybox"; "$r/bin/busybox" --install -s "$r/bin" 2>/dev/null || true
    for l in "$r"/bin/*; do [ -L "$l" ] && ln -sfn busybox "$l"; done
    cp "$top/$2.zip" "$r/sdcard/k.zip"; cp "$st/$src.img" "$r/dev/block/by-name/boot_a"; : > "$r/dev/null"; : > "$r/dev/zero"; : > "$r/dev/block/by-name/init_boot_a"
    local old; old=$(h "$st/$src.img")
    if [[ "$name" == again* ]]; then cp "$top/new-$v" "$r/dev/block/by-name/boot_a"; old=$(h "$top/new-$v"); fi
    printf 'a oplusboot.verifiedbootstate=%s b\n' "$lock" > "$r/cmdline"
    cat > "$r/bin/getprop" <<G
#!/bin/ash
case \$1 in ro.product.device) echo $dev;; ro.build.display.id) echo 'PKX110_${VER[$v]}(CN01)';; ro.boot.slot_suffix) echo _a;;
ro.vendor.build.fingerprint) echo 'OnePlus/PKX110/OP60F5L1:17/AP3A.240617.008/$fp:user/release-keys';; esac
G
    printf %s "$keys" > "$r/keys"
    cat > "$r/system/bin/getevent" <<'G'
#!/bin/ash
[ "$*" = "-lqc 1" ] || { echo "bad args $*" > /badargs; exit 1; }
k=$(cut -c1 /keys); cut -c2- /keys > /keys2; mv /keys2 /keys
e() { printf '/dev/input/event%s: %-12s %-20s %-20s\n' "$@"; exit 0; }
case "$k" in U) e 1 EV_KEY KEY_VOLUMEUP DOWN;; u) e 1 EV_KEY KEY_VOLUMEUP UP;; r) e 1 EV_KEY KEY_VOLUMEUP REPEAT;;
D) e 0 EV_KEY KEY_VOLUMEDOWN DOWN;; d) e 0 EV_KEY KEY_VOLUMEDOWN UP;; t) e 5 EV_ABS ABS_MT_POSITION_X 000004d2;; esac
exec sleep 60
G
    chmod 755 "$r/bin/getprop" "$r/system/bin/getevent"; echo 'sleep 100' > "$r/zygote"
    [ "$name" != restore-fails ] || touch "$r/always"; [ "$name" != no-getevent ] || rm "$r/system/bin/getevent"
    cat > "$r/go" <<'G'
mount -t proc proc /proc; mount -o bind /cmdline /proc/cmdline; ash /zygote & z=$!
cd /tmp; unzip -oq /sdcard/k.zip META-INF/com/google/android/update-binary
ash META-INF/com/google/android/update-binary 3 1 /sdcard/k.zip; r=$?; kill $z; exit $r
G
    local rc=0; env -i PATH=/bin:/usr/bin:/usr/sbin:/sbin R="$r" unshare -Urmpf bash -c 'mount --bind /dev/zero $R/dev/zero; mount --bind /dev/null $R/dev/null; exec chroot $R /bin/ash /go' > "$top/log" 2>"$top/err" || rc=$?
    local got n w ok=1; got=$(h "$r/dev/block/by-name/boot_a"); n=$(ls "$r/sdcard/Download" | wc -l); w=$(grep -c '秒后自动取消' "$top/log" || true)
    case $5 in new) [ "$got" = "$(want "$v")" ] || ok=0;; old) [ "$got" = "$old" ] && { [ "$2" = fail ] || [ "$n" = 0 ]; } || ok=0;; esac
    [ "$rc" = "$6" ] && grep -q "$7" "$top/log" && [ "$w" = "$warn" ] && [ ! -e "$r/badargs" ] || ok=0
    if [ $ok = 1 ]; then echo "ok   $name (exit $rc, warnings $w, backups $n)"; else echo "FAIL $name rc=$rc warnings=$w got=$got"; grep -v 'ui_print $' "$top/log" | tail -25; tail -5 "$top/err"; bad=1; fi
    case $name in install-*) cp "$r/dev/block/by-name/boot_a" "$top/new-$v"; [ "$(h "$r"/sdcard/Download/*)" = "$old" ] && echo "     backup matches the old boot" || bad=1;; esac
    [ "$name" != install-201 ] || grep ui_print "$top/log" | sed 's/^ *ui_print//;/^ *$/d;s/^/     > /'
}
run install-300     test 300 ''      new 0 '回读一致'
run again-300       test 300 ''      new 0 '无需写入'
run install-201     test 201 UuUu    new 0 '回读一致' 2
run again-201       test 201 ''      new 0 '无需写入' 0
run install-104     test 104 ttUutU  new 0 '回读一致' 2
run cancel-first    test 201 Dd      old 1 '已取消。未写入' 1
run cancel-second   test 201 UuDd    old 1 '已取消。未写入' 2
run timeout-first   test 201 ''      old 1 '已自动取消。未写入' 1
run timeout-second  test 104 Uu      old 1 '已自动取消。未写入' 2
run held-key        test 201 Urrrru  old 1 '已自动取消。未写入' 2
run touch-only      test 201 tttttt  old 1 '已自动取消。未写入' 1
run no-getevent     test 201 UuUu    old 1 '无法读取音量键' 0
run unknown-system  test 999 UuUu    old 1 '不在支持范围内' 0
run wrong-vendor    test 201 UuUu    old 1 'vendor 指纹不符' 0 OP60F5L1 orange 300
run wrong-device    test 300 UuUu    old 1 'Unsupported device' 0 OP5913L1
run locked          test 201 UuUu    old 1 '未确认 Bootloader' 0 OP60F5L1 green
run damaged-zip     bad  201 UuUu    old 1 '镜像哈希不符' 2
run write-error     fail 201 UuUu    old 1 '已恢复原来的 boot' 2
run restore-fails   fail 201 UuUu    any 1 '不要重启手机' 2
[ $bad = 0 ]; echo ALL PASSED
