# 发布清单

[English](RELEASE_CHECKLIST.md)

## 源码与构建

- [ ] 补丁为最新，工作区没有未提交的改动
- [ ] `sync.py` 和 `apply.py` 在空目录中运行成功
- [ ] 构建成功，日志、`.config` 和哈希已归档
- [ ] 符号、CRC 和签名与目标固件的原厂模块相符
- [ ] 已添加 `baseline/<version>.json`

## 手机

- [ ] 原厂 `boot` 镜像已备好，哈希已核对
- [ ] 临时引导：Build ID、模块、Root、SELinux 和内核日志
- [ ] 写入后：回读、两次重启和一次冷启动
- [ ] 发布的文件就是在手机上测试过的文件
- [ ] `installer/test_zip.sh` 的 `--release` 两组均通过且无跳过，已用同一 ZIP 完成实机安装

## 发布

- [ ] 成品符合[许可说明](LICENSING.zh.md)的要求，并附上完整源码、`.config`、构建脚本和许可证全文
- [ ] 更新日志、测试记录和已知问题的中英文版均已更新
- [ ] 已在 `main` 上打好版本标签
