# F13-T1 VERIFY (independent adversarial verifier, 2026-12-15)

Status: FINISHED. **Verdict: accept with notes.** No error found in the lemmas or the code read; no counterexample
found. The tiers stated by the producer are the right ones (see section 4). No producer file is modified; scratch is
/home/xavkal/.claude/jobs/f03577c1/tmp/f13_T1/. Cores 2,3 only (taskset -c 2,3 nice -n 10).

## 0. What was read
PREREG.md (T1), T1/LOG.md (it01-it11), T1/RESULT.md, frustopt_t1/src/certa.rs (all), src/bin/cert_a.rs (all),
cert.rs (forms, pool, qval, q_box, lse_point, quad_lower_qp, lam_lower, ldl_ok, mid_rad, infeasible_pre, grad_at,
run, mu0, theta_bct_m1, phistar, mcc_reps; diff against rust/frustopt/src/cert.rs), F12-H4 RESULT.md and VERIFY.md.
Also read: near/ (diff against F12_tropical/H4: arbcommon.py, common.py, near_bb.py, export_leaves.py identical;
cert_near.py differs only in accepting a dyadic a0 and passing the arb a0 to shell_constants), near/centre_only.py,
audit/audit_t1.py (head), runs/sweep.sh, runs/controls.sh, runs/sweep_log.jsonl.

## 1. Proofs and code, line by line

