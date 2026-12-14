# F9 literature sweep B: optimality (2026-12-14)

Scope: universal optimality, minimisation of theta and Epstein zeta among lattices, dimension 3 (FCC/BCC),
dimensions 4-7, notions equivalent to the minimax-over-scales index Phi_d, certified computer-assisted proofs.

Where I looked: alphaXiv semantic search (5 queries: lattice theta/Epstein minimisation; recent universal
optimality and computer-assisted proofs; Gaussian core model and even unimodular lattices; m.c.c./isodual/Bain
path/minimax; dimensions 5-7), one web search (minimax / isodual / "no universal optimum" wording), then full-text
reads through alphaXiv page extraction. Not searched: MathSciNet, zbMATH, Google Scholar citation graphs, the
journals directly. Anything not marked "read" below was not read.

Reading levels: FULL = the pages returned by the extractor covered the statements quoted (most of the paper);
PART = only some pages read; ABS = abstract/listing only; SEC = known only through another paper's citation.

## 0. Headline for the programme

Four preprints of autumn 2026 change the status of dimension 3 and 4. All are unrefereed preprints with
computer-assisted parts; none is formalised. They must be cited as [L, preprint], never as settled theorems.

1. Luo-Wei, arXiv:2609.17356v1: among covolume-one lattices in R^3, theta(alpha, .) is uniquely minimised by FCC
   for alpha > 1, by BCC for alpha < 1, and exactly by FCC and BCC at alpha = 1 (their Theorem 1.1).
   Consequence for us: the inner minimum m_alpha of Definition "Scale family" is known in closed form in d = 3,
   m_alpha = theta_FCC(alpha) for alpha >= 1 and theta_BCC(alpha) for alpha <= 1. Our numerical observation U2b
   ("FCC at all 161 scales in [1,8]") is their theorem.
2. Luo-Wei, arXiv:2609.37615v1: D4 uniquely minimises theta(alpha, .) among covolume-one lattices in R^4 for every
   alpha > 0 (their Theorem 1.1). Consequence: Phi_4 = 0 [L, preprint]. This settles the "if and only if" left
   open in our Corollary cor:dims; our Phi_4^{[1/8,8]} ~ 9e-15 [X] agrees.
3. Qiu-Cheng-Hao-Liu, arXiv:2612.01679v1: Epstein zeta in d = 3 for 0 < s < 3/2: BCC unique minimiser for
   s < 3/4, FCC for 3/4 < s < 3/2, exactly both at s = 3/4 (their Theorem 1.2). With Luo-Wei (s > 3/2) the Epstein
   part of the Sarnak-Stroembergsson conjecture is complete (their Corollary 1.3, conditional on the preprint of
   Luo-Wei).
4. Muratov-Novaga, arXiv:2610.29732v1: BCC uniquely minimises the renormalised Coulomb energy (s = 1/2) among
   Bravais lattices (their Theorem 1).

What I did NOT find anywhere: the index Phi_d itself (inf over lattices of the sup over scales of the log-ratio
to the pointwise minimum), any value or bound for it, or the statement that the m.c.c. lattice is the minimax
compromise between FCC and BCC. Absence in this sweep is not proof of absence (see "Where I looked").

## 1. Sources

### 1.1 Dimension 3, theta and Epstein

**[LW3] S. Luo, J. Wei, "On Sarnak-Stroembergsson conjecture", arXiv:2609.17356v1 (15 Sep 2026).** Read: PART
(pages 1-5, 14, 20, 27, 43-46, 55).
- Theorem 1.1 (theta, d = 3): as in 0.1 above, with equality cases.
- Theorem 1.2: E(L,s) >= E(FCC,s) for every real s > 3/2, equality only for FCC.
- States explicitly that Sarnak-Stroembergsson's Epstein conjecture "also includes exponents below 3/2, which are
  not covered by Theorem 1.2".
- Method: local-global strategy of Sarnak-Stroembergsson; Poisson duality reduces alpha < 1 to alpha > 1; local
  quantitative neighbourhoods of FCC (Theorem 4.1) and of BCC at the self-dual scale (Proposition 4.2); exterior
  region by finite Gaussian sums on boxes with a complete covering; convex continuation in the scale for alpha >= 5.
  Lemma 4.10: Delta'(alpha) > 1/200 on [1, 101/100] for the FCC-BCC theta gap in their normalisation.
