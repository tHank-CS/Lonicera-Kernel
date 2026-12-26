# Licensing

[中文](LICENSING.zh.md)

Lonicera combines the Linux kernel with several third-party components. Kernel code, scripts and documentation written for Lonicera are licensed under GPL-2.0-only, the same version as Linux. Third-party components keep their original licenses, copyright notices and SPDX lines.

`COPYING` and `LICENSES/` contain the license texts from the kernel source. `LICENSES/third-party/GPL-3.0` is the license file of SUSFS.

## Kernel patches

| Patches | Component | License |
|---|---|---|
| `common` 0001 | FinaSU `kernel/` | GPL-2.0-only |
| `common` 0001 | FinaSU `uapi/` | GPL-2.0-only WITH Linux-syscall-note |
| `common` 0001 | nolibc, included in FinaSU | LGPL-2.1 OR MIT |
| `common` 0002 | FinaSU integration | GPL-2.0-only |
| `common` 0003 | SUSFS | GPL-3.0, from the upstream license file. See [SUSFS](#susfs) |
| `common` 0004 | HMBIRD, Copyright (c) 2024 OPlus | GPL-2.0 or GPL-2.0-only, per file |
| `common` 0005–0008 | HMBIRD integration and additions | GPL-2.0-only |
| `common` 0009 | Module trust | GPL-2.0-only |
| `common` 0010–0011, 0015 | AutoFDO and power saving settings | GPL-2.0-only |
| `common` 0012 | AutoFDO profile from `kernel/common` | GPL-2.0, as in the source project |
| `common` 0013–0014 | Fixes backported from mainline Linux | Same as the files they change |
| `common` 0016 | SUSFS fix, backported from upstream | GPL-3.0, like patch 0003 |
| `build/kernel` 0001–0002 | Kleaf changes | Apache-2.0 |

### FinaSU

`hook/arm64/patch_memory.c` comes from KernelSU, where it is marked GPL-2.0-only. Its page table walk has a source comment that refers to [fuqiuluo/ovo](https://github.com/fuqiuluo/ovo), a GPL-3.0 project.

### SUSFS

Patch 0003 contains SUSFS v2.4.0 by [simonpunk](https://gitlab.com/simonpunk/susfs4ksu), taken unmodified from the commit listed in [Upstream sources](ARCHITECTURE.md#upstream-sources). It adds three files and changes 27 existing kernel files. The upstream repository is published under GPL-3.0, and its kernel files have no license notice of their own. Patch 0016 backports a later fix from the same repository.

This repository distributes SUSFS as source code only. A compiled kernel combines it with Linux, which is GPL-2.0-only and incompatible with GPL-3.0. Kernel binaries that include SUSFS therefore need permission from the SUSFS authors to use the kernel files under GPL-2.0. The question is open upstream in [issue 62](https://gitlab.com/simonpunk/susfs4ksu/-/work_items/62). The alternative is a build without patches 0003 and 0016 and with FinaSU switched back to its tracepoint hooks, because the Inline hooks depend on SUSFS. This project has not tested that combination.

### HMBIRD sources

Fourteen of the files in patch 0004 come from the [WildKernels patch collection](https://github.com/WildKernels/kernel_patches), which WildKernels [lists as GPL-2.0](https://github.com/WildKernels/GKI_KernelSU_SUSFS/blob/main/THIRD_PARTY_NOTICES.md). The fifteenth, `include/linux/sched/hmbird.h`, comes from OnePlus's kernel release. All files except `hmbird_proc_val.h` carry their own GPL-2.0 notice, and the original copyright lines are kept.

## Installer

| Component | License |
|---|---|
| `installer/anykernel.sh`, based on the AnyKernel3 template by osm0sis | AnyKernel3 license, changes GPL-2.0-only |
| AnyKernel3 scripts, added by `pack_ak3.py` | AnyKernel3 license, included in the ZIP |
| busybox 1.36.1, added by `pack_ak3.py` | GPL-2.0 |

## Build dependencies

`sync.py` fetches these from their original hosts.

| Projects | License |
|---|---|
| `kernel/common` | GPL-2.0 WITH Linux-syscall-note |
| `build/kernel`, most Bazel rules, `zopfli`, `absl-py` | Apache-2.0 |
| `libcap`, `libcap-ng`, `lz4`, `pigz`, `toybox`, `zlib`, `virtio-media` | BSD, GPL or zlib, listed in each project |
| `build/bazel_common_rules`, `tools/mkbootimg`, `kernel/configs`, `external/python`, `common-modules/virtual-device`, `common-modules/trusty` | See the notices in individual files |
| Prebuilt compilers, JDK, NDK and build tools | See the notices in each package |

Stock firmware and the stock module certificate come from the user's own phone or firmware package. The certificate is public data. `extract_cert.py` reads it from the stock `boot` image, and it can also be read from a compiled Lonicera `Image`.

## Scripts, documentation and artwork

`scripts/`, `manifest/`, `baseline/`, the README files and `docs/` are licensed under GPL-2.0-only. The full text is in `LICENSES/preferred/GPL-2.0`.

The Lonicera name and the artwork in `assets/` are separate from this license. The project banner was generated with GPT Image 2.6 Flare. It is unofficial fan art and is not affiliated with Arknights or Hypergryph.

## Development

The kernel changes, scripts and documents were made by the repository owner with AI coding tools. HMBIRD has two parts. The base scheduler in patch 0004 is imported and makes up about 77% of the lines in the final HMBIRD files. The rest was written for Lonicera: the integration with the GKI scheduler (0005), which follows the design of the same WildKernels patch, the balance callback diagnostics and fix (0006 and 0007), and the timeout, CPU swapping and uclamp logic (0008), which was reimplemented from analysis of the stock 17.0.2.300 kernel.

## Releasing binaries

A released kernel image comes with its complete source, `.config`, build scripts and license texts. The source can be recreated from the manifest and patches, and each release should also include a full source archive. The source of busybox must be offered as well when it is part of a ZIP.

A packed `boot` image and an AnyKernel3 ZIP also contain a small amount of data from the stock `boot` image: the header, the signature blocks, the AVB metadata and the public module certificates. These parts belong to the stock firmware and are not covered by the license of this project. Releasing `Image` on its own avoids them.
