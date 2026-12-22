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

## Addendum (22 Dec 2026) — theta forms and Madelung constants

**Theta forms** (`theta_check.py`, `theta_check_output.txt`, tier X): verified against brute enumeration (n ≤ 1200, two values of τ,
agreement ≤ 7e-31). With th(k, a) = θ_k(0, e^{−πa}), e = th(3, 4τ), o = th(2, 4τ):
- cuprite (coords ×4): Θ = 2[th(3,16τ)³ + th(2,16τ)³] − th(2,4τ)³/2;
- perovskite (coords ×2): origin A: 2e³ + 4o³ − 6eo²; origin B: 4e³ + 2o³ − 6e²o; origin O: −2e(e − o)².

**EpsteinLib decomposition** validated against direct enumeration at s = 3 and 4 for all four cases (diff ≤ 3e-13 at s = 4).

**Madelung constants** (`madelung_check.py`, `madelung_check_output.txt`): two independent routes agree, and match the published
values quoted by Robles-Navarro & Schwerdtfeger, arXiv:2612.10574 (RS26) from L. Glasser, *Inorg. Chem.* 51 (2012) 2420–2424 (tier L):
- Cu₂O: RS26 eq. (157) reproduced as −2.9616501398926376 (paper: …314); ×(−3/2) = 4.4424752098 = Glasser's value.
- Our perovskite (A +2 corners, B +4 body centres, O −2 edges) **is** RS26's BaBiO₃ with formal charges; our own charge sums give
  the same constant, −9.9019744226717616, and ×(−5/2) = 24.7549360566794 = Glasser's value.
- **Finding (tier X, to be checked by the verifier):** RS26 eq. (159) prints M_BaBiO₃ = +9.90197442267176, but the sign must be
  negative: RS26 states M < 0 for a bound neutral structure (after eq. 147), and only M < 0 gives their own scaled 24.7549360566794.
  Two independent computations here give −9.9019744226717…; this looks like a sign typo in the preprint. Not reported to anyone.

Producer error during this check, kept for the record: the first version of route B had a spurious sign on the Cu-site potential
(M = −0.7776 instead of −2.9617); found by the comparison itself, fixed before any verdict.
