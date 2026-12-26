<p align="center">
  <img src="assets/Lonicera-Silver-Shadow.svg#gh-light-mode-only" alt="Lonicera Kernel" width="100%">
  <img src="assets/Lonicera-A.svg#gh-dark-mode-only" alt="Lonicera Kernel" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-F1.3.2fix%20Testing-B7791F?style=flat-square" alt="Version: F1.3.2fix Testing">
  <img src="https://img.shields.io/badge/Device-OnePlus%2013T-F5010C?style=flat-square&amp;logo=oneplus&amp;logoColor=white" alt="Device: OnePlus 13T">
  <img src="https://img.shields.io/badge/SoC-SM8750-3253DC?style=flat-square" alt="SoC: SM8750">
  <img src="https://img.shields.io/badge/ColorOS-17.0.2.300-00A862?style=flat-square" alt="ColorOS: 17.0.2.300">
  <br>
  <img src="https://img.shields.io/badge/Linux-6.6.118-333333?style=flat-square&amp;logo=linux&amp;logoColor=white" alt="Linux: 6.6.118">
  <img src="https://img.shields.io/badge/Android%20GKI-android15--6.6-2E8B57?style=flat-square&amp;logo=android&amp;logoColor=white" alt="Android GKI: android15-6.6">
  <img src="https://img.shields.io/badge/Clang-r510928-262D3A?style=flat-square&amp;logo=llvm&amp;logoColor=white" alt="Clang: r510928">
  <img src="https://img.shields.io/badge/Kleaf-Bazel-43A047?style=flat-square&amp;logo=bazel&amp;logoColor=white" alt="Kleaf: Bazel">
  <img src="https://img.shields.io/badge/C-GNU11-5C6BC0?style=flat-square&amp;logo=c&amp;logoColor=white" alt="C: GNU11">
  <img src="https://img.shields.io/badge/Python-3-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" alt="Python: 3">
  <br>
  <img src="https://img.shields.io/badge/FinaSU-v2.1.1-7E57C2?style=flat-square" alt="FinaSU: v2.1.1">
  <img src="https://img.shields.io/badge/SUSFS-v2.4.0-546E7A?style=flat-square" alt="SUSFS: v2.4.0">
  <img src="https://img.shields.io/badge/HMBIRD-ES4G%20%2B%20SCX-EF6C00?style=flat-square" alt="HMBIRD: ES4G + SCX">
  <img src="https://img.shields.io/badge/License-GPL--2.0--only-A42E2B?style=flat-square&amp;logo=gnu&amp;logoColor=white" alt="License: GPL-2.0-only">
</p>

<p align="center"><a href="README.en.md">English</a></p>


Lonicera 是面向一加 13T（PKX110，骁龙 8 至尊版）的自定义内核。它以 Google 的 Android 通用内核 android15-6.6 为基础，内置 Root、SUSFS 和一加的风驰（HMBIRD）游戏调度，同时继续使用 ColorOS 的原厂驱动模块。

