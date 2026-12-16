# F15-H VERIFY (independent adversarial verifier, 2026-12-16)

Status: FINISHED. **Verdict: accept with notes.** No error found in the lemmas, the code or the numbers. No leaf
failed any of my checks. The tiers the producer states are right, with the notes in section 4.
No producer file was edited. My scripts are in verify/. My outputs are in scratch/verifier/ (git-ignored); copies of the small text outputs are in verify/out/.
Compute: cores 2,3, `taskset -c 2,3 nice -n 10`, `ulimit -v 4000000`, single-threaded processes.

## 0. What I read

PREREG.md section H; STRUCTURING_HYPOTHESIS.md was not needed for this track. H/RESULT.md, H/LOG.md (it01-it10).
Code: arbleaf.py (all), check_leaves.py, retry_failed.py, tiling.py, check_runlevel.py, summarize.py,
far/audit_far_all.py, far/check_far_root.py, far/arbcommon.py, the run scripts runs/it0*.sh. Also: F13-T1 RESULT.md and
VERIFY.md, and F12-H4 RESULT.md (lemmas 1-8, domain, root box).
Copies checked with diff: far/far.rs is identical to F12_tropical/H4/rust/far.rs. far/arbcommon.py is identical to
F12-H4's copy. far/audit_far.py and far/audit_far_infsup.py are identical to F13-T1 step0. check() in
audit_far_all.py is identical to check() in audit_far.py.

## 1. Proofs and code, line by line (hand review)

| item | result |
|---|---|
| forms(): g33 from det G = 1; G^{-1} = adj G (six entries re-derived); m_v = (z1^2, z2^2, z3^2, 2z1z2, 2z1z3, 2z2z3) in the order (11, 22, 33, 12, 13, 23) | correct |
| jets: the product rule for the Hessian, h[k] = d^2/dp_i dp_j (diagonal 2 f_i g_i), inverse rule | correct |
| pool(3): one vector per +- pair (first non-zero coordinate > 0), factor 2. Any subset gives a lower bound because all terms are > 0 | correct |
| Phi*(a): direct sum, \|z\|_inf <= 5, tail (S_R + t)^3 - S_R^3 with G0 - 0.3 I positive definite (checked) and a geometric tail t. V(mcc) = 2(theta - 1) uses isoduality. My mpmath code sums primal and dual separately and agrees (section 2) | correct |
| chord: Phi* is convex (log-sum-exp of affine functions of a). The chord through the UPPER ends at alo and ahi lies above Phi* on A | correct |
| T3: Phi_a >= ln 2 - pi a g11 >= ln 2 - pi a g11hi. Affine in a, so the two ends suffice | correct |
| T2: Psi convex in Y; tangent at Y0 = am X(p0): Psi(aX) >= Psi(Y0) + (a - am) u.X0 + a u.(X - X0), and a > 0. u.(X - X0) = gF.D + D^T H(xi) D / 2 with H enclosed over the (convex) box. The bound is affine in a | correct |
| quad_lower bound (i): -sum \|g_j\| h_j + sum_i min(H_ii, 0) h_i^2/2 - sum_{i<j} \|H_ij\| h_i h_j | correct |
| quad_lower bound (ii): min over all D of g.D + D^T(M + lam I)D/2 is -g^T (M + lam I)^{-1} g / 2. Then -lam\|D\|^2/2, and the E term with factor 2 off the diagonal | correct, but almost never used (note 1) |
| T4: q_v <= q_v(p0) + sum_j \|dq_v/dp_j(box)\| h_j; a -> log sum 2 e^{-pi a qhi_v} is convex, so it lies above its tangent at am; slope -pi sum e qhi / sum e | correct |
| refinement: the A split at the exact dyadic midpoint, each half gets its own chord; box bisection at exact midpoints | correct |
| infeasible_exact: g22 < g11; g12 or g13 > g11/2; \|g23\| > g22/2; g11 g22^2 > 3.65; the four 3-term conditions; g33 < g22; g11 g22 g33 > 3.65 > 36/pi^2. All are strict over the box, in exact fmpq inf-sup arithmetic | correct |
| near_ok: C = B0^{-1} U^{-1} (U unimodular, inverse checked); det C = 1, so S is the traceless log(I + K). The T error is -E33, so it is <= rem. The D error is <= sqrt2 rem <= 2 rem. Scales (p, sqrt2/4, sqrt2/2, 2^{-1/4}, 2^{-1/4}) match H4 Lemma 2. Zone 0.4 / 1, centre xi = 1/25, t0 = pi 10.79296875 | correct |
| tiling.py: a node passes only if every leaf lies in one closed half, both halves are non-empty, and a one-leaf node equals its leaf. Duplicates and gaps fail. The midpoints are asserted exact | correct |
| check_runlevel.py: R1 (lemma R at both ends, Arb), R2 (root box), R3 (exact contiguity), R4 (counts equal the T1 sweep log), R5 | correct. R5 is no longer needed |
| far check() (code 2): the gradient of w^T adj(G) w in (g22, g33, g12, g13, g23) re-derived term by term; the D lower bound (mean value) re-derived; the dual Gram of the covolume-one lattice is adj/D^{2/3}; Lemma 7 with 8 distinct pairs; eps0 = rigorous shell_constants(24) | correct |
| far check() (codes 1 and 3): the reduction conditions with g11 = 1 and g22 g33 <= (6/pi)^2 D; K = N0 C G C^T - I, using centre and radius | correct |
| far root (check_far_root.py): eps(24) <= 8.27e-8; gamma0 and Dmax; 1.5 >= sqrt(cm Dmax); 2.234375 >= cm Dmax | correct (re-run: same output) |

