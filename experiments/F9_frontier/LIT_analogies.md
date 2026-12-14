# F9 literature sweep C: analogies in other mathematics and other fields (2026-12-14)

Scope: structures analogous to "optimal at every scale yet zeros off the line" (Leech: Phi = 0, phi > 0) or to a
minimax-over-scales frustration index. Written before HYPOTHESES.md, as required by PREREG.md step 1.

Reading status codes: FULL = full text read through the tool (pages returned by the PDF reader, possibly not every page);
ABS = abstract or search snippet only; SEC = secondary source only; NOT READ = cited from memory, "not verified".
No theorem number is quoted unless it appears in the text returned to me. Preprints dated 2026 are unrefereed;
they are tier [L] only "as preprint, not independently checked".

Where I looked: alphaXiv discovery (5 queries: Duursma zeta / extremal self-dual codes; modular bootstrap / Narain /
sphere packing; Fourier quasicrystals / crystalline measures / Fourier interpolation; universally optimal codes;
Epstein zeros off the line), web search (4 queries: Duursma ultraspherical; Hartman-Mazac-Rastelli; frustration
index of signed graphs and Frank-Kasper; maximin-efficient designs / compromise programming). Not searched: MathSciNet,
zbMATH, Google Scholar citation trails, books (Martinet, Sadoc-Mosseri, Conway-Sloane) - these are "not verified".

---------------------------------------------------------------------------------------------------------------

## 0. Two prior-art items that change the state of the programme (found while sweeping)

These are not analogies; they are direct hits on the scale side and must be handled before any F9 claim.

P1. S. Luo, J. Wei, "On Sarnak-Strombergsson conjecture", arXiv:2609.17356v1 (15 Sep 2026). FULL (pages 1-5, 10, 13-14,
20, 27, 47, 55 returned). Statement read (their Theorem 1.1): for covolume-one lattices in R^3, Theta(alpha, L) >=
Theta(alpha, FCC) if alpha > 1, >= Theta(alpha, BCC) if alpha < 1, and at alpha = 1 the minimisers are exactly FCC and BCC;
equality cases are stated. Their Theorem 1.2: E(L, s) >= E(FCC, s) for every real s > 3/2. Proof is computer-assisted
(interval evaluation, complete coverings, rational bounds; the authors state the calculations "are distinct from an
independent mathematical audit or a proof-assistant formalization").
Consequence for us: if accepted, m_alpha in dimension 3 is explicit (FCC branch above 1, BCC branch below 1), so
Phi_3 = min_L sup_alpha [theta_L(alpha) / theta_{FCC or BCC}(alpha) - 1] has an exactly known denominator. Our
Theorem "dual-scale obstruction" for d = 3 (Phi_3 > 0) is independent of this and stays [C]; but any certified
enclosure of Phi_3 becomes much cheaper (see H1).
What they do NOT do (read on their p. 47): "These arguments give no conclusion when the support crosses the transition";
they treat Gaussian mixtures supported on one side of alpha = 1 only. No minimax-over-scales quantity, regret, or
compromise lattice appears in the pages returned. They do remark (p. 4) that "the mcc lattice can be viewed as the
geometric mean of the fcc and bcc lattices". So the index Phi_3 and the conjecture that m.c.c. attains it are, as far
as these pages show, not in that paper. Not verified: the pages not returned (6-9, 11-12, 15-19, 21-26, 28-46, 48-54).

P2. S. Luo, J. Wei, "On minima of theta and Epstein zeta functions in dimension four", arXiv:2609.37615v1 (29 Sep 2026).
FULL (pages 1-2, 5, 8, 11, 13-17, 19-20, 27, 36-37 returned). Statement read (their Theorem 1.1): for every alpha > 0 and
every covolume-one lattice L in R^4, Theta(alpha, L) >= Theta(alpha, D4), with equality iff L is isometric to D4.
Their Theorem 1.2: same for E(L, s), s > 2. Corollary 5.1: same for positive Gaussian mixtures. Computer-assisted.
Consequence: our statement "Phi_4 = 0 iff D4 is a universal optimum among lattices" becomes "Phi_4 = 0" [L, preprint,
not independently checked], and our Tier X value Phi_4^{[1/8,8]} ~ 9e-15 is superseded as evidence.
THREAT: the paper's d = 4 numerics have no novelty left; the paper must cite P2 and downgrade its own d = 4 line to a
consistency check. The list of dimensions with Phi_d = 0 would read {2, 4, 8, 24} (d = 1 trivial), all four being the
dimensions with an isodual universally optimal lattice.

Also seen (ABS only): S. Luo, J. Wei, "On ratios of theta functions", arXiv:2605.07580 (motivated by averaged Narain
partition functions); "Bootstrapping Euclidean Lattices", arXiv:2606.13771 (spectral identities on flat tori and
semidefinite programming bounds; abstract only - a possible competitor for certified lower bounds on lattice
functionals, NOT READ beyond the abstract).

---------------------------------------------------------------------------------------------------------------

## 1. Coding theory: Duursma zeta functions (the closest formal analogue of phi)

Sources.
- K. Chinen, "Extremal invariant polynomials not satisfying the Riemann hypothesis", arXiv:1709.03389. FULL.
  Definition 1.1 (read): for W(x,y) = x^n + sum_{i>=d} A_i x^{n-i} y^i and q, the zeta polynomial P(T) of degree at most
  n - d is defined by: the coefficient of T^{n-d} in P(T) (y(1-T) + xT)^n / ((1-T)(1-qT)) equals (W(x,y) - x^n)/(q-1).
  For a self-dual [n, n/2, d] code, P(T) = P(1/(qT)) q^g T^{2g}, g = n/2 + 1 - d (their (1.3)), which comes from
  MacWilliams invariance. Definition 1.2: W satisfies the Riemann hypothesis if all roots of P lie on |T| = 1/sqrt(q).
  Problem 1.3 (attributed to Duursma, "Open Problem 4.2" of his 2001 DIMACS paper): prove or disprove that all extremal
  weight enumerators satisfy the Riemann hypothesis. Chinen states: "So far, we do not know an example of an extremal
  weight enumerator which does not satisfy the Riemann hypothesis", and "There are examples of self-dual codes both
  satisfying and not satisfying the Riemann hypothesis". His Theorems 3.1, 3.2: for q = 6 + 2 sqrt 5 (not a prime power,
  no code) there are extremal sigma_q-invariant polynomials violating RH. His conclusion: "the extremal property is
  neither a necessary nor a sufficient condition for the Riemann hypothesis" (in the broad, formal sense).
