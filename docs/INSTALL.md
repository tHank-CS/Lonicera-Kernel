# Installation and compatibility

[中文](INSTALL.zh.md)

Lonicera is a 4K-page kernel for the OnePlus 13T (PKX110) running ColorOS `PKX110_17.0.2.300(CN01)`. It requires an unlocked bootloader. Installing a custom kernel can cause data loss and may affect your warranty. Read [Recovery](RECOVERY.md) first.

> **F1.3fix is the stable version on `main`. [Build and package it](BUILD.md) yourself.** The installation on 24 December 2026 used the previous installer. Revision r1 passed 100 file-based tests and 50 isolated ZIP tests with F1.3fix. The revised ZIP has yet to be installed on a phone.

## Compatibility

The table covers F1.3fix and identifies tests performed only on F1.3. See [Testing](TESTING.md) for device results and checks against stock modules.

| Configuration | Status |
|---|---|
| PKX110, 17.0.2.300, slot A | Temporary boot, installation with the previous AnyKernel3 installer, readback and three normal restarts passed. Cold boot tested only on F1.3 |
| Kernel modules on 17.0.2.300 | All 700 modules loaded on the temporary boot and the first restart after installation. See [Testing](TESTING.md#f13fix) for the change after charging with the phone off |
| Built-in FinaSU 2.1.1 | F1.3 was tested with the matching manager. On F1.3fix with manager and ksud 2.2.0, root worked and SELinux was enforcing. The manager’s “Path Hide” feature is unavailable on this kernel |
| Stock ES4G and SCX modules with HMBIRD | Game sessions tested on F1.3. No repeat test on F1.3fix |
| PKX110, 17.0.2.300, slot B | Untested |
| PKX110, 17.0.1.201 and 17.0.0.104 | Checked offline only. No device boot yet. See [Older systems](#older-systems) |
| Other ColorOS versions on PKX110 | Refused by the installer until their stock package has been checked |
| OnePlus 13 or other SM8750 phones, 16K pages, locked bootloader | All unsupported. Other phones have different firmware and modules |

## Known issues

- **Play Integrity** — Failures were reported on both F1.1 and the stock kernel on 17.0.2.300. The cause is unknown. F1.3fix has not been checked.
- **Game logs** — A `tsd_delay_work_fun` warning from `oplus_network_sched` has appeared during HMBIRD sessions since F1.2. The cause is unknown.
- **Idle refresh rate** — The display stayed at 10 Hz instead of 1 Hz in some F1.3 sessions and on one phone with the KernelSU build. The system software chooses the rate. The stock kernel also uses 10 Hz at times. The trigger is unknown.

## Temporary boot

1. Back up your data. Save the stock `boot` image for the installed system on your computer. Follow [Recovery](RECOVERY.md) to check its hash and the active slot. Have a USB data cable and fastboot ready.
2. Prepare a Lonicera `boot` image for that exact system version. See [Build and packaging](BUILD.md). **Temporary boot skips the system version check**, so verify the image yourself.
3. In the bootloader, use `fastboot boot` followed by the image path. Check root, Wi-Fi, Bluetooth and the camera. This leaves the installed `boot` unchanged. Restart to return to the previous kernel.

If the temporary boot fails, stop the installation and follow [Recovery](RECOVERY.md).

## Installing the stable version

1. After a successful temporary boot, use Kernel Flasher in the running, rooted system. Select an AnyKernel3 (AK3) ZIP that includes your system version and uses the same `Image` as the temporary boot image. Leave the ZIP intact.
2. Installer r1 checks the model, system version, vendor fingerprint, unlock state, active slot and partition size. If the current `boot` already matches the target image, it reports “无需写入” (no write needed) and exits without creating a new backup.
3. On the two older systems, the installer asks twice before writing. Press volume up separately at each prompt to continue. Volume down or no answer within 30 seconds cancels the installation.
4. The installer builds the image and verifies its hash, then backs up the current `boot` to `Download` and verifies the copy. Once the checks pass, it writes only the active slot’s `boot` partition and verifies the readback.
5. When the installer reports a matching readback (“写入完成，回读一致”), copy the backup from the displayed path to your computer. Restart and repeat the feature checks above.

Installer r1 never overwrites an existing backup and only reuses a regular file with the correct length and SHA-256. It rechecks the slot, size, target image, original contents and backup before writing. If writing or readback fails, it revalidates the target partition and backup before attempting recovery. A successful full readback after recovery confirms that the previous `boot` was restored. The installation still failed.

**If the installer cannot confirm recovery, keep the phone powered and do not reboot or retry.** Independently check the active slot, partition contents and a trusted recovery image for the same firmware. A backup filename alone cannot establish that the file is usable.

## Older systems

Support for 17.0.1.201 and 17.0.0.104 is experimental. Each system needs its own `boot` image. One AK3 ZIP can cover several versions. The stock module certificates have the same size but differ between versions. A mismatched certificate causes the kernel to reject modules required for Wi-Fi and Bluetooth.

Both `pack_boot.py` on the computer and the installer on the phone swap in the target system's certificate. The rest of the kernel is unchanged and the resulting images are identical. Both methods preserve the system's security patch date because a newer date could make the data partition unreadable after returning to the stock kernel.

## System updates

Restore the current system's stock `boot` image before an update. After the update, check the new stock modules' symbols, CRCs and signatures against the kernel before trying a temporary boot with an image for the new system.
