# Upstream sources

[中文](UPSTREAM.zh.md)

`manifest/upstream.json` lists the exact commit and tree of all 33 projects.

| Component | Source | Commit |
|---|---|---|
| Kernel | [`kernel/common`](https://android.googlesource.com/kernel/common), `android15-6.6-2026-01` | `cfe96e1b603c6dbc4e916e54e30ef4b984326e0a` |
| Build system (Kleaf) | [`kernel/build`](https://android.googlesource.com/kernel/build) | `a4049bc9debc1f1aa10f5846911d2c8d655be8ee` |
| Compiler, clang r510928 | `platform/prebuilts/clang/host/linux-x86` | `62dc563017359bca29c4a08f5f27d8ecae763462` |
| Other 30 projects | Android CI build 16683816, `kernel_aarch64` | See the manifest |
| FinaSU v2.1.1 | [LyraVoid/FinaSU](https://github.com/LyraVoid/FinaSU) | `19ab34b16668c09dc62a544b1d6f500712c61807` |
| SUSFS v2.4.0 | [simonpunk/susfs4ksu](https://gitlab.com/simonpunk/susfs4ksu), `gki-android15-6.6` | `ec03d0c73b821afa1d5037d6d493216f59744fcb` |
| SUSFS, SELinux type table fix (patch 0011) | Same repository | `76117ca5eeb34b744c5c13be6cd5aa3ab8f60ab6` |
| HMBIRD, 14 files | [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches), `oneplus/hmbird/fengchi_OP13T_A16.patch` | `14baf6a7b405cb60405cbbed4dfa6909003cca33` |
| HMBIRD, `include/linux/sched/hmbird.h` | [OnePlusOSS/android_kernel_common_oneplus_sm8750](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8750) | `4d611c32bedc11cf3ae46aa5e815dfe35707b93f` |

`sync.py` fetches only the pinned commits. To get the full history of a project, run `git fetch --unshallow upstream` in it.

## Updating a component

1. Work on `dev` and update one component at a time.
2. Change its commit in the manifest, or replace its import patch with the new upstream version. Keep Lonicera changes in separate patches.
3. Rebase in the workspace, run `export.py`, build, and check the kernel against the stock modules.
4. Follow the [release checklist](RELEASE_CHECKLIST.md).
