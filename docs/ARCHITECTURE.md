<!-- SPDX-License-Identifier: GPL-2.0-only -->
# Architecture and upstream sources

[中文](ARCHITECTURE.zh.md)

## Repository and build flow

The [upstream manifest](../manifest/upstream.json) pins the commits and source trees of 33 projects, including the kernel, build system, compilers and tools. Keeping Lonicera changes in separate patches makes each component easy to review and update.

In the build workspace, `apply.py` creates local `lonicera` branches in `common` and `build/kernel`. For `main`, `dev` and `exp` in this repository, see [Branches and roadmap](BRANCHES.md).

```
manifest/upstream.json --sync.py--> 33 pinned projects
patches/               --apply.py-> commits on local "lonicera" branches
                       --build.sh-> Image, modules, symbols
                       --compare.py--> check
                       --pack_boot.py / pack_ak3.py--> package
```

`apply.py` applies the patches in order and checks the resulting tree IDs against the [patch manifest](../manifest/patched.json). See [Build and packaging](BUILD.md) for the commands.

## Kernel patches

| Patches (`common`) | Component | Purpose |
|---|---|---|
| 0001–0002 | FinaSU v2.1.1 | Built-in root, with fixed version information for repeatable builds |
| 0003–0004 | SUSFS v2.4.0 | Hides root-related files and mounts, adjusted to work with FinaSU |
| 0005–0009 | HMBIRD | Imports the OnePlus game scheduling class, integrates it, fixes scheduler switching and implements the behaviour of the 17.0.2.300 stock kernel |
| 0010 | Module trust | Accepts the signed stock GKI modules of 17.0.2.300. The packaging scripts can exchange the certificate for [older systems](INSTALL.md#older-systems) |
| 0011 | SUSFS fix | Compares SELinux type numbers so a hash collision cannot hide an unrelated type |

| Patches (`build/kernel`) | Purpose |
|---|---|
| 0001 | Passes an additional trusted certificate to the kernel build |
| 0002 | Sets the kernel version name |

The patches are grouped by component and are meant to be applied as a complete series.

## On the phone

Lonicera replaces the kernel inside `boot`. The stock vendor modules, system modules, device tree and ramdisks stay in place, which is why the kernel keeps the GKI module interface and trusts the stock module signatures.

ColorOS decides when to use HMBIRD. During normal use the phone runs the standard scheduler. When a supported game starts, ColorOS enables HMBIRD, and the stock `oplus_bsp_game_opt.ko` module provides the ES4G and SCX parts.

FinaSU starts with the kernel. If `init_boot` also contains a FinaSU module, the built-in version takes over.

## Upstream sources

The table lists key projects from the build manifest and components imported through patches. For maintenance, see [Updating components](../CONTRIBUTING.md#updating-components).

| Component | Source | Commit |
|---|---|---|
| Kernel | [`kernel/common`](https://android.googlesource.com/kernel/common), `android15-6.6-2026-01` | `cfe96e1b603c6dbc4e916e54e30ef4b984326e0a` |
| Build system (Kleaf) | [`kernel/build`](https://android.googlesource.com/kernel/build) | `a4049bc9debc1f1aa10f5846911d2c8d655be8ee` |
| Compiler, clang r510928 | `platform/prebuilts/clang/host/linux-x86` | `62dc563017359bca29c4a08f5f27d8ecae763462` |
| Other 30 projects | Android CI build 16683816, `kernel_aarch64` | See the manifest |
| FinaSU v2.1.1 | [LyraVoid/FinaSU](https://github.com/LyraVoid/FinaSU) | `19ab34b16668c09dc62a544b1d6f500712c61807` |
| SUSFS v2.4.0 | [simonpunk/susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu), `gki-android15-6.6` | `ec03d0c73b821afa1d5037d6d493216f59744fcb` |
| SUSFS, SELinux type table fix (patch 0011) | Same repository | `76117ca5eeb34b744c5c13be6cd5aa3ab8f60ab6` |
| HMBIRD, 14 files | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches), `oneplus/hmbird/fengchi_OP13T_A16.patch` | `14baf6a7b405cb60405cbbed4dfa6909003cca33` |
| HMBIRD, `include/linux/sched/hmbird.h` | [OnePlusOSS/android_kernel_common_oneplus_sm8750](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8750) | `4d611c32bedc11cf3ae46aa5e815dfe35707b93f` |

`sync.py` fetches only the pinned commits. To get the full history of a project, run `git fetch --unshallow upstream` in it.
