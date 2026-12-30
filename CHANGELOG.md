# Changelog

[中文](CHANGELOG.zh.md)

Dates are build dates. This repository starts with F1.3. Earlier versions are listed for background.

## F1.3.2fix — 2026-12-24 (in testing)

- Backported the SUSFS type table fix from F1.3fix to F1.3.2. Inline hooks, AutoFDO, both power settings and the kernel configuration are unchanged.
- Temporary boot, AK3 installation and read-back passed on 17.0.2.300. The affected option was off during these checks. Testing with it enabled is still pending. See [Testing](docs/TESTING.md).
- This is the initial shared baseline for `dev` and `exp`. See [Branches and merging](docs/BRANCHES.md).

## F1.3fix — 2026-12-24 (stable line)

- Fixed incorrect SELinux type matches caused by SUSFS hash collisions in F1.3. Unpatched versions from F1.0 through F1.3.2 were affected when SELinux Hide was enabled. F1.3fix and F1.3.2fix both include the [same upstream fix](docs/ARCHITECTURE.md#upstream-sources). Only F1.3fix has been [tested on a phone](docs/TESTING.md) with the option enabled.

## F1.3.2 — 2026-12-24 (in testing)

- Lazy RCU is on by default. RCU callbacks that are not urgent are collected for up to 10 seconds and handled together. The boot parameter `rcutree.enable_rcu_lazy=0` turns it off.
- Power-efficient workqueues are on by default. The boot parameter `workqueue.power_efficient=0` turns them off.
- Seven fixes backported from mainline Linux, so that lazy RCU does not hold up urgent callbacks or the removal of network interfaces. See [Upstream sources](docs/ARCHITECTURE.md#upstream-sources).

## F1.3.1 and F1.3.1fix — 2026-12-24 (in testing)

- The kernel is compiled with AutoFDO, using a profile collected by Google. F1.3.1 uses the 6.6.111 profile that comes with the source, F1.3.1fix the one from 6.6.144.
- Five functions that stock modules probe by name are kept out of line. Otherwise USB logging, wakeup statistics and similar functions would miss events.

## F1.3-Inline — 2026-12-24 (in testing)

- FinaSU uses the SUSFS Inline hooks. Kernel functions call it directly, without tracepoints or a borrowed system call slot.

## Packaging — 2026-12-23

The F1.3 kernel itself is unchanged.

- New AnyKernel3 packaging with `scripts/pack_ak3.py` and an installer that verifies, backs up and reads back `boot`.
- Experimental support for 17.0.1.201 and 17.0.0.104. The module certificate is exchanged for the one of the target system, by the installer or by `scripts/pack_boot.py`.
- F1.3-Lite pre-release with FinaSU or KernelSU. It is no longer updated.

## F1.3 "Solstice" — 2026-12-22

- HMBIRD: two-level queue timeouts, extreme-load handling, target CPU swapping, light and real-time task classification, and the `uclamp_ctrl` request path, following the behaviour of the stock 17.0.2.300 kernel.
- HMBIRD: private structure layout matches the stock kernel.
- New read-only statistics in `/proc/hmbird_sched/f13_stats`.
- First version installed to `boot_a`.

## F1.2.fix1 rev1 — 2026-12-22

- Fixed balance callbacks left pending when a runqueue is unlocked during a scheduler switch. F1.2 printed a warning (`sched.h:1663`) in that case.

## F1.2.fix1 — 2026-12-22

- Diagnostic build for the F1.2 warning.

## F1.2 — 2026-12-22

- Added the HMBIRD scheduling class with the interfaces expected by the stock ES4G and SCX modules.

## F1.1 and earlier — 2026-12-21 to 2026-12-22

- F1.1: FinaSU updated to v2.1.1.
- F1.0: SUSFS v2.4.0 added.
- F0.9: GKI kernel with FinaSU v2.1.0 built in that accepts the stock signed modules.
