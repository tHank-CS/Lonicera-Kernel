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
| 0003 | SUSFS v2.4.0 | 隐藏与 Root 相关的文件和挂载，并提供 FinaSU 使用的 Inline 挂钩 |
| 0004–0008 | 风驰（HMBIRD） | 一加的游戏调度类：导入、集成、修复调度器切换问题，并实现 17.0.2.300 原厂内核的行为 |
| 0009 | 模块信任 | 接受 17.0.2.300 原厂签名的 GKI 模块。打包脚本可以为[旧版本系统](INSTALL.zh.md#旧版本系统)更换证书 |
| 0010–0012 | AutoFDO | 按 Google 采集的使用情况优化编译，并保留原厂模块要监听的 5 个函数 |
| 0013–0015 | 省电 | 默认开启 RCU 延迟批处理和省电工作队列，并移植配套的主线修复 |
| 0016 | SUSFS 修复 | 核对 SELinux 类型编号，避免哈希冲突导致其他类型被误判为隐藏 |

| 补丁（`build/kernel`） | 作用 |
|---|---|
| 0001 | 向内核构建传入一张额外的受信任证书 |
| 0002 | 设置内核版本名 |

补丁按组件分组，需要整套应用。

## 在手机上

Lonicera 替换的是 `boot` 里的内核。原厂的 vendor 模块、系统模块、设备树和 ramdisk 都保持不变，所以内核需要保留 GKI 模块接口，并信任原厂模块的签名。

何时使用风驰由 ColorOS 决定。日常使用时运行标准调度器，启动受支持的游戏时，ColorOS 会开启风驰，由原厂的 `oplus_bsp_game_opt.ko` 模块提供 ES4G 和 SCX 部分。

FinaSU 随内核启动，由 SUSFS Inline 挂钩处的内核函数直接调用。如果 `init_boot` 中也有 FinaSU 模块，则由内核内置的版本接管。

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
| SUSFS 的 SELinux 类型表修复（补丁 0016） | 同一仓库 | `76117ca5eeb34b744c5c13be6cd5aa3ab8f60ab6` |
| 风驰，14 个文件 | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches)，`oneplus/hmbird/fengchi_OP13T_A16.patch` | `14baf6a7b405cb60405cbbed4dfa6909003cca33` |
| 风驰，`include/linux/sched/hmbird.h` | [OnePlusOSS/android_kernel_common_oneplus_sm8750](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8750) | `4d611c32bedc11cf3ae46aa5e815dfe35707b93f` |
| AutoFDO 采样，6.6.144 | [`kernel/common`](https://android.googlesource.com/kernel/common)，`android15-6.6`，`android/gki/aarch64/afdo/` | `24ed9ed6cd5a870ca1d9053c5df39830c31aa767` |

`sync.py` 只获取固定的提交。需要某个工程的完整历史时，在该工程中运行 `git fetch --unshallow upstream`。

### 移植的主线修复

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