| item | checked | result |
|---|---|---|
| Lemma R (root box) | Phi_a >= ln 2 - pi a g11 (pair +-e1, other terms > 0); for g11 < g the bound is >= ln 2 - pi a g; a -> ln2 - pi a g - Phi*(a) is concave, so > 0 at alo, ahi gives > 0 on A; comparison uses phistar(.).hi (upper). Root box: g11^3 <= g11 g22 g33 <= (6/pi)^2 (Minkowski II, [L]) gives g11 <= 1.5394 < 1.54296875; g22^2 g <= g11 g22 g33 gives g22 <= sqrt(m2/g) (loop enforces g * g22max^2 >= m2 with m2 = upper of 36/pi^2); 0 <= g12, g13 <= g11/2; |g23| <= g22/2 | correct |
| Lemma A1 | Phi* = log sum of exp of affine functions of a: convex (Hoelder); chord through upper ends is above Phi* on A | correct |
| Lemma A2 | Psi(Y) = log sum 2 e^{-pi m.Y} convex in Y; u = c1 sum e m / sum e (lse_point) = am grad Psi(am X0); Psi(aX) >= lp + (a/am) u.(X - X0) + (a - am) u.X0/am re-derived; Lq from quad_lower_qp is a lower bound of g.D + 1/2 D^T M D for every g, M in the enclosures (M' = mid - s I PSD by the certified lam_lower (interval LDL), convex tangent at the float point d, radius term h^T rad h / 2, s|D|^2 >= s hh since s <= 0), with M enclosing the p-Hessian of u.X(p) over the whole box (jets over pv) and the Taylor/Lagrange form about the exact centre; u is an interval, so every product is an enclosure for the true u; a/am > 0; B is affine in a, so endpoints suffice | correct |
| Lemma A3 | z = ln2 - pi a g11hi, concave minus convex, endpoints, strict > | correct |
| Lemma A4 | a -> log sum 2 e^{-pi a qhi_v} convex, tangent at am with slope -pi sum e qhi / sum e (enclosures at c1m); qhi from the mean-value enclosure q_box (upper end); e^{-pi a q} decreasing in q | correct |
| truncation | every closed test uses a subset of the pool (distinct +- pairs: first non-zero coordinate positive), so dropping terms gives a lower bound; no tail bound is needed on the L side | correct |
| comparator phistar (Rust) | BCT product formula with A = sqrt2, C = 2 (mcc covolume a^2 c/2 = 1), mu0 tail = geometric bound, x >= 1; V(mcc) = 2(theta_mcc - 1) needs isoduality: confirmed in my own Arb code (primal and dual theta sums of my own mcc Gram agree to 3e-57 relative); Rust phistar(.).hi at all 9 endpoints exceeds my independent value by 7.9e-14 .. 1.5e-13 (upper bounds, as required) | correct |
| forms / jets | g33 = (1 + g11 g23^2 + g22 g13^2 - 2 g12 g13 g23)/(g11 g22 - g12^2) from det = 1; dual = adjugate, the six entries re-derived; m = (z1^2, z2^2, z3^2, 2z1z2, 2z1z3, 2z2z3) in the order (11,22,33,12,13,23) | correct |
| infeasible tests | g22 < g11; g12, g13 > g11/2; |g23| > g22/2; g11 g22^2 > 3.65 > 36/pi^2; four sign conditions; g33 < g22; g11 g22 g33 > 3.65 (all strict in the right direction) | correct |
| near-zone test (in_near_zone) | chart C = B0^{-1} U^{-1} with integer inverse checked, det C = 1 so S = log(I + K) is traceless (H4 Lemmas 1, 8 with no rescaling needed); kk = Frobenius upper bound of K; rem = kk^2/(2(1-kk)) bounds ||S - K||_F; T = -S33 = (2S33 - S11 - S22)/3 so the error is <= (sqrt6/3) rem <= rem; D error <= sqrt2 rem <= 2 rem; off-diagonal error <= rem; scales (p, sqrt2/4, sqrt2/2, 2^{-1/4}, 2^{-1/4}) match H4 Lemma 2; t0 = pi a0_near as in the certificate; zone half-widths [0.4, 1, 1, 1, 1] match the near certificate root box (same f64 0.4; d, beta, gamma >= 0 by the H4 symmetries) | correct |
| centre branch of in_near_zone | max|X_k| <= xi bounded by sums of |z_i|: correct; it compares with xi = 0.04 in f64 (= 1/25 + 8e-19) while the Arb centre constant is for xi = 1/25 exactly. Harmless: every point accepted by this branch has |tau| <= 0.04.. <= 0.4 and |d|, |alpha|, |beta|, |gamma| <= 0.04.. <= 1, so it lies in the zone box, which is certified leaf by leaf. The branch is redundant | nit (no effect) |
| near certificate at a0 = 10.79296875 | H4 Lemmas 4-6 hold for every t0 > 5 (Lemma 5 also needs t e^{-tg} decreasing for t > 4.83; t0 = 33.9); nothing in H4 Lemmas 3-6 uses a0 = 24; shell_constants with an arb a0 (exact dyadic) | correct |
| coverage (run) | a box is closed, infeasible, near, or split; a box below minwidth counts as failed; complete = no cap, 0 failed, exact dyadic volume bookkeeping | correct |
| sweep log | the 8 complete lines: shift 0, local_min_mu NaN (nolocal), contiguous [2763/256, 24] checked with exact fractions by me; the 19 incomplete lines are ignored | correct |
| duality a <= 1/a0 | V_{1/a}(L) = a^{3/2}(V_a(L) + 2) - 2 for covolume one (Poisson), increasing in V_a | correct |

## 2. Re-runs and own audits (cores 2,3)

| what | result |
|---|---|
| crate copied to scratch, built afresh; cargo test --lib (24 tests incl. jets_match_finite_differences, qp_bound_is_below_sampled_quadratic, phistar_matches_arb) | 24/24 pass |
| re-run of the hardest interval [10.79296875, 11.79296875] (own copy; only change: reservoir seed and a dump of up to 5000 closed boxes whose certified margin is in (0, 0.01)) | complete, identical counts: 944 877 boxes, 269 051 closed, 194 274 infeasible, 9 114 near, 0 failed, 0 open, 2^55/2^55; 153 s |
| own mcc / Phi* (varb.py: own Gram of mcc, both theta sums, tail via an Arb-certified lambda_min lower bound) | mcc isodual (primal and dual sums agree to 3e-57 relative); Rust phistar(.).hi is above my enclosure at all 9 interval endpoints (by 7.9e-14 .. 1.5e-13) |
| own Arb point audit of the 5000 closed boxes with the SMALLEST certifier margins (1.2e-7 .. 1e-2), 8 points each: centre at alo and at ahi, 4 random corners at an end of A, 2 random interior points at random a | 40 000 points, 0 not confirmed; smallest true margin Phi_a(L) - Phi*(a) = 2.50e-2 (the certifier's bounds are tight there, the function is not) |
| own Arb point audit of 3000 reservoir-sampled closed boxes (my seed, not the producer's sample) of the same run, same 8-point scheme | 24 000 points, 0 not confirmed; smallest margin 1.288e-3 (next to FCC/BCC at a = alo, as expected) |
| near certificate (cert_near.py near_a10p79.txt, python -B) | PASSED again: 4984 leaves, 0 failures, exact coverage, centre margin 0.005669276078 |
| own near-zone check (vnear.py: L = exp(S/2) mcc from my own Arb Taylor exp, z uniform / on the zone boundary / centre-weighted, a = a0 or random in [a0, 24]) | 630 points, 0 not confirmed; smallest margin 2.4e-7 at |z| ~ 5e-4 (next to mcc, where the margin is O(|S|^2)) |
| negative-control point, own Arb with tail bounds on both lattices (BCC built from its own basis) | log V(BCC) - log V(mcc) = -1.2159452e-3 (a = 10.6953125), -2.5170876e-4 (10.734375), -6.4e-17 (a = 10.74452094275914, i.e. a_c), +1.3614e-4 (10.75), +1.2090726e-3 (10.79296875): the producer's values, now with all tails bounded ([B]) |
| sharper planted fault (mine): claim Phi >= Phi* + 2e-3 on [10.79296875, 10.80078125], false at BCC by 7.9e-4 | not closed (cap 6e5: 61 102 open boxes, stored ones 0.017-0.038 from the BCC form). The same run with shift 0 also did not close under the same cap (36 702 open boxes; the full [10.79296875, 11.79296875] run needs 9.4e5 boxes), so this only confirms that a false claim does not close; it is not a sharpness test |
| own counterexample search (float, vsearch.py): Nelder-Mead on log V_a(L)/V_a(mcc) from random lattices with basis reduction, a = 10.79296875, 10.8, 13, 20; Bain path c/a in [0.6, 1.6] | 14 starts: every end is mcc (|ratio| < 1e-14) or a local minimum at FCC/BCC with ratio +6.9e-4..1.4e-3 at a = 10.8; Bain path minimum is mcc; FCC ratio +1.2091e-3 at 10.79296875, +6.75e-2 at 13, +0.366 at 20. No counterexample |

Scripts: scratch varb.py (own Arb V_a and Phi*), vaudit.py, vnear.py, vsearch.py, t_mcc.py, t_ps.py, t_neg.py; outputs
lo_run.*, lo_lowmargin.json, aud_lowm.txt, aud_rand.txt, pl_*.json/txt. Own CPU on cores 2,3: about 33 min.
An attempted independent whole-box Arb certificate (plain ball arithmetic over box x A) was abandoned: without a
mean-value form the enclosures are far too wide (margin bound -97 on a box whose true margin is +0.09), so the
[B*] status of the closed boxes stands; my checks of them are pointwise.

## 3. Notes (none changes the verdict)

1. [gap, disclosed] The eight a-interval runs are [B*]: float64 outward-rounded intervals (frustopt interval.rs), one
   author. Arb has seen samples only. I audited only the hardest interval [10.79296875, 11.79296875] (re-run, identical
   counts) with 64 000 points in 8 000 closed boxes, including the 5 000 boxes where the certifier's bound is tightest;
   I did not re-run the other seven intervals (their sweep-log lines were checked: shift 0, nolocal, complete, 0 failed,
   0 open, contiguous).
2. [gap, disclosed] Step 0 unit and property tests cover the far-zone interval type of F12-H4 (far.rs), not the
   frustopt interval.rs used by cert_a. The cargo tests (24/24) include finite-difference checks of the jets and a QP
   check, which are not soundness tests of the rounding. I did not re-run step 0 (it01, it02, it02b).
3. [minor] in_near_zone's centre branch compares with xi = 0.04 in f64 (1/25 + 8e-19) while the centre constant is
   certified for xi = 1/25; harmless, the branch is contained in the zone box (section 1).
4. [minor] The producer's planted fault in the certifier (shift 1) is far from any true value; my sharper one (shift
   2e-3 near BCC) did not close either, but the matching shift-0 run did not close under the same cap, so neither is
   a sharpness test (section 2).
5. [minor] RESULT section 4 calls the negative-control sign check "[B] up to the omitted tail"; my own Arb evaluation
   bounds all tails and gives the same numbers, so that check is now [B].
6. [minor] The 460 s of the hardest interval (RESULT section 3) became 153 s in my run with the same counts: wall
   time under load, not a discrepancy.
7. [scope, disclosed] Nothing for (a_c, 10.79296875), non-lattice configurations, u != 1, other dimensions. The
   combination with F12-H4 (a >= 24) inherits H4's [B*] far zone and its notes. Minkowski reduction and Minkowski's
   second theorem are [L].
8. Novelty: not assessed; the producer makes no novelty claim.

## 4. Headline as verified

For every a in [10.79296875, 24] (which contains [a_c + 0.05, 24]) and every covolume-one lattice L of R^3,
V_a(L) >= V_a(mcc), with equality only if L is isometric to mcc; with F12-H4 this extends to every a >= 10.79296875
and, by duality, every a <= 1/10.79296875. Lemmas R and A1-A4 are correct (re-derived by hand); the near zone is
certified in Arb at a0 = 10.79296875 (re-run) and holds for all a >= a0 by H4 Lemmas 4-6; the eight a-interval
certificates are [B*] (float64 intervals), the hardest one re-run with identical counts and audited in Arb at
64 000 points with no failure. Metric: 13.2054790572 = all of [a_c + 0.05, 24]. Kill criterion not triggered.
Open: the window (a_c, 10.79296875).
