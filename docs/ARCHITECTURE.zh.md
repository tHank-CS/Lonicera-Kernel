# 架构

[English](ARCHITECTURE.md)

## 仓库如何工作

[分支说明](BRANCHES.zh.md)介绍稳定主线 `main`、保守开发分支 `dev` 和实验分支 `exp`。下图中的 `lonicera` 是构建工作区内各源码工程的本地分支。

构建 Lonicera 需要 33 个 Git 工程，包括内核、构建系统、编译器和工具。本仓库只保存它们的准确版本和 Lonicera 的补丁，再据此生成工作区。

```
manifest/upstream.json --sync.py--> 33 个固定版本的工程
patches/               --apply.py-> 本地 "lonicera" 分支上的提交
                       --build.sh-> Image、模块、符号
                       --compare.py--> 核对
                       --pack_boot.py / pack_ak3.py--> 打包
```

这样仓库体积小，能对应到上游提交，各组件也可以单独审查或更新。`apply.py` 会把最终源码树与 `manifest/patched.json` 中的 ID 核对，因此同一版本的每个工作区源码都相同。

## 内核补丁

| 补丁（`common`） | 组件 | 作用 |
|---|---|---|
| 0001–0002 | FinaSU v2.1.1 | 内置 Root，并固定版本信息以便重复构建 |
| 0003 | SUSFS v2.4.0 | 隐藏与 Root 相关的文件和挂载，并提供 FinaSU 使用的 Inline 挂钩 |
| 0004–0008 | 风驰（HMBIRD） | 一加的游戏调度类：导入、集成、修复调度器切换问题，并实现 17.0.2.300 原厂内核的行为 |
| 0009 | 模块信任 | 接受 17.0.2.300 原厂签名的 GKI 模块。打包脚本可以为[旧版本系统](INSTALL.zh.md#旧版本系统)更换证书 |
| 0010–0012 | AutoFDO | 按 Google 采集的使用情况优化编译，并保留原厂模块要监听的 5 个函数 |
| 0013–0015 | 省电 | 默认开启 RCU 延迟批处理和省电工作队列，并移植配套的主线修复 |
| 0016 | SUSFS 修复 | 核对 SELinux 类型编号，避免哈希冲突导致其他类型被误判为隐藏 |

| 补丁（`build/kernel`） | 作用 |
|---|---|
| 0001 | 向内核构建传入一张额外的受信任证书 |
| 0002 | 设置内核版本名 |

补丁按组件分组，需要整套应用。

## 在手机上

Lonicera 替换的是 `boot` 里的内核。原厂的 vendor 模块、系统模块、设备树和 ramdisk 都保持不变，所以内核需要保留 GKI 模块接口，并信任原厂模块的签名。

何时使用风驰由 ColorOS 决定。日常使用时运行标准调度器，启动受支持的游戏时，ColorOS 会开启风驰，由原厂的 `oplus_bsp_game_opt.ko` 模块提供 ES4G 和 SCX 部分。

FinaSU 随内核启动，由 SUSFS Inline 挂钩处的内核函数直接调用。如果 `init_boot` 中也有 FinaSU 模块，则由内核内置的版本接管。