- I. Duursma, "A Riemann hypothesis analogue for self-dual codes" (DIMACS 56, 2001) and "Extremal weight enumerators and
  ultraspherical polynomials" (Discrete Math. 268, 2003). SEC (via Chinen and a search summary). Search summary says
  Duursma proved RH for all extremal Type IV codes; "not verified" by me.
- K. Chinen, "On the Riemann hypothesis for self-dual weight enumerators of genus three", arXiv:1811.08246. ABS.
- H. Cohn, Y. Zhao, "Energy-minimizing error-correcting codes", arXiv:1212.1913. ABS: "many familiar families of
  error-correcting codes minimize a broad class of potential energies" (linear programming bounds). Which codes are in
  the list: not verified. Afkhami-Jeddi et al. (section 2 below, read) say the analogue of "LP bound proves universal
  optimality" fails for binary codes, citing their ref. [45] (not read).

Dictionary (mine, [C]-level bookkeeping, nothing deep):
  lattice L            <-> linear code C;         theta_L(alpha)  <-> W_C(1, t), t in (0,1) ("scale" = t);
  Poisson alpha -> 1/alpha, L -> L*  <-> MacWilliams t -> (1-t)/(1+t), C -> C-perp;
  isodual lattice      <-> (formally) self-dual code;   Epstein zeta, line Re s = d/2 <-> Duursma P(T), circle |T| = q^{-1/2};
  phi(L) = sup Re rho - d/2  <-> phi_code(C) = max over roots of | log(|rho| sqrt q) |;
  universal optimality (CKMRV) <-> universally optimal codes (Cohn-Zhao);
  extremal lattice (Leech)     <-> extremal code (Golay), via Construction A.
The dictionary is not exact: Duursma's P is obtained after dividing out MDS enumerators (a normalisation with no
agreed lattice counterpart), so "Duursma RH" is not the image of "Epstein RH" under Construction A.

Quick check done in this sweep (kept: lit_checks/duursma_flint.py, lit_checks/duursma_flint.out; exact rational P(T)
from Chinen's Definition 1.1, roots enclosed with Arb via python-flint at 200 bits; q = 2). Tier [B] for "a root is
certified off the circle"; for the other rows the statement is only "every root is within 3.2e-60 of the circle"
(an enclosure, NOT a proof that the roots are on the circle).
  e8 (Hamming [8,4,4]):   P = (1 + 2T + 2T^2)/5; roots within 3.0e-60 of the circle.
  e8^2 (n=16, d=4, g=5):  all 10 roots within 3.1e-60 of the circle.
  e8^3 (n=24, d=4, g=9):  a root is certified OFF the circle; max | |rho| sqrt2 - 1 | <= 0.3632.   [B]
  e8 x g24 (n=32, d=4):   certified OFF the circle (0.3856).   [B]
  extremal Type II enumerators (Gleason ring, d = 4[n/24] + 4), n = 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 120,
  136, 144, 168, 192: every root within 3.2e-60 of the circle. Sanity: A_8(24) = 759, A_8(32) = 620, A_12(48) = 17296,
  A_16(72) = 249849; sum of coefficients = 2^{n/2}; P(1) = 1 in every case.
No novelty is claimed: this is the kind of evidence behind Duursma's problem and is presumably in his papers (not
verified). What matters for us is the PATTERN against T1:
  lattices (T1, F8):  rank 8 and 16: phi <= 0;  rank 24: phi > 0 for every Niemeier lattice INCLUDING the extremal one (Leech);
  codes (this check): n = 8 and 16: on the circle (to 3e-60);  n = 24: the non-extremal e8^3 is off, the EXTREMAL Golay
  enumerator is on (to 3e-60), and extremal enumerators stay on up to n = 192.