- Computer assistance: "outward rational evaluation", interval evaluation, complete subdivisions recorded in
  appendices and a separate supplement. The paper itself says the recorded calculations "are distinct from an
  independent mathematical audit or a proof-assistant formalization". Interval library: not verified (not on the
  pages read).
- Section 9 is announced to end with "positive Gaussian mixtures supported on one side of the self-dual scale"
  (statement not read).
- m.c.c.: one sentence only: "The mcc lattice can be viewed as the geometric mean of the fcc and bcc lattices,
  corresponding to the period matrix of a hyperelliptic Riemann surface [19]". No energy statement about m.c.c.
- Relevance: gives m_alpha exactly in d = 3; removes the inner minimisation from every Phi_3 computation.
- Threat: none to Phi_3 as an object; it supersedes U2b and any claim of ours about which lattice wins at a scale.

**[QCHL] Z. Qiu, X. Cheng, H. Hao, J. Liu, "Body-centred cubic and face-centred cubic lattices as minimizers of
the three-dimensional Epstein zeta function", arXiv:2612.01679v1 (1 Dec 2026).** Read: PART (pages 1-7, 9, 11,
15-17, 21).
- Theorem 1.2 as in 0.3; item (4) (finite part at s = 3/2) re-proves Sarnak-Stroembergsson's height theorem.
- Quantitative: crossing is transversal, 3/5000 < d/ds (H_s(BCC) - H_s(FCC)) < 9/10000 on [0, 3/2] in their
  normalisation (their (3.2)); both cubic lattices stay strict local minimisers for all 0 < s < 3/2
  (Corollary 9.2); near-minimiser statement (Corollary 9.3).
- They state: Corollary 9.2 "does not classify the other critical points of E_L(s), and it does not determine the
  saddle between the two wells" on the Bain path.
- Certificate: 13,151 initial boxes, forest of 139,919 nodes, 76,535 leaves; smallest certified exterior gap
  1.83e-10; replay 1,334 s on eight processes; "rigorous balls"; Arb is in the reference list ([23]); exponent s
  treated as a sixth interval variable. Not formalised.
- Their Table 1 (status as of November 2026) lists d = 4 "all s > 0, D4, [16] (preprint; s > 2 stated)".
- Their Table 2 (floating point, "for orientation only"): E_F(1/2) = -2.888282, E_B(1/2) = -2.888462,
  E_F(3/4) = E_B(3/4) = -4.920602, E_F(5/4) = -21.63146, E_B(5/4) = -21.62978. These agree with the values in our
  paper's table "Epstein zeta, FCC against BCC" to the printed digits (comparison made by me, Tier X on both sides).
- They note that in dimensions five and seven the lowest known Gaussian-core energies are, at some densities,
  attained by non-lattice periodic configurations (citing Cohn-Kumar-Schuermann 2009).
- Relevance: the Mellin image of our scale frustration (our Remark rem:mellin) is now a theorem [L, preprint].
  The technology (5 shape variables + 1 parameter, Arb, adaptive forest) is exactly what our failed axis A2 needs.

**[MN] C. B. Muratov, M. Novaga, "BCC optimality for the three-dimensional Coulomb lattice energy",
arXiv:2610.29732v1 (21 Oct 2026).** Read: PART (pages 1-14).
- Theorem 1: E(L) >= E(L_B) for the continued Epstein value at s = 1/2, equality only for BCC.
- Certified enclosures: H_1(Y_F) in [0.1115384969460437, 0.11153849694607266];
  H_1(Y_B) in [0.11171788097966455, 0.11171788097968673].
- Cover: 46,414 closed boxes (6,967 reduction-empty, 2,444 short vector, 45 local, 36,958 second-order
  comparison), smallest margin 5.10236e-12; cover built in under 5 minutes, certification about two minutes on
  one core; binary64 outward-rounded interval arithmetic; the certifier takes the subdivision record as untrusted
  input. Code built with AI assistance and cross-validated, authors state they re-verified manually.
