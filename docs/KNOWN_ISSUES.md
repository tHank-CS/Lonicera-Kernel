# Known issues

| Issue | Details |
|---|---|
| Play Integrity checks fail | Also happens with the stock kernel on the test phone. The cause is under investigation |
| `oplus_network_sched` logs a `tsd_delay_work_fun` warning during games | Appears once while HMBIRD is active, since F1.2. The origin is still open |
| Reading `es4ga_ctrl` returns an I/O error | Present since earlier versions |
| `pcp_timeout_cnt` differs from the stock kernel | Lonicera counts cleared timeouts differently |
| HMBIRD may restore an old CPU target | Happens if other code changes the target and then sets it back to the same value |
