# Install

[中文](INSTALL.zh.md)

There are two ways to install Lonicera. Both need an unlocked bootloader and the stock `boot` image of your system version on a computer. Read [Recovery](RECOVERY.md) first.

> F1.3.2fix is still in testing. For now, only use it with a temporary boot on 17.0.2.300. For everyday use, choose F1.3fix from the `main` branch.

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
    --stock boot-17.0.2.300.img --stock boot-17.0.1.201.img Image lonicera.zip
```

- `busybox` is `userspace/ksud/bin/aarch64/busybox` from [KernelSU](https://github.com/tiann/KernelSU) at commit `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15`. The script checks its hash.
- `--stock` takes unmodified stock images, which are recognised by hash. 17.0.2.300 is required. The ZIP accepts only the systems whose image was given.

## What the installer does

1. Checks the model, system version, vendor fingerprint, unlock state and partition size.
2. On systems other than 17.0.2.300, shows a warning and asks twice. Volume up continues and volume down cancels. No answer within 30 seconds also cancels.
3. Builds the image and compares its hash with the expected one.
4. Saves the current `boot` to `Download` and checks the copy.
5. Writes `boot` of the active slot and reads it back. If that fails, it writes the backup again.

The `boot` partition is not touched before all checks and the backup have succeeded. If the installer reports that writing and restoring both failed, do not restart the phone. Write the backup to `boot` first.

## Older systems

Each ColorOS version has its own certificate for the stock system modules. Without the right one, the kernel rejects modules that Wi-Fi and Bluetooth depend on. The certificates have the same size, so the one inside the kernel is replaced with the matching one. The installer does this on the phone, and `pack_boot.py` does it on the computer. The rest of the kernel is unchanged, and both ways give the same image.

The stock `boot` images also carry a security patch date. Both ways keep the date of the system they are for, because a newer date could make the data partition unreadable after going back to the stock kernel.

A system version is added only after its stock package has been checked. See [Compatibility](COMPATIBILITY.md).

## Test

`installer/test_zip.sh` runs a ZIP that contains all three systems against files that stand in for the partitions, in WSL or Linux and without a phone. It covers cancelling, timeouts, a held volume key, wrong systems, damaged files and write errors.
