# Architecture

[中文](ARCHITECTURE.zh.md)

## How the repository works

The [branch guide](BRANCHES.md) covers `main` (stable), `dev` (conservative changes) and `exp` (experiments). The local `lonicera` branches below belong to the generated source workspace.

Building Lonicera takes 33 Git projects: the kernel, the build system, compilers and tools. This repository stores their exact versions and the Lonicera patches, and creates a workspace from them.

```
manifest/upstream.json --sync.py--> 33 pinned projects
patches/               --apply.py-> commits on local "lonicera" branches
                       --build.sh-> Image, modules, symbols
                       --compare.py--> check
                       --pack_boot.py / pack_ak3.py--> package
```

This keeps the repository small, preserves the link to upstream commits, and lets each component be reviewed or updated separately. `apply.py` checks the finished source trees against the ids in `manifest/patched.json`, so every workspace of a version has the same source.

## Kernel patches

| Patches (`common`) | Component | Purpose |
|---|---|---|
| 0001–0002 | FinaSU v2.1.1 | Built-in root, with fixed version information for repeatable builds |
| 0003 | SUSFS v2.4.0 | Hides root-related files and mounts, and provides the Inline hooks used by FinaSU |
| 0004–0008 | HMBIRD | OnePlus game scheduling class: import, integration, a fix for scheduler switching, and the behaviour of the 17.0.2.300 stock kernel |
| 0009 | Module trust | Accepts the signed stock GKI modules of 17.0.2.300. The packaging scripts can exchange the certificate for [older systems](INSTALL.md#older-systems) |
| 0010–0012 | AutoFDO | Optimizes the build with a profile collected by Google, and keeps five functions that stock modules probe |
| 0013–0015 | Power saving | Turns on lazy RCU and power-efficient workqueues by default, with the mainline fixes they need |
| 0016 | SUSFS fix | Compares SELinux type numbers so a hash collision cannot hide an unrelated type |

| Patches (`build/kernel`) | Purpose |
|---|---|
| 0001 | Passes an additional trusted certificate to the kernel build |
| 0002 | Sets the kernel version name |

The patches are grouped by component and are meant to be applied as a complete series.

## On the phone

Lonicera replaces the kernel inside `boot`. The stock vendor modules, system modules, device tree and ramdisks stay in place, which is why the kernel keeps the GKI module interface and trusts the stock module signatures.

ColorOS decides when to use HMBIRD. During normal use the phone runs the standard scheduler. When a supported game starts, ColorOS enables HMBIRD, and the stock `oplus_bsp_game_opt.ko` module provides the ES4G and SCX parts.

FinaSU starts with the kernel and is called directly by the kernel functions that carry the SUSFS Inline hooks. If `init_boot` also contains a FinaSU module, the built-in version takes over.
