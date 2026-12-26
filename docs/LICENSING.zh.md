# 许可说明

[English](LICENSING.md)

> 本文是[英文版](LICENSING.md)的翻译，供阅读参考。许可证条款以 `COPYING` 和 `LICENSES/` 中的原文为准。

Lonicera 由 Linux 内核和多个第三方组件组成。为 Lonicera 编写的内核代码、脚本和文档采用 GPL-2.0-only，与 Linux 的版本相同。第三方组件保留各自原有的许可证、版权声明和 SPDX 行。

`COPYING` 和 `LICENSES/` 收录内核源码中的许可证全文，`LICENSES/third-party/GPL-3.0` 是 SUSFS 的许可证文件。

## 内核补丁

| 补丁 | 组件 | 许可证 |
|---|---|---|
| `common` 0001 | FinaSU `kernel/` | GPL-2.0-only |
| `common` 0001 | FinaSU `uapi/` | GPL-2.0-only WITH Linux-syscall-note |
| `common` 0001 | FinaSU 附带的 nolibc | LGPL-2.1 OR MIT |
| `common` 0002 | FinaSU 集成 | GPL-2.0-only |
| `common` 0003 | SUSFS | GPL-3.0，依据上游许可证文件，见 [SUSFS](#susfs) |
| `common` 0004 | 风驰（HMBIRD），Copyright (c) 2024 OPlus | GPL-2.0 或 GPL-2.0-only，以各文件为准 |
| `common` 0005–0008 | 风驰的集成和新增部分 | GPL-2.0-only |
| `common` 0009 | 模块信任 | GPL-2.0-only |
| `common` 0010–0011、0015 | AutoFDO 和省电功能的设置 | GPL-2.0-only |
| `common` 0012 | AutoFDO 采样，来自 `kernel/common` | GPL-2.0，与来源工程相同 |
| `common` 0013–0014 | 从 Linux 主线移植的修复 | 与所改文件相同 |
| `common` 0016 | 移植自上游的 SUSFS 修复 | GPL-3.0，与补丁 0003 相同 |
| `build/kernel` 0001–0002 | Kleaf 改动 | Apache-2.0 |

### FinaSU

`hook/arm64/patch_memory.c` 来自 KernelSU，在其中标为 GPL-2.0-only。其页表遍历部分有一条源码注释，引用了采用 GPL-3.0 的 [fuqiuluo/ovo](https://github.com/fuqiuluo/ovo) 项目。

### SUSFS

补丁 0003 包含 [simonpunk](https://gitlab.com/simonpunk/susfs4ksu) 的 SUSFS v2.4.0，取自[上游来源](ARCHITECTURE.zh.md#上游来源)中列出的提交，未作修改。它新增 3 个文件，改动 27 个现有内核文件。上游仓库以 GPL-3.0 发布，其中的内核文件没有单独的许可声明。补丁 0016 是同一仓库后来的一项修复。

本仓库只以源码形式分发 SUSFS。编译后的内核会把它与 Linux 结合，而 Linux 采用 GPL-2.0-only，与 GPL-3.0 不兼容。因此，包含 SUSFS 的内核成品需要 SUSFS 作者许可，允许按 GPL-2.0 使用其内核文件。这个问题在上游的 [issue 62](https://gitlab.com/simonpunk/susfs4ksu/-/work_items/62) 中尚无定论。另一种做法是不使用补丁 0003 和 0016，并把 FinaSU 改回 Tracepoint 挂钩，因为 Inline 挂钩依赖 SUSFS。本项目没有测试过这种组合。

### 风驰源码

补丁 0004 中有 14 个文件来自 [WildKernels 补丁集](https://github.com/WildKernels/kernel_patches)，WildKernels 将其[标为 GPL-2.0](https://github.com/WildKernels/GKI_KernelSU_SUSFS/blob/main/THIRD_PARTY_NOTICES.md)。第 15 个文件 `include/linux/sched/hmbird.h` 来自一加公开的内核源码。除 `hmbird_proc_val.h` 外，所有文件都自带 GPL-2.0 声明，原有版权行均已保留。

## 安装脚本

| 组件 | 许可证 |
|---|---|
| `installer/anykernel.sh`，基于 osm0sis 的 AnyKernel3 模板 | AnyKernel3 许可证，改动部分为 GPL-2.0-only |
| 由 `pack_ak3.py` 加入的 AnyKernel3 脚本 | AnyKernel3 许可证，已包含在安装包中 |
| 由 `pack_ak3.py` 加入的 busybox 1.36.1 | GPL-2.0 |

## 构建依赖

以下内容由 `sync.py` 从原始地址获取。

| 工程 | 许可证 |
|---|---|
| `kernel/common` | GPL-2.0 WITH Linux-syscall-note |
| `build/kernel`、大多数 Bazel 规则、`zopfli`、`absl-py` | Apache-2.0 |
| `libcap`、`libcap-ng`、`lz4`、`pigz`、`toybox`、`zlib`、`virtio-media` | BSD、GPL 或 zlib，见各工程 |
| `build/bazel_common_rules`、`tools/mkbootimg`、`kernel/configs`、`external/python`、`common-modules/virtual-device`、`common-modules/trusty` | 见各文件中的声明 |
| 预编译的编译器、JDK、NDK 和构建工具 | 见各软件包中的声明 |

原厂固件和原厂模块证书来自用户自己的手机或固件包。证书是公开数据，`extract_cert.py` 从原厂 `boot` 镜像中读取，也可以从编译好的 Lonicera `Image` 中读取。

## 脚本、文档和图片

`scripts/`、`manifest/`、`baseline/`、README 和 `docs/` 采用 GPL-2.0-only，全文见 `LICENSES/preferred/GPL-2.0`。

Lonicera 名称和 `assets/` 中的图片不在此许可范围内。项目横幅由 GPT Image 2.6 Flare 生成，为非官方同人作品，与《明日方舟》及鹰角网络无关。

## 开发

内核改动、脚本和文档由仓库所有者借助 AI 编程工具完成。风驰分为两部分。补丁 0004 中的基础调度器为导入代码，约占最终风驰文件行数的 77%。其余为 Lonicera 编写：与 GKI 调度器的集成（0005），设计参照同一份 WildKernels 补丁；负载均衡回调的诊断和修复（0006 和 0007）；以及超时、CPU 交换和 uclamp 逻辑（0008），根据对 17.0.2.300 原厂内核的分析重新实现。

## 发布成品

发布内核镜像时，需附上完整源码、`.config`、构建脚本和许可证全文。源码可以由清单和补丁重新生成，每次发布还应附上完整的源码包。如果安装包中含有 busybox，也必须提供它的源码。

打包后的 `boot` 镜像和 AnyKernel3 安装包还包含少量来自原厂 `boot` 镜像的数据：文件头、签名块、AVB 元数据和公开的模块证书。这些内容属于原厂固件，不在本项目的许可范围内。单独发布 `Image` 可以避免包含它们。