- Open directions listed by them: other Riesz exponents (since done by [QCHL]); periodic sets with m >= 2 points
  per cell (HCP); ionic crystals.
- Relevance: a certificate pattern (untrusted record + independent checker) we should copy for any Phi_3 bound.

**[LWY] S. Luo, J. Wei, "On exact solutions to three-dimensional Yukawa lattice model and BCC to FCC phase
transitions", arXiv:2610.31456v1 (22 Oct 2026).** Read: PART (pages 1-9, 20-27).
- Theorem 1.1: for the Yukawa energy E_kappa, BCC is the unique minimiser for 0 < kappa < kappa_*, FCC for
  kappa > kappa_*, exactly both at kappa_*; kappa_* is the unique positive root of their (1.4);
  1.717921868469903 < kappa_* < 1.717921868469904 (their (A.9)).
- Key structural lemma (their Theorem 5.1 / (1.8)): P(L,c) >= min{P(L_B,c), P(L_F,c)} for all c >= 0, and the
  transition is located by integrating the FCC-BCC theta difference D(t) = Theta(t,BCC) - Theta(t,FCC), with
  D(1) = 0, D(t) > 0 for t > 1 (Lemma 6.1) and D(1/t) = -t^{3/2} D(t).
- Relevance: a second one-parameter completely monotone family with the same two-phase picture. It shows the
  "frustration" is a property of the pair (FCC, BCC) under duality, not of the Gaussian family.

**[SS06] P. Sarnak, A. Stroembergsson, "Minima of Epstein's zeta function and heights of flat tori",
Invent. Math. 165 (2006) 115-151.** Read: SEC (not read; statements below are as reported by [LW3], [QCHL],
[LW4], [Bet21]).
- Reported: FCC uniquely minimises the height of 3-dimensional flat tori (their Theorem 2); conjectures (43)
  (theta) and (44) (Epstein) in their Section 5; strict local minimality of D4, E8, Leech for theta at every
  scale and for the continued Epstein zeta.
- Reported by [Bet21]: "In dimension d = 3, there is no universal minimizer at fixed density"; the web-search
  summary attributes to a 2021 paper the sentence that this "is also shown in [43, p. 117]" where [43] would be
  [SS06]. Exact page and wording: not verified.
- Threat: this is prior art for the d = 3 case of our Corollary cor:dims (Phi_3 > 0). Our paper already says the
  obstruction theorem is "very probably known"; the d = 3 case should now be cited to [SS06] after reading it.

**[Bet21] L. Betermin, "On energy ground states among crystal lattice structures with prescribed bonds",
arXiv:2103.10286v2.** Read: PART (pages 1-3, 5, 7-8, 10, 14-16).
- Introduction: "In dimension d = 3, there is no universal minimizer at fixed density but the FCC and
  Body-Centred-Cubic (BCC) lattices are believed to be the only possible minimizers for Gaussian interactions
  according to Sarnak-Strombergsson Conjecture (see [59, Eq. (43)])."
- Definition 2.6: universal optimality in a subset S of lattices = optimal for theta_L(alpha) in S for all
  alpha > 0 = optimal for E_f for every completely monotone f. Theorem 3.1: strongly eutactic lattices are
  universal minimisers among lattices with prescribed minimal vectors.
- Relevance: the standard definition our Phi = 0 corresponds to; changing the constraint set (fixed bonds instead
  of fixed density) removes the FCC/BCC transition. Phi is therefore constraint-dependent, a point to state.

**[CS25] S. Cooper, P. Schwerdtfeger, "A minimum property for cuboidal lattice sums", arXiv:2501.05746.**
Read: ABS. Abstract: on a family of lattices considered by Conway and Sloane, the Epstein zeta function attains a
minimum for BCC. Also arXiv:2105.08922 "The Cuboidal Lattices and their Lattice Sums" (ABS): the cuboidal family
connects "the face-centered with the mean-centered and the body-centered cubic lattices". Relevance: m.c.c. lies
on a one-parameter family joining FCC and BCC on which lattice sums are known in closed form. Whether they
discuss a compromise or minimax property: not verified.

