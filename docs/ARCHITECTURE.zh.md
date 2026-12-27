<!-- SPDX-License-Identifier: GPL-2.0-only -->
# 技术架构与上游来源

[English](ARCHITECTURE.md)

## 仓库与构建流程

Lonicera 用[上游清单](../manifest/upstream.json)固定内核、构建系统、编译器和工具等 33 个工程的提交与源码树。项目改动单独保存在补丁中，便于逐项审查和更新。

`apply.py` 在构建工作区的 `common` 和 `build/kernel` 两个工程中各创建一个本地 `lonicera` 分支。项目仓库的 `main`、`dev` 和 `exp` 见[分支与开发路线](BRANCHES.zh.md)。

```
manifest/upstream.json --sync.py--> 33 个固定版本的工程
patches/               --apply.py-> 本地 "lonicera" 分支上的提交
                       --build.sh-> Image、模块、符号
                       --compare.py--> 核对
                       --pack_boot.py / pack_ak3.py--> 打包
```

`apply.py` 按顺序应用补丁，并将结果与[补丁清单](../manifest/patched.json)中的源码树 ID 核对。具体命令见[构建与打包](BUILD.zh.md)。

## 内核补丁

| 补丁（`common`） | 组件 | 作用 |
|---|---|---|
| 0001–0002 | FinaSU v2.1.1 | 内置 Root，并固定版本信息以便重复构建 |
| 0003–0004 | SUSFS v2.4.0 | 隐藏与 Root 相关的文件和挂载，并调整为可与 FinaSU 配合 |
| 0005–0009 | 风驰（HMBIRD） | 导入并集成一加游戏调度类，修复调度器切换问题，并实现 17.0.2.300 原厂内核的行为 |
| 0010 | 模块信任 | 接受 17.0.2.300 原厂签名的 GKI 模块。打包脚本可以为[旧版本系统](INSTALL.zh.md#旧版本系统)更换证书 |
| 0011 | SUSFS 修复 | 核对 SELinux 类型编号，避免哈希冲突导致其他类型被误判为隐藏 |

| 补丁（`build/kernel`） | 作用 |
|---|---|
| 0001 | 向内核构建传入一张额外的受信任证书 |
| 0002 | 设置内核版本名 |

补丁按组件分组，需要整套应用。

## 在手机上

Lonicera 替换的是 `boot` 里的内核。原厂的 vendor 模块、系统模块、设备树和 ramdisk 都保持不变，所以内核需要保留 GKI 模块接口，并信任原厂模块的签名。

何时使用风驰由 ColorOS 决定。日常使用时运行标准调度器，启动受支持的游戏时，ColorOS 会开启风驰，由原厂的 `oplus_bsp_game_opt.ko` 模块提供 ES4G 和 SCX 部分。

FinaSU 随内核启动。如果 `init_boot` 中也有 FinaSU 模块，则由内核内置的版本接管。

## 上游来源

下表列出构建清单中的关键工程和补丁引入的组件。维护步骤见[更新上游组件](../CONTRIBUTING.zh.md#更新上游组件)。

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
