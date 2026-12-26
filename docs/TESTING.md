# Testing

[中文](TESTING.zh.md)

F1.3 was tested on 2026-12-22 on a OnePlus 13T with `PKX110_17.0.2.300(CN01)`, slot A. The tested kernel has GNU Build ID `17cea8a53370d15e25f62c75ce6967a301929750`.

## Results

| Area | Result |
|---|---|
| Installation | Temporary boot, then installed to `boot_a` and read back correctly |
| Startup | First boot, two restarts and a cold boot |
| Going back | On 2026-12-23, stock `boot` written over F1.3 and started, then F1.3 written again |
| Modules | 700 loaded |
| Root and SELinux | FinaSU working, SELinux enforcing |
| Kernel log | No KCFI failures, crashes, lockups or RCU stalls |
| Connectivity | Wi-Fi, mobile data, Bluetooth |
| Hardware | Camera, fingerprint reader, suspend and resume |
| HMBIRD | Two Honor of Kings training sessions, 8 and 25 minutes, both switched back normally |

In the game sessions, HMBIRD handled 292 queue timeouts and completed all pending callbacks when switching on and off.

## F1.3fix

The device installation below used the previous installer. The r1 ZIP needs its own device test even when the kernel is unchanged.

F1.3fix was tested on 2026-12-24 on the same phone and system, first with a temporary boot, then installed to `boot_a` with the AnyKernel3 ZIP and restarted three times. It has GNU Build ID `c960229042d1bca3c8f4857df17952f8a1702120`.

- All 700 modules loaded, root worked and SELinux was enforcing.
- The kernel log had no crashes or lockups. The only warning not seen in the F1.3 test log is one in `mm/slub.c`, which also occurs with the stock kernel.
- No problems were found in use afterwards. This was a general check, not a repeat of the F1.3 tests above.
- After the installation, `boot_a` matched the tested image, and the backup made by the installer matched the previous `boot`.
- The fix was tested on the phone with "Hide SELinux modification" (SELinux Hide) switched on. With an app UID, the kernel hid only the five types it should hide. All 4,634 types of the system were still found.
- With the lookup code of F1.3, tested on a computer, 25 other type numbers are also treated as hidden. On 17.0.2.300, 18 of them belong to real types, for example `camera_config_prop`.

## Still to test

- A cold boot of F1.3fix, and longer use of it with "Hide SELinux modification" switched on.
- Phone calls, wall charging and overnight standby.
- Recovery, fastbootd and charging while powered off.
- The volume key prompts of the AnyKernel3 installer on a phone, which appear on the two older systems. They have only been tested with stand-in partitions.
- Startup, Wi-Fi, Bluetooth and HMBIRD on 17.0.1.201 and 17.0.0.104.
- HMBIRD fatal timeouts, extreme mode, CPU swapping and uclamp requests, which need heavier game loads.
- Performance, temperature and battery comparisons with the stock kernel.
