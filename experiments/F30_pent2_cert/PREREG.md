# F30 — Arb/Rouché certification of four zeros of the five-state order `pent2` (frozen 2026-12-19, tag `prereg/F30`)
Producer: Claude (Sonnet 5.5). Verifier: to be designated (same-family first filter, then cross-family). Tier X claims become B only after a verifier other than the producer; no tier set here.

**Prior search** (LL-20 §4, LL-26 §2): the zeros of `pent2` come from F29 (float scan, `experiments/F29_harmonic_holdout/pilot_pent2.json`); the method is F22c-cert (theta constants + Rouché) with a flint-convention fix; literature (`experiments/LIT_REVIEW_2026-12/HARMONIC.md`) knows no certified zero of a 5-state charge order. Nothing claimed as new beyond the certificates themselves.

## 1. Claim
HP1. The Dirichlet series Z(s) = Σ_{v∈Z³∖0} cos(2π(x+y+2z)/5)|v|^{-2s} (neutral order, abscissa 3/2) has exactly one zero in a disc of radius 1e-8 around each Newton-refined centre starting from the float candidates
2.3609 + 3.890i, 1.807 + 13.236i, 1.974 + 14.974i, 1.8844 + 21.257i (all with Re > 1.7 > 3/2). Falsified if a Rouché test fails (then: nothing certified for that candidate).
Non-claims: these are the first zeros (the lowest candidate is at t = 3.89); that there are no other zeros; anything about the alignment rule.

## 2. Method (`E1/f30_e1.py`)
c(v) = Re e^{2πi(x+y+2z)/5}. Θ(t) = Σ_v c(v)e^{-πt|v|²} = ϑ₁(t)²ϑ₂(t), ϑ_a(t) = Σ_n e^{2πian/5}e^{-πtn²} (real) = θ₃(z = a/5 | it) in flint's convention θ₃(z|τ) = Σ q^{n²}e^{2πinz}.
Poisson: ϑ_a(1/u) = u^{1/2} Σ_m e^{-πu(m+a/5)²}, so Θ(1/u) = u^{3/2}Φ(u), Φ(u) = Π_j Σ_m e^{-πu(m+a_j/5)²}, a = (1,1,2); Σ_m e^{-πu(m+b)²} = e^{-πub²}θ₃(z = iub | iu).
Mellin: Λ(s) = π^{-s}Γ(s)Z(s) = ∫₁^∞ t^{s-1}(Θ−1)dt + ∫₁^∞ u^{1/2−s}Φ(u)du − 1/s (the second term replaces the pole term: Φ has no constant term because no shift a_j/5 is an integer; neutrality Σc = 0 over a period).
Tails beyond T = 100, for 1.3 ≤ Re s ≤ 4.5: (i) |Θ−1| ≤ ϑ₃(t)³ − 1 ≤ 7e^{-πt} (|c| ≤ 1; q = e^{-πt} ≤ e^{-100π}), integral ≤ 10T⁴e^{-πT}; (ii) Φ(u) ≤ 1.1e^{-6πu/25} for u ≥ 100 (nearest shifts 1/5, 1/5, 2/5 give exponent (1+1+4)/25; the other terms are smaller by e^{-πu·0.2} or more), integral ≤ 1.5e^{-6πT/25}. Total TAIL ≈ 1e-33 enclosed in both real and imaginary parts.
Rouché as in F22b PREREG §3: R = min(0.2, Re c − 1.55), r = 1e-8, e = 1e-10, majorant M = Z³ zeta at Re c − R (`z3` branch of the script, validated by control C3 against a direct sum). Centres refined by 3 Newton steps in Arb (search aid; the certificate is for the refined centre).

## 3. Controls (any failure: exit 2, no verdict; `repro/prereg_guard.py`)
PI; C1 transformation Θ(1/t) vs the definition at t = 2.3, 7.1 (1e-50); C2 direct lattice sums (cube 60) at s = 4 (3e-8) and s = 3 (2e-5) against the theta formula; C3 Z³ against its direct sum at s = 4 and majoration of |Z_pent2(4)|; C4 each refined centre within 2e-3 of the float candidate; C5 the test at a centre shifted by 1e-6 must NOT certify. Dry run `E1/dry_output.txt` (all controls except C4, C5): pass (a first dry run failed C1/C2: flint's theta convention e^{2πinz}, fixed before any zero was evaluated).
Budget 30 min. Command: `flock … taskset -c 2,3 nice -n 19 timeout 1800 …/venv-arb/bin/python3 -I E1/f30_e1.py /mnt/data/xdev-cache/f22c/f30_results.json` (`E1/CMD.txt`).
