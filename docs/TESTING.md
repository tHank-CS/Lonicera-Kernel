# Testing

F1.3 was tested on 2026-12-22 on a OnePlus 13T with `PKX110_17.0.2.300(CN01)`, slot A. The tested kernel has GNU Build ID `17cea8a53370d15e25f62c75ce6967a301929750`.

## Results

| Area | Result |
|---|---|
| Installation | Temporary boot, then installed to `boot_a` and read back correctly |
| Startup | First boot, two restarts and a cold boot |
| Modules | 700 loaded |
| Root and SELinux | FinaSU working, SELinux enforcing |
| Kernel log | No KCFI failures, crashes, lockups or RCU stalls |
| Connectivity | Wi-Fi, mobile data, Bluetooth |
| Hardware | Camera, fingerprint reader, suspend and resume |
| HMBIRD | Two Honor of Kings training sessions, 8 and 25 minutes, both switched back normally |

In the game sessions, HMBIRD handled 292 queue timeouts and completed all pending callbacks when switching on and off.

## Still to test

- Phone calls, wall charging and overnight standby.
- Recovery, fastbootd and charging while powered off.
- Restoring the stock `boot` image.
- HMBIRD fatal timeouts, extreme mode, CPU swapping and uclamp requests, which need heavier game loads.
- Performance, temperature and battery comparisons with the stock kernel.
