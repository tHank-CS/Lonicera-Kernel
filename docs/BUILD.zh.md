# 构建

[English](BUILD.md)

## 准备

- Linux x86-64 或 WSL2，工作区需放在 ext4 等 Linux 原生文件系统上。
- 约 20 GB 可用空间。
- Git 和 Python 3。编译器和构建工具会随源码一起获取。
- `PKX110_17.0.2.300(CN01)` 的原厂 `boot` 镜像。

参考环境为 WSL2 中的 Ubuntu 26.04，16 线程、16 GB 内存，Git 2.53、Python 3.14、GCC 15.2。

## 步骤

```bash
python3 scripts/extract_cert.py /path/to/stock-boot.img
python3 scripts/sync.py ~/lonicera
python3 scripts/apply.py ~/lonicera
bash scripts/build.sh ~/lonicera          # 可选的第二个参数：并行编译任务数
python3 scripts/compare.py BUILD_DIR      # build.sh 输出的路径
```

1. `extract_cert.py` 从 `boot` 镜像中读取原厂 GKI 模块的公开证书，保存到 `local/`。内核需要它才能接受这些模块。
2. `sync.py` 获取固定版本的工程。需要离线工作时，用 `--mirror DIR` 指定已有的 `repo` 检出目录。
3. `apply.py` 把补丁应用为提交，并核对结果。
4. `build.sh` 构建内核和模块，日志保存在 `out/lonicera-logs/`。
5. `compare.py` 将构建结果与 [F1.3.2fix 的参考校验值](../baseline/F1.3.2fix.json)对比。要核对其他版本，用 `--version` 指定 `baseline/` 中的版本。

## 制作 boot 镜像

```bash
python3 scripts/pack_boot.py stock-boot.img Image new-boot.img
```

这会把内核放进原厂 `boot` 镜像的副本，得到的镜像只适用于该原厂镜像所属的系统版本。除 17.0.2.300 外，脚本也接受 17.0.1.201 和 17.0.0.104。如果要制作 AnyKernel3 安装包，见[安装说明](INSTALL.zh.md)。

## 可复现性

从头重新构建 F1.3，得到的源码树、`.config`、`Module.symvers`、`System.map` 和符号列表都与原版相同。96 个 GKI 模块除签名外一致。

`Image` 的 37,333,504 字节中约有 1,100 字节不同。每次构建都会生成新的模块签名密钥，所以内嵌证书和 Build ID 每次都会变化。

F1.3.2fix 的离线核对从固定上游依次应用了 16 个内核补丁和 2 个构建补丁，两棵源码树均与原始构建清单一致。原构建的 8 项校验值和 Build ID 全部匹配。使用原来的 `Image` 重新打包，17.0.2.300 的镜像与实机回读一致。尚未从头重新编译 F1.3.2fix。

## 开发

在工作区中提交改动，再运行 `python3 scripts/export.py WORKSPACE`，更新 `patches/` 和 `manifest/patched.json`。
