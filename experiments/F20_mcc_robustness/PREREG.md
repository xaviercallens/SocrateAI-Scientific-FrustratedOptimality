# F20 preregistration (DRAFT): is the mcc/BCT win over FCC/BCC fragile or robust under a small perturbation of f_a?

Written 2026-12-18 (night), before any F20 experiment. Producer: Claude. **Status: frozen for round 1 by §6 (2026-12-18), tag `prereg/F20`.** §0-§5 are the draft history, kept for traceability; §0b and §6 fix the design, and §6 is the protocol actually run. Before the tag, nothing was run beyond the literature search (`experiments/LIT_REVIEW_2026-12/raw/Q5_*.log`, `Q6_*.log`) and arithmetic on already-committed F9-H2 outputs.

Rules (unchanged, as in AGENTS.md/CLAUDE.md): tiers A/B/L/C; producer ≠ verifier; no tier promotion by an AI; no
novelty claim; every error goes to `LL.md`. Nothing here is a result.

## 0. Motivation and provenance

`experiments/LIT_REVIEW_2026-12/PHYSICS.md` §Q5(a) (2026-12-18, requested by Xav, "les non-cristaux") found:
Hamrick-Radin, J. Stat. Phys. 21 (1979) 601-607 [cited via Blanc-Lewin arXiv:1504.01153 §2.3, NOT read directly —
Tier MEM, to be read before this file is frozen] construct a 1D pair potential whose crystalline (equidistant)
ground state is destroyed by an arbitrarily small, highly oscillating perturbation, producing an APERIODIC ground
state instead. Blanc-Lewin's own gloss: "crystallization is an unstable property if V is perturbed by a small but
highly oscillating function."

This raises an obvious question for this repository's own m.c.c./BCT result (F9-H2, SYNTHESIS.md row H2, Tier
B+C): for the self-dual two-Gaussian potential f_a(r) = e^{-πar²} + a^{-3/2}e^{-πr²/a}, the m.c.c. lattice is a
CERTIFIED strict local minimum (Tier B, `F9_frontier/H2/it05_hessian.py`/`it03_certify.py`) for a ≥ a_h, and beats
FCC/BCC globally among lattices for a > a_c = 10.7445... (Tier X globally, Tier B+C locally). Is this win FRAGILE
(destroyed by an arbitrarily small oscillating perturbation of f_a, as in Hamrick-Radin) or ROBUST (survives a
quantified, non-infinitesimal perturbation)? This is NOT a quasicrystal question — it does not ask whether an
aperiodic configuration ever wins; it asks about the STABILITY of the existing lattice result under the same kind
of perturbation that destroys crystallization in Hamrick-Radin's 1D example. It is motivated by, but independent
of, Q5's finding that quasicrystal stability in soft matter is always an entropic (T>0) phenomenon, never a T=0
energy statement — the natural "T=0, energy-only, is it fragile" question has not been asked of F9/F10's own
result, and this review raised it, rather than finding it answered.

## 0b. Revision 2026-12-18 (same day, before any run): design changed after reading the code and Bétermin-Petrache

Two findings, recorded in `LIT_REVIEW_2026-12/PHYSICS.md` §Q6, change the design below; §1-§3 are kept as written
for traceability and are SUPERSEDED by this section where they differ.
1. Perturbations must be Gaussian superpositions, not cos(2πνr)e^{-r²}. The energy used everywhere in F9 is a
   theta value (`arbtheta.theta_m1`); for g = Σ c_k e^{-π b_k r²} (atomic inverse Laplace transform, the framework
   of Bétermin-Petrache arXiv:1806.02233) the perturbed energy is EXACTLY Σ c_k θ_L(b_k) by linearity, with the
   existing certified tails. An arbitrary oscillating g would need new, uncertified Fourier machinery.
   Hamrick-Radin-style oscillation is then modelled by alternating signs c_k (sign changes of g in r).
