# F22 — crystal zeta functions: independent re-certification of three rebel zeros (preregistration)

Date: 2026-12-18. Producer: Claude (Fable 5.2). Requested by Xav (plan step 3; "use the documents in Downloads").
Frozen at tag `prereg/F22` with `E1/f22_e1.py` before any run. No tier promoted by the producer.

## 0. What is being re-checked
`~/Downloads/LatticeSolver.zip` (another Claude session, 17-18 Dec 2026, not in this repo; sha256 of the zip recorded
in `LOG.md`) claims in `program/CLAIMS.psv` B-005/B-006: Madelung constants enclosed by Arb, and exactly one zero in
the disc of radius 1e-8 around 1.75209738616538 + 9.41645709877172 i (charged NaCl), 1.73678582972512 +
16.34842021871 i and 1.77530332831049 + 22.21757713108 i (diamond), all with Re s > 3/2, with the note "producer =
verifier (same model): independent re-run needed". The producer of F22 has READ their scripts (`certify/zeta3d.py`,
`certify_zeros.py`, `certify_rouche.py`: shell enumeration + incomplete gamma functions) and does not run or import
them. Independence here is by method, not by ignorance: F22 uses Jacobi theta constants and a rigorous integral.

## 1. Objects (units of Z³)
- Charged NaCl: F(s) = Σ_{x∈Z³, x≠0} (−1)^{x1+x2+x3} |x|^{−2s} (their `2Z(D3) − Z(Z3)`).
- Diamond: F(s) = Σ |x|^{−2s} over x ≠ 0 in D3 ∪ (D3 + (½,½,½)), D3 = even-sum integer vectors (their
  `Z(D3) + (Z(BCC) − Z(Z3))/2`).
Both converge absolutely for Re s > 3/2 only; "rebel zero" = zero with Re s > 3/2.

## 2. Evaluation (producer's derivation, Tier C until checked)
With q = e^{−πt}: Σ_x (−1)^{…} q^{|x|²} = θ4³; diamond Θ = (θ3³ + θ4³ + θ2³)/2; Jacobi: θ3(1/t) = t^{1/2}θ3(t),
θ4(1/t) = t^{1/2}θ2(t). Hence, Λ(s) := π^{−s}Γ(s)F(s),
- NaCl: Λ(s) = −1/s + ∫_1^∞ [t^{s−1}(θ4³ − 1) + t^{1/2−s}θ2³] dt;
- diamond: Θ(1/t) = t^{3/2}Θ(t) (the diamond packing is formally self-dual), Λ(s) = −1/s − 1/(3/2 − s) +
  ∫_1^∞ (t^{s−1} + t^{1/2−s})(Θ − 1) dt; so Λ_diam(s) = Λ_diam(3/2 − s).
∫_1^T by `acb.integral` (rigorous), T = 80; tail: for t ≥ 1, |θ3³ − 1|, |θ4³ − 1| ≤ 7q and θ2³ ≤ 9q^{3/4}, exponents of
t have real part ≤ 2 (asserted: −0.9 < Re s < 3), t² ≤ e^{πt/4} for t ≥ 80, so |tail| ≤ 24·(2/π)e^{−πT/2} ≤ 16e^{−πT/2}.

## 3. Certification of a zero (Rouché)
c = the centre claimed in CLAIMS.psv (as a decimal), R = 0.2, r = 1e-8, e = 1e-10. M := F_abs(Re c − R) ≥ |F| on
|s − c| ≤ R (absolute Dirichlet series at real argument > 3/2; F_abs = Z³ zeta for NaCl, diamond itself for diamond).
D := (F(c+e) − F(c−e))/(2e), |F′(c) − D| ≤ e²M/(R−e)³ (Cauchy). On |s − c| = r:
|F(s) − F(c) − F′(c)(s−c)| ≤ M r²/(R(R−r)). If |F(c)| + M r²/(R(R−r)) + r·e²M/(R−e)³ < (|D| − e²M/(R−e)³)·r then F has
exactly one zero in |s − c| < r.

## 4. Hypothesis, controls
- **HC1.** Each of the three centres is certified (exactly one zero in the open disc of radius 1e-8). Falsified by any
  one not certified (which would not prove the other session wrong, only not confirm it).
- C1: −F_NaCl(1/2) encloses the published Madelung constant 1.747564594633182190636… with radius < 1e-19.
- C2: F(4) agrees to 3e-7 with a direct sum over the cube |x_i| ≤ 40 (no theta function), for NaCl and diamond.
- C3: the same Rouché test at 1.9 + 9.4 i (NaCl, not a zero) must NOT certify.
Any control failure: code wrong, no verdict.

## 5. Out of scope
The negative scan results of the other session (ZnS: none below height 10.5; CsCl: none below 25; FCC: none below 40),
the honeycomb/kagome factorisations, and any link with physical quantities. No novelty claim.

## 6. Run
`flock … taskset -c 2,3 nice -n 19 timeout 1800 /mnt/data/xdev-cache/venv-arb/bin/python3 -I E1/f22_e1.py
/mnt/data/xdev-cache/f22/e1_results.json`, budget 30 min. Before the tag: `py_compile` and an API check of
python-flint (`modular_theta` at τ = i reproduces θ3(e^{−π}) = π^{1/4}/Γ(3/4); `log(analytic=…)`; one toy integral).

## 7. Dated addendum (2026-12-18 ~12:40 CET), after run 1 crashed — before any re-run
Run 1 (tag `prereg/F22`, 4.5 s, `E1/e1_output.txt`, `E1/e1_time.txt`) printed C1 and then stopped on the producer's own
assertion; no zero was evaluated, no verdict exists. Two producer errors in the control code:
1. C1 tested `ball.contains(22-digit published value)`; the ball has radius 3.6e-26, so a 22-digit truncation cannot be
   inside it. The value printed, 1.747564594633182190636212 ± 3.6e-26, agrees with the published digits. New test, as
   §4 states it in words: |value − 1.747564594633182190636| < 1e-20 and radius < 1e-19.
2. C2 evaluates F at s = 4, outside the range −0.9 < Re s < 3 asserted for the tail bound. The bound holds on
   −0.9 < Re s < 4.5: the exponents of t then have real part ≤ 3.5, and t^{3.5} ≤ e^{πt/4} for t ≥ 80
   (80^{3.5} ≈ 4.6e6 < e^{62.8}). The assertion becomes Re s < 4.5.
Script `E1/f22_e1b.py` = `f22_e1.py` with those two lines (and the docstring title). Nothing else changes.
Lesson (for LL): a control must be exercised once on a non-metric input before the freeze; `py_compile` is not enough.