So on the code side extremality appears to restore the Riemann hypothesis, while on the lattice side it does not.
The mechanism on the lattice side is the cusp form (T1: theta_L eigenform iff 2k in {8,16}); the Duursma normalisation
has no cusp-form obstruction of that kind. This asymmetry is the most informative thing the coding analogy gives.

Transfers suggested.
 (a) A code-side scale frustration: Phi_code(n,k) = min over [n,k] codes C of sup_{t in (0,1)} [ W_C(1,t)/m_t - 1 ],
     m_t = min over [n,k] codes. It is a FINITE problem (classification of self-dual codes is known for small n; exact
     counts not verified here), with the MacWilliams involution giving the dual-scale structure of our Definition
     "dual-scale structure". Our obstruction theorem transfers verbatim: if the minimiser at small t (largest minimum
     distance, fewest minimum words) is not formally self-dual, then Phi_code > 0. This gives an exactly solvable
     testbed for the bridge question S3 (is there any relation between Phi-type regret and phi-type root displacement?).
 (b) A lattice-side Duursma normalisation: find the lattice analogue of "divide by MDS enumerators" (candidates: divide
     the completed Epstein zeta by the genus/Siegel-Weil Eisenstein part; or the "zeta polynomial" of the theta series in
     the basis E_4^a Delta^b). If a normalised zeta of the Leech lattice has its zeros on a line while the Epstein zeta
     does not, "arithmetic frustration" would be shown to be normalisation-dependent - a negative but important result.

Threat to novelty: S4 (PREREG seed) as "Duursma zeta of extremal codes satisfies RH" is a 25-year-old open problem with
a literature (Duursma, Chinen, others); we must not present numerical confirmation as new. What I did not find anywhere
(queries above): any minimax-over-t regret index for codes, or any comparison of Duursma-RH with Epstein-zeta zeros of
the Construction A lattice.

---------------------------------------------------------------------------------------------------------------

## 2. Conformal field theory: modular bootstrap and Narain lattices

Sources.
- T. Hartman, D. Mazac, L. Rastelli, "Sphere packing and quantum gravity", arXiv:1905.01319, JHEP 12 (2019) 048. ABS +
  SEC (described in detail in the next item, which I read). Statement (abstract): the modular bootstrap bound for chiral
  algebra U(1)^c maps exactly to the Cohn-Elkies LP bound in d = 2c; analytic functionals reproduce the magic functions
  at c = 4, 12.
- N. Afkhami-Jeddi, H. Cohn, T. Hartman, D. de Laat, A. Tajdini, "High-dimensional sphere packing and the modular
  bootstrap", arXiv:2006.02560v2. FULL (pages 1-5, 8-13, 23, 28, 39 returned). Read: spinless bootstrap = eigenfunction
  uncertainty principle (f-hat = -f, f >= 0 beyond r, Delta_gap = r^2/2); known sharp cases c = 1/2, 4, 12 and conjecturally
  c = 1; numerics "rule out sharp bounds for all other c < 90" (their caveat: not a proof); implied kissing number at
  d = 4 is 26.43..., above 24, so no packing attains the LP bound in R^4. The problem is defined for NON-INTEGER c via
  the Hankel transform, and c = 3/2 behaves irregularly. They note (p. 10-11) that LP bounds also apply to ground states
  under pair potentials and mention a conjecture that the LP bound for sphere packing extends to the Gaussian core model
  (their ref. [44], not read). Nothing on Epstein zeros or on a minimax over scales in the pages returned.
