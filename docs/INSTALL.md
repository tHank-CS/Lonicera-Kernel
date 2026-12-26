# Install

[中文](INSTALL.zh.md)

There are two ways to install Lonicera. Both need an unlocked bootloader and the stock `boot` image of your system version on a computer. Read [Recovery](RECOVERY.md) first.

| | `boot` image | AnyKernel3 ZIP |
|---|---|---|
| Made with | `scripts/pack_boot.py` | `scripts/pack_ak3.py` |
| Systems | One image for each version: 17.0.2.300, or 17.0.1.201 and 17.0.0.104 as experimental | One ZIP for the same three versions |
| Version check | None, choose the right file yourself | Automatic |
| Needs | A computer with fastboot | A phone that already has root |
| Use | Temporary boot with `fastboot boot` | Installation from the running system |

Use both, in this order: start the image for your system version with `fastboot boot`, check root, Wi-Fi, Bluetooth and the camera, and then install the ZIP. A temporary boot leaves the installed `boot` unchanged, so a restart returns to the previous kernel. This matters most on the two older versions, which have not been started on a phone yet.

## Package

The `boot` image is made for the system that the stock image comes from:

```bash
python3 scripts/pack_boot.py boot-17.0.1.201.img Image 17.0.1.201-lonicera-boot.img
```

The ZIP can cover several systems:

```bash
git clone https://github.com/osm0sis/AnyKernel3
git -C AnyKernel3 checkout 41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1
python3 scripts/pack_ak3.py --ak3 AnyKernel3 --busybox busybox \
    --stock local/stock/300.img --stock local/stock/201.img --stock local/stock/104.img \
    Image lonicera.zip
```

- `busybox` is `userspace/ksud/bin/aarch64/busybox` from [KernelSU](https://github.com/tiann/KernelSU) at commit `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15`. The script checks its hash.
- `--stock` takes unmodified stock images, which are recognised by hash. 17.0.2.300 is required. The ZIP accepts only the systems whose image was given.

## What the installer does

1. Checks the model, system version, vendor fingerprint, unlock state and partition size.
2. On systems other than 17.0.2.300, shows a warning and asks twice. Volume up continues and volume down cancels. No answer within 30 seconds also cancels.
3. Builds the image and compares its hash with the expected one.
4. Backs up the current `boot` to `Download` and verifies the copy.
5. Writes the image and verifies the readback. Copy the verified backup to your computer before restarting.

Installer r1 only writes the active slot's `boot`. It never overwrites an existing backup and only reuses a regular file with the correct length and SHA-256. It rechecks the slot, size, original contents and backup before writing. If writing or readback fails, it revalidates the target and backup before attempting recovery and verifies the full readback afterwards.

**If the installer cannot confirm recovery, keep the phone powered and do not reboot or retry.** Independently check the active slot, partition contents and a trusted recovery image for the same firmware. A backup filename alone cannot establish that the file is usable.

## Older systems

Each ColorOS version has its own certificate for the stock system modules. Without the right one, the kernel rejects modules that Wi-Fi and Bluetooth depend on. The certificates have the same size, so the one inside the kernel is replaced with the matching one. The installer does this on the phone, and `pack_boot.py` does it on the computer. The rest of the kernel is unchanged, and both ways give the same image.

The stock `boot` images also carry a security patch date. Both ways keep the date of the system they are for, because a newer date could make the data partition unreadable after going back to the stock kernel.

A system version is added only after its stock package has been checked. See [Compatibility](COMPATIBILITY.md).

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
