### AnyKernel3 Ramdisk Mod Script
## osm0sis @ xda-developers
# Lonicera kernels for PKX110, built for 17.0.2.300(CN01). expected.sh lists the systems that are let in.
# On any other listed system the user has to confirm twice with the volume keys, no answer means cancel.
# boot has no ramdisk on this device, so the image is rebuilt from fixed parts and checked by hash.
# Each system keeps its own stock boot metadata, so its boot security patch date never changes. The kernel
# trusts one stock module certificate; on the older systems it is swapped for theirs, which has the same size.

### AnyKernel setup
# global properties
properties() { '
kernel.string=@KERNEL@
do.devicecheck=1
do.modules=0
do.systemless=0
do.cleanup=1
do.cleanuponabort=1
device.name1=OP60F5L1
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; } # end properties

BLOCK=boot;
IS_SLOT_DEVICE=1;
NO_MAGISK_CHECK=1;

# import functions/variables and setup patching - see for reference (DO NOT REMOVE)
. tools/ak3-core.sh;
. ./expected.sh;

sha() {
  local line digest;
  line=$(sha256sum "$1" 2>/dev/null) || return 1;
  digest=${line%% *};
  valid_digest "$digest" || return 1;
  case "$line" in
    "$digest  $1"|"$digest *$1"|"$digest $1") printf '%s\n' "$digest";;
    *) return 1;;
  esac;
}

valid_digest() {
  [ "${#1}" -eq 64 ] || return 1;
  case "$1" in *[!0-9a-f]*) return 1;; esac;
}

# Do not accept a directory, a link, a short file, or a hash command that failed.
file_matches() {
  local bytes value;
  [ -f "$1" ] && [ -r "$1" ] && [ ! -L "$1" ] || return 1;
  bytes=$(wc -c < "$1") || return 1;
  [ "$bytes" -eq "$SIZE" ] 2>/dev/null || return 1;
  value=$(sha "$1") || return 1;
  [ "$value" = "$2" ];
}

