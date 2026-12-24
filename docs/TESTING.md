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

F1.3fix was started once with a temporary boot on 2026-12-24, on the same phone and system. It has GNU Build ID `c960229042d1bca3c8f4857df17952f8a1702120`.

- All 700 modules loaded, root worked and SELinux was enforcing.
- The kernel log had no crashes or lockups and no warnings that F1.3 does not have.
- No problems were found in use afterwards. This was a general check, not a repeat of the F1.3 tests above.
- The fix itself was tested on a computer with the lookup code of both versions. F1.3 took 25 normal SELinux types for hidden ones, F1.3fix none, and the five hidden types were still recognised. "SELinux Hide" was off on the phone, so the fix has not been used there.
- It has not been installed to `boot`.

## Still to test

- "SELinux Hide" on a phone with F1.3fix.
- Phone calls, wall charging and overnight standby.
- Recovery, fastbootd and charging while powered off.
- The AnyKernel3 installer on a phone, including the volume key prompts. It has only been tested with stand-in partitions.
- Startup, Wi-Fi, Bluetooth and HMBIRD on 17.0.1.201 and 17.0.0.104.
- HMBIRD fatal timeouts, extreme mode, CPU swapping and uclamp requests, which need heavier game loads.
- Performance, temperature and battery comparisons with the stock kernel.
