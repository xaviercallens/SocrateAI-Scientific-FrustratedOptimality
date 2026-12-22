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

## Stage B result (22 Dec 2026) — script verdict: NOT certified (enclosure radius above the coded tolerance)
Run: `B/f45b.py run i 6` (commit a360223, sha256 811975dc…c467), 6 shard workers, then `join`. Wall-clock 11:37 → 18:35 UTC
(≈ 7.0 h), 41.5 core-hours, 24,019 boundary pieces + 20 boxes, 944 elements, 0 failed. The dry-run projection (24 core-hours, 4.4 h)
was about 1.7× optimistic (timed on an idle CPU, run on a shared one). Output: `B/run_output.txt`, `B/f45b_results.json`.

| | CsCl | ZnS |
|---|---|---|
| Winding of Z on the boundary of W_X (ball) | midpoint 9.0000000075, radius 0.170 | midpoint 11.000000000, radius 0.170 |
| Stage-X zeros n | 9 | 11 |
| Coded test `|w − n| < 0.1` | **fail** | **fail** |
| Boxes (half-side 0.01) with winding 1 | 9/9 (radius ≤ 1e-12) | 11/11 (radius ≤ 1e-12) |
| Zeros whose box lies inside ±0.1·T | 6 (3 outside) | 11 |

- **Verdict of the frozen script: "NOT certified" for both crystals.** The only failing check is the tolerance 0.1 on the boundary
  winding, inherited from F40 and fixed in the code before the run. It is reported as is.
- **Observation (not a verdict):** each boundary enclosure is a ball of radius 0.170 < 0.5, so the only integer it contains is n
  (9 for CsCl, 11 for ZnS), and every box has winding exactly 1. Read with the rule "the winding is the unique integer in the ball",
  the stage-X lists would be complete and one zero per box. Adopting that rule after seeing the radius is a change of criterion: it
  needs a dated addendum decided by Xav and the verifier, not by the producer.
- **Where the radius comes from:** spread over all pieces (the ten largest elements carry 5–8 % of it), i.e. the Cauchy remainder
  M·q^{J+1}/(1−q) with q = 0.02/0.04 = 0.5 and J = 24, about 1e-4 rad per piece times ~8–16 thousand pieces. Halving the piece
  half-length to 0.01 (q = 0.25; allowed by the addendum's "≤ 0.02") would bring it near 1e-8 for about twice the pieces
  (≈ 80 core-hours, ≈ 14 h at today's CPU load). Not launched: decision for Xav.
- **Band edge:** the last ZnS zero (1.6231 + 359.36i) has a box offset in [0.0957, 0.0988]: inside ±0.1·T, but within 0.005 of the
  edge (reported as the addendum asks). One more box is within 0.01 of the edge: ZnS 1.7284 + 230.03i, offset in
  [−0.0937, −0.0906], inside the band. The three CsCl zeros outside the band are 0.017 to 0.064 beyond it.
- Stage B does not change the stage-X verdicts (ZnS 11/11 in band, H supported; CsCl 6/9, H refuted). Tier proposed: X, provisional.
  No tier set by the producer. Verification due: agy, then Xav.

Note added when merging into main (22 Dec 2026, by the producer of stage X, not by the session that ran stage B): the results file gives the
boundary-winding enclosure as a ball of radius **0.171** (Arb prints the radius rounded up: `[9e+0 +/- 0.171]`), while the text above
says 0.170. Either way the ball contains a single integer, so no conclusion changes. The infrastructure name and an internal directory
were removed from the instruction documents of this experiment before publication; they remain in the git history of the branch.
