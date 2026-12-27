# 构建与打包

[English](BUILD.md)

## 准备

- Linux x86-64 或 WSL2，工作区放在 ext4 等 Linux 原生文件系统，约需 20 GB 可用空间。
- Git 和 Python 3。编译器和构建工具会随源码一起获取。
- `PKX110_17.0.2.300(CN01)` 的原厂 `boot` 镜像。下面用 `local/stock/300.img` 表示该镜像。制作三系统安装包时，还需准备 17.0.1.201 的 `local/stock/201.img` 和 17.0.0.104 的 `local/stock/104.img`。哈希见[恢复指南](RECOVERY.zh.md)。

参考环境为 WSL2 中的 Ubuntu 26.04，16 线程、16 GB 内存，Git 2.53、Python 3.14、GCC 15.2。该环境下编译约需 8 分钟。请从仓库根目录执行以下命令。原厂镜像和打包工具放在 Git 忽略的 `local/` 下。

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
4. `build.sh` 的第二个参数是可选的正整数并行度。调用工具链之前和构建完成后，它会核对 33 个 Git 工程、4 个链接、目标、版本定义和 .300 公开证书。工作树和暂存区应干净，包含忽略文件在内，只允许 `apply.py` 放入的证书。修改源码后先提交到构建工作区并重新导出补丁。

每轮日志在工作区的 `out/lonicera-logs/` 下单独保存。`inputs.json` 记录构建前的输入，`bazel-exit-code` 是编译结果，`exit-code` 是整个脚本的结果。后置核对通过才会生成 `build.json`，其中含输入、10 项文件摘要、主 Build ID 和偏移。请保存这份记录和对应的构建文件。

## 开发重编和正式成品

构建成功后，`BUILD_DIR` 应与脚本最后一行一致。比较器也接受把 10 个文件放在同一目录的归档。

```bash
BUILD_DIR=$(readlink -f ~/lonicera/bazel-bin/common/kernel_aarch64)
python3 scripts/compare.py "$BUILD_DIR"
```

**开发比较**默认从补丁里的 `KSU_VERSION_FULL` 取版本。当前为 [F1.3.2fix](../baseline/F1.3.2fix.json)。脚本用 `System.map` 和 `vmlinux` 的 `.notes` 定位主 Build ID。只在比较 `Image` 时忽略该 ID 和自动生成的模块签名证书。原厂证书、其余内核字节、符号表、配置和接口文件仍须匹配。重编的 `vmlinux` 完整摘要允许变化。返回 0 只说明上述检查通过。

用 `--reference DIR` 指向含原始 `Image`、`vmlinux` 和 `System.map` 的目录，可按符号列出差异。历史版本可用 `--version F1.3` 等选项比较，旧基线没有归一化摘要，比较不同的 `Image` 时需同时指定原件目录。

**正式成品**使用已核准的原始构建目录。当前的[成品清单](../manifest/release.json)把上游清单、补丁清单、构建目标和有序补丁与基线文件的 SHA-256 绑定。以下示例假设已把原件放在 `local/reference/F1.3.2fix/`。严格模式仅接受当前源码版本，要求 10 项 SHA-256、主 Build ID、版本和证书全部匹配。失败会说明原因并返回非零，停止打包。

```bash
RELEASE_DIR=local/reference/F1.3.2fix
python3 scripts/compare.py --strict "$RELEASE_DIR"
```

两个打包器默认独立复核实际读取的 `Image`、版本、主 Build ID 和唯一的 .300 原厂证书。它们检查目标固件的 boot 摘要，拒绝覆盖已有输出并回读核对。仅有 `Image` 时也能重打已登记的成品，完整构建的严格验收仍需上面的命令。

**本地试包**使用 `build.sh` 打印的本次 `build.json` 路径。给打包命令加 `--development "$RECORD"`，改用 `"$BUILD_DIR/Image"`，输出名须以 `.dev.img` 或 `.dev.zip` 结尾。脚本检查记录与当前输入和内核相符，ZIP 标题带 `DEV`。新版本尚未登记基线时也能试包。构建记录是本地证据，不提供签名认证。

```bash
# RECORD 为本次构建打印的 build.json 路径
python3 scripts/pack_boot.py --development "$RECORD" local/stock/300.img "$BUILD_DIR/Image" lonicera.dev.img
```

## 制作 boot 镜像

```bash
python3 scripts/pack_boot.py local/stock/300.img "$RELEASE_DIR/Image" lonicera-300.img
```

