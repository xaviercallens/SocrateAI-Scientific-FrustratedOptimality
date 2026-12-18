# F21 LOG

| When (CET) | What | Result |
|---|---|---|
| 2026-12-18 ~11:55 | PREREG + `E1/f21_e1.py` committed (608217b), tag `prereg/F21`; before that only `py_compile` and a timing call (no metric) | frozen |
| 2026-12-18 11:53:59 | run 1 (`E1/CMD.txt`) | rc 0, 314 s. **Control C1 failed** → void for verdicts. C2, C3 pass. Part B printed. Search: candidates only for h = 0, 2 |
| 2026-12-18 ~12:20 | diagnosis in scratchpad (`dbg21.py`: |Z| at three centres, one segment ball) | zeros present; segment-ball enclosure too wide; ladder never refines the segments → addendum §7 |
| 2026-12-18 12:00:51 | PREREG §7 + `E1/f21_e1b.py` committed (d9af269), tag `prereg/F21-b`; run 2 (`E1/CMD_e1b.txt`) started after the lock was free | rc 0, 346 s. C1, C2, C3 pass. Part B output identical to run 1 |
| 2026-12-18 | independent verification → `VERIFY.md` (accept_with_notes); RESULT reworded (N2-N5), erratum on the guessed clock times (N6: trust git and `E1/start*.txt`) | N1 → round F21c |
| 2026-12-18 12:39:55 | F21c run at tag `prereg/F21-c` (`E2/CMD.txt`) | rc 0, 10.4 s; controls pass; HD1, HD2 hold; U_arg = 12.035 |
| 2026-12-18 | F21c independent verification → `VERIFY_c.md` (accept_with_notes); notes added to RESULT | — |