**[CSl07] J. H. Conway, N. J. A. Sloane, "The Optimal Isodual Lattice Quantizer in Three Dimensions",
arXiv:math/0701080.** Read: FULL (5 pages).
- Theorem 1: the m.c.c. lattice is the optimal quantizer among isodual 3-dimensional lattices; G = (17+4 sqrt2)/288
  = 0.0786696..., between BCC (0.0785432...) and FCC (0.0787450...). The proof also shows m.c.c. is the only
  isodual lattice where G has a local minimum.
- Recalls from Conway-Sloane 1994 (J. Number Theory 48, not read): among isodual 3-dimensional lattices m.c.c. has
  the largest packing radius and the smallest covering radius. Gram matrix given (same as ours up to sign
  conventions), kissing number 8, automorphism group of order 16; arises from the period matrix of w^2 = z^8 - 1.
- Parametrisation of all indecomposable isodual 3-dimensional lattices of determinant 1 by (alpha, beta) in
  (0,1)^2 (their (2)), m.c.c. at alpha = beta = 2 - sqrt2.
- No statement on theta functions, Gaussian energy or Epstein zeta.
- Relevance: (i) "optimal among isodual lattices for packing, covering, quantizing" is prior art for the m.c.c. being
  singled out; a theta/minimax statement is absent here. (ii) Their 2-parameter description of isodual lattices
  gives a cheap search space: on isodual lattices F(L) = sup_{alpha>=1} r_L(alpha) (our Reflection lemma).

### 1.2 Dimension 4

**[LW4] S. Luo, J. Wei, "On minima of theta and Epstein zeta functions in dimension four", arXiv:2609.37615v1
(29 Sep 2026).** Read: PART (pages 1-3, 5, 8, 11-20, 27).
- Theorem 1.1: Theta(alpha, L) >= Theta(alpha, D4) for every covolume-one L in R^4 and every alpha > 0, equality
  only for D4. Theorem 1.2: same for E(L,s), s > 2, by Mellin integration. Corollary 5.1: same for every positive
  Gaussian mixture.
- Method: isoduality of D4 gives Phi(alpha,L) = Phi(1/alpha,L*) for their difference functional; the two perfect
  forms D4 and A4; local comparison at D4 (Theorem 3.1) and near A4 (Proposition 3.10); a global minimiser of the
  difference over (scale, shape) is stationary in both, and stationarity identities plus a projected Fourier
  (Laguerre/LP-type) minorant on a rectangle of (alpha, a(L)) give positivity; thirty auxiliary triples with exact
  rational coefficients (Appendix B). Computer-assisted.
- Relevance: Phi_4 = 0 [L, preprint]. The proof technique "minimise over scale and shape jointly, use stationarity
  in the scale" is the closest existing argument to a treatment of a sup/inf over scales.
- Threat: any claim of ours that Phi_4 = 0 is new. Our statement was conditional and numerical; it should now cite
  this.

### 1.3 Universal optimality, general

**[CKMRV] H. Cohn, A. Kumar, S. D. Miller, D. Radchenko, M. Viazovska, "Universal optimality of the E8 and Leech
lattices and interpolation formulas", Ann. of Math. 196 (2022) 983-1082, arXiv:1902.05438.** Read: ABS (and as
cited by all papers above). E8 and Leech minimise energy for every completely monotone function of squared distance
among all point configurations of their density. Gives Phi_8 = Phi_24 = 0.

