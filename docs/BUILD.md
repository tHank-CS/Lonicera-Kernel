# Build

[中文](BUILD.zh.md)

## Requirements

- Linux x86-64 or WSL2, with the workspace on a native Linux filesystem such as ext4.
- About 20 GB of free space.
- Git and Python 3. The compiler and build tools are fetched with the source.
- The stock `boot` image of `PKX110_17.0.2.300(CN01)`.

The reference environment is Ubuntu 26.04 in WSL2 with 16 threads, 16 GB of memory, Git 2.53, Python 3.14 and GCC 15.2.

## Steps

```bash
python3 scripts/extract_cert.py /path/to/stock-boot.img
python3 scripts/sync.py ~/lonicera
python3 scripts/apply.py ~/lonicera
bash scripts/build.sh ~/lonicera          # optional second argument: number of compile jobs
python3 scripts/compare.py BUILD_DIR      # the path printed by build.sh
```

1. `extract_cert.py` reads the public certificate of the stock GKI modules from your `boot` image and saves it in `local/`. The kernel needs it to accept those modules.
2. `sync.py` fetches the pinned projects. To work offline, add `--mirror DIR` with the path of an existing `repo` checkout.
3. `apply.py` applies the patches as commits and checks the result.
4. `build.sh` builds the kernel and modules. Logs are saved in `out/lonicera-logs/`.
5. `compare.py` compares the build with the [F1.3.2fix reference hashes](../baseline/F1.3.2fix.json). For another version in `baseline/`, add `--version`.

## Create a boot image

```bash
python3 scripts/pack_boot.py stock-boot.img Image new-boot.img
```

This places the kernel in a copy of the stock `boot` image. The result is only for the system version of that stock image. Besides 17.0.2.300, the script accepts 17.0.1.201 and 17.0.0.104. To make an AnyKernel3 ZIP instead, see [Install](INSTALL.md).

## Reproducibility

A clean rebuild of F1.3 gives the same source trees, `.config`, `Module.symvers`, `System.map` and symbol lists as the original. The 96 GKI modules match apart from their signatures.

`Image` differs in about 1,100 of 37,333,504 bytes. Every build generates a new module signing key, so the embedded certificate and the Build ID change each time.

For F1.3.2fix, applying the 16 kernel patches and two build patches to the pinned upstream revisions reproduced both source trees. All eight hashes and the Build ID matched the archived build. Repacking its original `Image` reproduced the 17.0.2.300 boot image read back from the phone. A second full compile of F1.3.2fix is still pending.

## Development

Commit changes in the workspace, then run `python3 scripts/export.py WORKSPACE` to update `patches/` and `manifest/patched.json`.
