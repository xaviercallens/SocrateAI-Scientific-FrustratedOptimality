# F12-H2. Landau picture of the FCC - BCT - BCC diagram on the Bain path: result (2026-12-15)

Outcome in one sentence: the Ising structure (duality = Z2, log u = field) is exact and part (a) holds, but part (b)
is FALSE as stated and the kill criterion is triggered: the BCT branch never detaches continuously from FCC (or BCC);
the transition is first order for every a where it exists, because the third derivative at FCC is certified non-zero
on the whole stability line. There is no tricritical point, neither on the FCC/BCC lines nor at mcc.
Tiers: [C] proved here by hand, [B] certified with Arb (python-flint 0.9.0, 300 bits; 128 bits for interval scans;
series tails enclosed), [L] cited, [X] floating point / uncertified multiprecision.

## 0. Setting and notation
Bain path at covolume one, x = log(c/a) - log 2^(1/4): BCT(A, C) with A(x) = sqrt2 e^{-2x/3}, C(x) = 2 e^{4x/3}
(notation of F9-H2). x = 0 is mcc, x = +X0 is FCC, x = -X0 is BCC, X0 = log(2)/4.
Theta_a(x) := theta_BCT(x)(a) - 1 = t3(aA)^2 t3(aC) + t2(aA)^2 t2(aC) - 1 (product formula of F9-H2 [C there]).
Energy on the path (HYPOTHESES.md header, by Poisson, up to a constant): V_{a,u}(x) = Theta_a(x) + u Theta_a(-x),
using BCT(x)* isometric to BCT(-x) (F9-H2 Lemma 1 [C there]). Primes are d/dx.
F_k(a) := Theta_a^(k)(X0), B_k(a) := Theta_a^(k)(-X0)  (k-th x-derivative of the theta function of FCC, resp. BCC,
in the Bain direction). All statements below are about the path; a >= 1 (a < 1 is the mirror a -> 1/a).

## 1. Statements obtained

**Lemma 1 [C] (exact Ising structure).** (i) V_{a,u}(-x) = u V_{a,1/u}(x). (ii) With S = even part and Aodd = odd part
of Theta_a, and h := (1 - u)/(1 + u) = -tanh(log(u)/2): V_{a,u}(x)/(1 + u) = S(x) + h Aodd(x). So x is an Ising-type
order parameter around mcc, the duality L -> L* is the Z2 symmetry, and h (an odd function of log u) is the conjugate
field. (iii) F_1(a) = B_1(a) = 0 for every a: FCC and BCC are critical points of V_{a,u} for every (a, u).
Proof. (i), (ii): substitute in the definition. (iii): d/dx moves the lattice by exp(-(y/3) diag(1,1,-2)). For an
O(3)-invariant function E, the linear form l(S) = d/dt E(exp(tS) L) on symmetric traceless S satisfies l(g S g^-1) = l(S)
for g in the point group of L (F9-H2 Theorem A, step 2). For BCC = BCT(A, A) the point group contains the permutations
of the coordinate axes; for FCC = BCT(2^(1/3), 2^(4/3)) it contains the permutations of the cubic axes (1,1,0)/sqrt2,
(1,-1,0)/sqrt2, (0,0,1), in which diag(1,1,-2) keeps the same matrix because it commutes with rotations about z. The
average of diag(1,1,-2) over these permutations is (trace/3) Id = 0, so l(diag(1,1,-2)) = 0. QED.
Numerical control [B]: |F_1|/Theta, |B_1|/Theta <= 1e-85 at a = 2, 12, 16, 40 (it00).

**Theorem 2 [B, tail by Lemma T] (signs of the Landau coefficients at the cubic points).**
(i) B_2 has a sign change a_B in [1.4993053181814363656311273683775554663473644, ...4743787] (width 7.3e-41);
    B_2 > 0 on [1, a_B - 1e-12] and B_2 < 0 on [a_B + 1e-12, infinity). (Uniqueness of the zero inside the window of
    width 2e-12 is not certified.)
(ii) F_2 > 0 on [1, infinity); F_3 > 0 and B_3 < 0 on [1.49, infinity).
(iii) lambda1 := F_2 + B_2 (= V''_{a,1}(+-X0)) > 0 on [1, a_s - 1e-12], < 0 on [a_s + 1e-12, infinity),
    a_s in [13.7478973049124886373930841408570559876047576, ...8494] (inside the F9-H2 bracket of a_s, which was
    computed from the 5x5 Hessian: two independent codes).
