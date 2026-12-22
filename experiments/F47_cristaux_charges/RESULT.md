# F47 — P1 step 2, starting facts (22 Dec 2026, tier X, no PREREG yet, no tier set)

Producer: Claude (Opus 5.5). Output `facts_output.txt` (script `facts.py`).
- Fluorite CaF₂: seen from Ca, its sum is 4 × the zinc-blende sum (F38 addendum 4, tier X) ⇒ same zeros as ZnS; nothing new.
- Cuprite Cu₂O (O origin, weights O +2, Cu −1, coordinates ×4) and ideal cubic perovskite ABO₃ (coordinates ×2, origins A, B, O):
  cells neutral (0); first coefficients and crude dominance thresholds (truncated sums, tail ×2, not rigorous):

| case | first shells (n, a(n)) | first two shells | beat period / phase | crude dominance |
|---|---|---|---|---|
| cuprite, O | (3, −4), (11, −12) | equal signs | (k+½)·2π/ln(11/3) | ≈ 2.20 |
| perovskite, A | (2, −24), (3, 32) | opposite | k·2π/ln(3/2) | ≈ 2.50 |
| perovskite, B | (1, −12), (3, 16) | opposite | k·2π/ln 3 | ≈ 2.02 |
| perovskite, O | (1, 8), (2, −8) | opposite | k·2π/ln 2 | ≈ 2.06 |

Still to do before any search (PREREG F47): a(n) by a theta formula against this enumeration; Madelung constants against sourced
literature values (tier L, not yet sourced); exact dominance thresholds (F32 E2 method); torus targets.