target_ok() {
  local bytes active;
  case "$SLOT" in _a|_b) ;; *) return 1;; esac;
  [ "$SLOT_SELECT" != inactive ] || return 1;
  case "$BLOCK" in
    /dev/block/by-name/boot"$SLOT"|/dev/block/bootdevice/by-name/boot"$SLOT"|/dev/block/platform/*/by-name/boot"$SLOT") ;;
    *) return 1;;
  esac;
  active=$(getprop ro.boot.slot_suffix) || return 1;
  if [ -z "$active" ]; then
    active=$(getprop ro.boot.slot) || return 1;
    if [ -n "$active" ]; then
      active=_$active;
    else
      grep -Eq "(^|[[:space:]])androidboot[.](slot_suffix=$SLOT|slot=${SLOT#_})([[:space:]]|$)" /proc/cmdline || return 1;
      active=$SLOT;
    fi;
  fi;
  [ "$active" = "$SLOT" ] || return 1;
  bytes=$(blockdev --getsize64 "$BLOCK" 2>/dev/null) || return 1;
  [ "$bytes" = "$SIZE" ];
}

backup_boot() {
  local dir file prefix;
  prefix=$(printf '%.12s' "$old") || return 1;
  for dir in /sdcard/Download /data/media/0/Download; do
    [ -d "$dir" ] && [ -w "$dir" ] || continue;
    file="$dir/boot$SLOT-backup-$prefix.img";
    if [ ! -e "$file" ] && [ ! -L "$file" ]; then
      # Never truncate a previous backup, even if another installer races this one.
      (set -C && dd if="$BLOCK" bs=1048576 > "$file") 2>/dev/null || return 1;
    fi;
    sync || return 1;
    file_matches "$file" "$old" || return 1;
    backup=$file;
    return 0;
  done;
  return 1;
}

write_verified() {
  local readback;
  dd if="$1" of="$BLOCK" bs=1048576 conv=fsync,notrunc 2>/dev/null || return 1;
  sync || return 1;
  blockdev --flushbufs "$BLOCK" 2>/dev/null || return 1;
  readback=$(sha "$BLOCK") || return 1;
  [ "$readback" = "$2" ];
}

now() { cut -d. -f1 /proc/uptime; }
confirm() { # volume up = 0, volume down = 1, no answer = 2. Only a new press counts, not a held key.
  local end key;
  ui_print "是（音量上键）/ 否（音量下键）";
  sleep 1;
  end=$(($(now) + WAIT));
  while [ "$(now)" -lt "$end" ]; do
    key=$(timeout 1 /system/bin/getevent -lqc 1 2>/dev/null);
    case "$key" in
      *KEY_VOLUMEUP*DOWN*) return 0;;
      *KEY_VOLUMEDOWN*DOWN*) return 1;;
    esac;
  done;
  return 2;
}
must_confirm() {
  confirm;
  case $? in
    0) ;;
    1) abort "已取消。未写入。";;
    *) abort "超时没有选择，已自动取消。未写入。";;
  esac;
}

# checks, nothing is written before all of them pass
[ -d /postinstall/tmp ] && abort "请在正常开机的系统里安装。未写入。";
pick "$(getprop ro.build.display.id)" || abort "系统版本是 $(getprop ro.build.display.id)，不在支持范围内。" "支持：$SUPPORTED。未写入。";
[ "$(getprop ro.vendor.build.fingerprint)" == "$WANT_VENDOR" ] || abort "vendor 指纹不符，不能安装。未写入。";
grep -Eq '(^|[[:space:]])(oplusboot\.|androidboot\.)?verifiedbootstate=orange([[:space:]]|$)' /proc/cmdline || abort "未确认 Bootloader 已解锁，不能安装。未写入。";
target_ok || abort "boot 槽位或分区大小不符。未写入。";
valid_digest "$WANT_BOOT" || abort "安装包缺少有效镜像摘要。未写入。";
ui_print "AK3 安装器安全修订 r1";

old=$(sha "$BLOCK") || abort "无法读取当前 boot 的有效摘要。未写入。";
if [ "$old" == "$WANT_BOOT" ]; then
  ui_print "当前 boot 已是此内核，无需写入。";
  exit 0;
fi;

if [ "$NATIVE" != 1 ]; then
  [ -x /system/bin/getevent ] || abort "无法读取音量键，不能确认。未写入。";
  ui_print " " "【系统版本不匹配】" "当前系统为 $SHORT，与内核适配的 17.0.2.300 不一致，" "尚未在此版本上测试过，可能出现异常。" "是否刷入？（$WAIT 秒后自动取消）";
  must_confirm;
  ui_print " " "【请再次确认】" "此内核未在 $SHORT 上测试过，刷入后可能无法正常开机。" "确定要刷入吗？（$WAIT 秒后自动取消）";
  must_confirm;
  ui_print " " "已确认，开始安装。";
fi;

ui_print " " "正在生成并核对启动镜像...";
new=$AKHOME/boot-new.img;
dd if=/dev/zero of=$new bs=1048576 count=$((SIZE / 1048576)) 2>/dev/null &&
dd if=part-head of=$new bs=4096 conv=notrunc 2>/dev/null &&
dd if=Image of=$new bs=4096 seek=1 conv=notrunc 2>/dev/null &&
{ [ ! "$CERT" ] || dd if=$CERT of=$new bs=1 seek=$CERT_AT conv=notrunc 2>/dev/null; } &&
dd if=$META of=$new bs=4096 seek=$META_PAGE conv=notrunc 2>/dev/null &&
dd if=part-foot of=$new bs=4096 seek=$FOOT_PAGE conv=notrunc 2>/dev/null || abort "生成镜像失败。未写入。";
file_matches "$new" "$WANT_BOOT" || abort "镜像哈希不符，安装包可能损坏。未写入。";

backup=;
backup_boot || abort "无法备份或验证当前 boot，请检查空间、目录和同名备份。未写入。";
ui_print "已备份当前 boot：" "$backup";

# Abort before the first write if the target changed or safe readback is unavailable.
target_ok || abort "boot 槽位或分区大小发生变化。未写入。";
file_matches "$new" "$WANT_BOOT" || abort "镜像哈希不符。未写入。";
blockdev --setrw "$BLOCK" 2>/dev/null || abort "无法准备写入 boot。未写入。";
blockdev --flushbufs "$BLOCK" 2>/dev/null || abort "无法确认 boot 缓冲区已刷新。未写入。";
current=$(sha "$BLOCK") || abort "无法再次读取当前 boot。未写入。";
[ "$current" = "$old" ] || abort "当前 boot 已发生变化。未写入。";
file_matches "$backup" "$old" || abort "备份已变化或无法读取。未写入。";

ui_print " " "正在写入 $BLOCK ...";
if ! write_verified "$new" "$WANT_BOOT"; then
  # The backup may be on shared storage. Do not restore an unverified file.
  if target_ok && file_matches "$backup" "$old" && write_verified "$backup" "$old"; then
    abort "写入失败，已恢复原来的 boot，回读核验通过。";
  fi;
  abort "写入失败，无法确认已恢复。不要重启手机！" "请先核对当前槽位、分区和可信备份，不要盲目重试。";
fi;
ui_print "写入完成，回读一致。";
[ "$NATIVE" == 1 ] || ui_print "重启前，请先把上面的备份复制到电脑。";