Certificates: interval evaluation on adaptive pieces (it03: 1332 + 5698 + 343 + 1024 + 5655 pieces; it08: 38 + 29403 +
32663 pieces) up to a = 30 (a = 8 for B_3), then Lemma T.

**Lemma T [C] (tail).** Let K be FCC or BCC on the path, N its minimal norm, q2 its second norm, beta = pi a N.
Each lattice vector v contributes g_v = exp(-phi_v(y)), phi_v = pi a (P e^{-2y/3} + Q e^{4y/3}), P = A (i^2 + j^2),
Q = C k^2, to Theta. At y = 0: g'' = (phi'^2 - phi'') g, g''' = (-phi''' + 3 phi' phi'' - phi'^3) g, and
|phi'| <= (4/3) phi, 0 <= phi'' <= (16/9) phi, |phi'''| <= (64/27) phi with phi = pi a |v|^2. Hence
|g''| <= p2(phi) e^{-phi}, |g'''| <= p3(phi) e^{-phi}, p2 = (16/9)(phi^2 + phi), p3 = (64/27)(phi^3 + 3 phi^2 + phi).
Let rho_k(a) = sum over the non-minimal v of p_k(pi a |v|^2) exp(-pi a |v|^2). For a >= a1 each term is at most
(a/a1)^3 exp(-pi (a - a1) q2) times its value at a1, so
   rho_k(a) e^{beta(a)} <= rho_k(a1) e^{beta(a1)} (a/a1)^3 exp(-pi (a - a1)(q2 - N)) <= rho_k(a1) e^{beta(a1)}
as soon as 3/a1 <= pi (q2 - N). The minimal shells give exactly (FCC: 4 vectors (P,Q) = (N,0), 8 vectors (N/2,N/2);
BCC: 8 vectors (2N/3, N/3)):
   F_2 lead = e^{-beta}(24 beta^2 - 96 beta)/9,  F_3 lead = e^{-beta}(24 beta^3 + 144 beta^2 - 192 beta)/27,
   B_2 lead = -(64/9) beta e^{-beta},  B_3 lead = -(128/27) beta e^{-beta},
whose absolute values times e^{beta} increase with a (beta >= 2). So "|lead(a1)| e^{beta} > rho_k(a1) e^{beta}" at one
a1 gives the sign for all a >= a1. QED.
[B] inputs (it03): rho_k(a1) from the certified moments sum |v|^(2m) e^{-pi a1 |v|^2}; rho/|lead| = 4.5e-51 (F_2),
3.3e-50 (F_3), 1.7e-14 (B_2) at a1 = 30 and 0.319 (B_3) at a1 = 8; closed forms of the leading terms checked to 1e-60;
3/a1 < pi (q2 - N) asserted. lambda1 < 0 for a >= 30: (24 beta_F^2/9 + 1) e^{-(beta_F - beta_B)} = 54.4 < 64 beta_B/9 - 1
= 796.9 at a = 30, left side decreasing and right side increasing in a (it08).

**Corollary 3 [C from Theorem 2] (the FCC and BCC stability lines; "which coefficient").**
V''_{a,u}(X0) = F_2 + u B_2 and V'''_{a,u}(X0) = F_3 - u B_3. (At BCC: V''(-X0) = B_2 + u F_2, mirror by Lemma 1(i).)
(i) For 1 <= a <= a_B - 1e-12: FCC and BCC are strict local minima of V_{a,u} on the path for EVERY u > 0.
(ii) For a >= a_B + 1e-12: FCC is a strict local minimum on the path iff u < u_FCC(a) := F_2/|B_2|, a local maximum
for u > u_FCC; BCC likewise with 1/u_FCC. u_FCC is an explicit one-variable theta expression (as H2(c) asked), and
u_FCC(a) = 1 iff lambda1(a) = 0, i.e. at a_s.
(iii) There is no symmetry y -> -y at FCC on the path, so the next Landau coefficient is the CUBIC one,
kappa(a) := V'''_{a,u_FCC(a)}(X0) = W/B_2 with W := F_3 B_2 + F_2 B_3. By Theorem 2, W < 0 and kappa > 0 for every
a >= 1.49 with B_2(a) < 0 (in particular every a >= a_B + 1e-12). A tricritical point on the FCC line would be a zero
of W: there is none. By duality, none on the BCC line.

**Proposition 4 [C given Corollary 3] (no continuous detachment; H2(b) is false).** Fix a with B_2 < 0 < F_2 and
kappa != 0. There is no sequence u_n -> u in (0, infinity) with global minimisers x_n != X0 of V_{a,u_n} on the path
such that x_n -> X0.
Proof. Theta_a(x) -> infinity as |x| -> infinity (the minimal norm tends to 0), so minimisers exist and
m(u) := min_x V_{a,u}(x) is continuous. If x_n -> X0, critical points other than X0 accumulate at X0, so
V''_{a,u}(X0) = 0, i.e. u = u* := u_FCC(a). At u*, V(X0 + y) - V(X0) = kappa y^3/6 + O(y^4) is negative for small y of
the sign of -kappa, so m(u*) < V_{a,u*}(X0), and by continuity m(u_n) <= V_{a,u_n}(X0) - c for some c > 0 and large n.
But V_{a,u_n}(x_n) = m(u_n) and V_{a,u_n}(x_n) - V_{a,u_n}(X0) -> 0. Contradiction. QED.
Consequence: when u increases at fixed a, FCC stops being the path minimiser at some u_1(a) < u_FCC(a) by a jump to a
minimiser at positive distance (FCC is still a strict local minimum at u_1, since F_2 + u_1 B_2 > 0), or it never is
the minimiser. The local picture at u_FCC is a transcritical crossing: the second critical point
y_c(u) = -2 (F_2 + u B_2)/kappa + ... is the barrier (a local maximum, on the BCC side) for u < u_FCC and a local
minimum on the far side (c/a > sqrt2) for u > u_FCC, never the global one near u_FCC.

**Theorem 5 [B] (certified first-order points).** At each a below there is (x1, u1) with V'_{a,u1}(x1) = 0,
V_{a,u1}(x1) = V_{a,u1}(X0), V''_{a,u1}(x1) > 0, V''_{a,u1}(X0) > 0: FCC and a BCT lattice at finite distance are both
strict local minima on the path with equal energy (x1 bracketed to 1e-30 by a sign change of
h(x) = Theta'(x)(Theta(-x) - Theta_B) + (Theta(x) - Theta_F) Theta'(-x); u enters linearly). By Lemma 1(i) the mirror
point BCC / BCT(sqrt2/(c/a)) is at 1/u1.

| a | u_1 | c/a of the coexisting BCT | jump sqrt2 - c/a | u_FCC | u_1/u_FCC |
|---|---|---|---|---|---|
| 11 | 0.981959316465989819008726 | 1.206299123309760410230996 | 0.207914439063334 | 1.427472830772042911643 | 0.6879005297 |
| 12 | 0.898888483488997966457418 | 1.247146274955885499189166 | 0.167067287417209 | 1.262808260108335933551 | 0.7118170762 |
| 16 | 0.548997485409745499375205 | 1.314165197978108238521369 | 0.100048364394986 | 0.720361917079078883944 | 0.7621134216 |
| 24 | 0.154675132507281189442848 | 1.357604916284982693319859 | 0.056608646088112 | 0.193248715469280582017 | 0.8003941042 |
| 40 | 0.008279036754954567235979 | 1.383883582903967431143261 | 0.030329979469127 | 0.010027230696848467017 | 0.8256553584 |

(digits truncated from the Arb enclosures in it04_coex.json, radii below 1e-21; u_1/u_FCC from it04_output.txt.
That (x1, u1) is the transition of the GLOBAL path
minimiser is Tier X: grids of it01 and it07.)

**Theorem 6 [B] (the Ising point mcc, u = 1; part (a)).** S_2(a) := Theta_a''(0) (half of V''_{a,1}(0)) is < 0 on
[1, a_h - 1e-12] and > 0 on [a_h + 1e-12, 30], a_h in [9.86103202580436077755833632494785520821215171, ...224354]
(inside the F9-H2 bracket, independent code); on the bracket of a_h, V''''_{a,1}(0)/V_{a,1}(0) = -1481.5410811 < 0.
So the pitchfork of mcc at (a_h, u = 1) is subcritical: mcc becomes a local minimum by emitting two barriers, not by
a continuous Ising transition, and (a_h, 1) is not a tricritical point. V''''_{a,1}(0) vanishes at
a = 8.17498826393862731756697640908 (there S_2 < 0) and a = 53.6494689823079566080177108099 (there S_2 > 0), never
together with S_2 (brackets of width 8e-31, it06; these are sign changes, other zeros are not excluded).
With Theorem 2(iii): for every a in [a_h + 1e-12, a_s - 1e-12] the three points BCC, mcc, FCC are strict local
minima of V_{a,1} on the path (three wells), and for a >= a_s + 1e-12 FCC and BCC are local maxima on the path.
Equal depth of the three wells at a_c = 10.7445209427591423... is F9-H2 Theorem B [B there].
Linear response at mcc [B]: dx/dh at h = 0 equals -Aodd'(0)/S''(0) = 0.809785846, 0.273459472, 0.116813014,
0.0544199785 at a = 12, 16, 24, 40 (it diverges at a_h; check against F11-E: a = 40, u = 0.95 gives c/a = 1.190868).

**Observation 7 [X] (cross-check with the 5D search of F11-E).** The path minimiser of V_{a,u} reproduces all 28 BCT
ground states of F11 RESULT_E section 4: max |difference of c/a| = 5.0e-11, V relative 1.9e-11 (it05). F11's
coexistence remarks agree with Theorem 5: (a, u) = (12, 0.9) lies in (u_1, u_FCC) = (0.8989, 1.2628) where F11 found
BCT lowest with FCC a second local minimum (margin 3.07e-4); (16, 0.8) lies above u_FCC(16) = 0.7204 (no FCC minimum
found by F11); (16, 0.5) and (24, 0.1) lie below u_1 (FCC found); (24, 0.5), (40, 0.1) above u_FCC (BCT found).

**Observation 8 [X + heuristic, NOT proved] (the lines and the limit a -> infinity).** it07, 18 values of a in
[10.75, 400]: u_sn(a) < u_1(a) < u_FCC(a) (BCT-branch spinodal, coexistence, FCC spinodal); the jump of c/a at u_1
decreases from 0.2246 (a = 10.75; it tends to sqrt2 - 2^(1/4) = 0.2250 at the triple point (a_c, 1)) to 0.0026
(a = 400). Leading-shell computation near FCC (t = beta |y|/3, beta = pi a 2^(1/3)):
V - V_FCC ~ 8 e^{-beta} [e^t + e^{-2t}/2 - 3/2 - c t^2], c proportional to u; u_FCC <-> c = 3/2 and
u_1 <-> c1 = min_t (e^t + e^{-2t}/2 - 3/2)/t^2 = 1.28578636 at t1 = 0.97052222. Predictions: u_1/u_FCC -> 0.857191,
jump * a -> sqrt2 * 3 t1/(pi 2^(1/3)) = 1.040276, log(u_1)/(pi a) -> -(N(FCC) - N(BCC)) = -0.06937026.
Measured at a = 120, 200, 400: u_1/u_FCC = 0.84740, 0.85140, 0.85432; jump * a = 1.0933, 1.0716, 1.0558;
-log(u_1)/(pi a) = 0.0559, 0.0605, 0.0644 (slow: the prefactor of u_FCC grows like a). So the first-order jump
vanishes only in the limit a -> infinity (like 1.04/a): the "continuous detachment" of the tropical limit exists only
at infinity. The remainder of this expansion was not bounded.

## 2. The picture that replaces H2 (on the Bain path)
Plane (a, log u), symmetric under log u -> -log u with x -> -x [C].
- 1 <= a < a_c: FCC for u < 1, BCC for u > 1, first-order line u = 1 (V_u(FCC) - V_u(BCC) = (1 - u)(Theta_F - Theta_B)
  exactly). Both cubic lattices stay metastable on the path for all u if a < a_B = 1.4993 [B], and inside
  (1/u_FCC, u_FCC) otherwise.
- (a_h, 1), a_h = 9.8610: cusp where the mcc/BCT well is born, subcritically [B]. Triple point (a_c, 1), a_c = 10.7445
  (F9-H2). For a > a_c two first-order lines u_1(a) < 1 < 1/u_1(a) leave the triple point: FCC | BCT | BCC, with c/a
  of the BCT phase varying smoothly in between (through 2^(1/4) at u = 1) [B at 5 values of a, X in between].
- The FCC spinodal u_FCC(a) crosses u = 1 at a_s = 13.7479 and satisfies u_1 < u_FCC with kappa > 0 everywhere [B]:
  no tricritical point, no critical end point at finite a; the jump shrinks like 1/a [X].
- In Landau language the FCC end is not Ising-like but has a cubic term (in the full shape space the unstable mode of
  a cubic lattice is the two-dimensional tetragonal/orthorhombic doublet, for which a third-order invariant is allowed;
  the textbook criterion that such transitions are first order is in Landau-Lifshitz, Statistical Physics, ch. XIV
  [L, quoted from memory, NOT read in this session]). The Ising symmetry of H2 lives only at mcc.

## 3. Status of H2 against the preregistration
- (a) three wells between a_h and a_s at u = 1, first order at a_c: HOLDS (Theorem 6 + F9-H2 Theorem B) [B]; "exactly
  three wells and no other" is [X].
- (b) continuous detachment above a tricritical a_t: KILLED. Kill criterion (jump of c/a at the FCC boundary in the
  float profile at a = 16 and a = 24) triggered at iteration 1: jumps 0.1000 and 0.0566, later certified (Theorem 5)
  and explained for every a (Corollary 3, Proposition 4).
- (c) u_FCC(a) is the root of an explicit one-variable theta expression: yes, u_FCC = F_2/|B_2| [B]; a_t: does not
  exist. The coefficient asked for ("state precisely which") is the third x-derivative at FCC, kappa = W/B_2.
- Metric (width of the certified bracket of (a_t, u_t)): NOT AVAILABLE, the object does not exist; what is certified
  instead is its absence on a in [1, infinity). Brackets obtained on the way: a_B (7.3e-41), a_s (9.2e-41),
  a_h (9.2e-41), u_1 at five a (about 1e-26).

## 4. What is NOT shown
- Anything off the Bain path: transversal stability of the BCT phases, and the claim that the 5D ground state lies on
  the path, are Tier X (F11-E; 28-point agreement in Observation 7). Proposition 4 is a statement about path minimisers.
- Global minimality on the path at the coexistence points (only strict local minimality of both wells is certified);
  uniqueness of the root (x1, u1); the lines u_1(a), u_sn(a) between and beyond the five certified a.
- Uniqueness of the zeros a_B, a_s, a_h inside their windows of width 2e-12 (signs are certified outside the windows).
- S_2 > 0 beyond a = 30 (not needed here; F9-H2 lists the same gap). Other zeros of V''''_{a,1}(0).
- The large-a asymptotics (Observation 8) and monotonicity of the jump in a: numerical and heuristic only.
- Non-lattice configurations; other potentials. No novelty claim: no literature search was done in this test beyond
  ../../LIT_REVIEW_2026-12 (which has no Landau/tricritical statement for this family); whether a_B (Bain instability
  of BCC for one Gaussian, a = 1.4993) is in the literature was not searched. "Not searched" is not "new".
- Producer = this session; no independent verification yet.

## 5. Files and reproduction
bainjet.py (Arb jets of Theta_a in x), it00_selftest.py, it01_kill.py, it02_scan.py, it03_notricrit.py, it04_coex.py,
it05_f11check.py, it06_mcc.py, it07_lines.py, it08_axis.py, their *_output.txt / *.json, LOG.md. Discarded runs kept:
it03_v1_STOPPED_output.txt, it03_v2_FAILED_output.txt.
   cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F12_tropical/H2
   for s in it00_selftest it01_kill it02_scan it03_notricrit it04_coex it05_f11check it06_mcc it07_lines it08_axis; do
     taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I $s.py; done
CPU: about 1 min for it03, 6 min for it08, under 30 s for each other script. it00 and it08 read F9-H2 only for
comparison (it00 imports ../../F9_frontier/H2/arbtheta.py; it08 asserts inclusion in the F9 bracket of a_s); it05
reads ../../F11_rust_phase/RESULT_E.md. Nothing outside this directory was written.
