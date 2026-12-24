# 安全说明

[English](SECURITY.md)

Lonicera 内置 Root，运行在已解锁 BL 的手机上，更适合用于开发设备。

Lonicera 目前基于 android15-6.6-2026-01 分支的 6.6.118 内核。上游的安全修复会在更新内核基线时一并合入。

SELinux 强制模式、KCFI、符号版本校验和模块签名保护均按标准 GKI 配置启用。

## 模块签名

每次构建都会生成新的模块签名密钥，位于构建输出的 `common/kernel_aarch64/certs/signing_key.pem`。请勿公开这个文件，因为对应的内核会信任用它签名的模块。内核同时信任原厂 GKI 模块所用的证书。

## 报告问题

请使用 GitHub 的私密漏洞报告功能，不要在公开的 Pull Request 中写出细节。Linux、FinaSU 或 SUSFS 自身的问题，建议直接报告给对应项目。