2. The norm decides the answer. From existing committed numbers (`F9_frontier/H2/it02_output.txt`), the global
   flip threshold of the self-dual perturbation f_a + δ f_b is δ*(a, b) = D(a)/(−D(b)): 1.3e-17 for (a, b) = (12, 1),
   0.23 for (12, 10.7). In sup norm the win is extremely fragile, through a SCALE mismatch (lattice-dependent parts
   of f_a are ~1e-20 at a = 12), not through oscillation. Relative to its own scale (D/(T−2) = 3.4% at a = 12) it is
   not knife-edge. Every robustness statement must therefore name its norm.

**Prior work in this repository (must be cited, not redone).** The self-duality-breaking family
f_{a,u} = e^{-πar²} + u·a^{-3/2}e^{-πr²/a} is already studied: `experiments/F11_rust_phase/RESULT_E.md` (answer to E3,
Tier X, reproduced by the verifier; paper v3.9 Sec. F9 "Phase diagram") — for a ≥ 12 and u ≠ 1 the ground states are
body-centred tetragonal with axial ratio strictly between BCC and FCC, passing through m.c.c. at u = 1;
`experiments/STRUCTURING_HYPOTHESIS.md` (C4, Bain-selection rule) and F16-C4 test it out of sample. So F20 does NOT ask
about breaking self-duality by reweighting the two existing scales; it asks about ADDING a third scale b (and
alternating-sign mixtures of further scales), which no file in the repository covers (grep for f_{a,u}, "perturb",
"three scales" in `experiments/*.md` on 2026-12-18: the "perturbation" hits, F15-N phonons and F16-D around Λ5,
perturb the CONFIGURATION, not the potential; F15-N's local stability of m.c.c. against periodic perturbations is the
configuration-side companion of F20 and must be cited with it).

Revised round-1 question (replaces H0/H1 of §3 as the main target): **the (a, b, δ) phase diagram of the self-dual
family T_{a,b,δ} = T_a + δ T_b** — where is m.c.c. (i) the global lattice winner (δ < δ*), (ii) a local minimum
only (global flip happened, m.c.c. metastable), (iii) a saddle (a Bain or other diagonal Hessian entry of
H_a + δ H_b becomes ≤ 0)? Both thresholds are exact Arb quantities from existing code (D and the diagonal Hessian,
Lemma H applies to any radial self-dual energy). Candidate falsifiable hypothesis, to be fixed at the freeze:
**H-meta: for every (a, b) on the grid with a_c < a ≤ 30 and 1/a_c < b < a_c, the global threshold δ* is strictly
below the local threshold δ_loc (m.c.c. becomes metastable before it stops being a local minimum).** Falsified by
one grid point with δ_loc ≤ δ*. Secondary: the generic (non-self-dual) perturbation f_a + δ e^{-π b r²}, where the
critical point moves along the Bain path, and the alternating-sign mixtures (oscillation), measured in two
declared norms: sup norm, and the lattice-dependent part sup_L |Σ c_k (θ_L(b_k) − θ_FCC(b_k))| on the F9 list.

## 1. Question (scoped)