## 2. Re-runs and my own independent checks

| what (script) | result |
|---|---|
| Bookkeeping of the result files (verify/v_jsonl.py), against the leaf dumps | For all 8 runs, the chunks cover 0..n exactly once. Kind counts per chunk equal the dump. Every failed_idx (190715; 23215, 23226, 23227, 31017) has a retry line with ok = true and the right kind. Totals: closed 723 528 / 723 528, infeasible 539 043 / 539 043, near 46 708 / 46 708. Far: chunks cover 2 402 956 leaves exactly once. 170 leaves were not confirmed by the ball audit, all code 2. 170 lines in far_bad.txt. The inf-sup audit gives 0 not confirmed |
| My own tiling check (verify/v_tile.py: new code, axes searched in reverse order, exact volume sum, no duplicates, every leaf inside the root). Roots taken from the F13-T1 sweep log, not from the re-run lines | All 8 T1 dumps and the far dump: exact partition of the root box, and volume sum = root volume. The number of tree nodes equals the Rust "evaluated" count in every run (944 877, 445 747, 282 055, 203 289, 207 423, 200 977, 190 971, 143 211; far 4 805 911) |
| Reproduction of the producer's checker (check_leaves.py on chunk 190000 of [10.79, 11.79], and chunk 40000 of [23.25, 24]) | Identical JSON lines (apart from the seconds field), including failed_idx = [190715] |
| check_runlevel.py re-run | Output identical to runs/it06_runlevel.txt (ALL RUN-LEVEL CHECKS: True) |
| End-to-end soundness of the closing bounds (verify/v_bounds.py). 150 random closed leaves per run, plus the 5 hard leaves, run through the producer's closed_rec with cap 20. Every closing affine bound B(a) was recorded with its node. Phi_a(p) and Phi*(a) were evaluated in mpmath (40 digits; G^{-1} by matrix inversion; primal and dual sums; no isoduality assumed). Up to 6 closures per leaf, 3 points each (a corner at alo, and random points at ahi and inside A) | 1 317 closures, 3 951 points. Bound above the true Phi: 0. Phi* above the chord: 0. Claim false: 0. Producer's Phi* enclosure missing the mpmath value: 0. Smallest bound slack 1.1e-3; smallest true margin Phi - Phi* 1.8e-3. All 5 hard leaves closed again at cap 20 |
| Component test of quad_lower (verify/v_quad.py), on the real (g, H, h) met in closed leaves: q(D) at all 32 vertices and 200 random D, with g and H drawn inside their balls | 40 832 evaluations, 0 below the bound, smallest slack 1.5e-7 |
| Near-zone leaves, sampled (verify/v_near_infeas.py: no producer code; S = logm(C G C^T) in mpmath; all 192 charts built from the 8 minimal vectors; X_k from y^T S y) | 2 400 near leaves (300 per run), 4 800 points (corners + interior): 0 outside the zone. Controls: the 6 mcc chart forms are in the zone; mcc + 0.05 in g12 is not. As a check that the tests discriminate, I took 100 random interior points of closed leaves: 93 are not reduced and 12 lie in the zone. So the zone and reduction tests are not trivially true. Closed leaves are certified on the whole box anyway |
| Infeasible leaves, sampled (same script; exact Fractions; constant 3.6476 > 36/pi^2) | 12 000 leaves (1 500 per run), 36 000 points (corners + dyadic interior points): every point breaks a reduction condition |
| Far zone at a0 = 24, sampled (verify/v_far.py: no producer code) | 500 leaves per code, 1 000 points per code. Code 1: every point breaks a reduction condition. Code 2: Lemma 7 holds at every point with the 8 smallest TRUE norms and eps <= 8.27e-8. Code 3: every point is in the zone \|tau\| <= 3, others <= 4. 0 failures. Controls: mcc passes code 3 and fails code 2 (as it must); mcc + 0.2 in g33 fails code 3 |
| H1 (interval.rs) re-run with 2 new seeds (5 000 rounds each) | seed 21: 94 880 evaluations, 0 violations. Planted run, seed 22: 12 violations flagged (12/12). Seed totals in runs/it01_*: 1 897 904 + 1 897 950 + 1 897 873 = 5 693 727, as reported |

