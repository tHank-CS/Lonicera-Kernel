# Testing

[中文](TESTING.zh.md)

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

Still to test before the merge into `main`:

- Installation to `boot`, restarts and a cold boot.
- Switching VPN, Wi-Fi and airplane mode on and off repeatedly.
- Suspend and resume, memory use and background apps.
- Games with HMBIRD.
- Performance and battery comparisons with F1.3.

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
