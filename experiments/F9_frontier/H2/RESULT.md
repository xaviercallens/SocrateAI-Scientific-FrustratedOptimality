# H2. A third lattice phase for a completely monotone potential in dimension 3: result (2026-12-14)

Outcome: KEPT for (a) and (b); (c) stays a conjecture, not falsified, with new certified local information.
Tiers: [C] proved here, [L] cited, [B] certified with Arb (python-flint, 300 bits, enclosed tails), [X] floating point.

## 0. Setting
Lattices L in R^3 of covolume one, theta_L(s) = sum_{x in L} exp(-pi s |x|^2), L* the dual lattice.
For a > 0, f_a(r^2) = exp(-pi a r^2) + a^(-3/2) exp(-pi r^2 / a) (a positive combination of two Gaussians in r^2, hence
completely monotone as a function of r^2). Poisson summation at covolume one [L, classical]:
theta_L(1/a) = a^(3/2) theta_{L*}(a). Hence
   E_a(L) := sum_{x in L, x != 0} f_a(|x|^2) = T_a(L) - 1 - a^(-3/2),   T_a(L) := theta_L(a) + theta_{L*}(a),
T_a(L) = T_a(L*), and f_{1/a} = a^(3/2) f_a, so a >= 1 is no restriction.
BCT(A,C): body-centred tetragonal lattice {(sqrtA i, sqrtA j, sqrtC k) : (i,j,k) in Z^3 u (Z+1/2)^3}, covolume
A sqrtC / 2. BCC = BCT(2^(2/3), 2^(2/3)), FCC = BCT(2^(1/3), 2^(4/3)), mcc = BCT(sqrt2, 2) (c/a = 2^(1/4)).
   theta_BCT(A,C)(s) = t3(sA)^2 t3(sC) + t2(sA)^2 t2(sC),  t3(x) = sum_n e^{-pi x n^2}, t2(x) = sum_n e^{-pi x (n+1/2)^2}  [C].
D(a) := theta_FCC(a) + theta_BCC(a) - 2 theta_mcc(a) = T_a(FCC) - T_a(mcc) = T_a(BCC) - T_a(mcc).

## 1. Statements that survive

