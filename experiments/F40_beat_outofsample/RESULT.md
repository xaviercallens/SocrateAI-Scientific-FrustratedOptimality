# F40 result (2026-12-20): **NO VERDICT**. The planted-zero control C2 failed (winding 2, expected 1)
Producer: Claude. Tag `prereg/F40`. Run: `E1/run_all.sh` under the shared lock, 59,452 s for the census plus the planted control (`E1/run_output.txt`).
**Rule applied.** The PREREG says "Controls (failure ⇒ NO VERDICT)". C2 required the winding of G13, with a planted zero at 2 + 122.4i, to be 1 within 0.1. It came out **2.0000 ± 1.15e-5**. F40 therefore makes **no claim**: neither the alignment prediction nor the count is established by this run.
**What was computed (reported, not claimed).** PI and C3 passed. Gap windings G11, G12, G13, G14, G15: 0 (each ± 4e-6). Band windings: B12, B13, B15, B16: 0; B14: 1.00000 ± 2.8e-6. Total over the window: 1.0000 ± 2.9e-5.
**Diagnosis (not a rescue).** The planted function is g(s) = Z(s) + ε·1.3^(−s), with ε = −Z(s₀)·1.3^(s₀), so g(s₀) = 0. Its added term, |Z(s₀)|·1.3^(2−σ), is of the same size as |Z| on G13. Nothing in the design forces g to have exactly one zero in the rectangle. A certified winding of 2 means g has a second zero there (if the code is right), so the expectation "1" was badly designed. In the F37 pilot the same construction happened to give 1. This is the likeliest reading, but it is not verified: the second zero of g has not been located.
**What would settle it (a new preregistration, not done).**
- Option (a): a planted control with exactly one zero guaranteed by Rouché. Example: g(s) = Z(s) − Z(s₀) + K(s − s₀) with K·dist(s₀, ∂G13) > 2·M, which makes the winding 1 by construction (it tests the counting machinery, more weakly than intended).
- Option (b): certify the location of g's second zero, which would show the instrument counted correctly.
Either one needs an addendum frozen before it runs. The census itself need not be rerun: its pieces are checkpointed.
**Consequence for F35:** inconclusive by F35's own rule (see `../F35_jessen_density/RESULT.md`).

## Addendum 1 result (2026-12-21): C2b passed, **prediction not refuted: every gap G11–G15 is zero-free**
Replacement control C2b, frozen before it ran (`prereg/F40-a1`): g = Z·(s − s₀)/(s − s₁). Output: `E1/c2b_output.txt`, `f40.py` sha256 printed, unchanged since `prereg/F40`; 802 pieces, 7,259 s, 2026-12-21. **winding(g, G13) = 1.0000 ± 2.8e-5; minus the census value of Z on G13 = 1.0000 ± 3.2e-5 ⇒ pass.**
Rule of the addendum: C2 is replaced by C2b, and F40 is judged on the census already computed (not rerun, not changed).
- **Frozen alignment prediction:** every gap rectangle G11, G12, G13, G14, G15 has winding 0 (each ± 4e-6). **The prediction holds in this window**: every zero of charged NaCl with 1.55 ≤ σ ≤ 2.30 and 11.1·T₂ < t ≤ 16.1·T₂ lies within 0.1·T₂ of a multiple of T₂.
- **Reported, not predicted:** one zero in the window, in B14; the other bands are empty.
- **Tier B proposed** (Arb, argument principle), pending a verifier other than the producer.
**Reserves.**
- The control was redesigned after the first one failed. This is disclosed: the addendum and its rule were frozen before C2b ran, and the census itself was untouched.
- C2b is a single positive control; there is no negative witness.
- Alignment is certified in this window only (t ≈ 100.6 to 146); it is not a law for all t.
- With a single zero in the window, the alignment test has little power: it certifies empty gaps rather than many aligned zeros.
