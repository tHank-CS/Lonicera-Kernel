# Changelog

[中文](CHANGELOG.zh.md)

Dates are build dates. This repository starts with F1.3. Earlier versions are listed for background.

## F1.3fix — 2026-12-24

- SUSFS: fixed the table of hidden SELinux types. With "SELinux Hide" switched on in the manager, some normal SELinux types could be treated as hidden, because the table only checked whether a slot was in use. This is a backport of the upstream fix, see [Upstream sources](docs/ARCHITECTURE.md#upstream-sources). All versions from F1.0 to F1.3 are affected. "SELinux Hide" is off by default, and the faulty check is not used while it is off.

Everything else is the same as in F1.3.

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