Planted faults, to test my own checks:
- P1, arbleaf T2 with Qlo := 0 (the variation over the box ignored): v_bounds caught it. 20 of 63 points had a bound above the true Phi (worst by 0.35).
- P2, Phi* lowered by 1e-6: v_bounds caught it at 12 of 12 points (chord check and Phi* enclosure check).
- P3, quad_lower bound (ii) made optimistic (x 0.5, then x 0.05): no effect at all. This is how I found note 1: bound (ii) is never active.
- P4, quad_lower bound (i) with the off-diagonal term divided by 4: v_quad caught it (29 violations in 11 136 evaluations, worst -0.017). v_bounds did NOT catch it (0 of 48 points). End-to-end sampling has little power against subtle faults. So the soundness of the code rests on the hand review in section 1 plus the component tests, not on sampling.

## 3. Numbers checked against RESULT.md

All counts in the RESULT table and in runs/summary.txt match my own recount from the dumps: per-run closed,
infeasible and near counts, the "directly" and "after refinement" counts, and the 5 cap-20 leaves. 94.3% closed
directly: 682 508 / 723 528 = 0.9433. Smallest closing margin 6.585e-9 (in [10.79, 11.79]). Far: 412 683 + 1 854 765 +
135 508 = 2 402 956, 170 by inf-sup. The far root numbers match the re-run.

## 4. Notes (none changes the verdict)

1. [accuracy, minor] Bound (ii) of quad_lower (the shifted positive-definite matrix) is essentially never used. The
   Hessian of u.X(p) is negative definite on these boxes (eigenvalues -0.07 .. -22 in my probes). M + lam I with
   lam <= max\|M_ii\| was positive definite in 1 of 3 430 tries. So in practice the T2 bound uses the plain interval
   bound (i). RESULT section 2.3 ("the larger of (i) and (ii)") is literally true but misleading. Soundness is
   unaffected: (i) is elementary and correct.
2. [method] The independence of H2 is in the arithmetic and the code, not in the method. arbleaf.py uses the same
   bound structure (lemmas A1-A4) as the T1 Rust certifier, and the leaves come from the Rust branch and bound. That
   is fine for the claim: exact tiling + every leaf certified in Arb = the root box certified, whatever produced the
   leaves. This is disclosed in RESULT section 4.
3. [tier] The lemma statements behind T2/T3/T4, the chord and quad_lower are [C]. The producer flagged them as
   "[C] by me only". I re-derived them by hand (section 1), so they now have an independent check. They are still
   not formalised. Arb / python-flint 0.9.0 is trusted as a library.
4. [scope] The far-zone audit code (check(), audit_far_infsup.py) was written by the F13-T1 producer and copied
   verbatim (diff confirmed). I reviewed check() line by line and added an independent mpmath point sample (0
   failures). So the far zone at a0 = 24 is [B] on the same terms as the T1 runs.
5. [scope, disclosed] Not touched: the window (a_c, 10.79296875); F11-C; H4 at a0 = 20 (not needed for a >= 24: one
   a0 is enough by H4 Lemma 4). The near certificates (T1 at a0 = 10.79296875, H4 at a0 = 24) were [B] already and were
   not re-run here. The T1 verifier re-ran the T1 one.
6. [tier] H1 is a randomised test of interval.rs ([X] evidence). Nothing in the T1 or H4 statement depends on
   interval.rs or far.rs any more. R5 (the Rust phistar is an upper bound) is no longer needed.
