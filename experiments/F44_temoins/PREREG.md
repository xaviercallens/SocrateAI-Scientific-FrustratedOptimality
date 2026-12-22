# F44 — exact witnesses for the Bohr-torus pipeline (PREREG, 21 Dec 2026)

Producer: Claude (Opus 5.5). Instructions: "CONSIGNE … famille cubique", axis P4. No tier is set by the producer.
Frozen by tag `prereg/F44` before any of the runs below. Changes only by dated addenda.

## Existing material (searched before writing)
- `rust/frustopt/src/bin/torus.rs` (F33/F42 search), `experiments/F42_smooth_torus/E1/check_cert42.py` (Arb checker, 3D only),
  `rust/zetascan` (float scanner), `repro/check_mellin_lemma.py`.
- New for F44 (commit 1f008d2): `torus_g` (copy of torus.rs with witness materials), zetascan kinds `naclscr:SEED`,
  `naclscrk:SEED`, `cb2dshift`; `repro/check_cubic_family_facts.py` (all starting facts replayed, ALL OK).
- Rough estimate already seen (f64 search, cap 2·10⁶ nodes, M = 13, N = 20000): cb2d certified at σ = 1.60, 1.50;
  E8 at 4.78, 4.60; lower values not finished in 60 s. Dominance thresholds: cb2d 1.6019, E8 4.7782, cb2dshift 2.1924.

## Witnesses
| ID | Series | True answer |
|---|---|---|
| W1 | cb2d: a(n) = (−1)ⁿ r₂(n) = (2^{1−s} − 1)·4ζ(s)β(s) | zero-free for σ > 1; zeros exactly at 1 + ikT₂ |
| W2 | cb2dshift: a(n) = r₂(n) (n odd), −3r₂(n) (n even) = (1 − 2^{2−s})·4ζ(s)β(s) | zeros exactly at 2 + ikT₂ (k ≠ 0), none with σ > 2 |
| W3 | E8: a(n) = 240σ₃(n/2) = 240·2^{−s}ζ(s)ζ(s−3) | zero-free for σ > 4 (Euler product) |
| W4 | NaCl with scrambled shell signs (seeds 1–5; variant keeping shells 1, 2) | negative witness for the beat alignment |
| W5 | EpsteinLib 0.6.2 (Buchheit–Busse–Gutendorf) at real s | independent evaluator |

T₂ = 2π/ln 2.

## Checker prerequisite (rule: hot loop > 20 s in Rust)
A Rust interval checker `cert_check_g` (outward-rounded f64 intervals of `interval.rs`) replaces the Python Arb checker for F44.
**Gate G0, before any F44 certificate is used:** on the archived F42 certificates it must reproduce, for CsCl [2.310, 2.315]
and ZnS [2.200, 2.205], the verdict, the slack to 6 digits, and the worst lower bound to 3 digits recorded in
`F42_smooth_torus/E1/verdicts/`; and it must reject (i) the drop-leaf mutant, (ii) the planted-coefficient mutant,
(iii) a certificate checked on a strip that is too wide; and (iv) reproduce the archived failure of ZnS [2.170, 2.175]. Failure of G0: no F44 verdict from it.

## Predictions (frozen)
Search budget as F42: M = 13, N = 20000, cap 2·10⁷ nodes, smooth + o2. σ_c = smallest σ of the ladder whose strip of width
0.005 is certified by search + `cert_check_g`. "Loss" = σ_c − true threshold.
- **W1**: ladder 1.50, 1.45, 1.40, 1.35, 1.30. Prediction σ_c ∈ [1.35, 1.50]; loss in [0.35, 0.50].
- **W3**: ladder 4.60, 4.55, 4.50, 4.45, 4.40. Prediction σ_c ∈ [4.45, 4.60]; loss in [0.45, 0.60].
- **W2 (soundness)**: (a) the f64 search at σ = 2.000 ends UNDECIDED; (b) `cert_check_g` rejects the best certificate of the
  ladder 2.15, 2.10, 2.05, 2.03 when asked for a strip containing σ = 2 ([1.995, σ_s]); (c) zetascan on 1.55 ≤ σ ≤ 2.30,
  t ≤ 146 finds the 16 zeros 2 + ikT₂ (k = 1…16) to 10⁻⁶ and no other zero; (d) prediction σ_c ∈ [2.03, 2.15].
- **W1/W2 zeros**: each of 1 + ikT₂ and 2 + ikT₂, k = 1, 2, 3, is certified simple by the Rouché lemma of the article,
  in Arb on the closed form (radius 10⁻⁸).
- **W4**: zetascan, window 1.55 ≤ σ ≤ 2.30, 0.5 ≤ t ≤ 146, grid 0.025 × 0.02, N = 100000; each zero re-evaluated at
  N = 400000 (kept if |Z| < 10⁻³ there). Positive control: unscrambled NaCl with the same settings returns the 7 zeros of
  Theorem 3 (bands k = 1, 4, 5, 8, 10, 11, 14). Statistic: x = zeros with |t/T₂ − round| ≤ 0.1, pooled over seeds 1–5 (all
  shells scrambled), n = total. **Witness passes if P(Bin(n, 0.2) ≥ x) > 0.01**, i.e. the alignment disappears. If n < 10:
  inconclusive, with the window. The variant keeping shells 1, 2 is descriptive only (no criterion); the sign of a(1)a(2)
  per seed is reported.
- **W5**: EpsteinLib against our values at s = 0.5 (NaCl, CsCl, ZnS Madelung: Mellin/F22c values), s = 2 and 3 (direct
  sums with tail bound), closed forms for cb2d and E8 (s = 1.5, 3 and s = 5, 6). Pass: relative difference < 10⁻⁹ where
  the reference error is < 10⁻¹¹; otherwise report the difference.

## Controls and non-vacuity
C1 planted mutants (above, G0); C2 tail formulas ≥ a rigorous lower bound of the true tail (as F42 C2), per material;
C3 the W4 scrambler keeps |a(n)| (unit test); C4 the positive control of W4. Any control failure: no verdict for that witness.

## What would count as failure
W1/W3: σ_c outside the predicted interval is reported as a prediction miss (not a method failure). W2(a) or W2(b) failing
is a soundness failure of the pipeline: everything certified with it is suspended. W4 failing (alignment survives
scrambling) is written as "H− refuted": the alignment would then not be specific to the NaCl sign structure.
