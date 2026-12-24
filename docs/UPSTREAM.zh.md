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
| SUSFS 的 SELinux 类型表修复（补丁 0011） | 同一仓库 | `76117ca5eeb34b744c5c13be6cd5aa3ab8f60ab6` |
| 风驰，14 个文件 | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches)，`oneplus/hmbird/fengchi_OP13T_A16.patch` | `14baf6a7b405cb60405cbbed4dfa6909003cca33` |
| 风驰，`include/linux/sched/hmbird.h` | [OnePlusOSS/android_kernel_common_oneplus_sm8750](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8750) | `4d611c32bedc11cf3ae46aa5e815dfe35707b93f` |

`sync.py` 只获取固定的提交。需要某个工程的完整历史时，在该工程中运行 `git fetch --unshallow upstream`。

## 更新组件

1. 在 `dev` 分支上操作，每次只更新一个组件。
2. 修改清单中的提交，或用新的上游版本替换对应的导入补丁。Lonicera 的改动仍放在单独的补丁里。
3. 在工作区中变基，运行 `export.py`，构建后与原厂模块核对。
4. 按照[发布清单](RELEASE_CHECKLIST.zh.md)操作。
