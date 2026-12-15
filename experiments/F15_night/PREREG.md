# F15 preregistration: the five open items after v3.5.0 (owner's list, 2026-12-15)

Written before any F15 computation. Rules as in F8-F13: tiers [A] Lean, [B] Arb/interval certified, [B*] float64
outward-rounded intervals, [C] hand proof, [L] cited, [X] floating point; producer != verifier; kill criteria fixed
here; no novelty claim; at most 12 iterations per track; every error logged in LOG.md; nothing promoted without the
verifier. Compute: `taskset -c 2,3 nice -n 10`, memory guard `ulimit -v 8000000`, runs > 30 min detached with a
checkpoint. Five tracks share cores 2,3 overnight: keep processes single-threaded.

## W. The window (a_c, 10.79296875) for C3-sharp
Goal: mcc is the unique lattice ground state of f_a for every a in (a_c, 10.79296875].
Fact: at a_c the energies of FCC (= BCC by duality) and mcc are equal (F9-H2; F13-T1 VERIFY: log V(BCC) - log V(mcc)
= -6.4e-17 at a_c), so a uniform branch and bound cannot close near a_c: the margin at FCC/BCC is O(a - a_c).
Planned special argument at the threshold:
 (W1) gap derivative: g(a) = log V_a(BCC) - log V_a(mcc) has g(a_c) = 0 and g'(a) > 0 on the window, certified in Arb
      (a enclosure of a_c from F9-H2 is used, not a float value);
 (W2) local basins: there is a neighbourhood U of BCC (and U* of FCC = its dual image) in the reduced domain, uniform in
      a over the window, where V_a(L) >= V_a(BCC) (certified positive-definite Hessian bound plus Taylor remainder,
      as in the F11 near-zone lemma);
 (W3) outside U, U*, and the mcc near zone, the a-interval Rust branch and bound of F13-T1 closes with margin;
 (W4) the mcc near zone (H4 Lemma 4 style) at a = a_c.
Metric: the measure of the certified part of the window, target 0.0485 (all of it, with W1-W4).
Fallback metric: the smallest a_1 such that [a_1, 10.79296875] is certified.
Kill: a lattice L with V_a(L) < V_a(mcc) for some a in the window, certified [B]: that refutes C3-sharp. Report.

## D. Dimension 5: is Bavard's isodual Lambda_5 the global max-min lattice?
Goal: max over covolume-one lattices L in R^5 of min(N(L), N(L*)) = 7/5, attained only at Lambda_5 (and its isometry
class).
Known: lower bound 7/5 (Lambda_5, exact); upper bound sqrt2 (Berge-Martinet constant gamma'_5 = sqrt2, secondary source
in F13-T2 VERIFY; to be re-read in a primary source if reachable).
Route: (D1) literature: Bavard arXiv:1411.2142 (read online, do not commit a copy), Berge-Martinet on dual-extreme
lattices, any classification of "dual-perfect"/"dual-eutactic" lattices in dimension 5; (D2) a Voronoi-type
reduction: a local maximiser of min(N, N*) satisfies a perfection/eutaxy condition on the union of minimal vectors of
L and L*; enumerate the finitely many possibilities if the theory allows; (D3) otherwise a certified branch and bound
on the reduced domain, aiming to lower the upper bound.
Metric: the certified upper bound U5 on max min(N, N*); target 7/5. Baseline sqrt2 = 1.41421.
Kill: a lattice with min(N, N*) > 7/5 + 1e-9, certified exactly. That refutes the conjecture M_5 = Lambda_5. Report.

## N. Non-lattice periodic configurations
Goal: test whether mcc stays the lowest-energy configuration at density one when the competitors are periodic
configurations with k points per cell (k = 2..8), for f_a at a = 16, 24 and 40.
Route: (N1) phonons: certified positivity of the dynamical matrix of mcc over the Brillouin zone (local stability
against every periodic perturbation) [B target, X allowed first]; (N2) multistart search over k-point cells and cell
shapes with exact energy per particle (Poisson-accelerated sums) [X]; (N3) the best competitor found and its energy
gap certified in Arb at one point.
Metric: the number of (k, a) pairs searched with at least 200 starts each, and the certified lowest gap
E(best non-mcc) - E(mcc).
Kill: a periodic configuration with energy per particle below mcc, certified [B] at one a. That would show mcc is not
the ground state at that a: report it as a main result.
Wording rule: a negative search is [X] evidence, never a proof that mcc is the ground state.

## H. Hardening of [B*] certificates
Goal: promote the float64-interval parts of F12-H4 (far zone) and F13-T1 (eight a-interval runs) toward [B].
Route: (H1) soundness tests of rust/frustopt/src/interval.rs (the type used by cert_a) against Arb: every operation
used, randomised, plus directed-rounding edge cases; (H2) independent re-certification of stored leaves with a
rigorous arithmetic (Arb with the same Taylor/convexity bound structure, or a Rust interval crate with proven directed
rounding), starting with the hardest a-interval [10.79296875, 11.79296875].
Metric: the fraction of stored closed leaves re-certified independently, per run (report each run separately).
Kill: one leaf that the independent arithmetic cannot close after refinement. Find the cause, report it, and stop
claiming the run.

## L. Lean: the Poisson hypothesis for the real minorant f_alpha
Repository triangular-universal-optimality-lean (worktree /mnt/data/xdev-cache/tri-d8), new branch from origin/main.
Goal: prove `DeficitIdentity` (equivalently `ShiftedPoisson`) for `fAlpha` (PeriodicUpstream.lean), using the proved
Gaussian case (Poisson2Inst.lean); see docs/TODO_POISSON.md.
Metric: number of hypotheses removed from `periodic_unique_single_gaussian_fAlpha`; target 1 (DeficitIdentity).
Rules: Lean 4.34.1 / Mathlib d13f23b7 / openai/math adc7f124 pinned; no `sorry`, no new `axiom`, statements of existing
theorems frozen; `#print axioms` output recorded. Kill: none; if fAlpha is not a Gaussian mixture of the form the bridge
needs, report the exact obstruction.

## M. The Moebius of frustration (F14 conjecture B2, and B3)
Follow experiments/F14_bridge/PREREG.md sections B2 and B3 exactly (frozen definitions, metric, kill).
