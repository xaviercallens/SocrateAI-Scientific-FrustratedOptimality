# F18 LOG: E1-E4 runs

Every run through `/mnt/data/xdev-cache/f18/run_all.sh` (later `run_rest.sh` for E2-E4 after the first driver
process died), under `flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19`, Python `-I`,
per PREREG §5. Commands in each `E*/CMD.txt`. Raw log: `/mnt/data/xdev-cache/f18/run_all.log`.

```
e1 queued 2026-12-17T14:11:22+01:00
e1 done rc=0 2026-12-17T15:32:00+01:00 elapsed 56.65 s, cpu 56.02 s, maxrss 112060 KB
e2 queued 2026-12-17T15:32:00+01:00   [driver process died here; not a code failure, see note below]
e2 queued 2026-12-17T23:38:45+01:00   [restarted]
e2 done rc=0 2026-12-17T23:39:20+01:00 elapsed 35.09 s, cpu 35.03 s, maxrss 25076 KB
e3 queued 2026-12-17T23:39:20+01:00
e3 done rc=0 2026-12-17T23:39:59+01:00 elapsed 38.78 s, cpu 38.72 s, maxrss 22184 KB
e4 queued 2026-12-17T23:39:59+01:00
e4 done rc=0 2026-12-18T00:03:00+01:00 elapsed 1380.39 s, cpu 1356.43 s, maxrss 28540 KB
ALL DONE 2026-12-18T00:03:00+01:00
```

**Note on the gap between E1 and E2.** `run_all.sh` was launched at 14:11 in a prior session as a plain background
shell job, not detached (no `setsid`/`nohup`/`disown`). E1 itself waited on the shared Lean lock and finished at
15:32 (rc=0, see RESULT.md). The driver process was then killed when that session ended, before E2 started; no
Lean job was holding the lock at the time this was noticed (23:38), so nothing was actually blocking progress —
the driver simply was not alive. Restarted as `run_rest.sh` (E2 only, then E3, then E4) with `setsid nohup ... &
disown`, logging to the same `run_all.log`. No partial/corrupt output was produced by the dead driver (E2's
output and time files were empty, 0 bytes, before the restart); this is recorded as an operational note, not an
LL.md entry (no wrong result was produced or reported).

All four experiments completed within their individual 30-minute budgets (PREREG §5); E4 used its full scan
budget (1380s) as expected, since M3 asks only for existence and the scan found none (see RESULT.md).

SHA-256 of each experiment's script and output, taken after all four finished:

```
8877342806e78b21905c50655b0dbe37c2a0bf53c687c1f7dda7da57fa41ae0e  E1/e1_sw_membership.py
87e1234810ebc422c5ee15c5e7e9e1e886770f349afd18c656fa56ad084f285a  E1/e1_output.txt
2f6b11c71d2a9a8b347d58da3cee12f73fb12c261e7e19ad785be9db0552e68c  E2/e2_bruteforce.py
61a817c0c212195fd7c0ec3624c8011d253f9433ea41eb58707078b90264759f  E2/e2_output.txt
b62d4d8262042978d15ce94e06c5a8fe985459a2b70fbaf07c8f31380b614cb7  E3/e3_twod.py
2c393af2914df4e885f815f83113d1cb81d65e5f3188bf3c74286e8bb3feee1c  E3/e3_output.txt
e37801cd3c7d5116605439b93aa03cca929f52859e73ce36aca6c09fd4bfe96f  E4/e4_q5_zero.py
225c7663c0eccc15163a5e7557c99bbb9bb22e531c7968efd925c039433585e5  E4/e4_output.txt
```

Full command lines, e1_results.json / e2_results.json / e3_results.json / e4_results.json (large, kept only under
`/mnt/data/xdev-cache/f18/`, not copied into the repo) and raw stdout are in `E*/CMD.txt` and `E*/e*_output.txt`.
| 2026-12-18 16:29:17 | F18b run at tag `prereg/F18-b` (`E5/CMD.txt`) | rc 0, 4.9 s; controls pass; HE1, HE2 hold; U_arg = 1.136 |
| 2026-12-18 | F18b verification (same family, first filter) → `VERIFY_b.md` accept_with_notes; notes added to RESULT | cross-family check owed |
| 2026-12-18 18:02:04 | F18c run at tag `prereg/F18-c` (`E6/CMD.txt`), dry run archived | rc 0, 1.6 s; controls C1-C6 pass; HF1, HF2 hold; U_arg = 1.133 |
| 2026-12-18 | F18c verification (same family, first filter) → `VERIFY_c.md` accept_with_notes; notes added to RESULT | cross-family check owed |
| 2026-12-18 20:04:48 | F18d run 1 at tag `prereg/F18-d` (`E7/CMD.txt`) | rc 2, 74 s, NO VERDICT: control C7 failed (control too weak, not in the dry run); addendum d.5 |
| 2026-12-18 20:07:59 | F18d run 2 at tag `prereg/F18-d2` (`E7/CMD2.txt`) | rc 0, 3129 s; controls pass; HG1, HG2 falsified; U_support = 1.1325 (best phi always pi/2: grid on the wrong side) |
| 2026-12-18 21:05:04 | F18e run at tag `prereg/F18-e` (`E8/CMD.txt`) | rc 0, 637 s; controls pass; HH1, HH2 hold; U_support = 1.1323 |
| 2026-12-18 | F18d/F18e verification (same family, first filter) → `VERIFY_de.md` accept_with_notes | cross-family check owed |
