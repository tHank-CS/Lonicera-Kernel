# Test results and verification

[中文](TESTING.zh.md)

## F1.3fix

On 2026-12-24, F1.3fix passed a temporary boot, installation to `boot_a` with AnyKernel3 and three regular restarts on a OnePlus 13T with ColorOS `PKX110_17.0.2.300(CN01)`, slot A. The [reference build](../baseline/F1.3fix.json) has GNU Build ID `c960229042d1bca3c8f4857df17952f8a1702120`.

**The phone test used the previous installer.** On 2026-12-26, the r1 installer passed 100 tests with regular files and 50 isolated ZIP tests on the host, with no skips. The revised ZIP still needs its own device test even though the kernel is unchanged.

| Check | Result |
|---|---|
| Temporary boot and first restart | The temporary boot at 20:14 UTC and the first startup after installation at 20:35 UTC both loaded all 700 kernel modules. Their names and Build IDs matched F1.3 |
| Readback | `boot_a` matched the image used for the temporary boot. The installer backup matched the previous F1.3 `boot` |
| Root and SELinux | Root worked with FinaSU 2.1.1, manager 2.2.0 and ksud 2.2.0. SELinux was enforcing. Path Hide was unavailable |
| Second restart | With USB connected, the phone entered powered-off charging mode. The manual restart at 20:58 UTC counted as a regular restart. It loaded 699 kernel modules and used the built-in mount mechanism successfully without `nomount` |
| Third restart | At 21:04 UTC, NoMount was back and all 700 kernel modules were live. The log covered about 85 seconds after startup |
| Kernel log | No crashes or lockups. The only additional warning compared with the F1.3 test log was in `mm/slub.c`. The stock kernel also showed it |

With “Hide SELinux modification” (SELinux Hide) enabled on the third restart, the test process used an app UID while remaining in the `ksu` domain. It could query all 4,634 system types. Only the five registered types were hidden.

On the host, the F1.3 lookup code falsely matched 25 other type numbers. On 17.0.2.300, 18 of those numbers correspond to real types, including `camera_config_prop`. The F1.3fix lookup had zero false matches and still matched all five registered types.

No problems were reported during subsequent general use. The full F1.3 test suite below was not repeated on F1.3fix.

### Still to test

- Install the r1 ZIP on a phone and complete the [release checklist](../CONTRIBUTING.md#release-checklist), including a cold boot of F1.3fix.
- Check real apps and longer use with SELinux Hide enabled.
- Test phone calls, wall charging, overnight standby, recovery, fastbootd and a full powered-off charging cycle.
- Test the AnyKernel3 volume key prompts on 17.0.1.201 and 17.0.0.104. Only these older systems require the prompts, which have been tested only with simulated partitions. Check startup, Wi-Fi, Bluetooth and HMBIRD on both systems.
- Exercise HMBIRD fatal timeouts, extreme mode, CPU swapping and uclamp requests under heavier game loads.
- Compare performance, temperature and battery life with the stock kernel.

## Offline compatibility

F1.3 was checked against the stock kernel modules in all three full system packages. Each older version used its own stock certificate in the kernel, as in the packaged images. F1.3fix had the same symbol CRC and signature results on all three systems. The table shows matches out of total checks.

| | 17.0.0.104 | 17.0.1.201 | 17.0.2.300 |
|---|---|---|---|
| Symbol CRCs, normal startup | 40,717 / 40,717 | 40,880 / 40,880 | 40,950 / 40,950 |
| Symbol CRCs, recovery | 25,124 / 25,124 | 25,282 / 25,282 | 25,326 / 25,326 |
| Signed system modules accepted | 96 / 96 | 96 / 96 | 96 / 96 |
| HMBIRD structures of the stock kernel, compared with 17.0.2.300 | Same | Same | Reference |

The results suggest that the modules can load. They cannot establish that the phone boots or that all features work. Both older systems still need device testing. See [Installation and compatibility](INSTALL.md#compatibility) for supported configurations.

## HMBIRD diagnostics

These observations come from earlier debugging sessions. See [Known issues](INSTALL.md#known-issues) before installing.

| Observation | Details |
|---|---|
| Reading `es4ga_ctrl` returns an I/O error | Present since earlier versions |
| `pcp_timeout_cnt` differs from the stock kernel | Lonicera counts cleared timeouts differently |
| HMBIRD may restore an old CPU target | Happens if other code changes the target and then sets it back to the same value |

## Earlier versions

<details>
<summary>F1.3 · Startup, rollback and HMBIRD testing</summary>

F1.3 was tested on 2026-12-22 on a OnePlus 13T with `PKX110_17.0.2.300(CN01)`, slot A. The [reference build](../baseline/F1.3.json) has GNU Build ID `17cea8a53370d15e25f62c75ce6967a301929750`.

### Results

| Area | Result |
|---|---|
| Installation | Temporary boot, then installed to `boot_a` and read back correctly |
| Startup | First boot, two restarts and a cold boot |
| Going back | On 2026-12-23, stock `boot` written over F1.3 and started, then F1.3 written again |
| Modules | 700 loaded |
| Root and SELinux | FinaSU 2.1.1 worked with its matching manager. SELinux was enforcing |
| Kernel log | No KCFI failures, crashes, lockups or RCU stalls |
| Connectivity | Wi-Fi, mobile data, Bluetooth |
| Hardware | Camera, fingerprint reader, suspend and resume |
| HMBIRD | With the stock ES4G and SCX modules, scheduling returned to normal after each Honor of Kings training session (8 and 25 minutes) |

In the game sessions, HMBIRD handled 292 queue timeouts and completed all pending callbacks when switching on and off.

</details>