- H. Chu, Y. Jung, "Maximizing the spectral gap for free bosonic CFTs", arXiv:2610.22633v1. FULL (pages 1-10, 12-15, 18,
  20-21). Read: Theorem 1: Delta_1 <= 2/3 on Narain lattices in R^{2,2}, equality iff Lambda(A_2) (SU(3)_1). Theorem 2:
  Delta_1 <= 3/4 in R^{3,3}, equality iff Lambda(A_3) (SU(4)_1), via the Hermite-Rankin constant gamma_{4,2} = 3/2 and D4.
  Theorem 11: at c = 3 there is a local, non-global maximum (from A4). Theorem 12: a determinant-one Gram matrix E
  underlies a Narain lattice iff there is an even symmetric integral K with K E^{-1} K = E and tr(E^{-1} K) = 0. Section 5:
  E8, K12, BW16 each admit a unique Narain structure (computer enumeration); the best known lattices in dimensions
  10, 14, 18, 20, 22 are excluded arithmetically; the LEECH LATTICE CANNOT underlie a Narain lattice (trace-zero
  involutions of Co_0; also excluded numerically by Afkhami-Jeddi-Cohn-Hartman-Tajdini, JHEP 2021, not read).
- "Extremal Geometry of Narain Lattices", arXiv:2612.03720 (2 Dec 2026). ABS: scalar gap bounded by the Berge-Martinet
  constant, 2 Delta_sc <= (gamma'_c)^2. The Berge-Martinet constant is the dual-pair Hermite constant
  sup_L (min L . min L*)^{1/2} (definition from memory, "not verified").
- Narain averaging = Eisenstein series (Maloney-Witten; Afkhami-Jeddi et al. 2021): SEC/ABS only (arXiv:2611.02515
  abstract: "The ensemble average of Narain CFTs over their moduli space is a real-analytic Eisenstein series").

Why this is a real analogue. A Narain lattice is unimodular in R^{2c}, and (my remark, [C], one line: Lambda even
self-dual for J_c implies the Euclidean dual is J_c Lambda, an isometric copy) every Narain lattice is Euclidean-ISODUAL.
The spinless torus partition function at tau = i beta is, up to the eta factor, theta_Lambda(beta). So the Narain
moduli space O(c,c;Z)\O(c,c)/O(c)xO(c) is a natural sub-family of isodual lattices in dimension 2c on which our scale
family lives with r(alpha) = r(1/alpha) automatically. "Spectral gap maximisation" is the alpha -> infinity corner of it.

Transfers suggested.
 (c) Narain frustration index Phi^N_c = inf over Narain lattices of sup_beta [theta_Lambda(beta)/m_beta - 1], with m_beta
     the minimum over ALL covolume-one lattices in R^{2c} (or the Narain-restricted minimum: two different indices).
     Then, with the cited results: Phi^N_4 = 0 (E8 is Narain [Chu-Jung, read] and universally optimal [CKMRV]);
     Phi^N_12 > 0 PROVIDED the Leech lattice is the unique theta-minimiser among lattices at some scale (CKMRV
     uniqueness statement not re-read, "not verified") - a case where Phi_24 = 0 but an ARITHMETIC constraint
     (existence of the even form K) creates scale frustration. At c = 1 the hexagonal lattice is not Narain (c = 1
     Narain lattices form the one-parameter radius family), so Phi^N_1 > 0 and should be computable in closed form
     with Jacobi theta functions. At c = 2 (Lambda(A_2), product of two hexagonal lattices in the SL2 x SL2 picture) and
     c = 3 (Lambda(A_3) from D4) the gap maximiser is known; whether it is optimal at every beta is exactly a Phi = 0
     question on a locally symmetric space where everything is explicit.
     This turns "frustration" into a statement about a physical moduli space and links S1 (genus / Siegel-Weil) to the
     averaged partition function.
 (d) Dual certificates. The bootstrap/LP method bounds by exhibiting a FUNCTIONAL, not by covering the moduli space.
     For Phi_3 (A2 of F8 failed with a covering) the analogue is: Phi_3 >= t as soon as there is a positive measure mu
     on scales with min_L Int theta_L dmu > (1 + t) Int m_alpha dmu. With P1, m_alpha is explicit. For a two-atom
     mu = delta_{a} + w delta_{1/a} this is the bound already in the paper (line "Phi_d >= min_L max(r_L, r_L*)");
     the transfer is to optimise over mu and to certify min_L of ONE mixture energy with the Luo-Wei / Sarnak-
     Strombergsson local-global scheme instead of a 5-dimensional cover at every scale.
 (e) Non-integer dimension. The LP side is defined for real c; a relaxed index Phi^LP_d (is one LP-optimal "spectrum"
     simultaneously optimal for all Gaussian scales?) can be asked for real d. Sharp cases are only d = 1, 2, 8, 24;
     d = 4 has Phi_4 = 0 (P2) but the LP bound is NOT sharp there (implied kissing number 26.43, read). So d = 4 is a
     dimension where lattice scale-optimality holds without an LP certificate - this separates "Phi_d = 0" from
     "LP-sharp" and is worth one sentence in the paper.

Threat to novelty: the spectral-gap corner (alpha -> infinity) of any Narain index is taken (Chu-Jung; arXiv:2612.03720).
A full-scale (all beta) optimality statement on Narain moduli space was not found in what I read.

---------------------------------------------------------------------------------------------------------------

## 3. Fourier quasicrystals, crystalline measures, Lee-Yang / stable polynomials (analogue of "zeros on a line")

Sources.
- P. Kurasov, P. Sarnak, "Stable polynomials and crystalline measures", arXiv:2004.05678 (J. Math. Phys. 61, 2020). FULL.
  Read: for a stable pair (P, Q) of multivariate polynomials and b_j > 1, F(s) = P(b_1^{-s}, ..., b_n^{-s}) is a finite
  Dirichlet series whose zeros ALL lie on Re s = 0 ("The stability conditions on P and Q ensure that all zeroes ... are
  on the imaginary axis"); their Theorem 1: the zero-counting measure is a positive Fourier quasicrystal; the summation
  formula (27) is an explicit formula whose Fourier side is carried by the coefficients of log P. Zeros of F are the
  intersections of the line (gamma xi_1, ..., gamma xi_n) with the torus zero set of P (the Bohr-torus picture). They
  also remark that Guinand's measure from the prime explicit formula is not a Fourier quasicrystal even under RH.
- S. Favorov, "Application of methods of quasicrystals theory to entire functions of exponential growth",
  arXiv:2504.03365. FULL. Theorem (read): for an entire almost periodic f of exponential growth with zeros in a
  horizontal strip, the linear-growth condition sum_{|gamma|<r} (|h^+_gamma| + |h^-_gamma|) < K r on the Dirichlet
  coefficients of f'/f (outside the strip) is necessary and sufficient for f to be C e^{iaz} times a finite product of
  sines; in the proof the condition forces all zeros onto the real line. Cites Olevskii-Ulanovskii (zeros of real-
  rooted exponential polynomials <-> Fourier quasicrystals with unit masses), read only through this paper.
- L. Alon, A. Cohen, C. Vinzant, "Every real-rooted exponential polynomial is the restriction of a Lee-Yang
  polynomial", arXiv:2303.03201. ABS. F. Goncalves, "A classification of Fourier summation formulas and crystalline
  measures", arXiv:2312.11185. ABS. Favorov, "Analogues of Fourier quasicrystals for a strip", arXiv:2408.09563, and
  "Classification of Fourier summation formulas on a horizontal strip", arXiv:2608.10121. ABS.
- D. Radchenko, M. Viazovska, "Fourier interpolation on the real line" (Publ. IHES 2019); CKMRV (Ann. Math. 2022).
  NOT READ in this sweep (CKMRV is already cited in the paper).

Why this is a real analogue. In this literature "all zeros on one line" is EQUIVALENT to a structural property
(Lee-Yang stability of the Bohr lift / the zero measure being a Fourier quasicrystal), and "zeros in a strip of
positive width" is the generic, non-crystalline case. F8-A3 certified sigma*(Leech) through "the extremal Bohr-torus
point": that is the same object as the Kurasov-Sarnak torus zero set, seen from the side of absolute convergence.

Transfers suggested.
 (f) Stability distance. For a Dirichlet polynomial F = P(b^{-s}) define its strip half-width w(F) = sup |Re rho - centre|.
     By the torus picture, w(F) = 0 iff P is a (rotated) Lee-Yang polynomial (Alon-Cohen-Vinzant, abstract). Statement
     to try: for the degree-N truncations (or the two-term "Eisenstein + cusp" Euler-factor models used in T1) of the
     Epstein zeta of an even unimodular lattice, w is governed by the single ratio (cusp coefficient)/(Eisenstein
     coefficient) and w = 0 iff that ratio is 0, i.e. iff theta_L is an eigenform. This would restate T1 as "theta_L is
     an eigenform iff the Bohr lift is Lee-Yang stable" and give phi(L) a meaning as a distance to the stable cone,
     which is the natural route to the S2 "frustration spectrum" being MONOTONE in the cusp coefficient
     (for Niemeier lattices the cusp coefficient is an affine function of the Coxeter number - standard, from memory).
 (g) A quasicrystal test. Favorov's criterion is a growth condition on the coefficients of the logarithmic derivative.
     For zeta_L'/zeta_L of an even unimodular lattice these coefficients are explicit when theta_L is an eigenform and
     not otherwise; "the non-eigenform case violates linear growth by a computable amount" is a quantitative version of
     T1. Caveat: Favorov's theorem is for entire almost periodic functions of exponential type (Dirichlet polynomials),
     not for infinite Dirichlet series with a pole; the transfer needs the truncated or the theta-side version.

Threat to novelty: none found for T1 itself in this literature, but any claim of the form "zeros on a line iff
Lee-Yang" for Dirichlet POLYNOMIALS is prior art (Kurasov-Sarnak 2020, Olevskii-Ulanovskii 2020, Alon-Cohen-Vinzant
2024). We may only claim the application to Epstein models.

---------------------------------------------------------------------------------------------------------------

## 4. Robust / minimax / multi-objective optimisation and optimal design (analogue of Phi)

Sources. Web search only (SEC): maximin-efficient designs are defined by maximising the minimum, over a set of criteria
or over a parameter range, of the efficiency phi(xi)/max_zeta phi(zeta); such designs are "often close to a combination
of locally optimal designs for values of theta at the edges of the parameter space" (search summary; primary papers
by Dette and co-authors appeared in the result list, NOT READ). Compromise programming / Chebyshev scalarisation to the
utopia point: the search returned nothing; from memory only, "not verified".

