# F12-H3. Lattice-level test of the Torquato-Stillinger picture in d = 3, with coexistence: result (2026-12-15)

Outcome: KEPT. Kill criteria not triggered (potential in scope; certified margin positive). Producer report, not yet
verified by a second party. Tiers: [C] proved here by hand, [B] certified with Arb (python-flint, 300 bits, enclosed
tails), [L] cited, [X] floating point / grid.

## 0. Setting and notation
f_a(r^2) = e^{-pi a r^2} + a^{-3/2} e^{-pi r^2/a}, a = 16. L a lattice of covolume one in R^3, L* its dual,
theta_L(s) = sum_{x in L} e^{-pi s |x|^2}. Specific volume v = 1/rho. Energy of the lattice v^{1/3} L (pair sum over
the neighbours of one particle; the physical energy per particle is half of it, which changes no sign and no ratio):
   E_L(v) := sum_{x in L, x != 0} f_a(v^{2/3} |x|^2).
FCC, BCC, mcc = BCT(sqrt2, 2) as in F9-H2 (FCC* ~ BCC, mcc* ~ mcc, F9-H2 Lemma 1 [C there]).
Envelope: env(v0) := inf of sum_i lambda_i E_{L_i}(v_i) over finite families with L_i in {FCC, BCC}, v_i > 0,
lambda_i >= 0, sum lambda_i = 1, sum lambda_i v_i = v0 (lower convex envelope of the two curves in the (v, E) plane; it
contains every Maxwell double tangent FCC/BCC, FCC/FCC, BCC/BCC; lambda_i are particle fractions).

## 1. What arXiv:0710.5315 says, and scope [L, READ in full: v3, 11 pages, full text]
Class of potentials (p. 2): "We consider those stable radial pair potentials v(r) that are bounded and absolutely
integrable and call such functions admissible. Thus, the corresponding Fourier transform v~(k) ... exists, which we
also take to be admissible". Complete monotonicity (p. 8): "A radial function f(r) is completely monotonic if it
possesses derivatives f^(n)(r) for all n >= 0 and if (-1)^n f^(n)(r) >= 0."
Conjecture (pp. 8-9), exact wording: "The Gaussian potential, exponential potential, the dual of the exponential
potential, and any other admissible potential function that is completely monotonic (CM) in distance or squared
distance share the same ground-state structures in R^d for 2 <= d <= 8 and d = 24, albeit not at the same densities.
For any such potential function, the ground states are the Bravais lattices corresponding to the densest known sphere
packings [21] for 0 <= rho <= rho_1 and the reciprocal Bravais lattices for rho_2 <= rho < infinity, where rho_1 and
rho_2 are the density limits of phase coexistence of the low- and high-density phases, respectively. Whenever, the
Bravais and reciprocal lattices are self-dual (d = 2, 4, 8 and 24) rho_1 = rho_2, otherwise rho_2 > rho_1 (which
occurs for d = 3, 5, 6 and 7)."
Competitors: ALL configurations (ground states in the ensemble sense; coexistence states are "not even periodic",
p. 8 and note [16]). Coexistence is by "the Maxwell double-tangent construction in the U - rho^{-1} plane" (Theorem 2).
In d = 3: FCC for rho <= rho_1, BCC for rho >= rho_2, FCC/BCC coexistence in between.
Scope of f_a [C]: bounded (by 1 + a^{-3/2}), absolutely integrable, radial; its Fourier transform is again a positive
combination of two Gaussians (Gaussians are self-similar under Fourier transform), hence positive (so f_a is stable),
bounded and integrable: admissible in the sense above. f_a is a positive combination of e^{-c r^2}, hence completely
monotone in squared distance. d = 3 is in the list. So f_a IS in the scope of the conjecture as written; the kill
clause "out of scope" does not apply.
Known status [L, arXiv:0811.1236v2 READ in full]: Cohn-Kumar disprove the conjecture in d = 5 and 7 (non-Bravais
lattices lower than D_5, E_7 in the dilute limit of the Gaussian core model) and write that in R^3 the FCC result
"is consistent with the conjecture". They treat the single Gaussian only.

