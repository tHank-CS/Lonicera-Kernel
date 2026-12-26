#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# The real AK3 entry point runs in a fresh, unprivileged chroot per case.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd -P)
die() { printf 'ERROR: %s\n' "$*" >&2; exit 2; }

if [[ ${1-} == --list && $# == 1 ]]; then
    echo 'Regular cases below. --release also runs timeout-30 on both slots and the safety suite.' >&2
    exec python3 -B "$here/zip_fixture.py" --list
fi
if (( $# == 4 )) && [[ $4 == --release ]]; then
    pattern='.*' wait=4 slots=both release=yes
else
    (( $# >= 4 && $# <= 6 )) || die "usage: $0 ZIP X64_BUSYBOX STOCK_DIR CASE_REGEX [SECONDS] [a|b|both]  or use --release instead of CASE_REGEX"
    pattern=$4 wait=${5-4} slots=${6-both} release=no
fi
[[ -n $pattern ]] || die "empty case expression"
[[ $wait =~ ^([1-9]|[12][0-9]|30)$ ]] || die "wait must be 1..30 seconds"
[[ $slots == a || $slots == b || $slots == both ]] || die "slot must be a, b or both"

catalog=$(python3 -B "$here/zip_fixture.py" --list)
[[ -n $catalog ]] || die "empty ZIP case catalog"
mapfile -t cases <<< "$catalog"
if [[ $release == yes ]]; then cases+=(timeout-30); fi
selected=()
for name in "${cases[@]}"; do
    if [[ $name =~ ^($pattern)$ ]]; then
        selected+=("$name")
    elif (( $? == 2 )); then
        die "invalid case expression: $pattern"
    fi
done
(( ${#selected[@]} )) || die "no matching cases (selected=0 executed=0)"
(( EUID != 0 )) || die "run as an ordinary user with unprivileged namespaces"
if [[ $release == yes ]]; then
    python3 -B "$here/test_safety.py" || die "safety suite failed, ZIP suite not started"
fi

# The parent can only see an empty mount point. All test files disappear on exit.
top=$(mktemp -d)
trap 'rmdir -- "$top"' EXIT
unshare -Urmpfn --propagation private --kill-child -- bash -euc '
    mount -t tmpfs -o size=1536m,nodev,nosuid,mode=700 tmpfs "$2"
    exec python3 -B "$@"
' test-zip "$here/zip_fixture.py" "$top" "$1" "$2" "$3" "$wait" "$slots" "${#cases[@]}" "${selected[@]}"
if [[ $release == yes ]]; then echo 'RELEASE TESTS PASSED'; fi
