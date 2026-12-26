# SPDX-License-Identifier: GPL-2.0-only
# Sourced only in test_safety.py's disposable directory. Emulate AK3 setup
# and the native firmware entry; the full ZIP suite tests real selection.
AKHOME=.
BLOCK=blocks/by-name/boot$SLOT
SIZE=1048576 META_PAGE=3 FOOT_PAGE=255 META=metadata
NATIVE=1 WANT_VENDOR=vendor SUPPORTED=native
writes=0
log() { printf '%s\n' "$*" >> events; }
fault() { log "fault:$1"; }
ui_print() { printf '%s\n' "$@"; }
abort() { ui_print "$@"; exit 1; }
pick() { [ "$1" = native ]; }

getprop() {
  case "$1" in
    ro.build.display.id) echo "$BUILD";;
    ro.vendor.build.fingerprint) echo "$VENDOR";;
    ro.boot.slot_suffix)
      case "$CASE:$writes" in
        cmdline:*|inactive:*) return 0;;
        wrong-slot:*) echo "$OTHER"; return;;
        slot-changed:0) if [ -f copied ]; then fault slot; echo "$OTHER"; return; fi;;
        restore-slot:1) fault slot; echo "$OTHER"; return;;
      esac
      echo "$SLOT";;
    ro.boot.slot) return 0;;
    *) return 1;;
  esac
}
sync() {
  case "$CASE:$writes" in
    sync-backup:0|sync-write:1|restore-sync:2) fault sync; return 1;;
  esac
  return 0
}
blockdev() {
  [ "$2" = "$BLOCK" ] || exit 99
  case "$1" in
    --getsize64)
      if [ "$CASE" = size-changed ] && [ -f copied ]; then fault size; echo 1; return; fi
      wc -c < "$2"
      if [ "$CASE" = size-error ]; then fault size; return 1; fi;;
    --setrw) if [ "$CASE" = setrw ]; then fault setrw; return 1; fi;;
    --flushbufs)
      case "$CASE:$writes" in
        flush-before:0|flush-write:1|restore-flush:2) fault flush; return 1;;
      esac;;
    *) exit 99;;
  esac
  return 0
}

sha256sum() {
  local role
  case "$1" in
    "$BLOCK") role=boot;;
    ./boot-new.img) role=image;;
    primary/*.img|secondary/*.img) role=backup;;
    *) exit 99;;
  esac
  log "hash:$role:$writes"
  case "$CASE:$role:$writes" in
    empty-old:boot:0|both-empty:boot:0|both-empty:backup:0|empty-backup:backup:0)
      fault empty; return 0;;
    bad-old:boot:0|bad-backup:backup:0) fault malformed; printf 'z%063d  %s\n' 0 "$1"; return;;
    short-old:boot:0) fault short; printf '%063d  %s\n' 0 "$1"; return;;
    wrong-name:boot:0) fault name; printf '%s  wrong\n' "$OLD"; return;;
    old-error:boot:0|image-error:image:0|backup-error:backup:0|restore-hash:boot:2)
      fault nonzero; command sha256sum "$1"; return 1;;
    changed:boot:0) if [ -f copied ]; then fault changed; printf '%064d  %s\n' 0 "$1"; return; fi;;
    readback:boot:1|restore-check:backup:1|restore-read:boot:2)
      fault read; return 1;;
    false-recovery:boot:0|false-recovery:backup:0|false-recovery:boot:2)
      fault combined; return 1;;
  esac
  command sha256sum "$1"
}

dd() {
  local src dst arg
  for arg in "$@"; do
    case "$arg" in if=*) src=${arg#if=};; of=*) dst=${arg#of=};; esac
  done
  case "$dst" in
    ./boot-new.img) command dd "$@";;
    '') # backup_boot redirects stdout under noclobber.
      [ "$src" = "$BLOCK" ] || exit 99
      log copy; : > copied
      case "$CASE" in
        no-space|both-empty) fault copy; return 1;;
        short-copy|false-recovery) fault short; command dd if="$src" bs=4096 count=1; return;;
        late-copy-error) fault copy; command dd "$@"; return 1;;
      esac
      command dd "$@";;
    "$BLOCK")
      writes=$((writes+1)); log "write:$dst"
      if [ "$CASE:$writes" = short-write:1 ]; then
        fault short; command dd if="$src" of="$dst" bs=4096 count=1 conv=notrunc; return
      fi
      command dd "$@" || return 1
      case "$CASE:$writes" in
        restore-*:1|false-recovery:1|restore-corrupt:2)
          printf X | command dd of="$dst" bs=1 seek=4097 conv=notrunc || exit 99
          log "corrupt:$writes"
          case "$CASE:$writes" in
            restore-missing:1) fault missing; command mv "$backup" moved-backup;;
            restore-modified:1) fault modified; printf X | command dd of="$backup" bs=1 conv=notrunc;;
            restore-corrupt:2) fault corrupt;;
          esac;;
      esac;;
    *) log invalid-destination; exit 99;;
  esac
}
