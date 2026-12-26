# 参与贡献

[English](CONTRIBUTING.md)

Lonicera 是面向一加 13T 的个人项目，在业余时间维护。改动通过 Pull Request 提交，回复可能较慢。Issues 已关闭。

## 提交改动

1. 按[分支与开发路线](docs/BRANCHES.zh.md)选择目标分支。常规修复和保守调优从 `dev` 开始，新算法及可能影响兼容性的实验从 `exp` 开始。`main` 保留实机验收通过的版本。
2. 用 `scripts/sync.py` 和 `scripts/apply.py` 建立工作区，在其中修改源码并提交。
3. 运行 `scripts/export.py WORKSPACE` 更新补丁和 `manifest/patched.json`。
4. 向所选分支提交 Pull Request。将实验成果移入 `dev` 时，只提交已验证的单项改动和必要依赖。

每个提交只做一件事，并写明代码来源和许可证。格式可参考现有补丁。

新的内核代码、脚本和文档采用 GPL-2.0-only，源文件以 SPDX 行开头。`patches/build-kernel` 中对构建系统的改动沿用 Apache-2.0。请添加 `Signed-off-by:` 行，表示认可[开发者原创声明（DCO）](https://developercertificate.org/)。

## 测试结果

测试结果可以写在 Pull Request 里，请注明设备、系统版本、Lonicera 版本和测试内容。实验还需注明对照提交、允许变化的接口、收益和代价。只做了离线验证时请标明。

提交日志前请去掉序列号和个人信息。不要在提交或附件中包含密钥和原厂固件。
