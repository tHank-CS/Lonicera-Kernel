# 已知问题

[English](KNOWN_ISSUES.md)

| 问题 | 说明 |
|---|---|
| 无法通过 Play Integrity | 测试机使用原厂内核时也一样，原因仍在排查 |
| 游戏期间 `oplus_network_sched` 输出 `tsd_delay_work_fun` 警告 | 自 F1.2 起，风驰运行时会出现一次，来源尚未确定 |
| 屏幕静止时可能停在 10Hz，而不是 1Hz | 在 F1.3 的部分使用过程中，以及一台使用 KernelSU 版的手机上出现过。刷新率由系统上层决定，原厂内核有时也会用 10Hz。触发原因未知 |
| 读取 `es4ga_ctrl` 返回 I/O 错误 | 更早的版本就有 |
| `pcp_timeout_cnt` 与原厂内核不同 | Lonicera 对已清除的超时采用不同的计数方式 |
| 风驰可能恢复旧的 CPU 目标 | 其他代码改动目标后又改回相同的值时会出现 |
