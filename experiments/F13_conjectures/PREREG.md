# F13 preregistration: attack C3 (sharp), C6 (dimensions 4 and 5) and C2 (Pareto front)

Written 2026-12-15 BEFORE any F13 code. Source of the conjectures: experiments/STRUCTURING_HYPOTHESIS.md (adopted by
the owner as structuring hypothesis). Rules as in F8/F9/F12: one metric per track, logged iterations, kill
criteria fixed here, producer != verifier, no novelty claim, cores 2,3 only (taskset -c 2,3 nice -n 10), runs over
30 min detached with checkpoints. Budget per track: at most 12 iterations and about 75 min CPU.

## T1. C3 sharp: mcc is the unique lattice ground state of f_a on [a_c + 0.05, 24]
Starting point: F12-H4 (a >= 24, verified) and F11-C (a = 16, verified); code rust/frustopt (cert.rs, interval.rs)
and experiments/F12_tropical/H4.
Step 0 (hardening, required by the F12-H4 verifier): unit tests and a property test (Arb, >= 40 000 inputs) for the
interval type used in the H4 far zone; Arb re-check of a larger random sample of far-zone leaves (target 10%).
Step 1: make the scale a an interval variable (the energy V_a = theta_L(a) + theta_{L*}(a) - 2 and the comparator
V_a(mcc) both depend on a; each Gaussian term is monotone in a, which gives enclosures on a-intervals), and cover the
6-dimensional product (reduced domain) x [a_lo, a_hi] by branch and bound, splitting a when needed.
Metric (one): measure of the set of a in [a_c + 0.05, 24] that is covered by complete certificates (target: all of it).
Controls: the a = 16 run of F11-C reproduced as a degenerate a-interval; a negative control on [a_c - 0.05, a_c - 0.01]
must NOT close (FCC wins there, F9-H2); a planted fault.
Kill: a closed box whose Arb audit shows V_a(L) < V_a(mcc) for some sampled (L, a) -> stop and report.
Not claimed: (a_c, a_c + 0.05) (needs a separate local argument), non-lattice configurations, u != 1.

## T2. C6: the max-min lattice in dimensions 4 and 5
Statement to test: M_d := argmax over covolume-one lattices of min(N(L), N(L*)) is D4 in d = 4 (where D4 is similar
to its dual), and in d = 5 it is a lattice that is neither the densest (D5) nor its dual. Explore with the Rust
multistart (rust/frustopt phase.rs style, general d), then identify the best lattices (Gram matrix, automorphism
group order, isoduality, comparison with Conway-Sloane isodual lattices and Berge-Martinet dual-extreme lattices
as cited by the literature review).
Also test the link to the physics: the lattice ground state of the self-dual two-scale Gaussian f_a in d = 4 and
d = 5 at large a (a = 40, 80) should be M_d (Tier X).
Metric (one): in d = 5, the gap between max min(N, N*) found and the best value among known candidates (D5, D5*,
A5, A5*, and isodual lattices found in the literature); report all values.
Kill: if in d = 4 the max-min search finds a lattice strictly better than D4 by more than 1e-9 (relative), report it
and stop the d = 4 claim. If the physical ground state at a = 80 differs from M_d (d = 4 or 5), C6's link to physics
is killed for that d.

## T3. C2: the Pareto front of (N(L), N(L*)) is the Bain arc
Starting point: experiments/F12_tropical/H1 (Theorem A, tube lemma on tau in [sqrt2, 1.8458], float localisation).
Verifier note: at FCC, N* is first-order stationary on the 2-dimensional space of diagonal strains, so the FCC end
needs a second-order argument.
Goal: certify (a) the tube lemma on the whole arc (by duality the BCC half follows from the FCC half; prove that
reduction by hand), (b) the localisation (Arb certificate of the it12 float branch and bound), (c) a second-order
lemma at the FCC end.
Metric (one): fraction of the arc tau in [sqrt2, 2] covered by certified tube lemmas plus certified localisation.
Kill: a lattice off the arc that is not dominated by any arc lattice, confirmed in Arb.