脚本把内核放入原厂镜像副本。成品只适用于原厂镜像对应的系统版本。制作[旧系统](INSTALL.zh.md#旧版本系统)的镜像时，换用相应的原厂镜像和输出文件名。

## 制作 AnyKernel3 安装包

准备 [KernelSU](https://github.com/tiann/KernelSU) 提交 `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15` 中的 `userspace/ksud/bin/aarch64/busybox`，将其存为 `local/busybox`。脚本核对 BusyBox、AnyKernel3 提交、工作树、暂存区和四个入包文件的摘要。正式包还会核对 r1 模板。安装器和 NOTICE 的标题由内核、FinaSU 和 SUSFS 的版本定义生成。

```bash
git clone https://github.com/osm0sis/AnyKernel3 local/AnyKernel3
git -C local/AnyKernel3 checkout 41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1
python3 scripts/pack_ak3.py --ak3 local/AnyKernel3 --busybox local/busybox \
    --stock local/stock/300.img --stock local/stock/201.img --stock local/stock/104.img \
    "$RELEASE_DIR/Image" lonicera.zip
```

`--stock` 传入未修改的原厂镜像，脚本按哈希识别版本。必须提供 17.0.2.300，可按需省略两个旧版本。安装包只接受实际提供的版本。使用前请读[安装与兼容性](INSTALL.zh.md)。

## 身份回归

准备两套真实构建，第二套应是同一内核系列的其他版本。测试只改临时副本，覆盖跨版、错证书、模拟换签、错误标识、符号表和失败无输出。

```bash
python3 scripts/test_identity.py "$RELEASE_DIR" local/reference/F1.3.2 local/stock/300.img
```

## 模拟安装测试

在仓库根目录运行。只检查安装器逻辑时，用 Python 3 和 Bash 即可。Windows 使用 Git for Windows，并将命令中的 `python3` 改为 `python`。下面的命令用 1 MiB 普通文件测试 A/B 两槽，不需要手机、原厂镜像或 root。

```bash
python3 installer/test_safety.py
```

完整 ZIP 测试需要允许普通用户创建用户、挂载、PID 和网络命名空间的 Linux 或 WSL2。准备本分支打出的三系统 ZIP、`local/stock/{104,201,300}.img` 三个同版原厂镜像，以及 [FinaSU v2.1.1 的 x86-64 BusyBox](https://github.com/LyraVoid/FinaSU/blob/19ab34b16668c09dc62a544b1d6f500712c61807/userspace/ksud/bin/x86_64/busybox)，保存为 `local/busybox-x64`。测试程序会核对哈希，拒绝旧安装脚本和非预期输入。

```bash
bash installer/test_zip.sh --list
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock 'again-201' 4 b
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock '.*'
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock --release
```

筛选按 Bash 扩展正则匹配整个用例名。空表达式、语法错误或没有匹配项都会失败。可指定等待秒数（1–30，默认 4）和槽位（`a`、`b` 或默认的 `both`）。重装用例可以单独运行。

安装器验收要求 `--release` 全程退出 0。先执行 100 项普通文件测试，再执行 24 项 ZIP 场景各两槽，另在两槽分别按 30 秒实测确认超时。检查两组统计均无失败或跳过，并记录 ZIP 摘要。测试副本用主机 BusyBox 替换 ARM 程序，在独立的内存文件系统里运行 AK3 入口。模拟分区只用普通文件。通过表示安装器行为符合预期，内核版本、手机按键、真实写保护和断电恢复仍须单独核验。

## 可复现性

从头重新构建 F1.3，得到的源码树、`.config`、`Module.symvers`、`System.map` 和符号列表都与原版相同。96 个 GKI 模块除签名外一致。

`Image` 的 37,333,504 字节中约有 1,100 字节不同。每次构建都会生成新的模块签名密钥，所以内嵌证书和 Build ID 每次都会变化。

F1.3.2fix 从固定上游依次应用了 16 个内核补丁和 2 个构建补丁，两棵源码树均与原始构建清单一致。2026-12-26 的独立重编记录显示，`Image` 有 1,117 字节不同，全部位于主 Build ID 和新签名证书。用原始 `Image` 重新打包，17.0.2.300 的 boot 与当时的实机回读一致。

修改源码后如何导出补丁和更新清单，见[贡献与维护](../CONTRIBUTING.zh.md)。