| | |
|---|---|
| 版本 | F1.3.2fix，2026-12-24，测试中。稳定版为 🟢 [`main` 分支](https://github.com/tHank-CS/Lonicera-Kernel/tree/main)的 F1.3fix “Solstice” |
| 内核 | `6.6.118-android15-8-vulpisfoglia-4k` |
| 设备 | 一加 13T（PKX110），需解锁 BL |
| 系统 | ColorOS `PKX110_17.0.2.300(CN01)`，17.0.1.201 和 17.0.0.104 仅通过离线核对，见[兼容性](docs/COMPATIBILITY.zh.md) |

保守改动在 🟡 `dev` 验证，可能影响兼容性的实验在 🔴 `exp` 进行。F1.3.2fix 是两条分支的首个共同对照版本。参见[测试记录](docs/TESTING.zh.md)和[分支与开发路线](docs/BRANCHES.zh.md)。

## 特性

- **内置 FinaSU v2.1.1**，提供 Root 权限。
- **SUSFS v2.4.0**，隐藏与 Root 相关的文件和挂载。
- **风驰游戏调度**，由 ColorOS 在启动受支持的游戏时自动开启，配合原厂 ES4G 和 SCX 模块工作。
- **AutoFDO 编译优化**，使用 Google 为 android15-6.6 采集的数据。
- **省电设置**，默认开启 RCU 延迟批处理和省电工作队列，效果尚未实测。
- **沿用原厂模块**，只替换内核，Wi-Fi、相机、基带等驱动保持原样。
- **源码可复现**，33 个上游工程固定到具体提交，每项改动都是独立补丁。

## 下载

[F1.3-Lite](https://github.com/tHank-CS/Lonicera-Kernel/releases/tag/F1.3-Lite) 是预发布版，有 FinaSU 和 KernelSU 两种，均不含 SUSFS，只适用于 17.0.2.300。这一系列已停止更新。

F1.3fix 和 F1.3.2fix 目前需要自行构建和打包，见[安装说明](docs/INSTALL.zh.md)。

## 安装

F1.3.2fix 仍在测试，目前只建议做到第 2 步的临时引导。

1. 备份个人数据，把当前系统版本的原厂 `boot` 镜像存到电脑，并阅读[恢复说明](docs/RECOVERY.zh.md)。
2. 先用 `fastboot boot` 临时引导镜像，检查 Root、Wi-Fi、蓝牙和相机。镜像必须与当前系统版本对应，手机不会替你检查。
3. 用 Kernel Flasher 刷入 AnyKernel3 安装包，不需要解压。
4. 看到“写入完成，回读一致”后，把 `Download` 里的 `boot` 备份复制到电脑，再重启。

安装包会检查机型、系统版本和解锁状态，不符合就不写入。打包时可选支持两个旧系统版本，安装时需用音量键确认两次。打包方法和各版本的区别见[安装说明](docs/INSTALL.zh.md)。

刷入自定义内核可能导致数据丢失，也可能影响保修。

## 构建

需要 Linux 或 WSL2、约 20 GB 可用空间，以及当前系统的原厂 `boot` 镜像。

```bash
python3 scripts/extract_cert.py /path/to/stock-boot.img
python3 scripts/sync.py ~/lonicera
python3 scripts/apply.py ~/lonicera
bash scripts/build.sh ~/lonicera
```

在 16 线程的电脑上约需 8 分钟，详见[构建说明](docs/BUILD.zh.md)。

## 目录

| 路径 | 内容 |
|---|---|
| `manifest/` | 上游工程与构建目标 |
| `patches/` | 内核和构建系统补丁 |
| `scripts/` | 获取源码、打补丁、构建、对比、打包 |
| `installer/` | AnyKernel3 安装脚本和测试 |
| `baseline/` | 各版本的参考校验值 |
| `docs/` | 文档（中文和英文） |
| `assets/` | 项目横幅 |

## 文档

[架构](docs/ARCHITECTURE.zh.md) · [构建](docs/BUILD.zh.md) · [安装](docs/INSTALL.zh.md) · [兼容性](docs/COMPATIBILITY.zh.md) · [测试](docs/TESTING.zh.md) · [恢复](docs/RECOVERY.zh.md) · [上游来源](docs/UPSTREAM.zh.md) · [已知问题](docs/KNOWN_ISSUES.zh.md) · [许可](docs/LICENSING.zh.md) · [发布清单](docs/RELEASE_CHECKLIST.zh.md) · [更新日志](CHANGELOG.zh.md)

## 关于项目

Lonicera 是个人研究项目，在作者自己的一加 13T 上开发和测试。更新时间不固定，支持范围限于这款设备。

为 Lonicera 编写的内核代码、脚本和文档采用 GPL-2.0-only，第三方组件保留各自的许可证，见[许可说明](docs/LICENSING.zh.md)。

感谢 Android 通用内核、KernelSU、FinaSU、SUSFS、一加和 WildKernels 的开发者，本项目建立在他们的工作之上。

项目横幅由 GPT Image 2.6 Flare 生成，为非官方同人作品，与《明日方舟》及鹰角网络官方无关。
