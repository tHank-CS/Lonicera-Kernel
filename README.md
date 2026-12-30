<p align="center">
  <img src="assets/Lonicera-Silver-Shadow.svg#gh-light-mode-only" alt="Lonicera Kernel" width="100%">
  <img src="assets/Lonicera-A.svg#gh-dark-mode-only" alt="Lonicera Kernel" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-F1.3fix%20Solstice-B7791F?style=flat-square" alt="Version: F1.3fix Solstice">
  <img src="https://img.shields.io/badge/Device-OnePlus%2013T-F5010C?style=flat-square&amp;logo=oneplus&amp;logoColor=white" alt="Device: OnePlus 13T">
  <img src="https://img.shields.io/badge/ColorOS-17.0.2.300-00A862?style=flat-square" alt="ColorOS: 17.0.2.300">
  <img src="https://img.shields.io/badge/Linux-6.6.118-333333?style=flat-square&amp;logo=linux&amp;logoColor=white" alt="Linux: 6.6.118">
  <img src="https://img.shields.io/badge/License-GPL--2.0--only-A42E2B?style=flat-square&amp;logo=gnu&amp;logoColor=white" alt="License: GPL-2.0-only">
</p>

<p align="center"><a href="README.en.md">English</a></p>

Lonicera 是为**一加 13T**（PKX110，骁龙 8 至尊版）开发的自定义内核。基于 Google 的 `android15-6.6`，保留 ColorOS 原厂驱动和一加风驰游戏调度。

**[安装与兼容性](docs/INSTALL.zh.md) · [无法开机时如何恢复](docs/RECOVERY.zh.md) · [更新日志](CHANGELOG.zh.md)**

## 核心特性

- 内置 FinaSU v2.1.1 和 SUSFS v2.4.0，沿用原厂 Wi-Fi、相机和基带模块。
- 由 ColorOS 在支持的游戏中启用风驰（HMBIRD），与原厂 ES4G、SCX 模块配合。
- F1.3fix 修复了开启“隐藏 SELinux 修改”时可能误判正常类型的问题。其余内核功能沿用 F1.3。

## 版本与分支

| 分支 | 用途 | 版本 |
|---|---|---|
| 🟢 `main` | 稳定主线，供日常使用 | F1.3fix “Solstice” |
| 🟡 [`dev`](https://github.com/tHank-CS/Lonicera-Kernel/tree/dev) | 保守开发，优先保留原厂兼容性 | F1.3.2fix，测试中 |
| 🔴 [`exp`](https://github.com/tHank-CS/Lonicera-Kernel/tree/exp) | 实验性改动，可能无法启动 | 从 F1.3.2fix 起步 |

[F1.3fix](baseline/F1.3fix.json) 构建于 2026-12-24，内核版本为 `6.6.118-android15-8-vulpisfoglia-4k`。稳定线的实机结果见[测试与验证](docs/TESTING.zh.md)。

## 下载与使用

F1.3fix 面向已解锁 Bootloader 的 `PKX110_17.0.2.300(CN01)`，已在 A 槽实测。17.0.1.201 和 17.0.0.104 为实验性支持，仅通过离线核对。

安装前备份个人数据，将同版原厂 `boot` 镜像存到电脑并阅读[恢复指南](docs/RECOVERY.zh.md)。先[临时引导](docs/INSTALL.zh.md#临时引导)并检查功能。实机安装记录使用旧安装器，r1 ZIP 仍需单独实机验收。

F1.3fix 需[自行构建和打包](docs/BUILD.zh.md)。[F1.3-Lite](https://github.com/tHank-CS/Lonicera-Kernel/releases/tag/F1.3-Lite) 是已停止更新的预发布版，仅适用于 17.0.2.300，提供 FinaSU 和 KernelSU 两种版本，均不含 SUSFS。

## 文档导航

| 使用指南 | 开发指南 | 项目信息 |
|---|---|---|
| [安装与兼容性](docs/INSTALL.zh.md) | [构建与打包](docs/BUILD.zh.md) | [更新日志](CHANGELOG.zh.md) |
| [故障恢复](docs/RECOVERY.zh.md) | [技术架构与上游来源](docs/ARCHITECTURE.zh.md) | [安全说明](SECURITY.zh.md) |
| [测试与验证](docs/TESTING.zh.md) | [分支与合入](docs/BRANCHES.zh.md) · [开发路线](docs/ROADMAP.zh.md) | [许可说明](docs/LICENSING.zh.md) |
| [已知问题](docs/INSTALL.zh.md#已知问题) | [贡献与维护](CONTRIBUTING.zh.md) | [发布检查清单](CONTRIBUTING.zh.md#发布检查清单) |

## 鸣谢与许可

Lonicera 是个人研究项目，在作者自己的一加 13T 上开发和测试。更新时间不固定，支持范围限于这款设备。

为 Lonicera 编写的内核代码、脚本和文档采用 GPL-2.0-only，第三方组件保留各自的许可证，见[许可说明](docs/LICENSING.zh.md)。

感谢 Android 通用内核、KernelSU、FinaSU、SUSFS、一加和 WildKernels 的开发者，本项目建立在他们的工作之上。

项目横幅由 GPT Image 2.6 Flare 生成，为非官方同人作品，与《明日方舟》及鹰角网络官方无关。