## 2. Statements obtained

**Lemma 0 [C, Poisson is L classical].** E_L(v) = 1/v - a^{-3/2} + m_L(v), m_L(v) := P_L(v) + Q_L(v) > 0,
P_L(v) = theta_L(a v^{2/3}) - 1, Q_L(v) = (theta_{L*}(a v^{-2/3}) - 1)/v.
Proof. E_L(v) = P_L(v) + a^{-3/2}(theta_L(v^{2/3}/a) - 1). Poisson at covolume one, theta_L(s) = s^{-3/2} theta_{L*}(1/s),
with s = v^{2/3}/a gives a^{-3/2} theta_L(v^{2/3}/a) = v^{-1} theta_{L*}(a v^{-2/3}). QED.
Control [X]: direct real-space summation agrees with the formula to the truncation size (3.5e-57 at v = 1, 3e-68 at
v = 1.3; it01).
Consequence [C]: E_{L*}(1/v) + kappa = v (E_L(v) + kappa), kappa = 1 + a^{-3/2} = f_a(0) (this is the duality relation (4) of
arXiv:0710.5315 for a self-dual potential); in particular H(v) := E_FCC(v) - E_BCC(v) satisfies H(1/v) = -v H(v).

**Lemma 1 [C] (supporting line).** Let v0 > 0, 0 < delta < v0, c real, sigma real. Put t = v - v0 and
l(v) = 1/v0 - a^{-3/2} + c - (1/v0^2 + sigma) t. Then E_L(v) - l(v) = t^2/(v v0^2) + m_L(v) - c + sigma t, and if
E_L >= l on (0, infinity) for L = FCC and BCC, then env(v0) >= l(v0) = 1/v0 - a^{-3/2} + c.
Proof. 1/v - 1/v0 + t/v0^2 = t^2/(v v0^2). For an admissible family, sum lambda_i E_{L_i}(v_i) >= sum lambda_i l(v_i)
= l(sum lambda_i v_i) = l(v0) because l is affine. QED.
Far region [C]: t -> t^2/v is increasing for v > v0 and decreasing for v < v0 (derivative (v - v0)(v + v0)/v^2), so
for |t| >= delta, t^2/(v v0^2) >= delta^2/((v0 + delta) v0^2). With sigma = 0 and m_L > 0 it is therefore enough that
(i) m_L(v) >= c for |v - v0| <= delta, L in {FCC, BCC}, and (ii) c <= delta^2/((v0 + delta) v0^2).

**Lemma 2 [C] (convexity).** For L in {FCC, BCC} and a = 16, m_L is convex on (0, 2].
Proof. Termwise (the series converge locally uniformly with all derivatives). For c > 0:
(e^{-c v^{2/3}})'' = e^{-c v^{2/3}} ((4/9) c^2 v^{-2/3} + (2/9) c v^{-4/3}) > 0. For phi(v) = v^{-1} e^{-c v^{-2/3}}, with
y = c v^{-2/3}: (log phi)' = (-1 + (2/3) y)/v, (log phi)'' = (1 - (10/9) y)/v^2, so
phi''/phi = ((4/9) y^2 - (22/9) y + 2)/v^2 = (4/9)(y - 1)(y - 9/2)/v^2 >= 0 for y >= 9/2. Here c = pi a |x|^2 with
x in L* non-zero, |x|^2 >= (3/4) 2^{2/3} > 1.19 (minimal norm of BCC; FCC has 2^{1/3}), so for v <= 2:
y >= 16 pi 1.19 2^{-2/3} > 37 > 9/2. QED.

**Theorem 1 [C + B] (the preregistered statement, a = 16, density one).**
   env(1) - E_mcc(1) >= 1.4391083936549192946371e-26 > 0,
   M := (env(1) - E_mcc(1))/(T_a(FCC) - 2) >= 0.16798333184050945078537470523   (T_a(FCC) - 2 = m_FCC(1) = 8.5669713648808339075e-26),
   and M <= 0.16798333184050945078537470527 (explicit chord), so the bound is sharp to 28 digits.
