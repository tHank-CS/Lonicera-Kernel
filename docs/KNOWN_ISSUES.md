# Known issues

[中文](KNOWN_ISSUES.zh.md)

| Issue | Details |
|---|---|
| Play Integrity checks fail | Also happens with the stock kernel on the test phone. The cause is under investigation |
| `oplus_network_sched` logs a `tsd_delay_work_fun` warning during games | Appears once while HMBIRD is active, since F1.2. The origin is still open |
| The screen may stay at 10 Hz instead of 1 Hz when idle | Seen in some sessions with F1.3 and on a phone with the KernelSU build. The system software chooses the rate, and the stock kernel also uses 10 Hz at times. The trigger is unknown |
| Reading `es4ga_ctrl` returns an I/O error | Present since earlier versions |
| `pcp_timeout_cnt` differs from the stock kernel | Lonicera counts cleared timeouts differently |
| HMBIRD may restore an old CPU target | Happens if other code changes the target and then sets it back to the same value |
