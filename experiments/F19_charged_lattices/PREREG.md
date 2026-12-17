# F19 preregistration (DRAFT): rock-salt among charged 3D lattices, a finite test of Conjecture 2.7

Written 2026-12-17/18 (night), before any F19 experiment. Producer: Claude. Repo HEAD when written: see `git log -1`
at commit time. **Status: draft, NOT frozen.** Per AGENTS.md rule 5 it becomes frozen only when the lead commits it
and tags `prereg/F19`. **No experiment below may run before that tag and before Xav has read this file.** This
session does not run anything beyond the literature search already logged in `experiments/LIT_REVIEW_2026-12/`.

Rules (unchanged, as in AGENTS.md and CLAUDE.md): tiers A/B/L/C; producer ≠ verifier; no tier promotion by an AI; no
novelty claim here; every error goes to `LL.md`. Nothing in this file is a result.

## 0. Motivation and provenance

`experiments/LIT_REVIEW_2026-12/PHYSICS.md` §Q4(a) (written 2026-12-17, searches `raw/Q4_*.log`) found:
- Bétermin-Knüpfer, arXiv:1704.02887: Born's 1921 conjecture — rock-salt (alternating ±1 charges) minimises energy
  among periodic charge distributions on a FIXED d-dimensional orthorhombic lattice — is a THEOREM, for a class of
  completely monotone potentials.
- Bétermin-Faulhuber-Knüpfer, arXiv:2004.04553, Conjecture 2.7: rock-salt is the GLOBAL minimiser among ALL lattices
  (not just orthorhombic) and periodic charges, at fixed density — an OPEN conjecture, numerically supported in
  d = 2, 3, 8 by the authors' own (non-exhaustive, non-certified) numerics.

F18's PREREG explicitly puts "3D (diamond, hcp…)" charged/multi-point periodic sets out of scope and asks for a
separate preregistration (F18 §0). This is that preregistration's charged/3D sibling: not diamond, but the
rock-salt question, because F18's own machinery (Dirichlet polynomial × Euler product factorisation, exact
rational/finite-field tests, no floating point) is built for exactly this shape of question and has not yet been
pointed at a SIGNED (charged) configuration or at 3D.

This is exploratory, not a verification of 2004.04553's own numerics: an independent, exact, finite test of
Conjecture 2.7 restricted to a finite family of lattices, using F18-style tools, is NOT the same claim as "Conjecture
2.7 is true" and must never be reported as such even if every case checked agrees.

## 1. Question (scoped)

For which pairs (lattice shape, ± charge pattern) in a FINITE, fixed family of 3D lattices does the rock-salt
configuration (cubic lattice, period-2 alternating charges) have lower, equal, or higher Coulomb/Gaussian/inverse-
power pair energy than every other member of the family, at fixed covolume/density?

Scope of round 1 (to be fixed further before the tag, with Xav):
- Potentials: Gaussian f_a(r) = e^{-π a r²} (reuses the F9/F10/F18 Gaussian machinery already in the repo) and one
  inverse-power law f_s(r) = r^{-s}, s in a range where the sum converges conditionally via the same Epstein-zeta
  analytic continuation already used for F9/F10 (Hecke/Riemann-style functional equation), both as used in
  2004.04553 Thms 2.2-2.6.
- Lattices: a FINITE candidate list only — the cubic lattice itself (rock-salt's own lattice), plus the handful of
  3D Bravais lattices already computed for the m.c.c./BCT programme (FCC, BCC, mcc/BCT at the F9/F10 grid points,
  tetragonal/orthorhombic family at a coarse rational grid). NOT a search over all lattices: this round answers
  "does rock-salt beat our existing F9/F10 candidate list", nothing stronger.
- Charge patterns: period-2 alternation only (the rock-salt pattern itself) versus the UNCHARGED (all +1) energy of
  the same lattices, i.e. does introducing the rock-salt charge pattern on a NON-cubic lattice from the F9/F10 list
  ever beat rock-salt-on-cubic. (Testing OTHER charge patterns on the cubic lattice, i.e. reproducing Born's own
  theorem, is a cheap sanity check, Tier X, not the main question, and uses the already-proved 1704.02887 result as
  ground truth rather than as something this round could refute.)
- Out of scope for round 1: orthorhombic/general lattices beyond the F9/F10 list, charge patterns beyond period 2,
  d ≠ 3, diamond/other networks (separate PREREG per F18 §0), any claim about Conjecture 2.7 itself.

## 2. Definitions (to be fixed exactly, mirroring F18 §1, before the tag)

- Charged lattice energy: E_f(Λ, χ) = (1/2) Σ_{x,y ∈ Λ, x≠y} χ(x)χ(y) f(|x−y|), χ: Λ/Λ_0 → {±1} period-2 for a
  sublattice Λ_0 of index 2 (the rock-salt pattern), reusing 1704.02887 Def. 1.1 exactly (cite, do not reinvent).
- Energy comparison at FIXED covolume (density 1), exactly as in F9/F10, via Gaussian/Epstein-zeta values computed
  to the same certified precision already used there (mpmath/Arb, N digits TBD, not floating point alone).

## 3. Hypotheses (placeholder — to be sharpened with Xav before the tag)

- H0: among the finite F9/F10 lattice list with the rock-salt charge pattern applied to each, the cubic lattice
  (true rock-salt) has strictly lowest energy at density 1, for both f_a (Gaussian, a in a grid TBD) and f_s
  (inverse power, s TBD). [Consistent with, but weaker than, Conjecture 2.7.]
- H1: the rock-salt energy gap to the second-best lattice in the list is bounded away from 0 uniformly over the
  tested parameter grid (no near-degeneracy / no sign change), analogous to the a>a_c TS-conjecture check in H-3.
- H0/H1 are the producer's placeholders; this draft is not frozen and these are NOT yet success criteria.

## 4. Success criteria, budget, honesty rules (TO BE WRITTEN before the tag)

Not written yet. Per the project's own rule (preregister before any run), this file must NOT be tagged `prereg/F19`
and NO script under this directory may be executed until: (a) the definitions in §2 are exact and reviewed,
(b) §3's hypotheses are replaced by falsifiable, numbered success criteria with explicit thresholds (as F18 §4-§6
and its ADDENDUM.md did), (c) a compute/time budget is fixed (reuse F18's `flock`/`taskset -c 2,3`/`nice -n 19`/
30-minute-per-experiment convention), and (d) Xav has read and, if he chooses, committed this file.

## 5. Status

Literature-only tonight (2026-12-17/18): this file records the motivation and scope found in
`experiments/LIT_REVIEW_2026-12/PHYSICS.md` §Q4. No script exists yet under this directory. No tier is claimed for
anything in this file.
