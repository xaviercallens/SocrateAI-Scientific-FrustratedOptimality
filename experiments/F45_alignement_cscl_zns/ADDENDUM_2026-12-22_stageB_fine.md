# F45 addendum 2 (22 Dec 2026, evening) — stage B rerun with finer pieces, decided by Xav before launch

PREREG.md and `ADDENDUM_2026-12-22_stageB.md` are unchanged. This addendum is dated and written **before** the run it describes.

## Why
The first stage-B run (`RESULT.md`, "Stage B result") ended with the frozen script's verdict **NOT certified** for both crystals: the boundary
winding was enclosed in a ball of radius 0.171, above the coded tolerance 0.1 inherited from F40, although the ball contains a single
integer (9 for CsCl, 11 for ZnS) and all 20 boxes had winding exactly 1. Xav's decision (22 Dec 2026, evening): rerun stage B with finer
pieces rather than change the criterion.

## What changes, and nothing else
- `B/f45b_fine.py` is `B/f45b.py` (sha256 `811975dc…`) with **two edits**: `RHO_MAX` from 1/50 to **1/100** (Cauchy ratio q = 0.5 → 0.25; the
  first addendum allowed "half-length ≤ 0.02") and a separate default output directory `B/out_fine` (never mixed with `B/out`; the checkpoint
  header records RHO_MAX and refuses to mix). Everything else, including J = 24, R0 = 0.04, the box half-side 0.01, the tail bounds of
  `TAIL_BOUNDS.md`, the controls C3–C5 and the verdict test, is byte-identical. `diff f45b.py f45b_fine.py` shows exactly these lines.
- **The acceptance criterion is NOT changed.** The test stays |w − n| < 0.1 with n the number of stage-X zeros. The rule "the winding is the unique
  integer in the ball" is **not adopted** by this addendum; it would need its own dated addendum decided by Xav and the verifier.
- Machine: the swarm VM, CPU only, at most 6 workers at nice 19 so that the other jobs on it are not slowed; output on the large data disk.

## Prediction (frozen before the run)
With q = 0.25 the Cauchy remainder per piece drops by about 2²⁵ and the number of pieces doubles, so the boundary enclosure radius is predicted to fall
from 0.171 to **below 10⁻⁶**. Hence, under the unchanged criterion: **both crystals certified** (window winding = 9 for CsCl and = 11 for ZnS,
all 20 boxes winding 1). Cost: about twice the first run, about 80 core-hours, about 14 h on 6 workers at today's load.
If the winding comes out as an integer different from n, that is a **finding**, not an error: stage X would then have missed or invented a zero in the window.
The band-edge notes of the first run (ZnS box offset in [0.0957, 0.0988] and [−0.0937, −0.0906]) are re-examined with the finer boxes' result; no claim on them
before then. Verification due: agy, then Xav. Tier: X provisional until verified.