7. [operational] The 22:02 kill and the restarts did not corrupt the results. Chunk coverage is exact (no gap, no
   duplicate), and 2 chunks re-run bit-identically.
8. [nit] The end-to-end test's smallest bound slack (1.1e-3) shows that random points rarely probe the tight cases. The
   component test (slack 1.5e-7) and the hand review carry the soundness argument (see P4).
9. Novelty: not assessed. The producer makes no novelty claim.

## 5. Headline as verified

The float64-interval [B*] parts of the a >= 10.79296875 proof are now [B]: Arb balls plus exact rationals, with Arb
trusted as a library. This covers the eight F13-T1 a-interval certificates and the F12-H4 far zone at a0 = 24. For
each run, the dumped leaves tile the root box exactly; I checked this with my own exact code as well. Every leaf is
re-certified: 723 528 / 723 528 closed leaves (100% in each of the eight runs), 539 043 infeasible, 46 708 near zone;
in the far zone, all 2 402 956 leaves. The run-level facts (lemma R, root boxes, contiguity over [2763/256, 24], far
root numbers) hold in Arb. The lemmas used by the checker are correct (hand review by the verifier). So the statement
"mcc is the unique lattice ground state of f_a for every a >= 10.79296875" rests on [C] lemmas, [B] computations and
[L] citations (Minkowski reduction, Minkowski II, Poisson). Nothing is in Lean. The window (a_c, 10.79296875) is
still open. Kill criterion not triggered.

## 6. Verifier log (one row per iteration)

| id | step | result |
|---|---|---|
| v1 | read RESULT, LOG, PREREG H, T1 RESULT/VERIFY, H4 lemmas; hand review of arbleaf/check_leaves/tiling/check_runlevel | no error (section 1) |
| v2 | v_jsonl.py: bookkeeping of all result files against the dumps | consistent (section 2) |
| v3 | merge-based tiling check (first attempt) | discarded: greedy bottom-up merging gets stuck (it does not always reach the tree), a false negative of my method, not of the data; the exact volume sum held |
| v4 | v_tile.py (top-down, reversed axis order, exact volume) on 8 T1 dumps + far dump | all exact partitions; node counts = Rust evaluated counts |
| v5 | v_bounds.py (mpmath end-to-end), planted P1, P2 | 0 violations in 3 951 points; P1, P2 caught |
| v6 | v_quad.py, planted P3, P4; probe of bound (ii) | 0 violations in 40 832; P4 caught; P3 inert, so bound (ii) is never active (note 1) |
| v7 | v_near_infeas.py | 0 failures (4 800 near points, 36 000 infeasible points); controls OK |
| v8 | v_far.py | 0 failures (3 000 points); controls OK |
| v9 | reproduction of 2 producer chunks; check_runlevel.py, check_far_root.py; H1 2 new seeds | identical; same outputs; 0 violations, planted 12/12 |

## 7. Reproduction (from this directory; cores 2,3; ARB=/mnt/data/xdev-cache/venv-arb/bin/python)

    $ARB -I verify/v_jsonl.py
    bash verify/run_tiles.sh            # scratch/verifier/tiles.txt (8 T1 runs + far); [23.25, 24] run separately:
    $ARB -I verify/v_tile.py scratch/leaves_23.25_24.bin t1 1.17578125,1.17578125,0.0,0.0,-0.8828125 1.54296875,1.765625,0.7734375,0.7734375,0.8828125
    $ARB -I verify/v_bounds.py . 150 2015                     # scratch/verifier/bounds.txt
    $ARB -I verify/v_quad.py . 40 3                           # scratch/verifier/quad.txt
    $ARB -I verify/v_near_infeas.py 300 1500 99               # scratch/verifier/near_inf.txt
    $ARB -I verify/v_far.py 500 31                            # scratch/verifier/far.txt
    # planted faults: copies of arbleaf.py in scratch/verifier/planted{,2,3,4}/ (one line marked PLANTED each), e.g.
    $ARB -I verify/v_bounds.py scratch/verifier/planted 20 7 10.79296875_11.79296875
    $ARB -I verify/v_quad.py scratch/verifier/planted4 15 3
    # reproduction of producer chunks
    $ARB -I check_leaves.py scratch/leaves_10.79296875_11.79296875.bin 10.79296875 11.79296875 scratch/verifier/repro_190000.jsonl 190000 192000 maxdepth=10
