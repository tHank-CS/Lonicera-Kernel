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

sha() { sha256sum "$1" | cut -d' ' -f1; }
write_verified() { # <image> <sha256>
  dd if="$1" of="$BLOCK" bs=1048576 conv=fsync,notrunc 2>/dev/null || return 1;
  sync;
  blockdev --flushbufs "$BLOCK" 2>/dev/null;
  echo 3 > /proc/sys/vm/drop_caches 2>/dev/null;
  [ "$(sha "$BLOCK")" == "$2" ];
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
grep -q 'verifiedbootstate=orange' /proc/cmdline || abort "未确认 Bootloader 已解锁，不能安装。未写入。";
[ "$(blockdev --getsize64 "$BLOCK")" == "$SIZE" ] || abort "boot 分区大小不符。未写入。";

old=$(sha "$BLOCK");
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
[ "$(sha $new)" == "$WANT_BOOT" ] || abort "镜像哈希不符，安装包可能损坏。未写入。";

backup=;
for dir in /sdcard/Download /data/media/0/Download; do
  [ -d $dir ] || continue;
  file=$dir/boot$SLOT-backup-$(echo $old | cut -c1-12).img;
  [ -f $file ] || dd if="$BLOCK" of=$file bs=1048576 2>/dev/null;
  sync;
  [ "$(sha $file)" == "$old" ] && backup=$file && break;
done;
[ "$backup" ] || abort "无法备份当前 boot。未写入。";
ui_print "已备份当前 boot：" "$backup";

ui_print " " "正在写入 $BLOCK ...";
blockdev --setrw "$BLOCK" 2>/dev/null;
if ! write_verified $new "$WANT_BOOT"; then
  if write_verified "$backup" "$old"; then
    abort "写入失败，已恢复原来的 boot。";
  fi;
  abort "写入失败，且未能恢复。不要重启手机！" "请先用上面的备份重新写回 boot$SLOT。";
fi;
ui_print "写入完成，回读一致。";
[ "$NATIVE" == 1 ] || ui_print "重启前，请先把上面的备份复制到电脑。";
