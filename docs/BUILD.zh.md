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
4. `build.sh` 构建内核和模块，可通过第二个参数指定并行编译任务数。日志位于工作区的 `out/lonicera-logs/`。

构建成功后，在同一终端核对和打包。`BUILD_DIR` 应与 `build.sh` 输出的最后一行一致。

```bash
BUILD_DIR=$(readlink -f ~/lonicera/bazel-bin/common/kernel_aarch64)
python3 scripts/compare.py "$BUILD_DIR"
```

默认对比 [F1.3.2fix 的参考校验值](../baseline/F1.3.2fix.json)。其他版本用 `--version` 指定 `baseline/` 中的版本。脚本允许 `Image` 不同，请同时查看 Build ID 和各项差异。

## 制作 boot 镜像

```bash
python3 scripts/pack_boot.py local/stock/300.img "$BUILD_DIR/Image" lonicera-300.img
```

脚本把内核放入原厂镜像副本。成品只适用于原厂镜像对应的系统版本。制作[旧系统](INSTALL.zh.md#旧版本系统)的镜像时，换用相应的原厂镜像和输出文件名。

## 制作 AnyKernel3 安装包

准备 [KernelSU](https://github.com/tiann/KernelSU) 提交 `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15` 中的 `userspace/ksud/bin/aarch64/busybox`，将其存为 `local/busybox`。脚本会核对它的哈希和 AnyKernel3 的提交号。

```bash
git clone https://github.com/osm0sis/AnyKernel3 local/AnyKernel3
git -C local/AnyKernel3 checkout 41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1
python3 scripts/pack_ak3.py --ak3 local/AnyKernel3 --busybox local/busybox \
    --stock local/stock/300.img --stock local/stock/201.img --stock local/stock/104.img \
    "$BUILD_DIR/Image" lonicera.zip
```

`--stock` 传入未修改的原厂镜像，脚本按哈希识别版本。必须提供 17.0.2.300，可按需省略两个旧版本。安装包只接受实际提供的版本。使用前请读[安装与兼容性](INSTALL.zh.md)。

## 模拟安装测试

在支持 `unshare -Urmpf` 的 Linux 或 WSL2 中，准备上面的三系统安装包和可在隔离环境中运行的静态 x86-64 BusyBox（`local/busybox-x64`）。脚本使用普通文件模拟分区，测试副本使用这个主机版 BusyBox，无需连接手机。

```bash
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock '.*'
bash installer/test_zip.sh lonicera.zip local/busybox-x64 local/stock timeout-first 30
```

第一条运行全部 19 个用例，涵盖安装、取消、超时、按键长按、系统不符、文件损坏和写入出错，默认将等待时间缩短到 4 秒。第二条按实际的 30 秒复测首次确认超时。

## 可复现性

从头重新构建 F1.3，得到的源码树、`.config`、`Module.symvers`、`System.map` 和符号列表都与原版相同。96 个 GKI 模块除签名外一致。

`Image` 的 37,333,504 字节中约有 1,100 字节不同。每次构建都会生成新的模块签名密钥，所以内嵌证书和 Build ID 每次都会变化。

F1.3.2fix 的离线核对从固定上游依次应用了 16 个内核补丁和 2 个构建补丁，两棵源码树均与原始构建清单一致。原构建的 8 项校验值和 Build ID 全部匹配。使用原来的 `Image` 重新打包，17.0.2.300 的镜像与实机回读一致。尚未从头重新编译 F1.3.2fix。

修改源码后如何导出补丁和更新清单，见[贡献与维护](../CONTRIBUTING.zh.md)。
