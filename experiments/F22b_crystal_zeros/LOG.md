# F22 LOG

Input archive (read, not executed): `~/Downloads/LatticeSolver.zip` sha256 2d08e36db7330b25c714d35d9ad6ba6d059440d43cda480d1917b0cc5f4fb6b7, unpacked in `/mnt/data/xdev-cache/ext/dl-20261218/zip`.

| When (CET) | What | Result |
|---|---|---|
| 2026-12-18 12:28 | API check of python-flint (no metric), `py_compile`; PREREG + script committed, tag `prereg/F22` | frozen |
| 2026-12-18 12:28:26 | run 1 (`E1/CMD.txt`) | **crash** after C1 (producer's assertion), 4.5 s, no verdict → addendum §7, `E1/f22_e1b.py`, tag `prereg/F22-b` |
| 2026-12-18 12:31:27 | run 2 at tag `prereg/F22-b` (same command with `f22_e1b.py`) | rc 0, 10.0 s; C1, C2, C3 pass; HC1 3/3 |
| 2026-12-18 | independent verification → `VERIFY.md` (accept_with_notes); notes N1-N4, N7 added to RESULT; lesson recorded as LL-18 | — |
| 2026-12-18 23:20:25 | F22c-cert run at tag `prereg/F22c-cert` (`E1/CMD.txt`) | rc 0, 9.7 s; controls pass; HZ1 holds: two zeros certified |