Identification (mine, exact): with efficiency eff_L(alpha) = m_alpha / theta_L(alpha), one has
  1/(1 + Phi_d) = max_L min_alpha eff_L(alpha),
so Phi_d is the MAXIMIN-EFFICIENCY criterion of optimal design theory, and equivalently the weighted Chebyshev distance
from the Pareto front {theta_L(alpha)}_alpha to its utopia point (m_alpha)_alpha. "Phi = 0" is "the utopia point is
attained". The paper should say this in one sentence and use the standard name; it costs no novelty and gains readers.

Transfers suggested.
 (h) Equivalence-theorem / Danskin certificate. In maximin design theory an optimal design is characterised by a
     least-favourable probability measure on the set where the efficiency is minimal (form of the theorem from memory,
     "not verified"). Transfer, provable here by Danskin/Clarke calculus (no citation needed): if L0 attains Phi_d then
     there is a probability measure mu on A(L0) = argmax_alpha r_{L0}(alpha) with
         Int grad_L log theta_L(alpha) |_{L0} dmu(alpha) = 0   on the tangent space of covolume-one shapes.
     For an isodual L0 the set A(L0) is invariant under alpha -> 1/alpha. For the m.c.c. lattice with A = {a0, 1/a0} this
     is ONE vector equation at ONE scale, checkable with Arb; components not killed by the symmetry group of m.c.c. give
     a genuine necessary condition for Conjecture "m.c.c. attains Phi_3". If it fails, the conjecture is refuted in
     minutes; if it holds, together with a second-order (positive definiteness on the kernel) check it gives a certified
     LOCAL minimax statement, stronger and cleaner than the F8 box bound.
 (i) "Edges of the parameter space" heuristic: the maximin lattice should look like a compromise between the locally
     optimal lattices at the two sides of the transition (FCC, BCC) - compare Luo-Wei's remark that m.c.c. is the
     geometric mean of FCC and BCC. Statement to test: m.c.c. is the midpoint of the Bain path between FCC and BCC in the
     invariant metric of SL_3(Z)\SL_3(R)/SO(3), and the minimiser of Phi_3 restricted to the Bain path is that midpoint
     (a 1-parameter certified computation).
 (j) Tropical limit. If regret is measured on theta - 1 (excess energy) instead of theta, the alpha -> infinity limit of
     the minimax is min_L max(gamma_d - min L, gamma_d - min L*), i.e. "the densest lattice whose dual is equally dense".
     For isodual candidates this is the densest-isodual-lattice problem of Conway-Sloane 1994 (already cited in the
     paper as CS94; their statement that m.c.c. is the densest isodual lattice in dimension 3 is from memory, "not
     verified") and it is close to the Berge-Martinet dual-extreme problem. This gives candidate minimisers for
     Phi_5, Phi_6, Phi_7 from the Berge-Martinet / Conway-Sloane tables (NOT READ) at zero computing cost.

Threat to novelty: the minimax-regret FORM of Phi is standard in other fields; what is specific is the dual-scale
(Poisson) structure and the lattice setting. No source found that applies maximin efficiency to lattice theta
functions (two web queries only - weak evidence).

---------------------------------------------------------------------------------------------------------------

## 5. Geometric frustration in physics; frustration index of signed graphs

Sources. Web search only (SEC). Signed graphs: the frustration index is the least number of edges whose deletion (or
negation, Harary) makes the graph balanced; it equals the ground-state energy offset of the Ising model on the graph and
is NP-hard (contains MAX-CUT) - summary of Aref et al., arXiv:1611.09030 and arXiv:1712.04628, NOT READ. Geometric
frustration (Sadoc-Mosseri; Tarjus et al. review cond-mat/0509127, NOT READ): locally preferred icosahedral order
cannot tile flat R^3; it is unfrustrated on S^3 (polytope {3,3,5}); flat space forces disclination networks
(Frank-Kasper phases).

Honest assessment: this is the weakest analogy. Our Phi is a continuous regret, not a count of violated constraints,
and I found no theorem to transfer. Two usable ideas only:
 (k) "Change the ambient geometry to relieve frustration": Phi_d > 0 for d = 3, 5, 6, 7 and = 0 for d = 2, 4, 8, 24 is the
     same phenomenon with the dimension playing the role of curvature. The CFT side (section 2, (e)) makes d continuous.
     A statement to compute: the map d -> Phi^LP_d for real d near 8 (does frustration switch on linearly or
     quadratically in |d - 8|?). Speculative; needs the Gaussian-core LP machinery (Cohn-de Courcy-Ireland, NOT READ).
 (l) An L^0 version of Phi in the spirit of the signed-graph index: mu(L) = measure (in d alpha/alpha) of the set of
     scales at which L is NOT the minimiser. By P1, in d = 3 every lattice has mu = infinity except that FCC and BCC are
     optimal on a half-line each; "balance" (mu = 0) is exactly universal optimality. The odd-cycle obstruction of
     signed graphs corresponds to our dual-scale obstruction (the involution alpha -> 1/alpha, L -> L* with L not
     isodual). This is a dictionary entry for the introduction, not a research hypothesis.

---------------------------------------------------------------------------------------------------------------

## 6. Value distribution and "almost all zeros on the line, yet infinitely many off it"

Sources (ABS only, from the alphaXiv list): "The Epstein zeta-function contains a positive proportion of non-trivial
zeros on the critical line", arXiv:2411.18492 (binary integral forms); "Zeros of linear combinations of Dirichlet
L-functions on the critical line", arXiv:2311.10285; "Interplay between critical and off-critical zeros of
two-dimensional Epstein zeta functions", arXiv:2110.09368; "Zeros of theta functions associated with self-dual
lattices", arXiv:2509.06128 (family Gamma_{4k}); "Gaps between zeros of Epstein zeta-functions of binary quadratic
forms on the critical line", arXiv:2611.32154. Bombieri-Hejhal (linear combinations of L-functions: asymptotically all
zeros on the line under hypotheses, while off-line zeros exist): NOT READ, "not verified". This area is the subject of
sweep A; I only record the analogy.

