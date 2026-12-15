# F11 preregistration: Rust solver for the physics of lattice ground states (explore, then certify)

Written 2026-12-15, BEFORE any F11 code. Owner's plan (2026-12-15): Rust solver first ("find the physics, then go
back to the mathematics"), then Lean 4, then the Niemeier generalisation. Rules of experiments/F8_decisive/PREREG.md
apply (tiers, producer != verifier, no invented numbers, every iteration logged, kill criteria not loosened later).
CPU: cores 2,3 only (taskset -c 2,3); runs over 30 min detached with checkpoints (LL-7).

## Object
Two-scale Gaussian potential f_a(r^2) = e^{-pi a r^2} + a^{-3/2} e^{-pi r^2/a} (completely monotone), lattice energy
E_a(L) = sum over nonzero x in L of f_a(|x|^2), L ranging over 3D lattices of covolume one. Known so far (F9-H2,
verified): m.c.c. beats FCC and BCC for a > a_c = 10.7445209427591423... (and a < 1/a_c); m.c.c. is a strict local
minimum on [a_h + 1e-6, 30]; global minimality is Tier X only; F10-S1 (Python, a = 16) left 2.1% of the feasible
volume open.

## Stage E (explore, Tier X): the phase diagram
E1. Add to rust/frustopt (no new dependency): general potential energies (sum of Gaussians with weights), gradient
    and Hessian in the 5 Gram parameters, global multistart minimisation over the Minkowski-reduced domain.
E2. Phase diagram of f_a for a on a grid of [1, 40] (and the mirror a < 1 by the duality of f_a). For each a: the
    best lattice found (Gram matrix, name if it matches FCC, BCC, m.c.c., other), its energy, its Hessian spectrum.
E3. Second family (exploration only): f_{a,w}(r^2) = e^{-pi a r^2} + w e^{-pi r^2/a} with w != a^{-3/2} (breaks
    the self-duality) on a coarse (a, w) grid: do other phases than FCC/BCC/m.c.c. appear?
Metric E (one): agreement of the Rust a_c (bisection of E_a(FCC) - E_a(mcc)) with the certified a_c (target 1e-9).
Controls E: single Gaussian -> FCC for alpha > 1 and BCC for alpha < 1 (Luo-Wei regime); a = 1 -> FCC/BCC tie
structure; energies of FCC/BCC/mcc agree with the Arb values of F9-H2 to 1e-12 relative.
Kill E: if the Rust energies disagree with Arb by more than 1e-10 relative, stop and fix before anything else.

## Stage C (certify, Tier B): m.c.c. is the global lattice ground state of f_a at one a > a_c (target a = 16)
C1. Interval arithmetic in Rust, outward rounded (each f64 operation widened by one ulp on both sides with
    next_up/next_down; exp with a proved error bound then widened), with unit tests against exact cases and a
    property test (random inputs: the true value computed in higher precision lies in the interval).
C2. Branch and bound over the reduced domain (same domain and infeasibility tests as cert2.py / F10-S1, cited
    lemmas Tier L), objective E_a(L) - E_a(mcc) > 0 outside small boxes around the mcc representatives, and a
    whitened (Hessian eigenbasis) or full-matrix second-order bound near mcc, which F10-S1 identified as the obstruction.
C3. Lattice-sum tail enclosed for every point of each box (not only the centre).
Metric C (one): uncovered volume fraction of the reduced domain at a = 16 (F10-S1 baseline: 3.372e-4 of the root
box, about 2.1% of the feasible volume). Target: 0 (complete cover).
Controls C: planted fault (comparator lowered) must make a known false statement "pass" only where it is true and
fail elsewhere; tight negative control (threshold above the true minimum gap) must NOT close; the Python cert2.py
global result Phi_3 > 3e-4 must be reproduced by the Rust certifier (cross-check of the interval layer).
Kill C: any closed box containing a point whose float energy is below the comparator (audit of >= 1000 random
points of closed boxes) -> stop, report, do not claim. Budget C: at most 12 iterations, about 3 h CPU on cores 2,3.
Verification: an independent verifier re-runs the controls and audits closed boxes with an independent evaluator
(Arb), before any claim enters the paper.

## Not claimed in advance
No novelty: the literature review (experiments/LIT_REVIEW_2026-12) runs in parallel and decides the wording.
