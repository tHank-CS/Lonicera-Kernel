<!-- SPDX-License-Identifier: GPL-2.0-only -->
# Lonicera Kernel roadmap

[中文](ROADMAP.zh.md) · [Branches and merging](BRANCHES.md) · [Testing](TESTING.md)

**Updated 2026-12-30**. **F1.3.5** is undergoing daily use testing. In the repository, `main` is at F1.3fix and `dev` and `exp` share the F1.3.2fix baseline. F1.3.2fix2, F1.3.2fix3 and F1.3.5 are local test builds that have not been merged.

Expected benefits are research goals. A study can close without a release. Later stages keep their numbers. Check tags and release records for shipped versions.

## Lonicera Kernel · F1.3.x Dev Roadmap

| Version | Development area | Technologies | Expected benefits | Status |
|---|---|---|---|---|
| F1.3.3 | Network protocols | BBR, CUBIC, FQ, FQ-CoDel | Lower network latency | Closed without release |
| F1.3.4 | Storage I/O | MQ-Deadline, Kyber, BFQ, readahead | Lower read and write latency | Closed without release |
| F1.3.5 | Memory management | VFS cache, MGLRU, swap readahead, vmstat | Fewer app reloads and smoother switching | **On-device testing in progress** |
| F1.3.6 | Standby power | CPUIdle, timers, workqueues, wakeup sources | Fewer unnecessary wakeups and lower standby power | Three fixes awaiting review |
| F1.3.7 | F2FS tuning | Background garbage collection (GC), in-place updates (IPU), `fsync` | Lower write latency and write amplification | Observer tested on device |

### Device testing and review

- **F1.3.5** builds on F1.3.2fix3 and fixes vmstat labels and the MGLRU page table walk. Swap readahead is unchanged. After a temporary boot, the MGLRU mask and VFS cache pressure went from `1 / 100` to `3 / 100`, then `3 / 90`. The last check confirmed `3 / 90`. Automatic activation was off and `boot_a` still held F1.3.2fix3. Formal A/A and A/B tests were cancelled for this round. The tester manually cleared background apps during the second intensive switching session. Gains in app retention, responsiveness and battery life remain unconfirmed.
- **F1.3.6** fixes for wakeup duration reporting, POSIX alarms and high-resolution timers passed offline object-level checks and await individual review. RTC changes are on hold because a replacement alarm can still be missed. CPU idle behaviour, workqueues and power savings need device testing.
- **F1.3.7** verified metadata for ten tracepoints on F1.3.2fix2. The device entered urgent GC mode while charging with the screen off. Event tracing remained off and GC and IPU settings were unchanged. Tail latency, write volume and data integrity still need testing.

### Closed studies

Both studies closed on 2026-12-27 using F1.3.2fix as the baseline.

- **F1.3.3** Short trials did not establish a repeatable benefit from BBR. Keep CUBIC and the vendor queues. Defer the standalone network module. The study did not compare FQ with FQ-CoDel. Network handoffs remain on the [F1.3.2fix pre-merge checklist](https://github.com/tHank-CS/Lonicera-Kernel/blob/32705598881fc136e8e278e920811f6bd82b28ed/docs/TESTING.md#before-merging-into-main).
- **F1.3.4** No pair of MQ-Deadline random read A/A trials met the repeatability criteria. Keep the current scheduler and readahead settings. The study did not switch to Kyber, BFQ or `none`, or compare concurrent background writes. Retain the tools for ADIOS experiments.

## Lonicera Kernel · Exp Roadmap

| Version | Development area | Technologies | Expected benefits | Status |
|---|---|---|---|---|
| First experiment | I/O scheduling | ADIOS, blk-mq | Lower read and write latency under mixed loads | Strict KCSAN checks failed |
| F1.4 | Link-time optimisation, Oryon tuning and combined builds | LLVM ThinLTO, Clang `-mcpu` / `-mtune`, AutoFDO | Faster kernel execution, better use of the CPU microarchitecture and lower energy per task | Candidate |
| F1.5 | Queue management and TCP congestion control | CAKE, PIE, FQ-PIE, BBRv3, BBR, CUBIC | Less congestion, lower queuing delay and higher throughput on weak connections | Candidate |
| TBD | Compression algorithms | LZ4, LZ4HC, Zstd | Faster compression and better compression ratios | Independent experiment |
| TBD | Memory reclaim and compression | ZRAM, HybridSwap, MGLRU | Fewer app reloads and more efficient memory use | Independent experiment |
| TBD | CPU scheduling | EEVDF, EAS, HMBIRD | Lower scheduling latency and better energy efficiency | Independent experiment |
| TBD | Filesystem changes | F2FS, upstream backports | Better storage performance and stability | Independent experiment |
| TBD | Kernel upgrades | Linux LTS, Android Common Kernel | Upstream fixes and optimisations | Independent experiment |

### Experiment status and scope

- **ADIOS** built as an optional scheduler and passed offline compatibility checks. Two timer races also reproduced on a baseline without ADIOS. Some reports remain unattributed. Device testing has yet to start. MQ-Deadline remains the default. Retest the default and candidate schedulers on the same experimental build.
- **F1.4** Test ThinLTO and Oryon tuning separately before combining them with AutoFDO to assess performance and energy efficiency. Check stock modules, probes and callbacks at each step. Later candidates include MLGO, locally collected AutoFDO profiles, Full LTO, `-O3` and Polly.
- **F1.5** Test each queueing algorithm separately. Build BBRv3 in isolation, retest BBR and CUBIC, and check VPNs, network handoffs and stock module compatibility.
- **Unscheduled experiments** also cover LZ4KD, Kcompressd, UKSM, le9uo, replacements for ZRAM and zsmalloc, HybridSwap and ZMS redesigns, and changes to schedutil, BORE, HZ, WALT and HMBIRD. Evaluate EROFS changes and large upstream upgrades separately.
