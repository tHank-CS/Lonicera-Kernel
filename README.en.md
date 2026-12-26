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

<p align="center"><a href="README.md">中文</a></p>


Lonicera is a custom kernel for the OnePlus 13T (PKX110, Snapdragon 8 Elite). It is based on Google's Android Common Kernel, android15-6.6, and adds built-in root, SUSFS and OnePlus's HMBIRD game scheduler while keeping the stock ColorOS modules working.

| | |
|---|---|
| Version | F1.3.2fix, 2026-12-24, in testing. The stable version is F1.3fix "Solstice" on the 🟢 [`main` branch](https://github.com/tHank-CS/Lonicera-Kernel/tree/main) |
| Kernel | `6.6.118-android15-8-vulpisfoglia-4k` |
| Device | OnePlus 13T (PKX110), unlocked bootloader |
| System | ColorOS `PKX110_17.0.2.300(CN01)`. 17.0.1.201 and 17.0.0.104 have only been checked offline. See [Compatibility](docs/COMPATIBILITY.md) |

Conservative changes go to 🟡 `dev` and experiments that may affect compatibility go to 🔴 `exp`. F1.3.2fix is their first shared baseline. See [Testing](docs/TESTING.md) and [Branches and roadmap](docs/BRANCHES.md).

## Features

- **FinaSU v2.1.1** built into the kernel for root access.
- **SUSFS v2.4.0** for hiding root-related files and mounts.
- **HMBIRD game scheduling**, switched on by ColorOS when a supported game starts, together with the stock ES4G and SCX modules.
- **AutoFDO build optimization** with the profile Google collected for android15-6.6.
- **Power saving settings.** Lazy RCU and power-efficient workqueues are on by default. The effect has not been measured yet.
- **Stock module support.** Only the kernel is replaced. Wi-Fi, camera, modem and other drivers are the original ones.
- **Reproducible sources.** All 33 upstream projects are pinned by commit, and every change is a separate patch.

## Download

[F1.3-Lite](https://github.com/tHank-CS/Lonicera-Kernel/releases/tag/F1.3-Lite) is a pre-release in a FinaSU and a KernelSU variant, both without SUSFS. It is only for 17.0.2.300 and is no longer updated.

Build and package F1.3fix and F1.3.2fix from source. See [Install](docs/INSTALL.md).

## Install

F1.3.2fix is still in testing. For now, stop after the temporary boot in step 2.

1. Back up your data, save the stock `boot` image of your system version on a computer, and read [Recovery](docs/RECOVERY.md).
2. Start the image once with `fastboot boot` and check root, Wi-Fi, Bluetooth and the camera. The image has to be the one for your system version, because the phone does not check this.
3. Install the AnyKernel3 ZIP with Kernel Flasher, without unpacking it.
4. When the installer reports a matching read-back (“写入完成，回读一致”), copy the `boot` backup from `Download` to a computer, then restart.

The installer checks the model, system version and unlock state, and writes nothing if they do not match. Packages can optionally include the two older systems. Installing on either one requires two confirmations with the volume keys. See [Install](docs/INSTALL.md) for packaging and the differences between versions.

Installing a custom kernel can cause data loss and may affect your warranty.

## Build

You need Linux or WSL2, about 20 GB of free space, and the stock `boot` image of your system.

```bash
python3 scripts/extract_cert.py /path/to/stock-boot.img
python3 scripts/sync.py ~/lonicera
python3 scripts/apply.py ~/lonicera
bash scripts/build.sh ~/lonicera
```

The build takes about 8 minutes on a 16-thread PC. See [Build](docs/BUILD.md) for details.

## Repository

| Path | Contents |
|---|---|
| `manifest/` | Upstream projects and build targets |
| `patches/` | Kernel and build system patches |
| `scripts/` | Fetch, patch, build, compare and package |
| `installer/` | AnyKernel3 install script and its test |
| `baseline/` | Reference hashes for each version |
| `docs/` | Documentation |
| `assets/` | Project banner |

## Documentation

[Architecture](docs/ARCHITECTURE.md) · [Build](docs/BUILD.md) · [Install](docs/INSTALL.md) · [Compatibility](docs/COMPATIBILITY.md) · [Testing](docs/TESTING.md) · [Recovery](docs/RECOVERY.md) · [Upstream sources](docs/UPSTREAM.md) · [Known issues](docs/KNOWN_ISSUES.md) · [Licensing](docs/LICENSING.md) · [Release checklist](docs/RELEASE_CHECKLIST.md) · [Changelog](CHANGELOG.md)

## About the project

Lonicera is a personal research project, developed and tested on the author's own OnePlus 13T. Updates come as time allows, and support is limited to that device.

Kernel code, scripts and documentation written for Lonicera are licensed under GPL-2.0-only. Third-party components keep their own licenses, listed in [Licensing](docs/LICENSING.md).

Thanks to the Android Common Kernel, KernelSU, FinaSU, SUSFS, OnePlus and WildKernels developers whose work this project builds on.

The project banner was generated with GPT Image 2.6 Flare. It is unofficial fan art and is not affiliated with Arknights or Hypergryph.
