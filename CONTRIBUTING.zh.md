# 贡献与维护

[English](CONTRIBUTING.md)

Lonicera 是面向一加 13T 的个人项目，在业余时间维护。改动通过 Pull Request 提交，回复可能较慢。Issues 已关闭。

## 提交改动

1. 按[分支与开发路线](docs/BRANCHES.zh.md)选择目标分支。常规修复和保守调优从 `dev` 开始，新算法及可能影响兼容性的实验从 `exp` 开始。`main` 保留实机验收通过的版本。
2. 按[构建指南](docs/BUILD.zh.md)用 `scripts/sync.py` 和 `scripts/apply.py` 建立工作区，在其中修改源码并提交。
3. 运行 `python3 scripts/export.py WORKSPACE` 重新生成补丁和 `manifest/patched.json`，提交前核对差异。新版本同步更新内核的 `KSU_VERSION_FULL`。导出不会自动批准新成品，试包使用[开发构建记录](docs/BUILD.zh.md#开发重编和正式成品)。
4. 向所选分支提交 Pull Request。将实验成果移入 `dev` 时，只提交已验证的单项改动和必要依赖。

每个提交只做一件事，并写明代码来源和许可证。格式可参考现有补丁。

新的内核代码、脚本和文档采用 GPL-2.0-only，源文件以 SPDX 行开头。`patches/build-kernel` 中对构建系统的改动沿用 Apache-2.0。请添加 `Signed-off-by:` 行，表示认可[开发者原创声明（DCO）](https://developercertificate.org/)。

## 更新上游组件

1. 每次只更新一个组件。保留兼容性的局部修复在 `dev` 进行。整批 LTS 升级和可能影响原厂接口的改动先在 `exp` 验证。
2. 更新[上游清单](manifest/upstream.json)中的提交和源码树 ID，或在源码工作区替换组件的导入补丁。Lonicera 的改动仍放在单独的补丁里。
3. 在工作区中对本地补丁变基，运行 `python3 scripts/export.py WORKSPACE`，重新构建并核对原厂模块兼容性。更新[上游来源](docs/ARCHITECTURE.zh.md#上游来源)，记录验证结果。
4. 准备发布时逐项核对[发布检查清单](#发布检查清单)。

## 测试结果

测试结果可以写在 Pull Request 里，请注明设备、系统版本、Lonicera 版本和测试内容。实验还需注明对照提交、允许变化的接口、收益和代价。只做了离线验证时请标明。

提交日志前请去掉序列号和个人信息。不要在提交或附件中包含密钥和原厂固件。

## 发布检查清单

### 源码与构建

- [ ] 按[分支与开发路线](docs/BRANCHES.zh.md)核对候选版本，来自 `exp` 的改动已逐项在 `dev` 复测
- [ ] 补丁为最新，工作区没有未提交的改动
- [ ] `sync.py` 和 `apply.py` 在空目录中运行成功
- [ ] 构建成功，日志、`.config` 和哈希已归档
- [ ] 普通启动和 Recovery 的符号、CRC 和签名与目标固件的原厂模块相符
- [ ] 已核对 KCFI、BTF、调度回调和原厂探针目标，差异均有说明
- [ ] 从同一份已验收构建的 `build.json` 更新 `baseline/<version>.json` 的八项摘要、主 Build ID 和内核版本，核对 .300 boot 的大小与摘要
- [ ] 核对 `manifest/release.json` 中的版本、`source.inputs_sha256`、基线文件摘要、`System.map`、`vmlinux`、主 ID 偏移、归一化内核摘要、安装器模板和旧固件 boot 摘要。保留旧版基线，禁止用未知输入自动更新参考值
- [ ] `compare.py --strict` 和 `test_identity.py` 均通过。使用同一份原件默认打包，核对标题、目标固件、输出摘要和回读结果

### 手机

- [ ] 原厂 `boot` 镜像已备好，哈希已核对
- [ ] 临时引导后已核对 Build ID、模块、Root、SELinux 和内核日志
- [ ] 写入后已回读核对，完成两次重启和一次冷启动
- [ ] 已分别验证系统和 Recovery，复测休眠唤醒、风驰启停及本版受影响的功能
- [ ] 发布的文件就是在手机上测试过的文件
- [ ] `installer/test_zip.sh` 的 `--release` 两组均通过且无跳过，已用同一 ZIP 完成实机安装

### 发布

- [ ] 成品符合[许可说明](docs/LICENSING.zh.md)的要求，并附上完整源码、`.config`、构建脚本和许可证全文
- [ ] 更新日志、测试记录和已知问题的中英文版均已更新
- [ ] 已在 `main` 上为通过验收的提交打好版本标签，旧标签保持不变
