# F37 dry-run finding (2026-12-19): the preregistered method is infeasible as designed; **nothing was frozen, nothing was launched**
`PREREG.md` here is a DRAFT (no tag `prereg/F37`). Probe: `E1/ball_timing_probe.py` (python-flint, prec 400 and 160), Z_NaCl(s) at s ≈ 1.8 + 20i by the F22b theta route, input given as a ball of radius ρ:
| ρ | enclosure of |Z| (true value ≈ 7.4) | time |
|---|---|---|
| 0 | [7.36 ± 8e-4] | 0.07 s |
| 1e-6 | up to 4e5 | 0.04 s |
| 1e-2 | up to 5e9 | 0.04 s |
| 1e-1 | up to 3e11 | 0.04 s |
Cause: Λ(s) = π^{-s}Γ(s)Z(s) is tiny (≈ e^{-π t/2}) while −1/s and the integral are O(1) and cancel; naive ball propagation of an input width ρ keeps an O(ρ) absolute error on O(1) terms, so the relative error on Λ is ρ·e^{π t/2}, worse with t (1e-30·... at t = 100). Consequences: (i) HL1 by 2-D box evaluation cannot certify boxes of any useful size (the leaf side would have to be ≲ e^{-π t/2}); the dry slice (4000 nodes) did not finish in 25 min; (ii) the same holds for HL2's segment evaluations. The two controls that passed (PI, C0 direct-series comparison at σ=3) concern point evaluations only.
Options (each needs a new preregistration, not an addendum): (a) Taylor models: certified expansion of Λ at the centre using point integrals of log^j t ·(…) with the remainder bounded through |t^{s-1}| = t^{σ-1} (independent of Im s), degree J ~ 30 for t ≤ 100, then Z = Λ·π^s/Γ(s) handled by a separate certified expansion of 1/Γ; cost about 1 s per box, hence boxes of side ≳ 0.01 and 10^5 to 10^6 boxes: days on one core. (b) Replace the 2-D exclusion by the argument principle on the 12 rectangles (1-D boundaries, winding 0 on each gap ⇒ no zero; totals reconcile with F22b/F29 scans), with the same Taylor-model segments. (c) Reduce the pilot to t ≤ 30 (k ≤ 3, one expected zero at t ≈ 9.4) to test the pipeline before any larger window.
Lesson candidate (LL-27): test a certified evaluator **on a ball** (not only at points) before preregistering a box method, and time it; cancellation hides in the normalising factor.
