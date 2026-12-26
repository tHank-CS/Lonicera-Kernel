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
4. `build.sh` builds the kernel and modules. Its optional second argument sets the number of parallel compile jobs. Logs are in `out/lonicera-logs/` in the workspace.

After a successful build, continue in the same shell for verification and packaging. Check that `BUILD_DIR` matches the last line printed by `build.sh`.

```bash
BUILD_DIR=$(readlink -f ~/lonicera/bazel-bin/common/kernel_aarch64)
python3 scripts/compare.py "$BUILD_DIR"
```

The default is the [F1.3.2fix reference](../baseline/F1.3.2fix.json). To select another version from `baseline/`, add `--version`. The script allows `Image` to differ, so review the Build ID and individual differences as well.

## Create a boot image

```bash
python3 scripts/pack_boot.py local/stock/300.img "$BUILD_DIR/Image" lonicera-300.img
```

The script places the kernel in a copy of the stock image. The result is only for the system version of that stock image. For [older systems](INSTALL.md#older-systems), use the matching stock image and change the output name accordingly.

## Create an AnyKernel3 ZIP

Use `userspace/ksud/bin/aarch64/busybox` from [KernelSU](https://github.com/tiann/KernelSU) at commit `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15`, saved as `local/busybox`. The script checks its hash and the AnyKernel3 commit.

```bash
git clone https://github.com/osm0sis/AnyKernel3 local/AnyKernel3
git -C local/AnyKernel3 checkout 41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1
python3 scripts/pack_ak3.py --ak3 local/AnyKernel3 --busybox local/busybox \
    --stock local/stock/300.img --stock local/stock/201.img --stock local/stock/104.img \
    "$BUILD_DIR/Image" lonicera.zip
```

Pass unmodified stock images with `--stock`. The script recognises each version by hash. The 17.0.2.300 image is required. Both older versions are optional. The ZIP accepts only the versions supplied. Read [Installation and compatibility](INSTALL.md) before using it.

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

For F1.3.2fix, applying the 16 kernel patches and two build patches to the pinned upstream revisions reproduced both source trees. All eight hashes and the Build ID matched the archived build. Repacking its original `Image` reproduced the 17.0.2.300 boot image read back from the phone. A second full compile of F1.3.2fix is still pending.

See [Contributing and maintenance](../CONTRIBUTING.md) for how to export patches and update the manifest after editing the source.
