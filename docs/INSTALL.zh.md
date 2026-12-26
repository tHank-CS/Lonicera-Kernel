# 安装

[English](INSTALL.md)

安装 Lonicera 有两种方式，都需要已解锁的 BL，并在电脑上保存当前系统版本的原厂 `boot` 镜像。请先阅读[恢复说明](RECOVERY.zh.md)。

| | `boot` 镜像 | AnyKernel3 安装包 |
|---|---|---|
| 制作脚本 | `scripts/pack_boot.py` | `scripts/pack_ak3.py` |
| 适用系统 | 每个版本一个镜像：17.0.2.300，以及实验性的 17.0.1.201 和 17.0.0.104 | 一个安装包支持同样的三个版本 |
| 版本检查 | 没有，需要自己选对文件 | 自动检查 |
| 需要 | 装有 fastboot 的电脑 | 已有 Root 的手机 |
| 用途 | 用 `fastboot boot` 临时引导 | 在正常开机的系统里安装 |

建议两种都用，顺序如下：先用 `fastboot boot` 启动与当前系统版本对应的镜像，检查 Root、Wi-Fi、蓝牙和相机，正常后再刷入安装包。临时引导不会改动已安装的 `boot`，重启就会回到原来的内核。两个旧版本还没有在手机上启动过，更应该先做这一步。

## 打包

`boot` 镜像只适用于原厂镜像所属的系统版本：

```bash
python3 scripts/pack_boot.py boot-17.0.1.201.img Image 17.0.1.201-lonicera-boot.img
```

一个安装包可以支持多个系统版本：

```bash
git clone https://github.com/osm0sis/AnyKernel3
git -C AnyKernel3 checkout 41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1
python3 scripts/pack_ak3.py --ak3 AnyKernel3 --busybox busybox \
    --stock local/stock/300.img --stock local/stock/201.img --stock local/stock/104.img \
    Image lonicera.zip
```

- `busybox` 取自 [KernelSU](https://github.com/tiann/KernelSU) 提交 `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15` 中的 `userspace/ksud/bin/aarch64/busybox`，脚本会核对它的哈希。
- `--stock` 传入未修改的原厂镜像，脚本按哈希识别版本。17.0.2.300 的镜像必须提供。安装包只支持提供了镜像的系统。

## 安装脚本做了什么

1. 检查机型、系统版本、vendor 指纹、解锁状态和分区大小。
2. 系统不是 17.0.2.300 时显示警告，并要求确认两次。音量上键继续，音量下键取消，30 秒内没有选择也会取消。
3. 生成镜像，并与预期哈希核对。
4. 把当前 `boot` 备份到 `Download` 并核验。
5. 写入后回读校验。重启前把已核验的备份复制到电脑。

安装器 r1 只允许写入当前槽位的 `boot`。新备份不会覆盖同名文件。只有长度和 SHA-256 均相符的普通文件才能复用。写入前会重查槽位、容量、原内容和备份。若写入或回读失败，脚本会再次核验目标和备份，通过后才尝试恢复。恢复后还须完整回读。

**如果提示无法确认已恢复，请保持供电，不要重启或重复刷写。** 先独立核对当前槽位、分区内容及可信的同版恢复镜像。不能仅凭备份文件名判断可用。

## 旧版本系统

每个 ColorOS 版本的原厂系统模块都有各自的证书。证书不对应时，内核会拒绝加载 Wi-Fi 和蓝牙所依赖的模块。这些证书大小相同，所以可以把内核里的证书换成对应的那张。安装脚本在手机上更换，`pack_boot.py` 在电脑上更换。内核的其余部分不变，两种方式得到的镜像相同。

原厂 `boot` 镜像还带有安全补丁日期。两种方式都会保留对应系统的日期，因为日期变新后再换回原厂内核，数据分区可能无法读取。

新的系统版本要先核对过原厂固件包才会加入，见[兼容性](COMPATIBILITY.zh.md)。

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

发布检查只认 `--release` 全程退出 0。先执行 100 项普通文件测试，再执行 24 项 ZIP 场景各两槽，另在两槽分别按 30 秒实测确认超时。检查两组统计均无失败或跳过，并记录 ZIP 摘要。测试副本用主机 BusyBox 替换 ARM 程序，在独立的内存文件系统里运行 AK3 入口。模拟分区只用普通文件。通过表示安装器行为符合预期，内核版本、手机按键、真实写保护和断电恢复仍须单独核验。
