# F16 preregistration: three follow-up tracks after F15 (2026-12-16)

Written before any F16 computation. Rules as before: tiers [A]/[B]/[B*]/[C]/[L]/[X]; producer != verifier; kill
criteria fixed here; no novelty claim; at most 12 iterations per track; every error logged in LOG.md; nothing
promoted without the verifier. Compute: `taskset -c 2,3 nice -n 10`, `ulimit -v 4000000`; runs > 30 min detached with
checkpoints. Three tracks share cores 2,3.

## P. Sharpen Phi_3 toward C7 (minimax = max-min lattice)
Context: C3-sharp is now proved for lattices (F15-W/H): mcc is the unique lattice ground state for every a > a_c, and
by duality a < 1/a_c. C7 conjectures that mcc also realises the minimax Phi_3 = inf_L sup_alpha log(theta_L(alpha)/m_alpha).
Known: Phi_3 > 3e-4 [B] (F8-A2, GLOBAL CERTIFICATE); the frustopt numerical minimiser gives Phi_3 ~ 6.845e-4 [X].
Goal: narrow the certified lower bound toward 6.845e-4 using C3-sharp's new near-zone and far-zone machinery (the
scale a is now effectively free above a_c and below 1/a_c; only the window near beta = 1.327152, the F8 comparator
scale, is hard). Route: (P1) re-derive the A2 certificate with the F13-T1/F15-H Rust interval infrastructure instead
of cert2.py's Arb branch and bound, to go faster; (P2) tighten the domain lemmas (DOMAIN.md) if they are the
bottleneck; (P3) report the best certified lower bound reached, whatever it is.
Metric: the certified lower bound on Phi_3; target 6.845e-4 (equality with the numerical minimiser, up to its own
floating-point error). Baseline 3e-4.
Kill: a lattice L and scale alpha with log(theta_L(alpha)/m_alpha) certified < the claimed bound at mcc: that would
refute the mcc numerical minimiser itself. Report immediately and stop the track.

## D. Continue narrowing the dimension-5 gap (7/5 <= M_5 <= sqrt2)
Context: F15-D added an exact proof N(L)N(L*) <= 2 [B exact+C+L], Lemma B (local maximiser has N=N*), Lemma L
(certified neighbourhood where Lambda_5 strictly wins), Reduction R (counterexample lies in a thin polytope of the
D5 or A5^3 cone). Read experiments/F15_night/D/{RESULT.md,VERIFY.md} first.
Goal: lower the certified upper bound below sqrt2, using Reduction R to restrict the search to a finite-dimensional
polytope, then either (D1) enumerate its vertices/perfect-form neighbours exactly (if finite and small enough) or
(D2) a certified branch and bound over the polytope (reuse the F13-T2/F15-D exact.py machinery).
Metric: the certified upper bound U5; target 7/5. Baseline sqrt2 = 1.41421356.
Kill: a lattice in the polytope with min(N,N*) > 7/5 + 1e-9, certified exactly: refutes M_5 = Lambda_5. Report.

## C4. Preregister and test the Bain-selection rule before any more data is seen
Context: C4 (N(L*) - N(L) = log(u)/(pi*a - Gamma), Gamma = 31.556) was fit post hoc on F12-H1(c) data and is not
preregistered as a real test. Read experiments/F12_tropical/H1/RESULT.md section (c) and
experiments/F11_rust_phase/RESULT_E.md first.
Goal: a genuine out-of-sample test. FREEZE the rule (value of Gamma, functional form) from the existing fit BEFORE
running anything new, using only (a, u) pairs not in the original 28-phase dataset: at least 10 new (a, u) pairs,
spanning a in [12, 100] including values not multiples of 4, and both u > 1 and u < 1.
Metric: max relative error in c/a between the frozen rule's prediction and the Rust-solver ground state, over the new
pairs. Baseline: the original fit's 0.0011.
Kill: max relative error > 0.01 on any new pair, confirmed by an independent re-solve: C4 in its current form is
refuted; report the residual pattern (do not silently refit Gamma).
