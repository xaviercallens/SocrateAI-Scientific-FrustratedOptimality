# F45 — RESULT, stage X (21 Dec 2026)

Producer: Claude (Opus 5.5). PREREG `PREREG.md`, tag `prereg/F45` (sha256 96d11d89…), unchanged. **Tier proposed: X, provisional**
(stage B, the certified count, is not done). No tier set by the producer. Verification due: agy V2, then Xav.
Output: `X/x_output.txt` (script `X/x_analyse.py`, scans `X/scans/`).

## Controls
C1 (NaCl, Theorem 3 zeros): pass, 7 zeros in bands 1, 4, 5, 8, 10, 11, 14. C2 (F22c zeros t ≤ 200 recovered): CsCl 7/7, ZnS 13/13.
No zero was dropped by the |Z| < 10⁻³ re-evaluation filter.

## Primary criterion
| Crystal | window | n | in ±0.1·T | P(Bin(n, 0.2) ≥ x) | preregistered verdict |
|---|---|---|---|---|---|
| ZnS | σ ∈ [1.55, 2.20], t ∈ [200, 360] | 11 | 11 | 2.1·10⁻⁸ | **H supported** |
| CsCl | σ ∈ [1.55, 2.31], t ∈ [200, 500] | 9 | 6 | 3.1·10⁻³ | **H refuted** (threshold 10⁻³) |
CsCl offsets: +0.027, +0.164, +0.079, −0.047, +0.006, −0.128, +0.084, +0.117, +0.004 (three outside the band, all within 0.17).

## Secondary criteria
- Three-shell model: Spearman ρ = 0.418, permutation p = 0.055 (n = 16, 4 Newton failures) ⇒ **not supported**
  (in-sample estimate was 0.76).
- Wrong period 2π/ln 2: ZnS 4/11, P = 0.16 (as expected). **CsCl 7/9, P = 3·10⁻⁴: the negative control fails.** Reading (post hoc):
  CsCl has shells 4 and 8 (a(4) = 6, a(8) = 12) whose ratio is 2, so 2π/ln 2 is also a beat period of CsCl; the "wrong" period was
  badly chosen in the PREREG. For CsCl the band statistic therefore does not single out T_CsCl.

## Stage B
Not done. Cost probe `B/probe_cost.py` (dry run): the Mellin–theta evaluator reproduces Z_CsCl(2) and |Z| at t ≈ 45, but returns
absurd magnitudes at t = 200 and 500 (|Z| ≈ 10⁷⁶, 10²⁸⁰): truncation/cancellation not handled. The evaluator has to be fixed
before any cost estimate; the verdicts above stay X, provisional.

## Addendum (21 Dec 2026, later) — stage-B evaluator fixed, cost gate
Cause of the absurd values: integrals cut at τ = 40 with no tail, while Λ(s) ~ e^{−πt/2}; cutting at t/2 + 30 fixes it
(`B/probe_cost.py`). Check against zetascan (N = 4·10⁵): |Z_CsCl(1.8 + 200i)| = 1.2013 (Arb) vs 1.201; at t = 500: 0.34351 vs 0.3435;
at t = 45.31: 0.062340 vs 0.06234. Rigorous tail balls are still to be added. Cost: 0.6 s per value at t = 200 (600 bits), 4.4 s at
t = 500 (1300 bits). Rough projection with F40-type Taylor pieces (17 coefficients per piece, piece count scaled from F40's 802 for a
height of 46): about 5000 pieces for CsCl and 2800 for ZnS, i.e. of the order of 10⁵ s per crystal (≈ 100 h in total).
**This exceeds the preregistered 72 h gate: stage B is deferred, the verdicts stay "X, provisional".** Cheaper options to decide
(Xav): certify ZnS only (≈ 1/3 of the cost), or the zeros' neighbourhoods by Rouché plus the empty bands only.
