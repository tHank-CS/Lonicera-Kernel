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

<p align="center"><a href="README.md">中文</a></p>

Lonicera is a custom kernel for the **OnePlus 13T (PKX110, Snapdragon 8 Elite)**. It builds on Google's `android15-6.6` kernel and keeps the stock ColorOS drivers and OnePlus HMBIRD game scheduler.

**[Installation and compatibility](docs/INSTALL.md) · [Recovery if the phone won't boot](docs/RECOVERY.md) · [Changelog](CHANGELOG.md)**

## Features

- Built-in FinaSU v2.1.1 and SUSFS v2.4.0, with the original Wi-Fi, camera and modem modules.
- ColorOS activates HMBIRD for supported games alongside the stock ES4G and SCX modules.
- F1.3fix corrects false matches for ordinary SELinux types when SELinux Hide is enabled. All other kernel features carry over from F1.3.

## Versions and branches

| Branch | Purpose | Version |
|---|---|---|
| 🟢 `main` | Stable builds for daily use | F1.3fix “Solstice” |
| 🟡 [`dev`](https://github.com/tHank-CS/Lonicera-Kernel/tree/dev) | Conservative changes that preserve stock compatibility | F1.3.2fix, in testing |
| 🔴 [`exp`](https://github.com/tHank-CS/Lonicera-Kernel/tree/exp) | Experiments that may fail to boot | Starts from F1.3.2fix |

[F1.3fix](baseline/F1.3fix.json) was built on 2026-12-24 with kernel release `6.6.118-android15-8-vulpisfoglia-4k`. See [Testing](docs/TESTING.md) for stable branch results.

## Downloads and use

F1.3fix requires an unlocked bootloader and was tested on slot A with `PKX110_17.0.2.300(CN01)`. Support for 17.0.1.201 and 17.0.0.104 is experimental and has only been checked offline.

Before installing, back up your data, save the matching stock `boot` image on a computer and read the [recovery guide](docs/RECOVERY.md). Check the phone with a [temporary boot](docs/INSTALL.md#temporary-boot) first. The device tests used the previous installer. The r1 ZIP still needs its own device test.

[Build and package](docs/BUILD.md) F1.3fix from source. [F1.3-Lite](https://github.com/tHank-CS/Lonicera-Kernel/releases/tag/F1.3-Lite) is a discontinued pre-release for 17.0.2.300 only. It comes in FinaSU and KernelSU variants, both without SUSFS.

## Documentation

| Using Lonicera | Development | Project |
|---|---|---|
| [Installation and compatibility](docs/INSTALL.md) | [Build and packaging](docs/BUILD.md) | [Changelog](CHANGELOG.md) |
| [Recovery](docs/RECOVERY.md) | [Architecture and upstream sources](docs/ARCHITECTURE.md) | [Security](SECURITY.md) |
| [Testing](docs/TESTING.md) | [Branches and merging](docs/BRANCHES.md) · [Roadmap](docs/ROADMAP.md) | [Licensing](docs/LICENSING.md) |
| [Known issues](docs/INSTALL.md#known-issues) | [Contributing and maintenance](CONTRIBUTING.md) | [Release checklist](CONTRIBUTING.md#release-checklist) |

## Credits and licensing

Lonicera is a personal research project, developed and tested on the author's own OnePlus 13T. Updates come as time allows, and support is limited to that device.

Kernel code, scripts and documentation written for Lonicera are licensed under GPL-2.0-only. Third-party components keep their own licenses, listed in [Licensing](docs/LICENSING.md).

Thanks to the Android Common Kernel, KernelSU, FinaSU, SUSFS, OnePlus and WildKernels developers whose work this project builds on.

The project banner was generated with GPT Image 2.6 Flare. It is unofficial fan art and is not affiliated with Arknights or Hypergryph.
