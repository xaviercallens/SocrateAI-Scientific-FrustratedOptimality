# F10 seed S1 -- RESULT (in progress, written incrementally)

Tiers: [C] proved by hand here, [L] cited, [B] certified with Arb (python-flint), [X] floating point.
Claim S1(16): Phi(L) = log(T_16(L) - 2) >= Phi* = log(2(theta_mcc(16) - 1)) = -57.903200951875785073561544 (+-2e-27) [B]
for every covolume-one lattice L, equality iff L = mcc up to rotation.

## Done so far
- Domain: F8 DOMAIN.md (M1, M2 [L]) + new analytic exclusion g11 < 1.1640625 (vector e1 alone gives
  Phi >= log 2 - 16 pi g11 > Phi*): [B] check printed by cert_s1.py ("analytic exclusion ... True").
- mcc representatives in the root box: exactly 3 found by float enumeration [X] (reps.py; bases from lattice vectors
  of norm <= 2.8, coefficients |.| <= 3): p* = (m, m, 0.5, 0.5, -s), (m, m, 0.5, s, -0.5), (m, m, s, 0.5, -0.5),
  m = (1+sqrt2)/2, s = (sqrt2-1)/2.  Exact identification and det = 1 in Arb [B] (local.py).
  CAVEAT: completeness of this list is not proved; it is not needed for soundness (a missed representative would
  simply block the B&B: boxes containing it can never close).
- Local part (local.py, k = 16) [B, uses Theorem A of H2 [C] for grad = 0]: on B(p*) of half-widths
  (5.8e-6, 9.4e-6, 1.2e-5, 1.2e-5, 2.7e-5) the TRUE Hessian (finite sum R = 4 + tail bound) is Loewner-PD, min mu
  6.5..12.2.  Arb gradient of Phi_trunc at p* <= 3e-23 (cross-check); PF(b) planted shift of p* by 1e-3: |grad| >= 0.9,
  detected.

## Outcome: NOT PROVED (kill criterion K3: budget exhausted with uncovered volume > 0). Not refuted (K1 not triggered).
Metric (uncovered volume fraction of the root box, exact dyadic bookkeeping): 1 -> 0.220 (pilot level 13) ->
3.372e-4 (main run, checkpoint at depth 27, stopped at about 40 CPU-min of the 60 CPU-min budget, with controls and pilot about 52 CPU-min in total).

| part | status | tier |
|---|---|---|
| comparator Phi* = log(2(theta_mcc(16)-1)) = -57.9032009518757850735615441 | certified | [B] |
| analytic exclusion g11 < 1.1640625 | certified | [B] given DOMAIN.md [L] |
| mcc reps in the root box: 3 (list completeness) | float enumeration only | [X] (not needed for soundness) |
| grad Phi(p*) = 0 | Theorem A of H2 [C]; Arb cross-check <= 3e-23 | [C]/[B] |
| Hess Phi Loewner-PD on B(p*), half-widths ~1e-5 (3 reps) | certified | [B] |
| => Phi >= Phi* on the three local boxes (strict off p*) | proved | [C]+[B] |
| Phi > Phi* on 99.966 % of the root box (closed + infeasible leaves) | certified | [B] |
| remaining 3.37e-4 of the root box (45264 boxes) | OPEN | - |
| global statement S1(16) | NOT PROVED | - |
| float evidence: 302 open-box centres all >= Phi* (Arb upper values); H2 multistart 24/24 -> mcc | consistent | [B]/[X] |

Controls: NC (target Phi* + 0.02 near a rep) did not complete, and 72 of 201 open centres really lie below the false
claim: PASS. PF(a) (comparator lowered by 0.04) "completed", and the audit flagged the contradiction with the attained
value Phi(p*): PASS. PF(b) (p* shifted by 1e-3): gradient check fails as it should (|grad| >= 0.9): PASS.

## Why it did not close (diagnosis, for the next attempt)
1. The certified convex region around mcc is tiny (~1e-5): the true Hessian moves on the scale c1^3 ~ (16 pi)^3 ~ 1.3e5
   per unit of p, against a soft (Bain) eigenvalue of ~7-15 in p units.  With an isotropic mu bound, boxes in the
   0.1-neighbourhood of mcc must be very small, and the volume where Phi - Phi* < ~1e-3 is large in the soft direction.
2. The open boxes are still 0.01-0.02 wide; 1.35x growth per level projects to millions of boxes (~hours of CPU in
   Python Arb at ~6 ms per box).
Remedies, none tried here: (a) Taylor test in a whitened (Hessian eigen-)basis around mcc, or a box-constrained
quadratic lower bound with the full matrix instead of the isotropic mu; (b) a 3rd-order remainder (Taylor with the
Hessian at the centre, plus a bound on the 3rd derivative over the box) so that boxes near mcc close at width
~ distance; (c) smaller a (e.g. 12: c1 is 25% smaller, but the margin over FCC/BCC is also smaller, 3.4 % versus 16.8 %)
is NOT obviously easier; (d) the Rust/C interval rewrite (~100x).  Duality halving was not used (no proved criterion).

## Rigour notes / doubts
- cert_s1.py was edited during the main run (assert line only: controls skip the g11 exclusion assert via local_root);
  the running main process had already passed that line, and its logic is unchanged.
- The module-level PI of cert2 is 53-bit; c1 now uses arb.pi() at the working precision (rigorous either way; the old
  value only widened the balls).  F1 (Arb Gershgorin) and F2 (clamped weights) are kept verbatim.
- Truncation (relative cut 1e-12) only lowers Phi_trunc, so the global LB stays valid.  The local test uses the true
  function (pool R = 4 plus tail bound <= 1e-185 against S ~ 1e-25).
- Tail-bound lemma: lambda_min(G^-1) >= 1/(Gershgorin upper of G) is elementary [C]; the counts #{|z|_inf = n} <= 26 n^2
  and |m.h| <= 3|z|^2 max|h| are hand-checked [C], not machine checked.
- No independent re-implementation was run for this seed; the audit reuses cert_s1 primitives (forms, lse_point).

## Reproduction (cores 2,3)
  ARB="taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I"
  /mnt/data/xdev-cache/venv-jax-uv/bin/python -I reps.py                      # reps.json
  $ARB local.py c_main.json 16 0 runs/local_k16.json                          # local part + PF(b)
  $ARB cert_s1.py runs/main.json runs/main_out.json                           # resumes from runs/main_ckpt.json
  $ARB cert_s1.py runs/nc.json runs/nc_out.json; $ARB audit.py runs/nc_out.json
  $ARB cert_s1.py runs/pf.json runs/pf_out.json; $ARB audit.py runs/pf_out.json
  $ARB audit.py runs/main_stopped_sample.json                                 # K1 check on 302 open boxes
