# F30 — result (2026-12-19; producer Claude, Sonnet 5.5; not independently verified; no tier promoted; proposed: B after a verifier)
Run at tag `prereg/F30` (`E1/e1_output.txt`, `E1/f30_results.json`, `E1/start.txt`, `E1/CMD.txt`), single run, no addendum; dry run `E1/dry_output.txt`. All controls pass (transformation 1e-89; direct lattice sums at s = 4 and 3 agree to 5e-14 and 6e-12; Z³ against its direct sum; negative control at a centre shifted by 1e-6: not certified, |F(c)| = 3.8e-7).

**HP1 holds.** Four zeros of the five-state order Z(s) = Σ cos(2π(x+y+2z)/5)|v|^(-2s), certified by Rouché in Arb (300 bits), each alone in a disc of radius 1e-8, Re s > 1.80 > 3/2 (R = 0.2; corrected 2026-12-20: the second zero has Re s = 1.8070, the earlier "1.88" was wrong, found by the cross-family verifier):
| zero | t / T₂ (T₂ = 2π/log 2) | distance to a half-integer | Rouché: left < right | \|F'\| |
|---|---|---|---|---|
| 2.3609096841 + 3.8895047199 i | 0.4291 | 0.071 | 3.37887e-14 < 3.84868e-9 | 0.38486817 |
| 1.8070096739 + 13.2361620835 i | 1.4602 | 0.040 | 1.56426e-13 < 4.54274e-9 | 0.45427397 |
| 1.9739546971 + 14.9741665627 i | 1.6519 | 0.152 | 6.70960e-14 < 5.17011e-9 | 0.51701106 |
| 1.8843540587 + 21.2567106823 i | 2.3450 | 0.155 | 9.48989e-14 < 6.05529e-9 | 0.60552927 |
Reading (post hoc, tier X): the F29 rule A for this order is (T₂, offset ½). The first two zeros sit at 0.07 and 0.04 of a half beat, the last two at 0.15: the alignment is a tendency, not an identity (mean 0.137 in F29), consistent with the stated weakness of the evidence.
Not certified: that these are the first zeros or all zeros; the other ≈ 44 pent2 zeros of F29; any zero of col, tri3 (none found) or pent (none found).
**Verification request.** Re-run `E1/f30_e1.py` at the tag; derive Θ and the Poisson dual Φ independently (flint's θ₃ convention e^(2πinz) was the bug caught by the first dry run); check the two tail bounds of PREREG §2 (7e^(-πt), 1.1e^(-6πu/25), and the Φ decay argument); recompute F at one centre by another route (Dirichlet series with N = 10⁶ at Re s = 1.9, or mpmath with the same formulas).
