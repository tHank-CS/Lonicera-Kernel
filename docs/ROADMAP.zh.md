<!-- SPDX-License-Identifier: GPL-2.0-only -->
# Lonicera Kernel 开发路线

[English](ROADMAP.md) · [分支与合入](BRANCHES.zh.md) · [测试与验证](TESTING.zh.md)

**更新于 2026-12-30**。当前日用测试版本为 **F1.3.5**。仓库中，`main` 的稳定版为 F1.3fix，`dev` 与 `exp` 的共同基线为 F1.3.2fix。F1.3.2fix2、F1.3.2fix3 和 F1.3.5 均为尚未合入的本地测试构建。

表中“预期收益”是研究目标。研究可以不发版就结项，后续编号保持不变。实际发布版本以标签和发布记录为准。

## Lonicera Kernel · F1.3.x Dev Roadmap

| 版本 | 开发方向 | 涉及技术 | 预期收益 | 状态 |
|---|---|---|---|---|
| F1.3.3 | 网络协议优化 | BBR、CUBIC、FQ、FQ-CoDel | 降低网络延迟 | 已结项，未发版 |
| F1.3.4 | 存储 I/O 优化 | MQ-Deadline、Kyber、BFQ、预读（Readahead） | 降低读写延迟 | 已结项，未发版 |
| F1.3.5 | 内存管理优化 | VFS 缓存、MGLRU、换页预读、vmstat | 减少后台重载，改善应用切换 | **实机测试中** |
| F1.3.6 | 待机功耗优化 | CPUIdle、定时器、工作队列、唤醒源 | 减少无效唤醒，降低待机功耗 | 三项修复待评审 |
| F1.3.7 | F2FS 文件系统优化 | 后台垃圾回收（GC）、原地更新（IPU）、`fsync` | 降低写入延迟和写放大 | 观测工具已上机 |

### 实机进展与评审

- **F1.3.5** 基于 F1.3.2fix3 修复了 vmstat 标签和 MGLRU 页表遍历，保留原有换页预读设置。临时引导后，MGLRU 掩码与 VFS 回收压力从 `1 / 100` 依次调至 `3 / 100` 和 `3 / 90`。末次回读仍为 `3 / 90`，未启用自启动，`boot_a` 仍为 F1.3.2fix3。本轮取消正式 A/A 和 A/B。第二次高强度切换包含手动清理后台，日用观察尚不能确认保活、响应或续航收益。
- **F1.3.6** 唤醒时长统计、POSIX 闹钟和高精度定时器三项修复通过离线对象级检查，待逐项评审。RTC 替代闹钟仍有漏发风险，相关改动暂缓。CPU 空闲、工作队列和节电效果待实机核验。
- **F1.3.7** 在 F1.3.2fix2 上核验了十个跟踪点的元数据，观察到充电熄屏期间进入紧急 GC 状态。未启用事件跟踪或调整 GC、IPU 参数。后续需核对尾延迟、写入量和数据完整性。

### 已结项研究

两项研究均于 2026-12-27 在 F1.3.2fix 基线上结项。

- **F1.3.3** 短试未证实 BBR 有可重复的收益。保留 CUBIC 和厂商队列，暂缓独立网络模块。未比较 FQ 与 FQ-CoDel。切网仍列在 [F1.3.2fix 合入前的待测项](https://github.com/tHank-CS/Lonicera-Kernel/blob/32705598881fc136e8e278e920811f6bd82b28ed/docs/TESTING.zh.md#合入-main-前的待测项)中。
- **F1.3.4** MQ-Deadline 随机读 A/A 没有有效配对。保留现有调度和预读，未切换至 Kyber、BFQ 或 `none`，也未对照后台并发写入。保留工具供 ADIOS 实验复用。

## Lonicera Kernel · Exp Roadmap

| 版本 | 开发方向 | 涉及技术 | 预期收益 | 状态 |
|---|---|---|---|---|
| 首轮实验 | I/O 调度器优化 | ADIOS、blk-mq | 改善混合负载下的读写延迟 | 严格 KCSAN 验收未通过 |
| F1.4 | 链接时优化、Oryon 专项编译及组合优化 | LLVM ThinLTO、Clang `-mcpu` / `-mtune`、AutoFDO | 提高内核执行效率、CPU 微架构利用率和能效 | 候选 |
| F1.5 | 网络队列管理与 TCP 拥塞控制 | CAKE、PIE、FQ-PIE、BBRv3、BBR、CUBIC | 降低拥塞和排队延迟，改善弱网吞吐量 | 候选 |
| 未定 | 压缩算法优化 | LZ4、LZ4HC、Zstd | 提高压缩效率与速度 | 独立实验 |
| 未定 | 内存回收与压缩 | ZRAM、HybridSwap、MGLRU | 减少后台重载，提高内存利用率 | 独立实验 |
| 未定 | CPU 调度改造 | EEVDF、EAS、HMBIRD | 降低调度延迟，改善能效 | 独立实验 |
| 未定 | 文件系统改造 | F2FS、上游补丁回移 | 改善存储性能与稳定性 | 独立实验 |
| 未定 | 内核版本升级 | Linux LTS、Android Common Kernel | 引入上游修复与优化 | 独立实验 |

### 实验进展与范围

- **ADIOS** 可选调度器已完成构建和离线兼容性检查。两处定时器访问竞争也在未引入 ADIOS 的基线上复现，仍有报告无法归因。尚未上机，默认保留 MQ-Deadline。后续需在同一实验构建中重测默认策略和候选调度器。
- **F1.4** 先分别测试 ThinLTO 和 Oryon 专项编译，再结合 AutoFDO 评估性能和能效。每一步都核对原厂模块、探针和回调。后续编译候选还包括 MLGO、自采 AutoFDO、Full LTO、`-O3` 和 Polly。
- **F1.5** 分开测试各队列算法。BBRv3 单独构建，复测 BBR 和 CUBIC，检查 VPN、网络切换及原厂模块兼容性。
- **未定版本的实验** 还包括 LZ4KD、Kcompressd、UKSM、le9uo、ZRAM 与 zsmalloc 替换、HybridSwap 与 ZMS 重构，以及 schedutil、BORE、HZ、WALT 和 HMBIRD 的调整或替换。EROFS 改动和整批上游升级分别验证。
