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
| SUSFS, SELinux type table fix (patch 0016) | Same repository | `76117ca5eeb34b744c5c13be6cd5aa3ab8f60ab6` |
| HMBIRD, 14 files | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches), `oneplus/hmbird/fengchi_OP13T_A16.patch` | `14baf6a7b405cb60405cbbed4dfa6909003cca33` |
| HMBIRD, `include/linux/sched/hmbird.h` | [OnePlusOSS/android_kernel_common_oneplus_sm8750](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8750) | `4d611c32bedc11cf3ae46aa5e815dfe35707b93f` |
| AutoFDO profile, 6.6.144 | [`kernel/common`](https://android.googlesource.com/kernel/common), `android15-6.6`, `android/gki/aarch64/afdo/` | `24ed9ed6cd5a870ca1d9053c5df39830c31aa767` |

`sync.py` fetches only the pinned commits. To get the full history of a project, run `git fetch --unshallow upstream` in it.

### Backported mainline fixes

These commits come from mainline Linux and are needed once the kernel delays RCU callbacks by default. Some were adapted to the 6.6 code without changing their logic.

| Mainline commit | Title | Patch |
|---|---|---|
| [`463d46044f04`](https://git.kernel.org/torvalds/c/463d46044f04013306a4893242f65788b8a16b2e) | rcu: Fix delayed execution of hurry callbacks | 0013 |
| [`8d6902373fdc`](https://git.kernel.org/torvalds/c/8d6902373fdc3d48de46178d6bd3defe33f8de6e) | rcu/nocb: Keep lazy timer intact on second lazy callback | 0013 |
| [`4c714f015d9e`](https://git.kernel.org/torvalds/c/4c714f015d9ecc37d7a330b31822ccbcaff5ddc9) | rcu: fix shrink budget underflow in lazy_rcu_shrink_scan | 0013 |
| [`c4e86b4363ac`](https://git.kernel.org/torvalds/c/c4e86b4363ac8ecf836def8e46973707688fd98f) | net: add two more call_rcu_hurry() | 0014 |
| [`61f5338d6267`](https://git.kernel.org/torvalds/c/61f5338d62673379ff2ce5a8c05682658a196980) | inet: use call_rcu_hurry() in inet_free_ifa() | 0014 |
| [`b5327b9a300e`](https://git.kernel.org/torvalds/c/b5327b9a300e2ecec1372ed375615f39e3df0542) | ipv6: use call_rcu_hurry() in fib6_info_release() | 0014 |
| [`fff6e6accdb7`](https://git.kernel.org/torvalds/c/fff6e6accdb71e5dd36e50478bd82d5409ac32d2) | ipv6: anycast: use call_rcu_hurry() in aca_put() | 0014 |
