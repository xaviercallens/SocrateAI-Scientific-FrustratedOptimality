# F37 pilot result (2026-12-19; tag `prereg/F37p`; single run, one core, 98 min): the frozen prediction holds for 0 ≤ t ≤ 3.1·T₂ ≈ 28.1, σ ∈ [1.55, 2.30]
Tier B **proposed** (a verifier other than the producer is owed; cross-family check owed). Nothing set.
Certified windings of Z_NaCl on the boundary of each rectangle (Taylor-model pieces, degree 16, T = 120, 500 bits; `E1/run_output.txt`, `E1/pilot_results.json`):
| rectangle | t-range (units of T₂) | zeros (winding) | predicted |
|---|---|---|---|
| B₀ | [−0.1, 0.1] | 0 (± 1.9e-6) | 0 |
| G₀ | [0.1, 0.9] | 0 (± 3.8e-6) | 0 |
| B₁ | [0.9, 1.1] | 1 (1.00000 ± 2.2e-6) | 1 |
| G₁ | [1.1, 1.9] | 0 (± 3.5e-6) | 0 |
| B₂ | [1.9, 2.1] | 0 (± 3.3e-6) | 0 |
| G₂ | [2.1, 2.9] | 0 (± 4.0e-6) | 0 |
| B₃ | [2.9, 3.1] | 0 (± 2.4e-6) | 0 |
Reading: in this window, Z_NaCl has no zero with 1.55 ≤ Re s ≤ 2.30 outside the band around t = T₂ (that is, at distance more than 0.1·T₂ from the beats 0, T₂, 2T₂, 3T₂ with the real-axis beat k=0 empty), and exactly one zero, the one certified in F22b (1.7520974 + 9.4164571 i, offset 0.039·T₂ from T₂), inside the first band. Every boundary piece was accepted (no failed piece, no depth limit hit), so each of the 7 rectangle boundaries is zero-free. Σ of the seven windings = 1 (C3).
Reading with care: the window contains one zero; this is a **single instance** of the beat law (k = 1), not a test of it for larger k (the floating scan's zeros at t ≈ 36.2, 45.3, 72.1, 90.7, 99.8 are outside the window; extending to t ≤ 100 is a separate, costlier round). Not claimed: anything about σ > 2.30, σ < 1.55, t beyond 28.1, other crystals, why the law holds. Not a new method in itself (Taylor model + argument principle); the certificate on this object is what is archived. Literature: HARMONIC.md; no novelty claimed.
Controls: PI pass; C0 (coefficient 0 equals the independent point evaluation) pass; C1 (B₁ = 1) pass; C3 pass; C2 (planted zero in G₀ must give winding 1) pass: winding 1.0000 ± 2.3e-5 (`E1/run_output.txt`, 23 min).
Verification request: re-derive the Taylor remainder (Cauchy on r = 0.04 with |Z| ≤ ζ_{Z³}(1.51) ≈ 632, q = ρ/r ≤ 0.25, degree 16), re-run one boundary piece with independent code, and check that piece acceptance (|P| ≥ 4·remainder, ball radius < |mid|/2) implies the arg bound used (|arg(Z/P)| ≤ 2·ratio).

**Reserve (added 2026-12-19, night).** The frozen prediction came from a floating-point scan (`scan_nacl.txt`). This run certifies that scan and the alignment within 0.1·T₂; it is **not** an out-of-sample test of the beat law, and 6 of 12 bands are empty. The out-of-sample test is a separate round (window 100.6 < t ≤ 200, prediction frozen without scanning it first), queued after F39.
