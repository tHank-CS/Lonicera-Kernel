<!-- SPDX-License-Identifier: GPL-2.0-only -->
# Branches and roadmap

[中文](BRANCHES.zh.md)

| Branch | Purpose | Changes |
|---|---|---|
| 🟢 `main` | Daily use | Versions and maintenance fixes tested on the phone |
| 🟡 `dev` | Conservative development and release candidates | Tuning that preserves stock compatibility, focused upstream fixes and validated experiments |
| 🔴 `exp` | Experiments | New algorithms, global compiler options, full kernel updates and subsystem replacements. Builds may fail to boot |

On 2026-12-26, `main` stayed on [F1.3fix](../baseline/F1.3fix.json). Commit `af1497a` on `dev` brought the same SUSFS fix to F1.3.2, producing F1.3.2fix. After the documentation update, `exp` branched from the tip of `dev`. The first experiments use [F1.3.2fix](https://github.com/tHank-CS/Lonicera-Kernel/blob/32705598881fc136e8e278e920811f6bd82b28ed/baseline/F1.3.2fix.json) as their control. See [development test results](https://github.com/tHank-CS/Lonicera-Kernel/blob/32705598881fc136e8e278e920811f6bd82b28ed/docs/TESTING.md) for coverage.

## Choosing a branch

Choose by scope. Evaluate existing TCP congestion control algorithms on `dev`. BBRv3 changes shared TCP send and receive paths, so it starts on `exp`. An individual Linux fix can go to `dev` with its upstream commit, applicable versions and dependencies. Test full LTS updates and subsystem backports separately on `exp`.

| Stage | Branch | Findings and evaluation goals |
|---|---|---|
| F1.3.3 · Network research | 🟡 `dev` | Closed on 2026-12-27 without a separate release. Short trials on F1.3.2fix did not establish a repeatable benefit from BBR. Keep CUBIC as the default and retain the vendor queues. Defer the standalone network module |
| F1.3.4 · Storage I/O research | 🟡 `dev` | Closed on 2026-12-27 without a separate release. No pair of MQ-Deadline random read trials on F1.3.2fix met the repeatability criteria. Keep the current scheduler and readahead settings. Retain the findings and test tools for ADIOS experiments |
| F1.3.5 | 🟡 `dev` | Test VFS caching, MGLRU working set protection and swap readahead separately. Track app reloads and memory pressure |
| F1.3.6 | 🟡 `dev` | Investigate unnecessary wakeups and assess focused fixes for CPU idle, timers and workqueues |
| F1.3.7 | 🟡 `dev` | Evaluate F2FS garbage collection and in-place update settings. Check latency, write volume and data integrity |
| First experiment | 🔴 `exp` | Add ADIOS as an optional I/O scheduler, retain the stock default and compare schedulers on the same build |
| Candidates for F1.4 | 🔴 `exp` | Test ThinLTO and Oryon tuning separately, then together. Check stock modules and probe targets |
| Candidates for F1.5 | 🔴 `exp` | Evaluate CAKE, PIE, FQ-PIE and BBRv3 individually. Retest the existing TCP algorithms |
| Independent experiments | 🔴 `exp` | Compression libraries and algorithms, memory reclaim, ZRAM and HybridSwap, CPU scheduling and filesystem changes |

Roadmap numbers track evaluations. A study can close without a kernel change. Keep its original number and leave later stages in place. Release tags and release records identify the versions that passed acceptance and shipped.

F1.3.3 did not compare FQ with FQ-CoDel. Network handoffs remain on the [F1.3.2fix pre-merge checklist](https://github.com/tHank-CS/Lonicera-Kernel/blob/32705598881fc136e8e278e920811f6bd82b28ed/docs/TESTING.md#before-merging-into-main).

F1.3.4 did not switch to Kyber, BFQ or `none`, or compare schedulers under concurrent background writes. Future ADIOS experiments should retest the default policy and the candidates on the same experimental build.

## Testing and merging

Check the active settings on the phone first. Where a runtime switch exists, measure the effect before changing the default.

1. **Set a control.** Record the base commit, the one behaviour being changed, which interfaces may differ, the expected benefit and a fallback version. Parallel trials can use short-lived branches such as `trial/adios` and `trial/thinlto` from the same `dev` commit.
2. **Measure the effect.** Record the firmware, toolchain, configuration, Build ID and runtime settings. Alternate repeated runs under the same workload at similar temperatures. Report costs, benefits and failures. Mark offline-only results clearly. Keep the existing default if the difference falls within normal variation.
3. **Move one change at a time to `dev`.** Port only the verified patches and their dependencies. Follow the [build instructions](BUILD.md) to export the patches and manifest again. Check the source trees, module interfaces and stock probe targets, then repeat the relevant tests. Changes that require breaking compatibility stay on `exp`. Never merge the entire `exp` branch into `dev` or `main`.
4. **Test the final combination.** Merge a candidate from `dev` into `main` only after [compatibility checks](TESTING.md#offline-compatibility) and testing on the phone. Bring fixes made directly on `main` and their regression tests to `dev` and any affected experiments. Record the corresponding commits.

## Versions and releases

Development versions use numbers such as `F1.3.2`. Release candidates can use `F1.4-rc1`. Experimental versions include a sequence number and topic, such as `F1.4-exp1-adios`. Keep the compatible `uname -r` and identify builds by commit, GNU Build ID and file SHA-256. If changing a version string requires a rebuild, test the new files again.

After merging into `main`, check the tested files and distribution terms separately using the [release checklist](../CONTRIBUTING.md#release-checklist). Tag the tested commit on `main` and leave existing tags in place.
