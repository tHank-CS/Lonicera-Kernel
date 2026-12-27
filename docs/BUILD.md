# Build and packaging

[中文](BUILD.zh.md)

## Requirements

- Linux x86-64 or WSL2, with the workspace on a native Linux filesystem such as ext4 and about 20 GB of free space.
- Git and Python 3. The compiler and build tools are fetched with the source.
- The stock `boot` image for `PKX110_17.0.2.300(CN01)`, called `local/stock/300.img` below. For a three-system package, also prepare `local/stock/201.img` for 17.0.1.201 and `local/stock/104.img` for 17.0.0.104. See [Recovery](RECOVERY.md) for hashes.

The reference environment is Ubuntu 26.04 in WSL2 with 16 threads, 16 GB of memory, Git 2.53, Python 3.14 and GCC 15.2. A build takes about eight minutes in this environment. Run the commands from the repository root. Keep stock images and packaging tools under `local/`, which Git ignores.

## Build and verify

```bash
python3 scripts/extract_cert.py local/stock/300.img
python3 scripts/sync.py ~/lonicera
python3 scripts/apply.py ~/lonicera
bash scripts/build.sh ~/lonicera
```

1. `extract_cert.py` saves the stock GKI module certificate in `local/` so the kernel can verify the modules.
2. `sync.py` fetches the pinned projects. To work offline, add `--mirror DIR` with the path of an existing `repo` checkout.
3. `apply.py` applies the patches as commits and checks the resulting source trees.
4. `build.sh` takes an optional positive job count. Before invoking the toolchain and again after building, it checks 33 Git projects, four links, the targets, version definitions and the .300 public certificate. Keep each index and worktree clean. The only permitted extra file, including ignored files, is the certificate installed by `apply.py`. Commit source edits in the build workspace and export the patches again before building.

Each run has its own directory under `out/lonicera-logs/`. The initial snapshot is in `inputs.json`. See `bazel-exit-code` for the compiler result and `exit-code` for the whole script. Successful post-build checks produce `build.json` with the inputs, ten output digests, the kernel Build ID and its offset. Archive this record with the build files.

## Development rebuilds and release identity

Check that `BUILD_DIR` matches the last line printed by `build.sh`. The comparison also accepts a flat directory containing the ten files.

```bash
BUILD_DIR=$(readlink -f ~/lonicera/bazel-bin/common/kernel_aarch64)
python3 scripts/compare.py "$BUILD_DIR"
```

**Development comparison** takes its default version from the patched `KSU_VERSION_FULL`, currently [F1.3.2fix](../baseline/F1.3.2fix.json). It uses `System.map` and the `.notes` section of `vmlinux` to locate the kernel Build ID. In `Image` only this ID and the generated module signing certificate may differ. The OEM certificate, remaining kernel bytes, symbol map, configuration and interface files must match. The full digest of a rebuilt `vmlinux` may change. Exit 0 covers only these checks.

Use `--reference DIR` with the original `Image`, `vmlinux` and `System.map` for a breakdown by symbol. Select a historical baseline with an option such as `--version F1.3`. Older baselines lack a normalized digest and require the original reference directory to compare a different `Image`.

**Release verification** uses the approved original build. The [release manifest](../manifest/release.json) binds the upstream and patched manifests, build targets and ordered patch series to the baseline file's SHA-256. The example assumes the originals are under `local/reference/F1.3.2fix/`. Strict mode accepts only the current source version and requires all ten SHA-256 digests, the kernel Build ID, versions and certificate to match. Stop on a nonzero exit and review the diagnostic.

```bash
RELEASE_DIR=local/reference/F1.3.2fix
python3 scripts/compare.py --strict "$RELEASE_DIR"
```

Both packers independently check the actual `Image` bytes, version, kernel Build ID and unique .300 OEM certificate by default. They check the resulting boot digest for each target, refuse to overwrite files and verify the output by reading it back. A pinned release can be repacked from just its `Image`. Full build acceptance still requires the strict command above.

**Development packages** use the path to `build.json` printed by this run of `build.sh`. Add `--development "$RECORD"` to either packer, pass `"$BUILD_DIR/Image"` and use a name ending in `.dev.img` or `.dev.zip`. The record must match the current inputs and kernel. ZIP titles start with `DEV`. This works before registering a baseline for a new version. A local build record provides no signature authentication.

