# 构建与打包

[English](BUILD.md)

## 准备

- Linux x86-64 或 WSL2，工作区放在 ext4 等 Linux 原生文件系统，约需 20 GB 可用空间。
- Git 和 Python 3。编译器和构建工具会随源码一起获取。
- `PKX110_17.0.2.300(CN01)` 的原厂 `boot` 镜像。下面用 `local/stock/300.img` 表示该镜像。制作三系统安装包时，还需准备 17.0.1.201 的 `local/stock/201.img` 和 17.0.0.104 的 `local/stock/104.img`。哈希见[恢复指南](RECOVERY.zh.md)。

参考环境为 WSL2 中的 Ubuntu 26.04，16 线程、16 GB 内存，Git 2.53、Python 3.14、GCC 15.2。该环境下编译约需 8 分钟。请从仓库根目录执行以下命令。原厂镜像和打包工具放在 Git 忽略的 `local/` 下。`~/lonicera` 是单独的构建工作区，首次同步时应为空或尚未创建。

## 构建与核对

```bash
python3 scripts/extract_cert.py local/stock/300.img
python3 scripts/sync.py ~/lonicera
python3 scripts/apply.py ~/lonicera
bash scripts/build.sh ~/lonicera
```

1. `extract_cert.py` 将原厂 GKI 模块的公开证书提取到 `local/`，供内核验证这些模块。
2. `sync.py` 获取固定版本的工程。离线时用 `--mirror DIR` 指定已有的 `repo` 检出目录。
3. `apply.py` 把补丁应用为提交，并核对源码树。
4. `build.sh` 构建内核和模块，可通过第二个参数指定并行编译任务数。日志位于工作区的 `out/lonicera-logs/`。

构建成功后，在同一终端核对和打包。`BUILD_DIR` 应与 `build.sh` 输出的最后一行一致。

```bash
BUILD_DIR=$(readlink -f ~/lonicera/bazel-bin/common/kernel_aarch64)
python3 scripts/compare.py "$BUILD_DIR"
```

默认对比 [F1.3fix 的参考校验值](../baseline/F1.3fix.json)。要对比 F1.3，可加 `--version F1.3`。脚本会列出 GNU Build ID 和 8 项文件校验结果。仅 `Image` 或 Build ID 不同时，脚本仍会正常退出，请核对差异后再打包。

## 制作 boot 镜像

```bash
python3 scripts/pack_boot.py local/stock/300.img "$BUILD_DIR/Image" lonicera-300.img
```

脚本把内核放入原厂镜像副本。成品只适用于原厂镜像对应的系统版本。制作[旧系统](INSTALL.zh.md#旧版本系统)的镜像时，换用相应的原厂镜像和输出文件名。原厂 AVB 元数据与换过内核的内容不再匹配，启动需要已解锁的 Bootloader。

## 制作 AnyKernel3 安装包

准备 [KernelSU](https://github.com/tiann/KernelSU) 提交 `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15` 中的 `userspace/ksud/bin/aarch64/busybox`，将其存为 `local/busybox`。脚本会核对它的哈希和 AnyKernel3 的提交号。

```bash
git clone https://github.com/osm0sis/AnyKernel3 local/AnyKernel3
git -C local/AnyKernel3 checkout 41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1
python3 scripts/pack_ak3.py --ak3 local/AnyKernel3 --busybox local/busybox \
    --stock local/stock/300.img --stock local/stock/201.img --stock local/stock/104.img \
    "$BUILD_DIR/Image" lonicera.zip
```

`--stock` 传入未修改的原厂镜像，脚本按哈希识别版本。必须提供 17.0.2.300，可按需省略两个旧版本。安装包只接受实际提供的版本。两种打包脚本均拒绝覆盖已有文件。用同一份 `Image` 打包时，请核对 ZIP 打包脚本打印的对应系统 `boot` 摘要是否与上一步一致。使用前请读[安装与兼容性](INSTALL.zh.md)。

## 模拟安装测试

在仓库根目录运行。只检查安装器逻辑时，用 Python 3 和 Bash 即可。Windows 使用 Git for Windows，并将命令中的 `python3` 改为 `python`。下面的命令用 1 MiB 普通文件测试 A/B 两槽，不需要手机、原厂镜像或 root。

```bash
python3 installer/test_safety.py
```

完整 ZIP 测试需在 Linux 或 WSL2 下以普通用户运行，系统须允许该用户创建用户、挂载、PID 和网络命名空间。准备本分支打出的三系统 ZIP、`local/stock/{104,201,300}.img` 三个同版原厂镜像，以及 [FinaSU v2.1.1 的 x86-64 BusyBox](https://github.com/LyraVoid/FinaSU/blob/19ab34b16668c09dc62a544b1d6f500712c61807/userspace/ksud/bin/x86_64/busybox)，保存为 `local/busybox-x64`。测试程序会核对哈希，拒绝旧安装脚本和非预期输入。

```bash
bash installer/test_zip.sh --list
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock 'again-201' 4 b
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock '.*'
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock --release
```

筛选按 Bash 扩展正则匹配整个用例名。空表达式、语法错误或没有匹配项都会失败。可指定等待秒数（1–30，默认 4）和槽位（`a`、`b` 或默认的 `both`）。重装用例可以单独运行。

发布检查只认 `--release` 全程退出 0。先执行 100 项普通文件测试，再执行 24 项 ZIP 场景各两槽，另在两槽分别按 30 秒实测确认超时。检查两组统计均无失败或跳过，并记录 ZIP 摘要。测试副本用主机 BusyBox 替换 ARM 程序，在独立的内存文件系统里运行 AK3 入口。模拟分区只用普通文件。通过表示安装器行为符合预期，内核版本、手机按键、真实写保护和断电恢复仍须单独核验。

## 可复现性

从头重新构建 F1.3，得到的源码树、`.config`、`Module.symvers`、`System.map` 和符号列表都与原版相同。96 个 GKI 模块除签名外一致。

`Image` 的 37,333,504 字节中约有 1,100 字节不同。每次构建都会生成新的模块签名密钥，所以内嵌证书和 Build ID 每次都会变化。

上述重建结果仅适用于 F1.3。F1.3fix 尚未做过第二次完整构建。

修改源码后，在构建工作区提交改动，再从项目仓库运行 `python3 scripts/export.py WORKSPACE`，更新 `patches/` 和 `manifest/patched.json`。详见[贡献与维护](../CONTRIBUTING.zh.md)。
