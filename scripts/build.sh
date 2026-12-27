#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Build a patched workspace: build.sh WORKSPACE [MAKE_JOBS]
# Uses only the pinned toolchain in the workspace plus the host tools listed in
# docs/BUILD.md. Logs go to WORKSPACE/out/lonicera-logs/.
set -euo pipefail
(( $# == 1 || $# == 2 )) || { echo 'usage: build.sh WORKSPACE [MAKE_JOBS]' >&2; exit 2; }
root=$(cd "$(dirname "$0")/.." && pwd -P)
ws=$(cd "$1" && pwd -P)
jobs=${2-$(( $(nproc) > 2 ? $(nproc) - 2 : 1 ))}
[[ "$jobs" =~ ^[1-9][0-9]*$ ]] || { echo 'MAKE_JOBS must be a positive integer' >&2; exit 2; }
mapfile -t targets < "$root/manifest/targets.txt"
check=(python3 -B "$root/scripts/check_build.py" "$ws" --targets "${targets[@]}")
inputs=$("${check[@]}")
mkdir -p "$ws/out/lonicera-logs" "$ws/out/home" "$ws/out/tmp"
logs=$(mktemp -d "$ws/out/lonicera-logs/$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")
trap 'echo "$?" > "$logs/exit-code"' EXIT
printf '%s\n' "$inputs" > "$logs/inputs.json"
cd "$ws"
clean=(env -i "HOME=$ws/out/home" "TMPDIR=$ws/out/tmp" LC_ALL=C.UTF-8 TZ=UTC
       "PATH=${LONICERA_PATH:-/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin}")
{
    date -u; uname -srm; . /etc/os-release; echo "$PRETTY_NAME"; nproc; free -b
    git -C common rev-parse HEAD 'HEAD^{tree}'; git -C build/kernel rev-parse HEAD 'HEAD^{tree}'
    prebuilts/clang/host/linux-x86/clang-r510928/bin/clang --version
} > "$logs/host.txt"
cmd=(tools/bazel --batch build --jobs=2 "--make_jobs=$jobs" --color=no --curses=no
     --show_progress_rate_limit=15 --show_result=200 "${targets[@]}")
printf '%q ' "${cmd[@]}" > "$logs/command.txt"
echo "Building in $ws, log: $logs/build.log"
rc=0
"${clean[@]}" "${cmd[@]}" > "$logs/build.log" 2>&1 || rc=$?
echo "$rc" > "$logs/bazel-exit-code"
grep -E '^ERROR|^INFO: (Elapsed|Build completed)' "$logs/build.log" | cut -c1-300 || :
[ "$rc" = 0 ] || { tail -20 "$logs/build.log" | cut -c1-300; exit "$rc"; }
build=$(readlink -e bazel-bin/common/kernel_aarch64)
record=$("${check[@]}" --record "$logs/inputs.json" "$build")
printf '%s\n' "$record" > "$logs/build.json"
echo "Development build record: $logs/build.json"
echo "$build"
