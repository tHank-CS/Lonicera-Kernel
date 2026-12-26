# 上游来源

[English](UPSTREAM.md)

`manifest/upstream.json` 列出了全部 33 个工程的准确提交和源码树。

| 组件 | 来源 | 提交 |
|---|---|---|
| 内核 | [`kernel/common`](https://android.googlesource.com/kernel/common)，`android15-6.6-2026-01` | `cfe96e1b603c6dbc4e916e54e30ef4b984326e0a` |
| 构建系统（Kleaf） | [`kernel/build`](https://android.googlesource.com/kernel/build) | `a4049bc9debc1f1aa10f5846911d2c8d655be8ee` |
| 编译器，clang r510928 | `platform/prebuilts/clang/host/linux-x86` | `62dc563017359bca29c4a08f5f27d8ecae763462` |
| 其余 30 个工程 | Android CI 构建 16683816，`kernel_aarch64` | 见清单 |
| FinaSU v2.1.1 | [LyraVoid/FinaSU](https://github.com/LyraVoid/FinaSU) | `19ab34b16668c09dc62a544b1d6f500712c61807` |
| SUSFS v2.4.0 | [simonpunk/susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu)，`gki-android15-6.6` | `ec03d0c73b821afa1d5037d6d493216f59744fcb` |
| SUSFS 的 SELinux 类型表修复（补丁 0016） | 同一仓库 | `76117ca5eeb34b744c5c13be6cd5aa3ab8f60ab6` |
| 风驰，14 个文件 | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches)，`oneplus/hmbird/fengchi_OP13T_A16.patch` | `14baf6a7b405cb60405cbbed4dfa6909003cca33` |
| 风驰，`include/linux/sched/hmbird.h` | [OnePlusOSS/android_kernel_common_oneplus_sm8750](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8750) | `4d611c32bedc11cf3ae46aa5e815dfe35707b93f` |
| AutoFDO 采样，6.6.144 | [`kernel/common`](https://android.googlesource.com/kernel/common)，`android15-6.6`，`android/gki/aarch64/afdo/` | `24ed9ed6cd5a870ca1d9053c5df39830c31aa767` |

`sync.py` 只获取固定的提交。需要某个工程的完整历史时，在该工程中运行 `git fetch --unshallow upstream`。

## 移植的主线修复

以下提交来自 Linux 主线，内核默认延迟处理 RCU 回调后需要它们。部分补丁按 6.6 的代码作了改写，逻辑不变。

| 主线提交 | 标题 | 补丁 |
|---|---|---|
| [`463d46044f04`](https://git.kernel.org/torvalds/c/463d46044f04013306a4893242f65788b8a16b2e) | rcu: Fix delayed execution of hurry callbacks | 0013 |
| [`8d6902373fdc`](https://git.kernel.org/torvalds/c/8d6902373fdc3d48de46178d6bd3defe33f8de6e) | rcu/nocb: Keep lazy timer intact on second lazy callback | 0013 |
| [`4c714f015d9e`](https://git.kernel.org/torvalds/c/4c714f015d9ecc37d7a330b31822ccbcaff5ddc9) | rcu: fix shrink budget underflow in lazy_rcu_shrink_scan | 0013 |
| [`c4e86b4363ac`](https://git.kernel.org/torvalds/c/c4e86b4363ac8ecf836def8e46973707688fd98f) | net: add two more call_rcu_hurry() | 0014 |
| [`61f5338d6267`](https://git.kernel.org/torvalds/c/61f5338d62673379ff2ce5a8c05682658a196980) | inet: use call_rcu_hurry() in inet_free_ifa() | 0014 |
| [`b5327b9a300e`](https://git.kernel.org/torvalds/c/b5327b9a300e2ecec1372ed375615f39e3df0542) | ipv6: use call_rcu_hurry() in fib6_info_release() | 0014 |
| [`fff6e6accdb7`](https://git.kernel.org/torvalds/c/fff6e6accdb71e5dd36e50478bd82d5409ac32d2) | ipv6: anycast: use call_rcu_hurry() in aca_put() | 0014 |

## 更新组件

1. 在 `dev` 分支上操作，每次只更新一个组件。
2. 修改清单中的提交，或用新的上游版本替换对应的导入补丁。Lonicera 的改动仍放在单独的补丁里。
3. 在工作区中变基，运行 `export.py`，构建后与原厂模块核对。
4. 按照[发布清单](RELEASE_CHECKLIST.zh.md)操作。
