# 安装

[English](INSTALL.md)

安装 Lonicera 有两种方式，都需要已解锁的 BL，并在电脑上保存当前系统版本的原厂 `boot` 镜像。请先阅读[恢复说明](RECOVERY.zh.md)。

> F1.3.2fix 仍在测试，目前只建议在 17.0.2.300 上临时引导。需要长期使用时，请选择 `main` 分支的 F1.3fix。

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
    --stock boot-17.0.2.300.img --stock boot-17.0.1.201.img Image lonicera.zip
```

- `busybox` 取自 [KernelSU](https://github.com/tiann/KernelSU) 提交 `aa2bf79f14b2ccb416f6e9cf5cc7ff3d76210e15` 中的 `userspace/ksud/bin/aarch64/busybox`，脚本会核对它的哈希。
- `--stock` 传入未修改的原厂镜像，脚本按哈希识别版本。17.0.2.300 的镜像必须提供。安装包只支持提供了镜像的系统。

## 安装脚本做了什么

1. 检查机型、系统版本、vendor 指纹、解锁状态和分区大小。
2. 系统不是 17.0.2.300 时显示警告，并要求确认两次。音量上键继续，音量下键取消，30 秒内没有选择也会取消。
3. 生成镜像，并与预期哈希核对。
4. 把当前 `boot` 备份到 `Download`，并核对备份。
5. 写入当前槽位的 `boot` 并回读校验。如果失败，就把备份写回去。

所有检查和备份都成功之前，不会改动 `boot` 分区。如果提示写入失败且未能恢复，不要重启手机，先把备份写回 `boot`。

## 旧版本系统

每个 ColorOS 版本的原厂系统模块都有各自的证书。证书不对应时，内核会拒绝加载 Wi-Fi 和蓝牙所依赖的模块。这些证书大小相同，所以可以把内核里的证书换成对应的那张。安装脚本在手机上更换，`pack_boot.py` 在电脑上更换。内核的其余部分不变，两种方式得到的镜像相同。

原厂 `boot` 镜像还带有安全补丁日期。两种方式都会保留对应系统的日期，因为日期变新后再换回原厂内核，数据分区可能无法读取。

新的系统版本要先核对过原厂固件包才会加入，见[兼容性](COMPATIBILITY.zh.md)。

## 测试

`installer/test_zip.sh` 可以在 WSL 或 Linux 中测试包含全部三个系统的安装包，用普通文件代替分区，不需要手机。测试内容包括取消、超时、长按音量键、系统不符、文件损坏和写入出错。
