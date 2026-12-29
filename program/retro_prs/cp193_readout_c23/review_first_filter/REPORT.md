# First-filter review of readout_c23.py (S3 channel, conductor 23): same-family review

Reviewer: a Claude agent (same model family as the author, so this is a **same-family first filter** and not an
independent cross-family verification). Inputs reviewed (sha256 in `sha256_inputs.txt`): `../readout_c23.py`, `../brackets_T18.json`,
the run outputs `../run_*.txt`, and the upstream notes `q_i.md` and `general.md`.

## Independent computations (files in this directory)
- `zeros_mp.py`: my own mpmath code. It computes Λ(s) with the incomplete-gamma formula, taking a_n from a direct
  power-series expansion of q∏(1−q^n)(1−q^{23n}). It checks ε = +1 (split-parameter test: rel. diff 1.7e-37) and the
  Dirichlet series at s = 3 (3.5e-8, coming from truncation at n ≤ 400), and locates zeros on 0 < T ≤ 18.5. All 9 zeros
  fall inside the certified brackets. The next zero is at 18.0807, beyond the guard.
- `predict_C.py`: predicts C from the explicit formula, independently of the prime-power code. The formula is
  −Σρ J(ρ−1−it)G(ρ−1/2−it) − J(−1−it)G(−1/2−it) + (1/2π)∫ D(−3/4+i(y+t)) J(−7/4+iy) G(−5/4+iy) dy, where D = −L′/L is
  continued by the functional equation and checked against a numerical log-derivative of Λ (agreement 6e-7).
  - main design: C_pred = −0.3709463422 − 0.0008047128i, C_arith = −0.3709463350 − 0.0008047143i (Δ ≈ 7e-9)
  - no_nulls design: C_pred = −0.2086441316 − 0.0661517558i, C_arith = −0.2086441151 − 0.0661517709i (Δ ≈ 2e-8)
  These checks confirm the signs, the trivial-zero boundary term (its size is 1e-5, far above the size of the residual), the
  absence of any other boundary term, the kernel and J normalisation, G, and the prime-power data up to 1.16e6.
- `check_budget.py`: float re-derivation of the budget constants (output in `check_budget.txt`).
- `rerun_main.txt`: the main run, reproduced (identical C and budget, exit 0).

## Findings
1. Explicit-formula bookkeeping: correct (no finding). The residue of D at a zero is −ν. L is entire (ρ is irreducible
   and dihedral). Between Re w = 3/2 and −3/4 the only extra singularity is the simple trivial zero at s = 0: Γ has a
   pole there and Λ(0) = Λ(1) ≠ 0. For −3/4 < Re s ≤ 0 we have Λ(1−s) ≠ 0, so there are no other zeros, and s = −1 is
   not crossed. The script puts the trivial term into the budget as |E4| rather than subtracting it, which is conservative.
   The numerical agreement to 1e-8 confirms all of this.
2. E2 (remote zeros): valid. JC: |2^s|, |3^s| ≤ 1 and |s−a| ≥ |y| give the factor 4·3·5·9·(3/2)²; the sampled ratio is
   at most 0.993. The G bound: |(1+e^{zh})/2|² = e^{xh}(cos²(yh/2)+sinh²(xh/2)), so the bound holds for |x| ≤ 1/2, with
   sampled ratio 1 + 2e-14, i.e. equality at x = 1/2. The ball mesh is rigorous and starts at 18−t on the positive side and
   18+t on the negative side. The tail is valid because (4+y²)/y⁶ decreases and cos² ≤ 1. Hadamard: for β ∈ (0,1), each
   term (2−β)/((2−β)²+y²) is at least 1/(4+y²). Actual Re Λ′/Λ(2+it) = 1.407 ≤ bound 2.543. The sup on my fine grid is
   1.0025e-4, against 1.0053e-4 in the script. Remark: the bound is very loose (7.6e-3 against an actual ~1e-13).
3. E3 (left contour): valid. The FE formula is verified numerically. |cot(π(−3/4+iY))| = 1 exactly. Binet with
   |t²+w²| ≥ 2 holds: the real part is ≥ 33/16 when |Y| ≤ 1 and the imaginary part is ≥ 7/2 otherwise. The actual
   max of |ψ| − log|w| is 0.44, against the 1.898 used. The prime sums are valid: −ζ′/ζ(7/4) = 0.8728 and the tails
   dominate the integrals. The tail at |x| > 200 is valid (log(|x|+t+2) ≤ log 2|x|, and +1 ≥ 2/5). The factor T0^{−5/4}
   holds because u ≥ log 64. My float re-evaluation gives 3.6e-3, against 4.5e-3 in the script. **Minor**: the comment at
   lines 259–260 (|cot| ≤ coth ≤ 2, 1/(12 Im w)) is stale; the code uses c1 with |cot| = 1.
4. E1: complete. There are 8 positive non-target zeros and 9 negative ones (the target's conjugate is included), each
   evaluated over its full bracket ball with multiplicity 1. The actual value 0.0012003 equals the script's E1.
5. Decision logic: correct. Orders 0–5 are tested with interval bounds, n ≥ 5 is excluded via Re B > 0, and n < 0 is
   impossible because L is entire. The mutant outputs are reported correctly. **Remark**: no_nulls surviving is a
   design variant, not a defect. It is the upstream Q(i) averaging without the two extra factors. Its arithmetic also
   matches the explicit formula to 2e-8, and it legitimately reads n = 1 (E = 0.1857). Its margin is thin: E is just
   above Re B/2 = 0.1852, so uniqueness there depends on where Re C falls. It should be relabelled as a positive variant
   or control, not listed as a mutant that must be killed.
6. **Minor (wording of the claim)**: the result is not independent of the guard. The guard says all 18 zeros are simple
   (2 × 9 sign changes = count 18), and E1 uses multiplicity 1 for the 17 other zeros, which together already imply that the
   target is simple. The readout is a finite consistency check of the Euler data against the guard, as in upstream q_i.md.
   It is not a new determination of the order. Phrase it as "the compact prime-power statistic reproduces order 1 under the
   guard".
7. **Remark**: K0 checks the Frobenius law only up to 3000. Beyond that the code relies on theory, but the 1e-8 agreement
   of the explicit formula is evidence for the data up to 1.16e6.

## Verdict
**Accept with corrections** (the corrections are wording and labels only: findings 3 comment, 5 relabel, 6 phrasing).
I found no blocking issue. This is a same-family first filter: a cross-family verification is still required before
any tier is assigned.