Hence mcc at density one has strictly lower energy than FCC, than BCC, and than every coexistence of FCC and/or BCC
phases of any densities with mean density one.
Proof. Lemma 1 at v0 = 1 with delta = 1e-6, sigma := the double nearest to -(m_FCC'(1) + m_BCC'(1))/2
(sigma = 4.2834856824e-26; any value is admissible), b_L := m_L'(1) + sigma. For |t| <= delta, Lemma 2 gives
m_L(v) >= m_L(1) + m_L'(1) t, and 1/v >= 1/(1 + delta), so
E_L - l >= t^2/(1 + delta) + b_L t + m_L(1) - c >= m_L(1) - c - b_L^2 (1 + delta)/4, which is >= 0 for
c := min_L (m_L(1) - b_L^2 (1 + delta)/4). For t >= delta: t^2/v + sigma t = t (t/v - |sigma|) >= delta (delta/(1 + delta) - |sigma|)
(both factors increasing in v and positive); for t <= -delta (so 0 < v < 1): t^2/v + sigma t >= |t| (|t| - |sigma|) >= delta (delta - |sigma|).
[B] (it03): m_FCC'(1) = 3.0272678929356503e-24, m_BCC'(1) = -3.1129376065844586e-24 (formula
m_L'(1) = (2/3) a theta_L'(a) - (theta_{L*}(a) - 1) - (2/3) a theta_{L*}'(a)), c = 8.5669713648808339075447e-26,
both far bounds = 1.0000e-12 > c, and c - m_mcc(1) = 1.43910839365491929463717e-26 > 0 with
m_mcc(1) = 2(theta_mcc(16) - 1) = 7.127862971225914612907561e-26. Upper bound: the chord between FCC at v = 1 - s and
BCC at v = 1 + s (weights 1/2, s = 1.535051374880e-24) has value 1 - a^{-3/2} + s^2/(1 - s^2) + (m_FCC(1 - s) + m_BCC(1 + s))/2. QED.
Other normalisations of the same margin [B]: (env(1) - E_mcc(1))/E_mcc(1) >= 1.4619e-26 (E_mcc(1) = 0.984375 + 7.1e-26);
lattice-only gap D = E_FCC(1) - E_mcc(1) = 1.439108393654919294637407e-26 (equal to F9-H2 Theorem B at a = 16).

**Corollary 1 [C + B] (size of the coexistence effect).** The Maxwell gain G := min(E_FCC, E_BCC)(1) - env(1) satisfies
2.35638272352e-48 <= G <= 2.35638507991e-48 (= (m_FCC'(1) - m_BCC'(1))^2/16 up to a factor 1 + 1e-6), i.e.
G/D = 1.6374e-22. FCC/BCC coexistence does lower the energy below both lattices at density one (as Theorem 2 of
arXiv:0710.5315 says it must in a coexistence interval), but by 22 orders of magnitude less than mcc does. The
double tangent touches FCC at v = 1 - 1.535e-24 and BCC at v = 1 + 1.535e-24 (test chord; not certified as the optimum).

**Theorem 2 [C + B] (a density interval, not one point).** For every v0 in [0.99527812230904544, 1.0047442796084636],
E_mcc(v0) < env(v0). In densities: for every rho in [0.9952781223, 1.0047442795] the mcc lattice of density rho has
strictly lower energy than FCC, BCC and every FCC/BCC coexistence of mean density rho.
The interval is essentially the whole lattice-level window: m_mcc = m_BCC at
v_+ in [1.004744280608463595757451272, 1.004744280608463595757451357] and m_mcc = m_FCC at v_- = 1/v_+ (bracket
[0.99527812130904541753606934, 0.99527812130904541753606943]); beyond these points one of the cubic lattices at the same
density is lower than mcc (signs certified at the bracket ends only).
Proof. Lemma 1 with sigma = 0, delta = 1e-12, far-region criterion (i)-(ii), on 374 cells [x0, x1] covering the
interval; on a cell, by monotonicity [C] (P_L decreasing in v; theta_{L*}(a v^{-2/3}) - 1 increasing; 1/v decreasing):
m_L >= c_L := P_L(x1 + delta) + (theta_{L*}(a (x0 - delta)^{-2/3}) - 1)/(x1 + delta) on [x0 - delta, x1 + delta], and
m_mcc <= u := P_mcc(x0) + (theta_mcc(a x1^{-2/3}) - 1)/x0 on [x0, x1]. [B] (it05): min(c_FCC, c_BCC) > u and
delta^2/((x1 + delta) x1^2) > min(c_FCC, c_BCC) on all 374 cells, 0 failures; smallest relative margin 3.95e-8. QED.

**Theorem 3 [C + B] (the literal conjecture fails already for FCC and BCC: re-entrance).** At a = 16:
(a) [B] H(v) = E_FCC(v) - E_BCC(v) > 0 on [1 + 1e-12, 64 - 1e-9], H < 0 on [64 + 1e-9, 1e4], H(64) = G(256) < 0 where
G(s) = theta_FCC(s) - theta_BCC(s) (because G(1) = 0), and H changes sign in (64 - 2e-30, 64). By H(1/v) = -v H(v) [C]:
H < 0 on [1/(64 - 1e-9), 1/(1 + 1e-12)], H > 0 on [1e-4, 1/(64 + 1e-9)]. In increasing density, the lower of the two
cubic lattices is: FCC (rho < 1/64), BCC (1/64 < rho < 1), FCC (1 < rho < 64), BCC (rho > 64) on the certified ranges.
(Certificate: 6381 + 5905 interval boxes, 0 failures, it04. Not covered: v in (1, 1 + 1e-12), the two windows of width
2e-9 around 64 and 1/64, v > 1e4 and v < 1e-4.)
(b) [C, uses only H(2) > 0 and H(1/2) < 0 from (a)] No pair rho_1 < rho_2 makes the conjecture true for f_16.
Proof. If rho_1 >= 1/2 the ground state at rho = 1/2 would be FCC, but BCC at the same density is lower (H(2) > 0).
If rho_2 <= 2 the ground state at rho = 2 would be BCC, but FCC is lower (H(1/2) < 0). So rho_1 < 1/2 < 2 < rho_2 and
density one lies in the coexistence interval: the ground-state energy at v = 1 would be
lambda E_FCC(v1) + (1 - lambda) E_BCC(v2) with v1 = 1/rho_1 > 2, v2 = 1/rho_2 < 1/2, lambda v1 + (1 - lambda) v2 = 1.
By Lemma 0 and 1/v = 2 - v + (v - 1)^2/v this is >= 1 - a^{-3/2} + lambda (v1 - 1)^2/v1 + (1 - lambda)(v2 - 1)^2/v2
>= 1 - a^{-3/2} + 1/2, since (v - 1)^2/v >= 1/2 for v >= 2 and for v <= 1/2. But the FCC lattice of density one has
energy 1 - a^{-3/2} + 8.57e-26 [B], lower by 0.5. QED.
Mechanism [C, heuristic part X]: near v = 1 the narrow Gaussian (scale a v^{2/3}, favours FCC) and the wide one
(scale v^{2/3}/a, favours BCC) exchange dominance; far from v = 1 one Gaussian alone decides and crosses its own
self-dual scale at v = a^{+-3/2}.

**Observation 4 [X] (Bain-path scan, it06).** Minimising m_BCT(c/a; v) over the Bain path on a grid: the minimiser is
FCC for v <= 0.990, an interior BCT for 0.993 <= v <= 1.007 (c/a = 1.297, 1.259, 1.229, 1.202, 2^{1/4} at v = 1,
1.176, 1.151, 1.124, 1.091), BCC for v >= 1.010. Density moves the lattice along the Bain path; the BCT window is
wider than the fixed-mcc window of Theorem 2. Bain path only; no transversal check, no envelope certificate.

## 3. Reading of the result against the conjecture
- Literal form (one FCC range, one BCC range, one coexistence interval): contradicted for f_16 by Theorem 3, with FCC
  and BCC only and a margin of 0.5 in energy. The mcc lattice is not needed for this.
- Weaker "structure" form (at every density the ground state is FCC, BCC or an FCC/BCC coexistence, any number of
  transitions allowed): contradicted for f_16 on the density interval of Theorem 2, by the mcc lattice.
- Both are statements "the configurations named by the conjecture are not ground states there". Neither says what
  the ground state is.
- Prior art: not found (see LOG.md: two papers read in full, one search). This is "not found", not a novelty claim.
  Theorem 3 uses nothing beyond the known single-Gaussian FCC/BCC order and Poisson summation; it may well be known
  or considered obvious for two-scale mixtures. MathSciNet / Google Scholar not searched.

## 4. What is NOT shown
- Nothing about non-lattice periodic configurations (HCP, lattices with a basis) or disordered ones, neither as
  competitors of mcc nor as components of a coexistence. mcc is NOT shown to be the ground state at any density.
- Coexistence is treated in the thermodynamic limit by the convex envelope in v of the energy per particle
  (interface energy neglected, which favours the coexistence side: the bound is conservative for our purpose).
  Coexistences involving a third phase are irrelevant to the conjecture and not treated.
- Only a = 16. No statement for other a (the sign of D requires a > a_c = 10.7445, F9-H2), none for u != 1.
- Global minimality of mcc among lattices at v = 1 is not used and not shown here (F11-C producer report, unverified).
- Theorem 2 certifies the fixed lattice mcc only; the optimal BCT at v != 1 is Tier X (Observation 4).
- Theorem 3(a): uniqueness of the sign change near v = 64 inside the 2e-9 window, and the ranges listed as not
  covered, are not certified. Theorem 3(b) needs only two point signs.
- Absolute size: the mcc margin is 1.4e-26 on an energy of 0.98; the statements are exact but the effect is tiny.
  The relative number 0.168 refers to the lattice-dependent part T_a - 2 only.
- The normalisation of the metric ("relative") was not fixed in HYPOTHESES.md; I fixed it in LOG.md before the first
  run (division by T_a(FCC) - 2). Other normalisations are given in Theorem 1.
- Dependence: arbtheta.py is copied unchanged from F9-H2 (product formula and tail bounds proved there); the BCT
  duality (A, C) -> (2/A, 4/C) is F9-H2 Lemma 1. My independent control of these is Tier X only (it01 direct sums).
- Not verified by a second party (producer != verifier still to be done).

## 5. Reproduction (each under 1 min except it04, about 50 s; cores 2,3)
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F12_tropical/H3
PY="taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I -u"
$PY it01_baseline.py    # Lemma 0 control, D(16)                    -> it01_output.txt
$PY it02_line.py        # first certificate (slope -1, delta 1e-9)  -> it02_output.txt, it02_line.json
$PY it03_tilted.py      # Theorem 1, Corollary 1                    -> it03_output.txt, it03_tilted.json
$PY it04_reentrant.py   # Theorem 3(a)                              -> it04_output.txt, it04_reentrant.json
$PY it05_window.py      # Theorem 2                                 -> it05_output.txt, it05_window.json
$PY it06_bct_scan.py    # Observation 4 (Tier X)                    -> it06_output.txt, it06_bct_scan.json
$PY it07_controls.py    # controls + planted fault (needs it03_tilted.json) -> it07_output.txt
Files: h3lib.py (definitions), arbtheta.py (copy from F9-H2), LOG.md (7 iterations of 12; about 7 CPU min of 45).
it04_probe.py is a debug probe, not part of the result. Nothing committed, pushed or deleted.
