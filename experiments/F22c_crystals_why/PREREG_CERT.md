# F22c-cert — Arb/Rouché certification of the first rebel zero of ZnS and CsCl (frozen 2026-12-18, tag `prereg/F22c-cert`)
Producer: Claude (Sonnet 5.5). The claimed centres are the float results of the handoff (`RESULT.md`, tier X). The received
`PREREG.md` (sha256 20429189…) is not modified. A verifier other than the producer is needed; tiers are Xav's.

## 1. Claim to test
- **HZ1.** Exactly one zero of Z_ZnS in |s − c| < 1e-8 around the Newton-refined 1.7617316271 + 12.3044394712 i, and exactly one
  zero of Z_CsCl around 1.8548841229 + 45.3097119727 i; both have Re > 3/2 (outside absolute convergence). Falsified if either
  Rouché test fails (then: nothing certified, reported as such).
- Non-claim: that these are the first zeros, or all zeros, of the two functions; anything about the Re s = 2.0105 zero.

## 2. Method (script `E1/f22c_e1.py`)
Same route as F22b (no shell enumeration): Λ(s) = π^−s Γ(s) Z(s) = ∫₁^∞ [t^(s−1)(Θ(t) − 1) + t^(−s−1)Θ(1/t)] dt − 1/s, Θ from
Jacobi theta constants (formulas and derivation in the script's docstring: CsCl Θ = θ3(4t)³ − θ2(4t)³; ZnS
Θ = (θ3(4t)³ + θ4(4t)³ − θ2(4t)³)/2; Θ(1/t) by θ3(4/t) = √(t/4)θ3(t/4), θ4(4/t) = √(t/4)θ2(t/4), θ2(4/t) = √(t/4)θ4(t/4)).
Integral on [1, 200] by `acb.integral`; tail > 200 bounded by 80·200⁴·exp(−π·200/4): for t ≥ 200 and Re s in [−0.9, 4.5],
|t^(s−1)(Θ − 1)| ≤ 10 t^3.5 e^(−4πt) and |t^(−s−1)Θ(1/t)| ≤ (15/8) t^(1/2+0.9)... ≤ 40 t^4 e^(−πt/4) (bounds of θ3³ − 1 ≤ 7.5q and θ3³ − θ4³ ≤ 15q
for nome q ≤ 0.1). Rouché exactly as F22b PREREG §3 (R = 0.2, r = 1e-8, e = 1e-10, majorant M = Z³ zeta at Re c − R > 3/2).
The centre is first refined by 3 Newton steps in Arb (a search aid: the certificate is for the refined centre).

## 3. Controls (any failure: no verdict, exit code 2 by `repro/prereg_guard.py`)
PI; C1, C2: Madelung constants of CsCl (1.762674773…) and ZnS (1.638055053…), α = −√3 Z(1/2), to 1e-9; C3: Θ(1/t) by the
transformation equals the definition at t = 2.3 and 7.1 (to 1e-50); C4: direct lattice sums at s = 4 (cube |X_i| ≤ 60) against
the theta formula (3e-8); C5 (negative): the same Rouché test at 1.9 + 12.3 i (ZnS) must NOT certify.
The dry run (all controls except C5, no zero evaluated) is archived in `E1/dry_output.txt`: all pass.
Budget 30 min. Command: `flock … taskset -c 2,3 nice -n 19 … python3 -I E1/f22c_e1.py /mnt/data/xdev-cache/f22c/e1_results.json`.

## Addendum 1 (2026-12-18, before re-run; after first-filter verification VERIFY_cert.md)
Two lemma errors found by the verifier; the first run's certificates are NOT claimed. Corrections (no change of claim or thresholds):
(a) Tail: for ZnS, Θ(1/t) contains ½θ2(t/4)³ ≈ 4e^(−3πt/16), slower than e^(−πt/4). New tail, both crystals: for t ≥ 200, Re s ∈ [−0.9, 4.5],
|integrand| ≤ 20 t² e^(−3πt/16), so TAIL = 100·T³·e^(−3πT/16) (generous; ≈ 1e-43).
(b) Majorant "z3": must be the true Z³ zeta (X∈Z³, nome e^(−πt|X|²)): Θ = θ3(t)³ and the F22b formula Λ = −1/s − 1/(3/2−s) + ∫₁^∞ (t^(s−1) + t^(1/2−s))(Θ−1)dt.
New control C6: Z³ at s = 4 against the direct lattice sum (cube 60, 3e-8) and ≥ the |ZnS|, |CsCl| values there. C5 negative control: start 1.9+12.3i is replaced by
the claimed-centre test at c + 1e-6 (no Newton step), which must fail.
