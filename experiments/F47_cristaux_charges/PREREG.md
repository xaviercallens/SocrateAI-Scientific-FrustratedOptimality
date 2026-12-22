# F47 — P1 step 2: cuprite and ideal cubic perovskite (PREREG, 22 Dec 2026)

Producer: Claude (Opus 5.5). Frozen by tag `prereg/F47`. No tier set by the producer. Stage X (f64 Bohr-torus search) now; stage B
waits for agy's `cert_check_g`. Already seen: `facts_output.txt`, `dominance_output.txt` (thresholds below), a smoke test at σ = 2.5.

Charges (integer weights seen from the origin ion): cuprite O origin, coordinates ×4, O +2, Cu −1; perovskite coordinates ×2,
A +2, B +4, O −2, origins A, B, O. Tails: tail_Z3 × max|q| (2 for cuprite, 4 for perovskite).

| case | dominance | target σ_T (= dominance − 0.05) |
|---|---|---|
| cuprite (O) | 2.1536 | 2.10 |
| perovskite A | 2.5009 | 2.45 |
| perovskite B | 2.0208 | 1.97 |
| perovskite O | 2.0638 | 2.01 |

Search: `torus_g` M = 13, N = 20000, cap 2·10⁷, smooth o2, at σ_T, then an exploratory ladder by steps of 0.05 until the first
UNDECIDED (exploration, no prediction). Prediction: each target is reached (NaCl, CsCl, ZnS, cs, bcc, fcc all reached theirs).
Fluorite is not searched: its sum is 4 × the zinc-blende sum (F38 addendum 4).
