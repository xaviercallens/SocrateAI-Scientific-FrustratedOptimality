# RETRACTIONS.md — claims withdrawn or corrected (kept visible; model: Agora-Physique-Cinetique `RETRACTIONS.md`)
| ID | Date | What was claimed | Why withdrawn or corrected | Where |
|---|---|---|---|---|
| R1 | 2026-12-18 | F22c-cert first run: zeros of ZnS and CsCl certified | tail bound and the Z³ majorant were wrong (found by the first-filter verifier); re-run after addendum 1 certified them again | `experiments/F22c_crystals_why/VERIFY_cert.md`, tag `prereg/F22c-cert-a1` |
| R2 | 2026-12-19 | F29: zeros analysed in σ ∈ [1.5, 2.6] | the frozen window is [1.55, 2.25]; verdicts unchanged but the counts were restated | `experiments/F29_harmonic_holdout/RESULT.md` |
| R3 | 2026-12-19 | F29: col decisive test, rule A fits better than rule B | the test failed: A and B fit equally; the music-interval rule is NOT presented as a result | `RESULT.md`, README |
| R4 | 2026-12-19 | F28 `analyse.py`: p ≈ 0.02 for nacl+cscl | the shipped script tests the fractional part, not the claim; the matching test gives p ≈ 1e-7 | `experiments/F28_harmonic_octave/README.md` |
| R5 | 2026-12-19 | F33 first run: NaCl strips certified (planned) | not certified: padding preregistered too small; fixed by a post hoc, disclosed addendum | `experiments/F33_torus_cert/RESULT.md` |
| R6 | 2026-12-19 | F37 first draft: 2-D ball exclusion | infeasible (ball evaluation inflates |Z| by 1e5 to 1e12); never frozen; replaced by the Taylor/argument-principle pilot | `experiments/F37_harmonic_localisation/DRY_FINDING.md`, LL-27 |
| R7 | 2026-12-19 | F34: CsCl and ZnS torus half-planes | nothing certified in two preregistered runs | `experiments/F34_ionic_cert/RESULT.md` |
| R8 | 2026-12-20 | F41: diamond covered by `Harmonic.ZeroCountTwoSided` (linear zero count), as in F38 | the module needs f 1 ≠ 0; diamond starts at n₄ = 3 (found by the cross-family verifier); diamond keeps only relative density | `experiments/F41_diamond_dominance/RESULT.md` |
| R9 | 2026-12-20 | `lean/ArgBound/Q5.lean` applies once F18's certified inequality holds (README, CERTIFICATION) | its hypothesis `hA` uses arcsin on inert primes, F18 certified arctan; `hA` is false at F18's thresholds 1.1323–1.150 (true from ≈ 1.1504); the docs also omitted `1 < Re s` (found by the cross-family verifier, batch 1) | `README.md`, `lean/CERTIFICATION.md` |
