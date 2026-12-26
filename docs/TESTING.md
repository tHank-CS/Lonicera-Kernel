# Testing

[中文](TESTING.zh.md)

## F1.3.2fix

Tested on 2026-12-24 on a OnePlus 13T with `PKX110_17.0.2.300(CN01)`, slot A. The [reference build](../baseline/F1.3.2fix.json) has GNU Build ID `431e022484c328cc24002784ac1e4beed0ec9f56`. The checks covered about 90 seconds after a temporary boot and a readback about 114 seconds after restarting with the installed kernel.

| Area | Result |
|---|---|
| AnyKernel3 | 19 simulated cases and a 30-second timeout test passed. Installation on 17.0.2.300 also passed |
| Readback | `boot_a` matched the temporary boot image. The backup matched F1.3fix. `boot_b` and `init_boot_a` were unchanged |
| Modules and root | All 700 modules were live. FinaSU worked with the Inline backend and SELinux was enforcing |
| Power saving | Lazy RCU and power-efficient workqueues were active on both boots. Battery savings have not been measured |
| Kernel log | No KCFI failures, crashes, lockups, RCU stalls or new warning sites |

On the host, the SUSFS lookup test found 25 false matches in F1.3.2 and none in F1.3.2fix. All five registered types still matched. **SELinux Hide was off during both device checks.** The on-device result with the option enabled belongs to F1.3fix below.

The [offline compatibility checks](COMPATIBILITY.md) also covered 111 scheduling callbacks, 12 Inline hook sites and 127 stock probe targets on 17.0.2.300. No additional inlining of those targets was found compared with F1.3.2.

### Before merging into `main`

- Complete the restart and cold boot checks in the [release checklist](RELEASE_CHECKLIST.md). Test Android and recovery separately with the final candidate.
- Verify the type lookup on the phone with SELinux Hide enabled.
- Repeat VPN, Wi-Fi and airplane mode switches. Check suspend, resume, memory use and background app retention.
- Check HMBIRD during a game and the return to normal scheduling afterwards.
- Test longer daily use and compare performance and battery use with F1.3 under matching conditions.

## F1.3.2

Started once with a temporary boot on 2026-12-24, on a OnePlus 13T with `PKX110_17.0.2.300(CN01)`, slot A. The tested kernel has GNU Build ID `3afff0d2ea821cdaf772f081f597db3f65c42978`. It was observed for about 70 seconds after startup, and no partition was written.

| Area | Result |
|---|---|
| Startup | The first temporary boot started normally |
| Modules | 700 loaded, the same as with F1.3-Inline |
| Root and SELinux | FinaSU working, SELinux enforcing |
| Power saving | Lazy RCU and power-efficient workqueues are active |
| Kernel log | No KCFI failures, crashes, lockups or RCU stalls, and no warnings that the stock kernel does not also show |

F1.3-Inline, F1.3.1 and F1.3.1fix were each started once in the same way on the same day, and all started normally.

## F1.3fix

On 2026-12-24, F1.3fix passed a temporary boot, AnyKernel3 installation and three restarts on the same system. Its GNU Build ID is `c960229042d1bca3c8f4857df17952f8a1702120`.

With SELinux Hide enabled, the test process used an app UID while remaining in the `ksu` domain. It could still query all 4,634 system types. Only the five registered types were hidden. A cold boot, real app behaviour and prolonged use with this option enabled remain untested.

## F1.3

F1.3 was tested on 2026-12-22 on a OnePlus 13T with `PKX110_17.0.2.300(CN01)`, slot A. The tested kernel has GNU Build ID `17cea8a53370d15e25f62c75ce6967a301929750`.

### Results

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

### Still to test

- Phone calls, wall charging and overnight standby.
- Recovery, fastbootd and charging while powered off.
- The AnyKernel3 installer on a phone, including the volume key prompts. It has only been tested with stand-in partitions.
- Startup, Wi-Fi, Bluetooth and HMBIRD on 17.0.1.201 and 17.0.0.104.
- HMBIRD fatal timeouts, extreme mode, CPU swapping and uclamp requests, which need heavier game loads.
- Performance, temperature and battery comparisons with the stock kernel.
