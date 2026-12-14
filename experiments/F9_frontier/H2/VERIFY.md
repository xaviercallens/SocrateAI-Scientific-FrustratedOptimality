# H2 independent adversarial verification (2026-12-14, after session crash)

Verifier: independent agent; producer files read, not modified. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/h2verify/
Status: COMPLETE. Verdict: ACCEPT WITH NOTES.

## 1. Read-through of statements and code

### 1.1 Complete monotonicity
f_a(t) = e^{-pi a t} + a^{-3/2} e^{-pi t/a} as a function of t = r^2 is a positive combination of two exponentials, so it is
completely monotone in t (Bernstein: the representing measure is two point masses). CONFIRMED. Note it is CM in r^2
(the Cohn-Kumar convention), not in r; that is the standard convention and is what RESULT.md says.
Poisson at covolume one, f_{1/a} = a^{3/2} f_a and E_a(L) = T_a(L) - 1 - a^{-3/2}: checked by hand, CONFIRMED.

### 1.2 Lemma 1 (Bain duality) and it01
Hand check of the proof: y.b3 = (x+y'+z)/2, the substitution p=(x+y')/2, q=(x-y')/2, r=z/2 is a bijection onto
Z^3 u (Z+1/2)^3, and y = M(...) as stated. M = R diag(1,-1,1) with R the 45-degree rotation used in hess.py, and
diag(1,-1,1) is a symmetry of BCT, so the code's "dual = R K'" is the same statement. The 6x6-grid polynomial-identity
argument in it01 is valid (A^2 C G^{-1} = 4 adj G has degree <= 2 in A, <= 1 in C; so does A^2 C G(2/A,4/C)).
Re-run of it01_exact.py: output byte-identical to it01_output.txt. CONFIRMED [C].

### 1.3 Theorem A (criticality of mcc by symmetry + isoduality)
Averaging over the point group {sign changes, x<->y} kills off-diagonal entries and E2; the remaining Bain direction
is odd under duality because M commutes with diag(1,1,-2). Proof steps checked; correct. CONFIRMED [C].
(Uses only O(3)-invariance, duality invariance and differentiability: T_a qualifies.)

### 1.4 Lemma H (exact diagonality of the Hessian)
Characters of the sign-change group on E3 (xy), E4 (xz), E5 (yz) are (-,-,+), (-,+,-), (+,-,-): distinct and
non-trivial, E1/E2 trivial; swap fixes E1, negates E2, exchanges E4/E5. Hence H_K diagonal with H44 = H55.
For the dual term, conjugation by R fixes E1, maps E2 -> +-E3, E3 -> -+E2 and rotates (E4,E5); diagonality survives
because H_K' is scalar on span(E4,E5). Hessian formula in hess.py (d2 of exp(-pi a x^T e^{2S} x), polarised
2 x^T(SS'+S'S)x term) re-derived by hand: correct; dual term enters as E_{K'}(-R^T S R) so Hessian sign is +, correct.
Smooth chart: T_a(exp(S)K) depends on S only through the Gram matrix B^T e^{2S} B, so zero gradient + PD Hessian on
Sym_0 => strict local minimum modulo rotations (finite automorphism group only creates a finite local quotient).
CONFIRMED [C]. Independent numeric check (section 2): off-diagonal entries <= 1.3e-32 relative by brute-force FD.

### 1.5 Interval code (arbtheta.py)
- tail_bound: ratio bound (1+1/m)^p e^{-pi x(2m+1)} is decreasing in m and evaluated at the lower endpoint of x;
  geometric tail 2 term(m0)/(1-r) with r < 1/2 asserted by Arb comparison: rigorous. Half-integer case uses step 1
  from m0 = N + 3/2: consistent with the loop that stops at N + 1/2. CORRECT.
- The tail is added as a ball of radius tb around 0 (wasteful, rigorous).
- arb(mid_fmpq, rad_fmpq) in the covers: tested here (python-flint 0.9.0): arb(1/3, 1/3) contains 0 and 2/3, so the
  constructor encloses the rational interval; C3 also pads by 1e-60. RIGOROUS.
- theta_m1 algebra (1+eA)^2(1+eC) - 1 = (2eA+eA^2)(1+eC) + eC: correct, no cancellation.
- No floats are passed off as certified in the B-tier statements; float numbers only appear in it05 printout
  (float(...mid()) for display; the PD decisions use Arb comparisons).

### 1.6 Theorem B certificate (it03) and tail for a >= 30
- C3 covers [1, lo-1e-6] and [hi+1e-6, 30] by Arb balls; D' > 0 on the gap [lo-1e-6, hi+1e-6] gives monotonicity, so
  with the certified signs at lo and hi the zero is unique on [1, 30]. Logic complete; no hole between pieces
  (adaptive bisection pushes both halves; pieces share endpoints).
- C4 tail re-derived: shells of mcc are (1+sqrt2)/2 (8 vectors) then sqrt2 (4) then 2 (2) [it01 + own count];
  for a >= 30, e^{-pi a q} <= e^{-30 pi q} e^{-pi (a-30) sqrt2} for q >= sqrt2, so theta_mcc(a)-1 <= 8e^{-pi a m} +
  R30 e^{-pi(a-30)sqrt2}; theta_BCC(a)-1 >= 8 e^{-pi a m_B} (m_B = 3/4 * 2^{2/3}, 8 vectors); theta_FCC-1 >= 0.
  Factoring e^{-pi a m_B} gives g(a) as stated; code uses 2 R30.upper() e^{30 pi m_B} which equals the a = 30 value of
  2 R30 e^{30 pi sqrt2} e^{-pi a (sqrt2 - m_B)}; both subtracted terms decrease in a since m > m_B and sqrt2 > m_B
  (asserted). CORRECT; inequality directions right.
- Symmetry a -> 1/a: T_{1/a}(L) = a^{3/2} T_a(L) by Poisson, so D(1/a) = a^{3/2} D(a): the "a < 1/a_c" clause holds.
- Literal statement "D has exactly one zero on [1, inf)": CERTIFIED [B] (with [C] tail).

## 2. Re-runs (scratch copies, cores 2-3, nice 10)
- it01_exact.py: output byte-identical to it01_output.txt (0.9 s).
- it03_certify.py: output byte-identical to it03_output.txt (all 20 lines incl. a_c bracket, 5837/3515 pieces,
  D' enclosure, g(30) = 4.6390515232944527307); 18.6 s CPU. "ALL CERTIFICATES PASSED".
- Independent brute-force check (my own code, indep/brute.py: explicit bases, FCC/BCC in the CUBIC frame, duals by
  inverse transpose, direct enumeration of Z^3, mpmath 60 digits, Hessian on Sym_0 by central finite differences,
  no H2 code): Tier X high precision.
  D(a) agrees with it03 to all 16 printed digits at a = 1.327, 3, 6, 12, 16, 30 (e.g. D(12) = 9.80438068079041e-21,
  D(30) = 8.655094808666138e-49, metric 268.092848427 at 30, relative gain 0.0343103285915 at 12).
  D(10.7445209427591) = -3.39e-32 < 0, consistent with a_c = 10.74452094275914230... (input is 4.2e-14 below a_c).
  Hessian/(T-2) at mcc: a = 12: 13.619322, 657.71937 (x2), 1945.1502 (x2); a = 6: -9.0100753, 156.04908 (x2),
  465.33973 (x2); a = 9.861032025804 (3.6e-13 below a_h): Bain -1.8e-12 (sign change at a_h confirmed).
  Off-diagonals <= 1.3e-32 relative (Lemma H confirmed independently). FCC/BCC at a = 16: eigenvalues -21.333687 (x2),
  3080.9885 (x3); FCC a = 12: 14.172003 (x2), 1702.1016 (x3). All match it05_output.txt to the printed digits.
- it05_hessian.py (full, incl. the a_h bisection and both diagonal covers): output identical to it05_output.txt
  (a_h bracket, 5068 + 14411 pieces, all fixed-a lines); 241 s CPU. it10_spinodal.py: identical (1.7 s CPU).
  Total verifier CPU about 6 min Arb + about 10 min numpy/mpmath.
- Independent Tier-X multistart (indep/ms.py: my own parametrisation G = expm(Y), Y traceless, dual Gram G^{-1},
  log-sum-exp evaluation, 12 random starts, Nelder-Mead then BFGS):
  a = 10: best = FCC/BCC (kissing 12, min norm 2^{1/3}), mcc found as the other local minimum, (mcc - best) = 1.70e-2
  in log(T-2) [RESULT: -1.690e-2 relative: agrees]; a = 12, 16, 30: best = mcc (min norm 1.207107, 8 vectors), equal
  to the mcc value to 7e-15..6e-14 in log, FCC higher by 3.5e-2, 0.184, 0.869 in log. Agrees with Observation E.
  (A first version of my script had a truncation bug that made the optimiser exploit the cut-off; fixed before use;
  noted only so the reader knows the numbers above are from the corrected run.)

## 3. Literature claims
- Luo-Wei arXiv:2609.17356v1 (read via alphaXiv, pages 1, 4, 5, 14, 19-21, 27, 44, 47): Theorem 1.1 (theta minimiser
  FCC for alpha > 1, BCC for alpha < 1, both at 1) CONFIRMED. Page 47, section 9.3: mixtures supported in [1, inf)
  or (0, 1] are handled, and verbatim "These arguments give no conclusion when the support crosses the transition"
  and "they do not assert FCC optimality for all completely monotone radial potentials, whose Gaussian representations
  may involve scales on both sides of 1". So the HYPOTHESES claim is CORRECT; but its provenance ("p. 47 as read by
  sweep C") is not supported by LIT_optimality.md, which lists pages read 1-5, 14, 20, 27, 43-46, 55 and says the
  Section 9 statement was "not read". RESULT.md correctly marks it "not verified by me". Now verified here.
  p. 4: "The mcc lattice can be viewed as the geometric mean of the fcc and bcc lattices": CONFIRMED verbatim.
  f_a corresponds to the measure delta_a + a^{-3/2} delta_{1/a}, which does cross the transition: Theorem B is
  exactly in the case Luo-Wei leave open.
- arXiv:1611.07798 = Betermin, "Local optimality of cubic lattices for interaction energies": CONFIRMED title. Its
  Theorem 1.3 (FCC saddle for small alpha, local min for large alpha; BCC dually) is consistent with Theorem D's
  picture (the BCC-theta part of T_a destabilises FCC at large a). It does not state a third lattice phase.
- arXiv:2611.19696, 2610.31456, 2612.01679: not re-read by me (RESULT says abstracts only; acceptable as stated).
- Novelty: "not found" only; physics literature on two-scale Gaussian-core potentials and Betermin's other papers not
  searched. RESULT.md says this honestly. Not refuted, not confirmed.
- m.c.c. = BCT with c/a = 2^{1/4}: the unique isodual covolume-one BCT (from Lemma 1: A = 2/A, C = 4/C), and the
  geometric mean of BCC (c/a = 1) and FCC (c/a = sqrt2) on the Bain path: consistent with the name; Conway-Sloane
  page not checked.

## 4. Theorem vs evidence (what the record supports)
THEOREMS (proof by hand [C] or Arb-certified [B], all re-run and independently reproduced):
- Lemma 1 (Bain duality; mcc isodual) [C]; Theorem A (mcc critical for every O(3)- and duality-invariant energy) [C];
  Lemma H (Hessian exactly diagonal in E1..E5 at any BCT) [C].
- Theorem B [B + C tail]: D(a) = T_a(FCC) - T_a(mcc) has exactly one zero a_c on [1, inf), a_c in a bracket of width
  7.3e-41 around 10.744520942759142301415210..., D < 0 before, D > 0 after; so for a > a_c (and a < 1/a_c) neither FCC
  nor BCC is the lattice ground state of the completely monotone potential f_a.
- Theorem C [B, uses Lemma H]: mcc is a strict local minimiser of T_a (mod rotations) for every a in [a_h + 1e-6, 30],
  a_h = 9.8610320258043607775...; the Bain eigenvalue is negative at a = 1.327, 3, 6, 9 (saddle).
- Theorem D [B]: Hessian at FCC/BCC PD at a = 1.327, 3, 6, 10.7, 12 and at 13.7478973049124886373 (lower bracket end);
  two negative eigenvalues (the cubic E_g pair) at a = 16, 24, 30 and at the upper bracket end; a sign change of that
  eigenvalue lies in the bracket a_s = 13.74789730491248863739...
NUMERICAL EVIDENCE ONLY [X]: global ground-state status of mcc for a > a_c and of FCC/BCC for 1 < a < a_c (H2(c));
the "triple point" picture, metastability intervals, barrier 0.75 %; local minimality of mcc for a > 30.

## 5. Findings (none invalidates a theorem)
1. minor (provenance): HYPOTHESES.md attributes the Luo-Wei p. 47 sentence to "sweep C", whose notes do not cover p. 47.
   The sentence is real (verified here, section 3). Fix: cite p. 47, section 9.3 directly.
2. minor (overclaim in wording): Theorem D / LOG row 12 / the "picture" call a_s the scale where FCC/BCC "stop being
   local minima" and "saddles beyond". Certified: one sign change inside a bracket in [12, 16], PD at isolated points
   below it, two negative eigenvalues at 16, 24, 30. Not certified: uniqueness of the sign change, PD on [1, a_s),
   indefiniteness on (a_s, inf). RESULT.md already says PD on [1, a_s) was not certified; the LOG wording and the
   picture should carry the same caveat.
3. minor: Theorem C leaves (a_h, a_h + 1e-6) uncovered and does not certify uniqueness of the Bain sign change on
   [1, a_h] (only negativity at 1.327, 3, 6, 9). "mcc is metastable on (a_h, a_c)" in the picture is certified only on
   [a_h + 1e-6, a_c] and is not about global status anyway.
4. minor: the preregistered metric D/(theta_FCC - 1) is unbounded; RESULT.md says so and reports D/(T_a(FCC) - 2)
   (0.0343 at a = 12, 0.581 at 30). Physical size tiny (D(12) = 9.8e-21 vs E_a ~ 0.98) - stated honestly.
5. gap: novelty is "not found" only (physics two-scale Gaussian-core literature unsearched). Stated honestly.
6. note: the finite-difference controls in it03/it05 print identical balls because str(n) shows display rounding,
   not the true radius; the agreement is real (my brute force confirms) but only to ~12 digits.
No floats passed off as certified, no tail bound with a wrong direction, no hole in the interval covers found.
