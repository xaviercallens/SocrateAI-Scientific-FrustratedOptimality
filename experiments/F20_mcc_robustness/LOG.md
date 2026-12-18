# F20 LOG

| When (CET) | What | Result |
|---|---|---|
| 2026-12-18 06:30-07:10 | literature (Q5, Q6), PREREG draft and revision §0b, prior-work check (grep) | no computation; Tier X arithmetic on committed F9-H2 outputs only |
| 2026-12-18 ~07:14 | PREREG §6 + `E1/f20_e1.py` committed (`4aba922`), tag `prereg/F20` | frozen before any run; no smoke test was run |
| 2026-12-18 07:15:42 | E1 run, command in `E1/CMD.txt` (flock lock, `taskset -c 2,3`, `nice -n 19`, `timeout 1800`, python-flint 0.9.0, `-I`) | rc = 0, elapsed 0.80 s, cpu 0.75 s, maxrss 29 MB (`E1/e1_time.txt`); budget 30 min, so no coverage limit |

The run took 0.8 s, not minutes: the code evaluates D, the gradient and the Hessian at 25 scales (8 values of a, 15 of b, 2 duals for C2), as point values, not the
interval covers of F9-H2 it05. Nothing was re-run.

SHA-256 after the run:
```
9d5f9e641c0b81f6049f5223127512788555465cfec3fc0f8615208c51713f19  E1/f20_e1.py
c8377dc30436e05598d10a6ac2d154ceac701cd63bd0db9242d714e703db7109  E1/e1_output.txt
0ac53d2552b100ee655975ae58e148ebac01f8e09dcbd72971c9aa91340484fd  E1/e1_results.json
```

## Round 2
| When (CET) | What | Result |
|---|---|---|
| 2026-12-18 (before tag) | `E2/f20_e2.py` written; `py_compile`; one timing call of the building block (interval-a Bain Hessian + D at a = 150, width 0.02) in the scratchpad | 0.012 s; no metric computed |
| 2026-12-18 09:49:16 | E2 run at tag `prereg/F20-r2` (`E2/CMD.txt`) | **timeout** (rc 124, 1800 s): C1 pass, Part A complete (`E2/e2_output.txt`), Part B b = 1 cover unfinished, C3 not run; no JSON written |
| 2026-12-18 ~10:20 | diagnosis in scratchpad: relative radius of h_a over an a-interval of width w ≈ 160·w at a = 11, 15-40·w for a = 20-150 | covers infeasible in budget → addendum §7b |
| 2026-12-18 10:20:41 | E2b run at tag `prereg/F20-r2b` (`E2/CMD_e2b.txt`) | rc = 0, elapsed 19.9 s (`E2/e2b_time.txt`); C1, C3 pass; B1 7/7, B2 7/7 single sign change |
| 2026-12-18 ~10:55 | independent verification of round 2 → `VERIFY_r2.md`, accept_with_notes | RESULT round 2 reworded per notes N1, N3-N5; N2: the §7b heading says "~10:25 CET", git records the commit at 10:20:41 (the frozen text is left unchanged) |
| 2026-12-18 11:03:00 | E2c run at tag `prereg/F20-r2c` (`E2/CMD_e2c.txt`) | rc = 0, 3.0 s; H-grid holds at 379/379 points (min diagonal entry / (T − 2) = 6.54) |
| 2026-12-18 ~11:06 | verification of addendum 7c appended to `VERIFY_r2.md` (accept_with_notes; fresh-clone re-run identical, independent check 379/379) | stale round-2 bullet given a forward pointer to 7c |