The closest structural analogue of the Leech phenomenon is the Bombieri-Hejhal dichotomy: a linear combination of
Euler products is "optimal in density" (100% of zeros on the line, conditionally) and still has infinitely many zeros
off it, some to the right of absolute convergence (Davenport-Heilbronn). Transfer: a DENSITY version of phi. Define
phi_1(L) = limsup_T (1/N(T)) sum_{|gamma| < T} |Re rho - d/2|. Conjecture-shaped statement: for the Leech lattice
phi_1 = 0 although phi > 0 (the sup is carried by a density-zero set of zeros). This would be the arithmetic twin of
"Phi = 0": optimal on average / at every scale, non-optimal in sup norm. It is conditional at best; a Tier X census of
zeros of the Leech Epstein zeta up to moderate height is cheap and would tell whether the claim is even plausible.

---------------------------------------------------------------------------------------------------------------

## 7. Gaps in the literature (as far as this sweep can tell; each is "not found with the queries listed at the top")

 G1. No minimax-over-scales (regret / maximin efficiency) index for lattice theta functions; Luo-Wei explicitly stop at
     mixtures supported on one side of the transition. Phi_3 as a number, and its minimiser, are not in what I read.
 G2. No statement linking scale optimality (theta side) with the location of Epstein zeros, in either direction. The
     coding analogue (Cohn-Zhao universal optimality vs Duursma RH) is also unlinked in what I read.
 G3. No full-scale optimality study on Narain moduli space; only the gap (alpha -> infinity) corner is treated.
 G4. No "Duursma-type" normalised zeta for lattices in which extremal lattices could satisfy a Riemann hypothesis.
 G5. No application of the Lee-Yang / Fourier-quasicrystal characterisation of "zeros on a line" to Epstein models.
 G6. Luo-Wei's two theorems are computer-assisted and unformalised; an independent Arb re-verification or a Lean
     statement-level formalisation of the d = 3 transition would itself be a contribution (and is needed before we lean
     on them).

