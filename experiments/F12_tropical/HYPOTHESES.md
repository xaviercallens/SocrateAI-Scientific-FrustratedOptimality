# F12: mathematics for the physics found in F11 (preregistration of four hypotheses)

Written 2026-12-15 BEFORE any F12 test, after F11 stage E (verified), the producer report of F11 stage C (not yet
verified) and the two literature reviews (experiments/LIT_REVIEW_2026-12). Owner's instruction: go further, use
mathematical methods on the physics found, Karpathy autoresearch style. Rules of F8/F9 PREREG apply: one metric per
hypothesis, at most 12 iterations and about 45 min CPU on cores 2,3 each (taskset -c 2,3 nice -n 10), every iteration
logged, kill criteria not loosened, producer != verifier, no novelty claim (wording follows the literature review).
Each hypothesis has its own directory H1..H4 and shares no file with the others.

Notation: L a 3D lattice of covolume one, L* its dual, N(L) the minimal squared norm, kiss(L) the number of minimal
vectors. Potential f_{a,u}(r^2) = e^{-pi a r^2} + u a^{-3/2} e^{-pi r^2/a}; by Poisson its lattice energy is, up to a
constant, V_{a,u}(L) = (theta_L(a) - 1) + u (theta_{L*}(a) - 1). u = 1 is the self-dual f_a. F11-E found (Tier X) a
one-parameter family of body-centred tetragonal (BCT) ground states between FCC and BCC, with mcc at u = 1.

Guiding idea (to be tested, not assumed). As a -> infinity, -(1/(pi a)) log V_{a,u}(L) -> min(N(L), N(L*) - s) with
s = log(u)/(pi a) held fixed: the physics becomes a two-objective geometry problem (separate the nearest neighbours
of L and of L* at once). FCC maximises N(L), BCC maximises N(L*); the ground-state family should be the Pareto
front of (N(L), N(L*)), and mcc its balanced point. The same limit explains the obstruction met in F10-S1: near mcc
the energy is close to a non-smooth (conical) function, so second-order Taylor bounds are weak there.

## H1. The Pareto front of (N(L), N(L*)) is the Bain arc; mcc is the unique max-min lattice
Statement. (a) max over L of min(N(L), N(L*)) = N(mcc) = (1 + sqrt2)/2, attained only at mcc. (b) The Pareto front
of the pair (N(L), N(L*)) is exactly the BCT arc from FCC to BCC (c/a from sqrt2 down to 1). (c) Prediction for
F11-E: the ground state BCT(c/a) at (a, u) satisfies N(L) - N(L*) = log(u)/(pi a) + correction of order
log(kiss ratio)/(pi a); compare with the 28 BCT phases of F11 RESULT_E section 4.
Method: in a Minkowski-reduced basis N(L) = g11 and N(L*) is the minimum of finitely many quadratic forms of the
adjugate, so (a), (b) are polynomial optimisation problems on the reduced domain: exact (rational/algebraic, e.g.
sympy or interval branch and bound on piecewise-polynomial functions, much easier than lattice sums). Cite
Conway-Sloane (densest isodual lattice) and Berge-Martinet (dual-extreme lattices) for what is already known.
Metric: number of counterexamples (lattices with min(N, N*) > N(mcc) + 1e-9, or Pareto-nondominated lattices off the
BCT arc by more than 1e-6) found in >= 1e6 random reduced lattices plus local ascent; then proof status of (a).
Kill: one confirmed counterexample to (a) or (b); for (c), a mismatch of c/a above 0.01 at a = 40 after the
kissing-number correction.

## H2. Landau picture: duality is an Ising symmetry, log u is the field; tricritical point on the FCC boundary
Statement. Along the Bain path (one variable x = log(c/a) - log 2^{1/4}) the energy at u = 1 is even in x [C, by
duality], FCC and BCC are x = +-x0 and are critical for every (a, u) by cubic symmetry. (a) At u = 1 the picture is
a first-order transition at a_c with spinodals a_h (mcc) and a_s (FCC/BCC): three wells between a_h and a_s. (b) For
u != 1 the BCT branch detaches continuously from FCC (resp. BCC) where the Bain eigenvalue of FCC (resp. BCC)
vanishes, for a above a tricritical value a_t, and jumps (first order) below it. (c) a_t and the line u_FCC(a) are
roots of explicit one-variable theta expressions (tetragonal product formula of F9-H2), certifiable with Arb.
Metric: width of the certified bracket of the tricritical point (a_t, u_t) (two equations: Bain eigenvalue of FCC = 0
and vanishing of the next Landau coefficient along the Bain path; state precisely which coefficient).
Kill: if at a = 16 and a = 24 the float Bain profile shows a jump of c/a at the FCC boundary (no continuous
detachment), (b) is false as stated; report the true picture instead. Scope: lattices on the Bain path only for the
certified part; transversal stability is Tier X (F11-E Hessians).

## H3. Lattice-level test of the Torquato-Stillinger picture in d = 3, with coexistence, certified
Statement. For the completely monotone f_a at a = 16 and density one, the mcc lattice has lower energy per particle
than FCC, BCC and every FCC/BCC coexistence (Maxwell construction: convex hull in the specific volume of the energy
per particle of FCC and BCC at densities rho1 != rho2 with average density one). First read arXiv:0710.5315 and
state EXACTLY what the conjecture says and for which class of potentials and competitors; say whether our potential
is in its scope. Then certify with Arb the sign of mcc energy minus the lower convex envelope of the FCC and BCC
energy curves at v = 1 (one- or two-variable interval optimisation).
Metric: certified lower bound of the margin (envelope minus mcc energy), relative.
Kill: margin not positive, or the conjecture's scope excludes f_a (then report "out of scope" and stop). Not
claimed: anything about non-lattice periodic configurations (state it in the result).

## H4. Large-a theorem: mcc is the ground state of f_a for every a >= a0 (explicit a0), via the tropical bound
Statement. If H1(a) holds with a quantitative gap (min(N(L), N(L*)) <= N(mcc) - c dist(L, mcc) near mcc, conical),
then V_a(L) >= e^{-pi a min(N(L), N(L*))} and V_a(mcc) <= 16 e^{-pi a N(mcc)} (1 + eps(a)) give V_a(L) > V_a(mcc)
outside a neighbourhood of mcc of size O(log(16)/a); inside it, a first-order (log-sum-exp over the 8 + 8 minimal
vectors of mcc and mcc*, convex in G plus convex in G^{-1}) or the certified local convexity of F11-C closes the gap.
Goal: an explicit a0 and a proof for all a >= a0 (hand proof plus a finite certified check), which F11-C at a = 16
would anchor. Also the mirror statement for u != 1 is NOT attempted.
Metric: the explicit a0 obtained (smaller is better; any finite proved a0 is a success).
Kill: H1(a) false, or the maximum of min(N, N*) at mcc not strict in all 5 directions (then the tropical argument
gives no neighbourhood and H4 stops).

## Ranking (novelty x feasibility, before tests)
H1 (9 x 8), H4 (9 x 5), H3 (7 x 8), H2 (6 x 7). All four are tested in parallel; H4 may use H1's result.