```bash
# Set RECORD to the build.json path printed by build.sh
python3 scripts/pack_boot.py --development "$RECORD" local/stock/300.img "$BUILD_DIR/Image" lonicera.dev.img
```

## Create a boot image

```bash
python3 scripts/pack_boot.py local/stock/300.img "$RELEASE_DIR/Image" lonicera-300.img
```

The script places the kernel in a copy of the stock image. The result is only for the system version of that stock image. For [older systems](INSTALL.md#older-systems), use the matching stock image and change the output name accordingly.

## Create an AnyKernel3 ZIP

Use `userspace/ksud/bin/aarch64/busybox` from [KernelSU](https://github.com/tiann/KernelSU) at commit `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15`, saved as `local/busybox`. The script checks BusyBox, the AnyKernel3 commit, worktree and index, and the digests of all four imported files. Release packaging also checks the r1 template. The installer and NOTICE titles come from the kernel, FinaSU and SUSFS version definitions.

```bash
git clone https://github.com/osm0sis/AnyKernel3 local/AnyKernel3
git -C local/AnyKernel3 checkout 41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1
python3 scripts/pack_ak3.py --ak3 local/AnyKernel3 --busybox local/busybox \
    --stock local/stock/300.img --stock local/stock/201.img --stock local/stock/104.img \
    "$RELEASE_DIR/Image" lonicera.zip
```

Pass unmodified stock images with `--stock`. The script recognises each version by hash. The 17.0.2.300 image is required. Both older versions are optional. The ZIP accepts only the versions supplied. Read [Installation and compatibility](INSTALL.md) before using it.

## Identity regression

Supply two real builds with different Lonicera versions from this kernel series. The tests modify temporary copies only. They cover mixed versions, incorrect certificates, simulated re-signing, mismatched IDs, the symbol map and absence of output on rejection.

```bash
python3 scripts/test_identity.py "$RELEASE_DIR" local/reference/F1.3.2 local/stock/300.img
```

## Simulated installation tests

Run from the repository root. The safety suite needs Python 3 and Bash. On Windows use Git for Windows and replace `python3` with `python`. It uses 1 MiB files for both slots and needs no phone, stock images or root access.

```bash
python3 installer/test_safety.py
```

For the full ZIP suite use Linux or WSL2 with unprivileged user, mount, PID and network namespaces. Supply a ZIP built from this branch for all three systems, stock boot images at `local/stock/{104,201,300}.img`, and [the x86-64 BusyBox from FinaSU v2.1.1](https://github.com/LyraVoid/FinaSU/blob/19ab34b16668c09dc62a544b1d6f500712c61807/userspace/ksud/bin/x86_64/busybox) as `local/busybox-x64`. The runner checks digests and rejects stale installers and unexpected inputs.

```bash
bash installer/test_zip.sh --list
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock 'again-201' 4 b
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock '.*'
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock --release
```

The Bash extended regular expression matches the entire case name. Empty, invalid and unmatched filters fail. The optional wait is 1–30 seconds (default 4). Select `a`, `b` or the default `both`. Repeat-install cases can run on their own.

For a release, require a zero exit from `--release`. It runs 100 file-based safety checks, all 24 ZIP scenarios on both slots and one full 30-second confirmation timeout per slot. Check both summaries for failures or skips and record the ZIP digest. The runner substitutes the host BusyBox for the ARM binary and runs the AK3 entry point in a private memory filesystem with regular files as partitions. Verify kernel identity separately. Actual write protection, power loss and hardware keys still need device tests.

## Reproducibility

A clean rebuild of F1.3 gives the same source trees, `.config`, `Module.symvers`, `System.map` and symbol lists as the original. The 96 GKI modules match apart from their signatures.

`Image` differs in about 1,100 of 37,333,504 bytes. Every build generates a new module signing key, so the embedded certificate and the Build ID change each time.

For F1.3.2fix, applying the 16 kernel patches and two build patches to the pinned upstream revisions reproduced both source trees. An independent rebuild recorded on 2026-12-26 differed in 1,117 bytes of `Image`, all in the kernel Build ID and generated signing certificate. Repacking the original `Image` reproduced the 17.0.2.300 boot image read back from the phone at the time.

See [Contributing and maintenance](../CONTRIBUTING.md) for how to export patches and update the manifest after editing the source.