Does the existing certified local-minimum property of m.c.c. for f_a (a ≥ a_h, F9-H2) survive when f_a is replaced
by f_a + δ·g, for a FIXED, FINITE family of bounded perturbing functions g and a FIXED, EXPLICIT, non-infinitesimal
threshold δ_0 — i.e. is there an explicit δ_0 > 0, not merely "small", such that the certificate's own Hessian
bound provably survives for all |δ| ≤ δ_0? This reduces to interval arithmetic on an already-certified quantity
(the Hessian's smallest eigenvalue / the existing branch-and-bound margin), NOT to a new instability construction:
round 1 only asks "how much slack does the existing certificate already have", not "can an adversarial g always be
found" (that second, harder question is explicitly out of scope, §3 below).

Scope of round 1 (to be fixed further before the tag, with Xav):
- Perturbation family: g in a small, explicit, finite list — e.g. g(r) = cos(2πνr)·e^{-r²} for a grid of
  frequencies ν (an OSCILLATING, bounded, rapidly-decaying perturbation, in the spirit of Hamrick-Radin's own
  construction, but NOT a reproduction of their 1D proof technique, which this round does not attempt). NOT a
  search over all perturbations.
- Only the LOCAL certificate (Hessian strict positivity / the existing branch-and-bound margin at fixed a, e.g.
  a = 16, matching F9-H2's own existing certified point) is tested, not the GLOBAL (vs. FCC/BCC) comparison.
- Method: reuse `F9_frontier/H2/it05_hessian.py`/`it03_certify.py`'s existing certified bound and Arb interval
  arithmetic directly: for each g in the family and a grid of δ, recompute the Hessian (or the existing B&B
  per-box lemma) for f_a + δg at the SAME certified point/box, and find the largest δ for which the sign of the
  relevant quantity (smallest eigenvalue, or the existing branch-and-bound inequality) is unchanged, certified, not
  estimated.
- Out of scope for round 1: the GLOBAL mcc-vs-FCC/BCC comparison under perturbation; any attempt to construct an
  adversarial g that provably destroys the result (a genuine Hamrick-Radin-style instability proof, which would be
  a much larger undertaking and its own preregistration); d ≠ 3; any claim that the result is "generically robust"
  beyond the finite family and grid tested.

## 2. Definitions (to be fixed exactly before the tag)

- Reuse F9-H2's own definitions of f_a, m.c.c., the Hessian basis E1..E5, and the certified point/box exactly
  (cite `F9_frontier/H2/it05_hessian.py`, `it03_certify.py`; do not reinvent).
- δ-robustness margin at a fixed a, g: the certified supremum of |δ| for which the existing sign/positivity
  statement provably still holds, computed by Arb interval arithmetic (not floating point alone), to the same
  precision convention as F9-H2's own certificate.

## 3. Hypotheses (placeholder — to be sharpened with Xav before the tag)

- H0 (expected, weak): for at least the smoothest, slowest-oscillating g in the family (e.g. ν small), the
  robustness margin δ_0 is bounded away from 0 by an explicit, non-tiny amount (order 1e-2 to 1e-4, TBD) — i.e.
  the existing certificate has genuine slack, not knife-edge sensitivity.
- H1 (the Hamrick-Radin-flavoured hypothesis, falsifiable and the more interesting one): the robustness margin
  δ_0(ν) DECREASES as ν grows (faster oscillation is more dangerous to the certificate), possibly towards 0 as
  ν → ∞ within the tested grid — this would be the 3D/Gaussian-potential analogue, at the level of a LOCAL
  certificate only, of the fragility Hamrick-Radin prove outright in 1D; it would NOT itself be a proof of
  instability (round 1 does not search for an adversarial g), only evidence consistent with or against the
  Hamrick-Radin pattern transferring to this setting.
- These are producer placeholders; not yet success criteria.

## 4. Success criteria, budget, honesty rules (TO BE WRITTEN before the tag)

Not written yet. Per the project's own rule, this file must NOT be tagged `prereg/F20` and NO script under this
directory may be executed until: (a) §2's definitions are exact (and the existing F9-H2 certificate's precise
statement is re-read and quoted, not paraphrased), (b) §1/§3 are replaced by falsifiable, numbered success
criteria with explicit thresholds (as F18/F19 did), (c) Hamrick-Radin's actual paper is read (currently Tier MEM
via Blanc-Lewin's citation only — PREREG §0 must not be frozen on an unread source), (d) a compute/time budget is
fixed (reuse the `flock`/`taskset -c 2,3`/`nice -n 19`/budget-per-experiment convention), and (e) Xav has read and,
if he chooses, committed this file.

## 5. Status

Literature-only tonight (2026-12-18): this file records the motivation and scope found in
`experiments/LIT_REVIEW_2026-12/PHYSICS.md` §Q5. No script exists yet under this directory. No tier is claimed for
anything in this file. Hamrick-Radin 1979 is cited at Tier MEM only (via Blanc-Lewin's 2015 survey) and MUST be
read directly before any novelty, priority, or "analogous to Hamrick-Radin" wording is used anywhere beyond this
draft.

## 6. Round-1 protocol, fixed before any run (2026-12-18, supersedes the placeholders of §1-§5 where they differ)

Xav asked on 2026-12-18 to go further on F20. This section fixes everything §4 required; the file is then committed
with the script and tagged `prereg/F20` (AGENTS.md rule 5) before the run.

**Status of §4's conditions.** (a) definitions: below, reused verbatim from F9-H2 (`arbtheta.py`, `hess.py`, Lemma H
of `F9_frontier/H2/RESULT.md`, all imported unchanged). (b) criteria: below. (c) Hamrick-Radin is no longer used by
the design: round 1 makes no "analogous to Hamrick-Radin" claim, and the source stays Tier MEM (motivation only); it
must be read before any such wording appears anywhere. (d) budget: below. (e) Xav's go-ahead: his message of
2026-12-18 ("go further on" the F20 summary).

**Object.** For a > a_c, b > 0, δ ≥ 0: T = T_a + δ·T_b, the lattice energy of f_a + δ·f_b, f_c(r) = e^{-πcr²} +
c^{-3/2}e^{-πr²/c}. It is radial, completely monotone in r² for δ ≥ 0, and self-dual (T(L) = T(L*)), so m.c.c. stays a
critical point and Lemma H (Hessian at m.c.c. diagonal in E1..E5) holds for every δ.

**Quantities (Arb balls, ctx.prec = 300).**
- δ_FB(a, b) = D(a)/(−D(b)), D = T(FCC) − T(mcc). For δ > δ_FB, FCC and BCC beat m.c.c. It is an UPPER bound on the
  true global (all-lattice) flip threshold.
- δ_loc(a, b) = min over diagonal entries i with h_b,i < 0 of h_a,i/(−h_b,i); +∞ if none. For δ < δ_loc m.c.c. is a
  strict local minimiser among covolume-one lattices, at δ_loc it stops being one.

**Grid.** a ∈ {10.8, 11, 12, 13, 16, 20, 24, 30} (all > a_c, where m.c.c. is the unique lattice ground state at δ = 0,
F15-W/H, verified); b ∈ {1, 1.25, 1.5, 2, 3, 4, 5, 6, 8, 9, 9.5, 9.8, 10, 10.5, 10.7} (all in (1/a_c, a_c), where D(b) < 0
is expected; a point with D(b) not certified < 0 is excluded and reported). b < 1 is not in the grid: b ↦ 1/b
multiplies T_b by b^{3/2}, so both thresholds scale by the same factor and the verdict is unchanged (checked in C2).
120 points.

**Hypothesis H-meta (main).** At every grid point, upper(δ_FB) < lower(δ_loc): m.c.c. stops being the lowest of
{m.c.c., FCC, BCC} strictly before it stops being a strict local minimiser. Then for every δ in (δ_FB, δ_loc) m.c.c.
is a certified strict local minimiser that is not the global lattice minimiser (metastable). **Falsified** by one
grid point with lower(δ_FB) ≥ upper(δ_loc). Overlapping balls or a diagonal entry of H_b without certified sign:
UNDECIDED, reported, not counted either way.
Producer's expectation, written now from already-committed numbers (it02/it05, Tier X reading): it holds at (12, 3)
and (12, 6) with margins of about 2; the tightest points should be b near 1 (small |h_b,Bain|) — this is where it
can fail.

**H-scale (secondary, descriptive, partly already seen).** Over the grid, the spread max/min of δ_FB exceeds 1e10,
while the spread of the normalised threshold δ_FB·(T_b(mcc) − 2)/(T_a(mcc) − 2) is below 1e3. Honest note: the
it02 column D/(T(FCC) − 2) already showed this at a = 12 for b = 1..10.7 (Tier X); round 1 only certifies it on the
grid. Falsified if either inequality fails.

**Controls (any failure = code wrong, stop, no H verdict).** C1: δ = 0 reproduces F9-H2 at a = 12 (D = 9.804381e-21
to 1e-6 relative; Hessian/(T − 2) = 13.6193, 657.719, 1945.15 to 1e-5). C2: D(1/b) = b^{3/2}D(b) and the same for
the five diagonal Hessian entries, as Arb ball identities, at b = 2, 5. C3: at every scale computed, off-diagonal
Hessian entries and the gradient at m.c.c. are below 1e-60 relative to T − 2 (Lemma H, criticality). C4 (independent
of `hess.py`): the Bain second derivative of T_12 + δT_3 by finite differences of the certified theta (h = 1e-25) is
> 0 at 0.99·δ_loc(12, 3) and < 0 at 1.01·δ_loc(12, 3), if that δ_loc is attained in the Bain direction.

**Metrics.** M1 = number of grid points where H-meta is falsified (success: 0). M2 = number of UNDECIDED points
(reported; success needs M2 ≤ 12, i.e. ≥ 90% decided). M3 = max over finite-δ_loc points of δ_FB/δ_loc (reported:
the safety margin of the metastable window). M4, M5 = absolute and normalised spreads (H-scale).

**What a success would and would not say.** Tier B after verification, for the 120 listed (a, b) only, for the
one-parameter direction f_b added to f_a, among lattices, comparing m.c.c. with FCC/BCC for the global part. It says
nothing about non-lattice periodic sets, other perturbation directions (non-self-dual, alternating mixtures: round 2),
or values between grid points (no interval in a or b in round 1).

**Run.** `flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 1800
/mnt/data/xdev-cache/venv-arb/bin/python3 -I E1/f20_e1.py /mnt/data/xdev-cache/f20/e1_results.json`, between 07:00 and
22:00, output and timing into `E1/`. **Budget 30 min wall time.** If it runs out: report the completed points only;
any extension needs a dated addendum first. Records: `LOG.md`, `RESULT.md`; then an independent verifier writes
`VERIFY.md`. No tier is promoted by the producer.

## 7. Round-2 protocol, fixed before any run (2026-12-18, after round 1 and its verification)

Motivation: round 1 holds at all 120 points (a ≤ 30), but the verifier (`VERIFY.md` §4b, mpmath floating point, Tier X)
found that H-meta fails for a ≳ 48.33 at b = 1, because BCC (inside T(FCC)) has a shorter minimal vector than m.c.c.
Round 2 certifies that failure in Arb and locates the crossover. Script: `E2/f20_e2.py`, committed with this section.
Before the tag, the only execution was a compile check and one timing call of the building block (one interval-a
Hessian + D evaluation at a = 150: 0.012 s), logged in `LOG.md`; no metric was computed.

**Object.** As in §6. R(a, b) = δ_FB/δ_loc = D(a)·h_b/(D(b)·h_a), h = Bain diagonal entry of the Hessian at m.c.c.
(valid where h_b < 0 is the only negative diagonal entry of H_b, checked at each b, and h_a > 0). H-meta ⇔ R < 1.

**H-fail (Part A).** Certified R ≥ 1 (i.e. lower(δ_FB) ≥ upper(δ_loc)) at (a, b) = (50, 1), (60, 1), (60, 3),
(100, 9), each with H_a certified PD and D(a) > 0. Reference points (40, 1), (100, 9.8): expected R < 1 (verifier
0.897, 0.256). Falsified by any of the four with certified R < 1.

**H-cross (Part B).** For b ∈ {1, 2, 3, 6, 9, 9.5, 9.8}: rational bisection on [30, 200] yields [a_lo, a_hi] with
a_hi − a_lo ≤ 1e-4, certified R(a_lo) < 1 < R(a_hi); interval-a covers (pieces ≥ 1e-9 wide) certify R < 1 on
[10.8, a_lo], R > 1 on [a_hi, 200], and H_a PD with D(a) > 0 on all of [10.8, 200]. Then R is continuous on
[10.8, 200] and every crossing of R = 1 there lies in [a_lo, a_hi]: H-meta holds for all a ∈ [10.8, a_lo] and fails
for all a ∈ [a_hi, 200], at that b. Falsified at a b where R is certified ≥ 1 somewhere left of the bracket or ≤ 1
right of it; a stalled cover is UNDECIDED. Prediction (verifier, Tier X): a*(1) ∈ [48.3295, 48.3296]; a*(b)
increasing in b (round-1 columns), a*(9.8) roughly 120-130 (producer's extrapolation, low confidence).
Side product, if Part B succeeds: the diagonal Hessian of T_a at m.c.c. is PD on [10.8, 200] (extends Theorem C's
[a_h + 1e-6, 30]; with Lemma H this is PD of the full Hessian). Reported, not claimed beyond that interval.

**Controls.** C1: R(30, 1) reproduces round 1 (0.8273390290222981) to 1e-12. C3 (independent of `hess.py`): at
(60, 1), δ = (δ_loc + δ_FB)/2, the Bain second derivative of T_60 + δT_1 at m.c.c. by finite differences of the
certified theta is < 0 and T(FCC) − T(mcc) of the total energy is > 0 (m.c.c. a Bain saddle that still beats FCC/BCC).
Any control failure: code wrong, no verdict.

**Scope.** Lattices only; δ_FB compares with FCC/BCC only; only the direction f_a + δf_b with b in the list; the
whole-family statement is for a ∈ [10.8, 200] at those seven b only, nothing between b values.

**Run.** As §6 with `E2/f20_e2.py` and output `/mnt/data/xdev-cache/f20/e2_results.json`, budget 30 min; if it runs
out, the b values completed are reported and the rest are not run without a dated addendum.

## 7b. Dated addendum (2026-12-18 ~10:25 CET), after the round-2 run timed out — before any re-run

Round 2 (`E2/f20_e2.py`, run 09:49-10:19) completed C1 and Part A, then hit the 30-min timeout inside the first
Part B cover (b = 1); C3 did not run. Part A and C1 are kept as run. Diagnosis (scratchpad, not a metric): over an
interval of a of width w the Arb enclosure of the Bain entry h_a has relative radius ≈ 160·w (cancellation inside the
Hessian sum; 15-40·w at larger a), so the covers of §7 need about 1e4-1e5 pieces per b. The §7 Part B claim
(uniqueness of the crossing on [10.8, 200]) is therefore **withdrawn for this round, not reported as failed or held**.
It is replaced by the following, with the same objects, b values and controls. Script: `E2/f20_e2b.py`, which reuses
the frozen definitions of `f20_e2.py` unchanged.

- **B1 (existence).** As §7: bisection on [30, 200] → [a_lo, a_hi], width ≤ 1e-4, certified R(a_lo) < 1 < R(a_hi),
  and an interval-a evaluation (subdivided down to 1e-9 if needed) certifying H_a PD and D(a) > 0 on the bracket.
  Claim: R − 1 has a zero in [a_lo, a_hi] (intermediate value theorem). No uniqueness claim.
- **B2 (point grid).** The certified sign of R − 1 at a = 11, 11.5, ..., 200 (379 points per b). Reported: counts and
  the positions of sign changes. Expected: one sign change per b, next to the B1 bracket. No claim between points.
- **H-cross′.** For each of the 7 values of b: B1 certified, and B2 has exactly one sign change with no undecided point.
  Falsified at a b where B2 has more than one sign change (R not monotone along the grid).
- **Controls.** C1 again and C3 as §7.
- Budget 30 min; same run command shape, output `/mnt/data/xdev-cache/f20/e2b_results.json`.

## 7c. Dated addendum (2026-12-18), answers VERIFY_r2.md note N1 — before any run

B2 certified only the sign of R − 1 at the 379 grid points. **H-grid:** at every a = 11, 11.5, ..., 200 the five
diagonal Hessian entries of T_a at m.c.c. are certified > 0 (so H_a is PD, Lemma H) and D(a) > 0. Falsified by one
point where either is certified ≤ 0; a point without certified sign counts as a failure of the addendum (not of the
physics). Script `E2/f20_e2c.py` (reuses the frozen `f20_e2.py` definitions); budget 10 min; output
`/mnt/data/xdev-cache/f20/e2c_results.json`. If H-grid holds, the round-2 statements "window below a*(b) / Bain
entry turns negative first above a*(b)" become certified at the B2 grid points (still nothing between points).
