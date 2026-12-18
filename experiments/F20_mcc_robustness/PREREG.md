# F20 preregistration (DRAFT): is the mcc/BCT win over FCC/BCC fragile or robust under a small perturbation of f_a?

Written 2026-12-18 (night), before any F20 experiment. Producer: Claude. **Status: draft, NOT frozen.** Per
AGENTS.md rule 5 it becomes frozen only when the lead commits it and tags `prereg/F20`. **No experiment below may
run before that tag and before Xav has read this file.** This session ran nothing beyond the literature search
logged in `experiments/LIT_REVIEW_2026-12/` (raw/Q5_*.log) and this draft.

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