## 8. Suggested hypotheses (ranked; each with the transfer it rests on, one metric, a quick test, a kill criterion)

 H1 (from P1 + section 4(h); highest value, cheapest). "Certified two-sided control of Phi_3 conditional on Luo-Wei."
    Statement: (i) Phi_3 <= F(mcc) = sup_alpha [theta_mcc(alpha)/min(theta_FCC, theta_BCC)(alpha) - 1], a 1-dimensional
    Arb computation, giving the FIRST certified upper bound (tier [B] conditional on [L] = arXiv:2609.17356);
    (ii) the Danskin stationarity vector of section 4(h) vanishes at m.c.c. with mu = (delta_a0 + delta_{1/a0})/2.
    Metric: width of the certified enclosure of F(mcc); norm of the stationarity residual with its Arb radius.
    Kill: residual certified nonzero => Conjecture "m.c.c. attains Phi_3" is false (report as falsified).
    Prior art: none found for the index; m_alpha from Luo-Wei.
 H2 (section 2(c)). "Narain frustration." Statement: Phi^N_4 = 0, Phi^N_12 > 0, Phi^N_1 > 0 with a closed form, and
    determine whether Lambda(A_2) (c = 2) and Lambda(A_3) (c = 3) are optimal at every beta within the Narain family.
    Metric: certified sup_beta regret of Lambda(A_2) against the SL2 x SL2 family (2 + 2 real parameters, product of two
    planar theta functions only for rank-one vectors - the full theta is NOT a product; check). Kill: a Narain lattice
    beating Lambda(A_2) at some beta by more than the Arb radius. Prior art: gap corner only (Chu-Jung; 2612.03720).
 H3 (section 1(a)). "Finite testbed for the bridge S3." Statement: over all binary self-dual codes of length n <= 32
    (or all [n,k] codes for small n), compute Phi-type regret F(C) = sup_t [W_C(1,t)/m_t - 1] and phi_code(C); test
    whether {F = 0} and {phi_code = 0} are nested, equal, or unrelated. The check above already shows phi_code(e8^3) > 0
    and phi_code(Golay) = 0 to 3e-60. Metric: the 2x2 contingency table (F = 0?, phi_code = 0?) with exact arithmetic.
    Kill for the bridge: both off-diagonal cells non-empty (then no implication either way, as on the lattice side
    where Leech has Phi-optimality and phi > 0). Prior art: Duursma's problem (extremal => RH) is old; the comparison
    with scale regret was not found.
 H4 (section 3(f), supports S2). "phi as distance to Lee-Yang stability." Statement: for the 24 Niemeier lattices,
    sigma*(L) - 12 is a strictly monotone function of |c(L)|, c(L) the cusp coefficient of theta_L (affine in the
    Coxeter number), and tends to 0 exactly as c -> 0; in the two-factor Bohr model the dependence is explicit.
    Metric: monotonicity of the certified sigma* values against h (24 points, F8-A3 code reused). Kill: two Niemeier
    lattices ordered the wrong way beyond their enclosures. Prior art: Kurasov-Sarnak / Alon-Cohen-Vinzant for the
    polynomial statement; nothing found for Niemeier lattices (sweep A should confirm).
 H5 (section 4(j)). "Tropical frustration and candidates in d = 5, 6, 7." Statement: the minimiser of the excess-energy
    minimax in the large-scale limit is the densest lattice with equally dense dual; in d = 3 this is m.c.c.; in
    d = 5, 6, 7 take the Conway-Sloane isodual / Berge-Martinet dual-extreme lattices as seeds for Phi_d. Metric: Tier X
    regret F of these seeds versus the current best of the frustopt solver. Kill: the solver's minimiser is far (in the
    invariant metric) from every seed. Prior art: the tropical problem itself is Conway-Sloane 1994 / Berge-Martinet
    1989 (NOT READ; statements from memory).
 H6 (section 6; lowest priority, overlaps sweep A). "Density-zero frustration": phi_1(Leech) = 0 while phi(Leech) > 0.
    Metric: Tier X mean of |Re rho - 12| over zeros up to height T for increasing T. Kill: the mean does not decrease.
    Prior art: Bombieri-Hejhal type results ("not verified"); novelty doubtful.

Dropped or demoted seeds, with reasons: S4 as originally phrased (RH for extremal codes) is a known open problem
(Duursma) - replaced by H3. The signed-graph / Frank-Kasper analogy yields vocabulary, not a theorem (section 5).

## 9. Corrections the paper needs regardless of F9 outcomes

 - Cite arXiv:2609.17356 and arXiv:2609.37615 (as unrefereed, computer-assisted preprints) and restate: Phi_4 = 0 [L];
   m_alpha explicit in d = 3 [L]; our Tier X d = 4 line becomes a consistency check.
 - Name Phi as a maximin-efficiency / Chebyshev-to-utopia index (section 4).
 - One sentence separating "Phi_d = 0" from "LP bound sharp" using d = 4 (section 2(e)).