**[CK07] H. Cohn, A. Kumar, "Universally optimal distribution of points on spheres", JAMS 20 (2007) 99-148.**
Read: SEC (through Cohn's lectures below). Definition of universal optimality; LP bounds for energy; conjecture of
universal optimality of A2, E8, Leech in Euclidean space (their Section 9, as reported).

**[Cohn16] H. Cohn, "Packing, coding, and ground states", arXiv:1603.05202.** Read: PART (pages 8-13, 20-25,
50-56).
- Universal optimality defined on spheres; note that for five points on S^2 "the first case without universal
  optimality", the conjectured picture is a two-family alternative (triangular bipyramid or square pyramid) for
  each completely monotone potential. This is the spherical analogue of our FCC/BCC alternative.
- "parameter count for the family": as the potential varies, the dimension of the space of ground states (0 for
  universal optima). This is a different measure of non-universality (a dimension, not a loss factor).
- LP bounds seem sharp only for n = 1, 2, 8, 24. The minimal vectors of D4 are not universally optimal on the sphere
  (Cohn-Conway-Elkies-Kumar 2007, cited there).
- Relevance: the only "how far from universal" quantities found in this literature are (a) the parameter count,
  (b) lists of phase transitions. No loss-factor index.

**[CKS09] H. Cohn, A. Kumar, A. Schuermann, "Ground states and formal duality relations in the Gaussian core
model", Phys. Rev. E 80 (2009) 061116, arXiv:0911.2169v2.** Read: FULL.
- Numerical (Parrinello-Rahman), all periodic configurations, potential exp(-pi r^2), density rho.
- d = 3: FCC optimal at low density, BCC at high density, crossover at rho = 1, "but in fact the Maxwell
  double-tangent construction ... leads to phase coexistence for 0.99899854... <= rho <= 1.00100312...".
- d = 4: D4 at all densities; "it appears probable that ... the D4 lattice is universally optimal".
- d = 5: non-lattice family D5^+(alpha) (deformations of Lambda_5^2), phase coexistence for
  0.99836946... <= rho <= 1.00163526....
- d = 6: E6 (low density) and E6* (high density) are the lowest known at extreme densities; in between the
  non-lattice family P6(alpha) improves on them for 0.25384516... <= rho <= 3.93940925....
- d = 7: family D7^+(alpha) at all densities, D7^+ itself for 0.04660088... <= rho <= 21.45881937..., no phase
  coexistence (alpha varies continuously).
- d = 8: E8. Remark that D9^+ "may be" universally optimal.
- Formal duality: D_n^+(alpha) formally dual to D_n^+(1/alpha); hypothesis that all periodic ground states of the
  Gaussian core model occur in formally dual pairs.
- Table I, lowest known energies at rho = 1: n = 3: 0.11576766... (phase coexistence of D3 and D3*).
- Relevance: (i) Among all configurations, the d = 3 answer at alpha near 1 is a mixture, not a lattice: our Phi_3
  is an index of the LATTICE problem only. (ii) In d = 5, 6, 7 the lattice problem and the configuration problem
  differ even more. (iii) In d = 7 a continuous family replaces the two-phase picture: a qualitatively different
  frustration (no crossing, a moving optimum).

**[OpenAI26a,b] "Universal optimality of the triangular lattice" and "An atomic certificate for
triangular-lattice universal optimality" (Sep 2026).** Read: ABS (alphaXiv listing). Claimed: the triangular
lattice minimises energy for every completely monotone function of squared distance among all locally finite
planar configurations of density one. Already cited in our paper as [OpenAI26]. Not read in full; status as
preprint.

**[FP26] M. Faulhuber, P. Petersen, "Uniqueness of the hexagonal lattice's universal optimality",
arXiv:2611.06278.** Read: ABS. Already cited in our paper.

**"The hexagonal lattice is universally locally optimal", arXiv:2511.03353.** Read: ABS. Local minimality among
all configurations for completely monotone potentials.

**[Mon88] H. L. Montgomery, "Minimal theta functions", Glasgow Math. J. 30 (1988) 75-85.** Read: SEC. Hexagonal
lattice minimises theta for all alpha among 2-dimensional lattices (as reported by every paper above).

### 1.4 Even unimodular lattices, local analysis (relevant to seeds S2, S5)

**[HMTVZ] A. Heimendahl, A. Marafioti, A. Thiemeyer, F. Vallentin, M. C. Zimmermann, "Critical even unimodular
lattices in the Gaussian core model", arXiv:2105.07868v2.** Read: PART (pages 1-3, 5, 7-11, 17-29).
- All even unimodular lattices up to dimension 24 are critical points of L -> E(f_alpha, L) on density-one
  lattices (all shells are spherical 2-designs, Venkov).
- Theorem 3.1: closed formula for all Hessian eigenvalues in terms of the theta coefficients a_m, the unique
  normalised cusp form of weight n/2 + 4, and the eigenvalues lambda of Q[H] = sum over roots of H[x]^2
  (Theorem 4.1 gives lambda for A_n, D_n, E_n in terms of the Coxeter number h).
- Dimension 16: D16^+ local minimum for alpha large, E8+E8 saddle for alpha large; at alpha = pi the smallest
  eigenvalue is negative for both (mu(D16^+, 8, pi) = -0.06196..., mu(E8+E8, 0, pi) = -0.13245...).
- Dimension 24: the theta series of a Niemeier lattice is E4^3 + (|L(2)| - 720) Delta; for alpha large only the
  Niemeier lattices with irreducible root system (A24, D24) are local minima; all others are saddles. Table 2 at
  alpha = pi (rows read: A1^24 to E6^4): the lambda = 0 eigenvalue goes 0.0018, -0.0050, -0.0120, -0.0189,
  -0.0259, -0.0328, -0.0398, -0.0467, -0.0537, ..., -0.0676 as h = 2, 3, 4, 5, 6, 7, 8, 9, 10, ..., 12.
- Dimension 32: some even unimodular lattices are not critical; those without roots are local MAXIMA at
  alpha = pi (answers a question of Regev and Stephens-Davidowitz).
- Relevance to S2: since Z_L(s) is the Mellin transform of theta_L - 1 and theta_L = E4^3 + (24h - 720) Delta for
  a Niemeier lattice with Coxeter number h (|L(2)| = 24h), the Epstein zeta of a Niemeier lattice depends on the
  lattice only through h. So "sigma*(L) of the 24 Niemeier lattices and its dependence on the Coxeter number" is
  a one-parameter family c -> sigma*(E4^3 + c Delta) sampled at c = 24h - 720, and lattices with equal h
  (the table shows A5^4 D4 and D4^6 at h = 6; A9^2 D6 and D6^4 at h = 10) must give the same sigma*. This is an
  inference of mine from the theta formula quoted in [HMTVZ]; it makes S2 cheaper and less novel than it looks.
- Relevance to the bridge S3: in dimension 24 the Gaussian energy landscape distinguishes Niemeier lattices
  through the root system (Hessian), while the zeros of the Epstein zeta see only h. Energy data is strictly finer.

**"Critical modular lattices in the Gaussian core model", arXiv:2503.22895.** Read: ABS. Local analysis for
modular lattices (Coxeter-Todd, Barnes-Wall mentioned in the abstract). Not read further.

**R. Coulangeon, "Spherical designs and zeta functions of lattices", IMRN 2006; R. Coulangeon, A. Schuermann,
"Energy minimization, periodic sets and spherical designs", IMRN 2012.** Read: SEC (as cited in [HMTVZ], [LW4],
[Bet21]): lattices whose shells are spherical 4-designs are strict local minima of Epstein zeta in the convergence
range; gradient/Hessian formulas for periodic sets.

### 1.5 Neighbouring formulations

**L. Betermin, M. Faulhuber, S. Steinerberger, "A variational principle for Gaussian lattice sums",
arXiv:2110.06008.** Read: ABS. Among 2-dimensional lattices of fixed density, "the minimal value is maximized by
the hexagonal lattice" for a 2-dimensional analogue of Jacobi theta functions. This is a max-min statement over
(lattice, translation), the closest formulation to a minimax that I found; the inner variable is a shift, not a
scale.

**"Polarization of lattices: Stable cold spots and spherical designs", arXiv:2502.08819.** Read: ABS. Minimum of
inhomogeneous Gaussian lattice sums; same max-min flavour.

**"A Sharp Reverse Minkowski Inequality for the Gaussian Mass of Integral Unimodular Lattices Through Rank 32",
arXiv:2606.01347; "Gaussian mass inequalities for lattices", arXiv:2611.19749.** Read: ABS. Conjecture that Z^n
maximises the Gaussian mass Theta_L(t) over stable lattices for every t > 0: a "universal maximiser at all scales"
problem on a restricted family. Our Phi can be defined for that family too (sign reversed).

**Optimal quantizers and spectral optimisers in d = 3 (Oct-Nov 2026): arXiv:2610.39705, 2611.09523, 2610.26553,
2611.18368, 2610.28547.** Read: ABS. BCC optimal lattice quantizer for all p >= 1, sharp stability, BCC maximises
the first Neumann eigenvalue of the Voronoi cell. Relevance: other functionals where one of the dual pair wins
outright (no frustration).

**Luo-Wei 3D Lennard-Jones, arXiv:2611.19696.** Read: ABS. FCC - tetragonal - simple hexagonal transitions: for
non-completely-monotone potentials a third phase appears.

## 2. Threats to our novelty

T-1 (high). U2b, "FCC is the inner minimiser on [1,8]", and the whole numerical inner minimisation in d = 3: now a
theorem in preprint [LW3]. We must cite it and stop presenting it as our observation.
T-2 (high). "Phi_4 = 0 iff D4 is universally optimal among lattices" and Phi_4 ~ 0 numerically: [LW4] proves the
right-hand side (preprint). Phi_4 = 0 is theirs.
T-3 (medium). Phi_3 > 0: reported as known since [SS06] (page not verified) and stated in [Bet21]. Our
obstruction theorem for d = 5, 6, 7 (dual of the densest lattice is not densest) is elementary; I found no source
stating it in that form, and no source contradicting it, but [SS06] and [CK07] were not read.
T-4 (medium). The Mellin image (FCC/BCC exchange at s = d/4 = 3/4): theorem in preprint [QCHL]; the conjecture is
[SS06].
T-5 (low, but check). m.c.c. as a distinguished compromise: known for packing, covering, quantizing among ISODUAL
lattices (Conway-Sloane). "Geometric mean of fcc and bcc" in [LW3]. No theta/minimax statement found.
T-6 (context). Certified covers of the 5-dimensional shape space with Arb or outward-rounded intervals now exist
in three independent preprints. A certified Phi_3 bound would be an application of an existing technique, not a
new technique.

## 3. Gaps in the literature (as far as this sweep saw)

G-1. No loss-factor index of non-universality. The literature records WHICH lattice wins at each scale; nobody
asks for the lattice that loses least at its worst scale. Phi_d and its minimiser appear to be new as objects.
G-2. With m_alpha known in d = 3, F(L) = sup_alpha log(theta_L(alpha)/m_alpha) is an explicit function on the
space of lattices. Its minimiser (our conjecture: m.c.c.) and its value are not in the literature I read.
G-3. The saddle between the FCC and BCC wells is explicitly left undetermined by [QCHL] (after Corollary 9.2).
G-4. Dimensions 5, 6, 7 among lattices: no theorem and, in what I read, no conjecture for the theta minimiser at
intermediate scales. [CKS09] gives numerics for all configurations only.
G-5. Among all periodic configurations, d = 3 has phase coexistence near rho = 1: there is no formulation of a
"frustration index" that is compatible with the Maxwell (convexified) energy.
G-6. No proof-assistant formalisation of any of the 2026 dimension 3 / 4 results (each paper says so or is
silent); only the planar triangular lattice has a Lean development (per our paper's citation [OpenAI26], not
checked here).
G-7. No link between the energy side (which lattice wins) and the zeros of the Epstein zeta off the critical
line. [HMTVZ] shows the two see different data in dimension 24 (root system versus Coxeter number only).

## 4. Suggested hypotheses (each with the transfer it rests on)

H-B1. Certified two-sided enclosure of F(m.c.c.), conditional on [LW3].
  Statement: F(mcc) = sup_{alpha >= 1} log(theta_mcc(alpha)/theta_FCC(alpha)) lies in a certified interval of
  width <= 1e-12 around ~6.845e-4, attained at a unique alpha* near 1.327.
  Transfer: [LW3] replaces the unknown m_alpha by theta_FCC; isoduality of m.c.c. (our exact check) reduces the
  sup to alpha >= 1; the rest is a one-variable Arb problem with an explicit tail (r -> 0 as alpha -> infinity).
  Metric: width of the Arb enclosure. Kill: the sup is not attained at an interior simple maximum, or the
  enclosure disagrees with 6.845e-4. Gives Phi_3 <= F(mcc) as [B] conditional on an [L, preprint].
H-B2. m.c.c. is a strict local minimiser of F on the 5-dimensional lattice space, and the global minimiser on
  isodual lattices.
  Transfer: Conway-Sloane's 2-parameter family (alpha, beta) of isodual lattices; at a minimax point of a max of
  two smooth branches (r_L and r_{L*} at alpha*), the first-order condition is that 0 lies in the convex hull of
  the two gradients, which duality symmetry forces at a self-dual point (same mechanism as [QCHL] splitting the
  comparison near BCC into two brackets). Metric: certified sign of the directional derivatives / of the reduced
  Hessian (Arb). Kill: a descent direction exists at m.c.c.
H-B3. m.c.c. is the mountain-pass saddle of theta(1, .) (and of H_{3/4}) between the FCC and BCC wells.
  Transfer: G-3; at alpha = 1 (s = 3/4) the energy is invariant under L -> L*, the FCC and BCC wells are exchanged,
  and the cuboidal family through m.c.c. ([CS25] abstract) is a duality-symmetric path. Metric: Hessian signature
  (4,1) at m.c.c. for theta(1, .), certified. Kill: m.c.c. is not critical for theta(1, .), or index != 1.
  If true this gives m.c.c. a second, scale-free characterisation and links Phi_3 to a barrier height.
H-B4. Certified lower bound Phi_3 >= t with t within 10% of F(mcc), by a single-scale cover.
  Transfer: our Reflection bound Phi_3 >= min_L max(r_L(a0), r_{L*}(a0)) with m_{a0} = theta_FCC(a0) from [LW3],
  and the box-forest certificates of [MN] (46,414 boxes, minutes) and [QCHL]. Metric: fraction of the reduced
  domain certified at level t. Kill: more than 5% of the domain open after the budget at t = 3e-4 (the F8 A2
  failure level). Expect difficulty near m.c.c. where the margin vanishes; needs H-B2 as the local step.
H-B5. Family-independence: for the Epstein family H_s (0 < s < 3/2) and the Yukawa family, the minimax lattice is
  again m.c.c.
  Transfer: [QCHL] and [LWY] give the inner minimum for both families (min of the FCC and BCC branches), and both
  families are positive Gaussian mixtures with the same duality. Metric: distance (in Gram-matrix norm) between
  the numerical minimax lattice of each family and m.c.c. Kill: distance > 1e-3 for either family. If it holds,
  "the compromise" is a property of the dual pair, a candidate theorem; if it fails, Phi is family-specific and
  the paper must say so.
H-B6. First open dimension is 5: among lattices, the inner minimiser of theta in d = 5, 6, 7 is always the densest
  lattice or its dual (two-phase picture), and the minimax lattice is isodual.
  Transfer: Sarnak-Stroembergsson's d = 3 picture; [CKS09] reports E6 / E6* as the best lattices at extreme
  densities; our Problem "is there always a self-dual minimiser". Metric: number of scales (out of a fixed grid)
  where a third lattice beats both, Tier X. Kill: any such scale with a reproducible third lattice (then the
  frustration in that dimension is of the d = 7 "moving optimum" type seen in [CKS09] for configurations).

Remark for seed S2 (not a hypothesis of this sweep): by the theta formula quoted in [HMTVZ], sigma* of a Niemeier
lattice is a function of the Coxeter number alone; test first that lattices with equal h give identical sigma*
(a free negative control), then study c -> sigma*(E4^3 + c Delta).

## 5. Corrections our paper needs (for the synthesis step, nothing edited here)

- Cite [LW3] for m_alpha in d = 3 and present U2b as a check of their theorem.
- Replace "Phi_4 = 0 iff ..." by "Phi_4 = 0 by [LW4] (preprint)".
- Cite [SS06] (after reading it) for the non-existence of a universal optimum in d = 3.
- State that Phi_d is an index of the lattice problem; among periodic configurations d = 3 has phase coexistence
  near density 1 ([CKS09]).
- Cite [QCHL] for the Epstein exchange at s = 3/4 and [CSl07] for the three isodual optimality properties of
  m.c.c.
