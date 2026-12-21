# F45 — beat alignment of CsCl and zinc-blende zeros, out of sample (PREREG, 21 Dec 2026)

Producer: Claude (Opus 5.5). Axis P2 of the "cubic family" instructions. Frozen by tag `prereg/F45` before any computation
in the test windows. Changes only by dated addenda. No tier set by the producer.

## Known before writing (declared)
See `HANDOFF.md`: F22c float zeros t ≤ 200 were read (in-band fractions CsCl 4/7, ZnS 11/13); F44 W4 (phase follows the
sign of a(1)a(2)); in-sample three-shell estimate (Spearman 0.76, n = 15). No CsCl/ZnS data above t = 200 exists in the repo.

## Hypothesis H
For X ∈ {CsCl, ZnS}, zeros of Z_X in W_X lie within 0.1·T_X of a multiple of T_X.
T_CsCl = 2π/ln(4/3) = 21.8407259571, T_ZnS = 2π/ln(8/3) = 6.40599297776 (first two shells of opposite signs).

## Windows
W_CsCl: 1.55 ≤ σ ≤ 2.31, 200 ≤ t ≤ 500. W_ZnS: 1.55 ≤ σ ≤ 2.20, 200 ≤ t ≤ 360.
(Above 2.31 and 2.20 the half-planes of F42 are zero-free.) Expected about 10 zeros each (F22c density).

## Stage X (float)
`rust/zetascan` (commit of this PREREG): `scan` on the window, grid 0.025 × 0.02, N = 100000; each zero re-evaluated at
N = 400000 (`evalmany`), kept if |Z| < 10⁻³; dropped minima are listed and a sensitivity count including them is reported.

## Primary criterion (per crystal)
x = kept zeros with |t/T − round(t/T)| ≤ 0.1, n = kept zeros. **H supported for X if P(Bin(n, 0.2) ≥ x) < 10⁻³;
H refuted for X otherwise; inconclusive if n < 8.** The full list of offsets is reported.

## Secondary criteria
1. Three-shell model: P3 = Σ_{i≤3} a_i n_i^{−s} (CsCl (3,−8),(4,6),(8,12); ZnS (3,−4),(8,12),(11,−12)); Newton on P3 from
   each kept zero (mpmath findroot); predicted offset from Im of the root. Pooled Spearman ρ ≥ 0.5 with one-sided
   permutation p < 0.01 (10⁴ permutations, seed 45). Newton failures counted and excluded.
2. Wrong period (negative): same zeros with T' = 2π/ln 2; expected P(Bin ≥ x') > 0.01.

## Stage B (completeness)
Certified count by the argument principle in Arb on each window. The evaluator (theta–Mellin, CsCl and ZnS) and its dry run
come first; if the projected cost exceeds 72 h on one core, stage B is deferred and the verdict stays "X, provisional".

## Controls
C1 positive: NaCl with the same stage-X settings returns the 7 zeros of Theorem 3. C2 the F22c zeros t ≤ 200 are
recovered by the same scan. Any control failure: no verdict.