**Lemma 1 [C] (Bain duality).** BCT(A,C)* = M BCT(2/A, 4/C), M = (1/sqrt2)[[1,1],[1,-1]] (+) 1, an orthogonal map that
commutes with diag(1,1,-2). In particular mcc* = M mcc (mcc is isodual) and FCC* is isometric to BCC.
Proof. y = (x/sqrtA, y'/sqrtA, z/sqrtC) pairs integrally with the basis (sqrtA,0,0), (0,sqrtA,0),
(sqrtA/2, sqrtA/2, sqrtC/2) iff x, y' in Z and z in Z with x + y' + z even. Put p = (x+y')/2, q = (x-y')/2, r = z/2:
then (p,q,r) runs over Z^3 u (Z+1/2)^3 and y = M (sqrt(2/A) p, sqrt(2/A) q, sqrt(4/C) r). QED.
Machine check (exact rational / Q(sqrt2) arithmetic, it01): U^T G(A,C)^{-1} U = G(2/A,4/C) with
U = [[-1,-1,-1],[-1,1,0],[-1,0,-1]]; det G(mcc) = 1; minimal norm of mcc = (1+sqrt2)/2 with 8 vectors.

**Theorem A [C] (H2(a)).** Let E be any function on lattices of R^3, invariant under O(3), with E(L) = E(L*) for
covolume-one lattices, such that S -> E(exp(S) mcc) is differentiable at 0. Then mcc is a critical point of E on the
space of covolume-one lattices. This applies to T_a for every a > 0.
Proof. (1) Every covolume-one lattice near L is g L with g in SL3(R) near 1; g = k exp(S), k in SO(3), S symmetric
traceless, so it suffices to show l(S) := d/dt E(exp(tS) mcc) at t = 0 vanishes on the 5-dimensional space Sym_0.
(2) The sign changes diag(+-1,+-1,+-1) and the swap of x and y preserve mcc, and
E(exp(g S g^-1) mcc) = E(g exp(S) mcc) = E(exp(S) mcc) for such g; so l(S) = l(average of S over this group). The
average kills the off-diagonal entries and equalises S_11 and S_22: it is a multiple of E1 = diag(1,1,-2)/sqrt6.
(3) Along L(t) = exp(t E1) mcc: L(t)* = exp(-t E1) mcc* = exp(-t E1) M mcc = M L(-t) by Lemma 1, so
E(L(t)) = E(L(t)*) = E(L(-t)) and l(E1) = 0. QED.
Numerical control [B]: |gradient| / (T_a - 2) <= 4e-86 at mcc for the 11 tested a; non-zero at the Bain point
c/a = 1.1 (it05).

**Theorem B [B, with a [C] tail] (H2(b), stronger form).** D has exactly one zero a_c on [1, infinity),
   a_c in [10.74452094275914230141521001577962643713392, 10.74452094275914230141521001577962643713400],
D < 0 on [1, a_c) and D > 0 on (a_c, infinity). Consequently, for every a > a_c (and every a < 1/a_c) neither FCC
nor BCC minimises the energy E_a of the completely monotone potential f_a among covolume-one lattices: the isodual
lattice mcc has strictly lower energy.
Certificate (it03): signs at the two rational ends of the bracket; D < 0 on [1, a_c - 1e-6] and D > 0 on
[a_c + 1e-6, 30] by interval evaluation on 5837 + 3515 subintervals; D' in [7.9e-19, 8.1e-19] > 0 on
[a_c - 1e-6, a_c + 1e-6]. Tail [C + B]: with m_B = 3/4 * 2^(2/3) (minimal norm of BCC, 8 vectors), m = (1+sqrt2)/2,
second norm of mcc = sqrt2, and R30 := theta_mcc(30) - 1 - 8 e^{-30 pi m} (certified 5.2056e-58), for a >= 30:
theta_mcc(a) - 1 <= 8 e^{-pi a m} + R30 e^{-pi (a-30) sqrt2}, theta_BCC(a) - 1 >= 8 e^{-pi a m_B}, theta_FCC(a) - 1 >= 0,
so D(a) >= e^{-pi a m_B} g(a), g(a) = 8 - 16 e^{-pi a (m - m_B)} - 2 R30 e^{30 pi sqrt2} e^{-pi a (sqrt2 - m_B)},
g increasing, g(30) = 4.639 > 0.
Exact numbers at fixed points [B]:

| a | D(a) | D/(theta_FCC - 1) (the metric) | D/(T_a(FCC) - 2) (relative gain of mcc) |
|---|---|---|---|
| 1.327 | -4.776786373291819e-4 | -0.00758433 | -0.00376294 |
| 3 | -3.736464091745227e-6 | -0.04469897 | -0.01939457 |
| 6 | -1.040404676066635e-10 | -0.17867343 | -0.05155183 |
| 12 | +9.804380680790410e-21 | +0.34698986 | +0.03431033 |
| 16 | +1.439108393654919e-26 | +3.82838910 | +0.16798333 |
| 30 | +8.655094808666138e-49 | +268.09284843 | +0.58079158 |

(radii below 1e-22 relative; full enclosures in it03_certify.json.)

**Lemma H [C].** For K = BCT(A,C) of covolume one, the Hessian at S = 0 of S -> T_a(exp(S) K) is diagonal in the basis
E1 = diag(1,1,-2)/sqrt6, E2 = diag(1,-1,0)/sqrt2, E3 = xy, E4 = xz, E5 = yz (unit symmetric matrices).
Proof. T_a(exp(S)K) - 2 = E_K(S) + E_K'(-R^T S R), K' = BCT(2/A,4/C), R = rotation by 45 degrees about the c axis
(Lemma 1; R = M composed with a symmetry of K'), E_K(S) = sum_{x in K, x != 0} exp(-pi a x^T exp(2S) x).
The Hessian form H_K of E_K is invariant under S -> g S g^T for g in the group generated by the three sign changes
and the swap x <-> y. E1 is fixed; the swap sends E2 to -E2; the sign changes act on E3, E4, E5 by three different
characters and fix E1, E2. So H_K(Ei, Ej) = 0 for i != j and H_K(E4,E4) = H_K(E5,E5). Conjugation by R fixes E1, exchanges
E2 and E3 up to sign, and rotates the pair (E4, E5) by 45 degrees; H_K' of the rotated pair is still diagonal because
H_K'(E4,E4) = H_K'(E5,E5). QED. (Numerical control: off-diagonal entries are below 1e-83 relative, it05.)

**Theorem C [B, uses Lemma H] (local part of H2(c)).** There is a_h in [9.861032025804360777551, 9.861032025804360777561]
at which the Bain eigenvalue of the Hessian of T_a at mcc changes sign, and for every a in [a_h + 1e-6, 30] the Hessian
of T_a at mcc is positive definite: mcc is a strict local minimiser of T_a among covolume-one lattices (up to rotation).
Since a_h < a_c, mcc is already a local minimiser before it becomes lower than FCC/BCC.
At a = 1.327, 3, 6, 9 the Bain eigenvalue is certified negative (mcc is a saddle there).
Hessian eigenvalues divided by T_a(mcc) - 2 (Bain; x^2-y^2 = xy; xz = yz):
a = 10.8: 5.269, 528.4, 1569.4; a = 12: 13.619, 657.7, 1945.2; a = 16: 53.83, 1192.3, 3487.3; a = 30: 337.9, 4308.0, 12401.1.

**Theorem D [B] (FCC/BCC lose local minimality).** The Hessian of T_a at FCC (and BCC) is positive definite at
a = 1.327, 3, 6, 10.7, 12 and has two negative eigenvalues at a = 16, 24, 30; the doubly degenerate eigenvalue changes
sign at a_s in [13.74789730491248863738965, 13.74789730491248863739642]. (Positive definiteness on the whole interval
[1, a_s) was NOT certified, only at the listed points and at the lower end of the bracket.)

**Observation E [X] (H2(c), global part; 24 random starts per a, BFGS then Nelder-Mead, final values in long double).**

| a | best value of T_a - 2 found | nearest lattice | (best - mcc)/mcc |
|---|---|---|---|
| 2 | 9.169358012781e-03 | FCC/BCC (24/24) | -9.078e-03 |
| 6 | 2.018172157949e-09 | FCC/BCC (23/24) | -4.902e-02 |
| 10 | 5.340268663332e-16 | FCC/BCC (18/24); mcc is a local minimum (5/24) | -1.690e-02 |
| 10.7 | 3.815088171701e-17 | FCC/BCC (5/24); mcc local minimum (19/24) | -1.100e-03 |
| 10.8 | 2.613814945103e-17 | mcc (13/24); FCC/BCC local minimum (11/24) | +3.2e-15 |
| 12 | 2.759515733800e-19 | mcc (21/24) | +7.0e-16 |
| 16 | 7.127862971226e-26 | mcc (24/24) | +8.1e-16 |
| 24 | 4.757395386071e-39 | mcc (23/24) | +1.6e-15 |
| 30 | 6.247144031748e-49 | mcc (23/24) | +1.9e-15 |

No lattice below mcc by more than 1e-9 relative was found for a > a_c (falsification criterion of (c) not triggered);
no lattice below FCC/BCC was found for the four tested a < a_c. Other local minima seen (all higher than the best):
a = 6: 2.0603e-09; a = 10: 5.4261e-16 (below mcc, above FCC/BCC); a = 30: 1.3534e-48 (below FCC/BCC, above mcc).
Control: with a single Gaussian the same code returns BCC at a = 0.5 and FCC at a = 2, 6, 12 (10/10, 10/10, 10/10, 9/10
starts; relative difference to FCC <= 1.3e-15), in agreement with the Luo-Wei theorem as summarised in
../LIT_optimality.md.

Picture suggested by A-E [X]: a first-order "triple point" at a_c = 10.7445...: for a_h < a < a_s the three lattices
BCC, mcc, FCC are simultaneously local minima; they have equal energy exactly at a_c (barrier along the Bain path
about 0.75 % of T - 2, it06); mcc is metastable on (a_h, a_c), FCC/BCC are metastable on (a_c, a_s) and saddles beyond.

## 2. What is NOT shown
- Global minimality of mcc for a > a_c, and of FCC/BCC for 1 < a < a_c: only 24 float starts at 9 values of a
  (Observation E). (c) remains a conjecture. No certified cover of the 5-dimensional shape space was attempted.
- Positive definiteness of the Hessian at mcc for a > 30 (expected from the leading shell: the 8 minimal vectors of
  mcc and of mcc* give quadratic forms spanning Sym_0; not written as a proof here).
- Nothing about non-lattice configurations (periodic configurations with several points per cell may be lower).
- Size of the effect in absolute terms: at a = 12, D = 9.8e-21 while E_a(L) = T_a(L) - 1 - a^(-3/2) is about 0.976;
  the lattice-dependent part of the energy is T_a - 2 = 2.8e-19. The gain of mcc is 3.4 % of that lattice-dependent
  part (58 % at a = 30) but about 1e-20 of the total energy. The statement is exact, the physical effect is tiny.
- The metric D/(theta_FCC - 1) is unbounded as a grows, so its value 268.09 at a = 30 has no meaning as a "margin";
  the relative gain D/(T_a(FCC) - 2) (between 0 and 1) is the meaningful number.
- No statement about Phi_3: Theorem B makes mcc the best of the three lattices for a self-dual two-point potential at
  scales a > 10.74, far from the scale alpha* = 1.327 used in H5; at a = 1.327 FCC/BCC are lower (D < 0), in agreement
  with H5(d).
- Other weights or scales (general w1 e^{-pi a r^2} + w2 e^{-pi b r^2}) were not explored.

## 3. Prior art checked
- ../LIT_optimality.md (sweep B/C notes) on Luo-Wei arXiv:2609.17356 (read in part by the sweep, not by me): FCC for
  alpha > 1, BCC for alpha < 1, mixtures on one side of the self-dual scale; the sentence that mcc is "the geometric
  mean of the fcc and bcc lattices"; no energy statement about mcc reported there. Page 47 statement on mixtures
  crossing the transition: not verified by me.
- This session: one alphaXiv search and one web search (keywords: lattice energy, Gaussian mixture, body-centred
  tetragonal, completely monotone, isodual, theta). Titles and abstracts only, papers NOT read: arXiv:2611.19696
  (Lennard-Jones, FCC - tetragonal - simple hexagonal transitions; not a completely monotone potential),
  arXiv:2610.31456 (Yukawa, BCC to FCC), arXiv:2612.01679 (Epstein zeta, BCC and FCC), arXiv:1611.07798 (local
  optimality of cubic lattices). None was found to state a lattice ground state other than FCC/BCC for a completely
  monotone potential in dimension 3, nor the value a_c. This is "not found", not a proof of novelty.
- Not searched: physics literature on two-scale Gaussian-core mixtures; Conway-Sloane on isodual lattices (the name
  m.c.c. and its optimality among isodual lattices are quoted from the hypothesis file, not verified).

## 4. Files
arbtheta.py (Arb thetas, tail bound), hess.py (Arb gradient/Hessian), it01_exact.py, it02_scan.py, it03_certify.py,
it05_hessian.py, it06_bain.py, it07_multistart.py, it10_spinodal.py, the matching *_output.txt and *.json, LOG.md.
Reproduce: taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I itNN_*.py (it07 needs numpy/scipy:
/mnt/data/xdev-cache/venv-jax-uv/bin/python -I it07_multistart.py mix 24 11 2,6,10,10.7,10.8,12,16,24,30).
No code of experiments/F8_decisive was needed (product formula for tetragonal thetas); none was modified.
