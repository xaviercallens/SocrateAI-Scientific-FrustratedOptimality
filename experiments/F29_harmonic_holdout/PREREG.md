# F29 — hold-out test of the "interval rule" on new charge orders (preregistration, frozen 2026-12-19 before any zero with t in [150, 400])
Producer: Claude (Sonnet 5.5). Verifier: to be designated (first filter: a same-family agent; cross-family check owed). Tier X (float, heuristic truncation). No tier promoted.

**Prior search** (LL-20 §4, LL-26 §2). Harmonie 1-3 (handoff 2026-12-19, `experiments/F28_harmonie_octave`): zeros of NaCl, CsCl, ZnS lie near t = kT with T = 2π/log(n₂/n₁), (n₁,n₂) the first two shells of opposite charge. All of it was found after seeing data (post hoc). The five certified zeros of F22b/F22c are within 0.08 of kT (opposite signs) or (k+½)T (diamond, same signs): computed in `RESULT.md`, not independent either. Literature: not searched here beyond the handoff's note; no novelty claimed.

## Rule A (new, general; frozen now)
Let a(n) be the Dirichlet coefficients, n₁ < n₂ the first two shells with a(n) ≠ 0, T_A = 2π/log(n₂/n₁), offset o = 0 if a(n₁)a(n₂) < 0 and 1/2 if a(n₁)a(n₂) > 0. Prediction: zero heights t satisfy t/T_A ≈ o (mod 1). Reason (hand argument, tier C, not a proof): two dominant partials of pitch log n; Lean theorems `two_layer_zero_iff` and `two_layer_zero_iff_same` (lean/Harmonic).
## Rule B (Harmonie's): first shell n₁ and the first later shell n_B of opposite sign to a(n₁): T_B = 2π/log(n_B/n₁), offset 0. Same as A when n₂ is of opposite sign.

## Materials (charge c(x,y,z), integers, Z³; norm n = x²+y²+z²; all neutral)
nacl (-1)^(x+y+z) control; col (-1)^(x+y); pent2 cos(2π(x+y+2z)/5); tri3 cos(2π(x+y+z)/3); pent cos(2π(x+2y+3z)/5).
Pilot (t < 150, σ ∈ [1.55, 2.3], exploratory, `pilot_*.json`): nacl 9 zeros; col 20; pent2 36; tri3 0; pent 0.
Shells: nacl (1,−6)(2,12); col (1,−2)(2,−4)(3,8): A = (T=2π/log 2 = 9.065, o = ½), B = (T=2π/log 3 = 5.719, o = 0) — A and B DISAGREE; pent2 (1,−0.38)(2,−1.62): A = (9.065, ½).

## Window and predictions (hold-out: t ∈ [150, 400], σ ∈ [1.55, 2.25]; scanner `harm.py`, N = 2·10⁴ for the scan, 2·10⁵ for Newton)
- P0 (control): nacl, rule A (= B), mean distance < 0.10.
- P1 (decisive): col, mean distance to A < 0.15 AND at least 0.03 smaller than to B. Reverse (B better by 0.03) refutes A for col.
- P2: pent2, mean distance to A < 0.15 (otherwise A is refuted for 5-state orders).
- P3 (absence, with its window, LL-22): tri3 and pent have NO zero with σ ≥ 1.55 for t ∈ [150, 400]. Falsified by one zero. (Power: nacl has ≥ 20 zeros in the window; the pilot windows t < 150 already had 0 for both.)
- Minimum 8 zeros per material, else "inconclusive". Significance: KS test of 2·distance against uniform, p < 0.01 (one pre-specified rule per material, no best-of choice). T₂, T₃ are reported as rivals.
Failure of P0: scanner untrustworthy, no verdict. Truncation error: heuristic |s|N^(1/2−σ), stated, not a bound.
Command: `OMP_NUM_THREADS=1 taskset -c 2,3 nice -n 19 python3 -I harm.py <mat> 150 400 hold_<mat>.json`, then `python3 -I analyse29.py .`.
