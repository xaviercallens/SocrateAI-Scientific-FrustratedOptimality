# A2 LOG (metric: largest t with Phi_3 >= t certified on a FULLY covered domain)

Status of the metric: no global t > 0 certified. Global coverage not reached (see rows). The first four
rows are 'recovered, re-verified': the earlier session left only planner.py / explore_float.py / nm_float.py
(floating point, Tier X, heuristics only) and runs/p0.json; certify.py (Arb) is new in this session.

| id | single change | metric before | metric after | keep/discard | note |
|---|---|---|---|---|---|
| 0 | recovered planner.py (float, naive interval, cube vectors) on t=1e-4 | - | no cover, 1.1e6 open boxes at depth 27 | discard | Tier X; first-order interval bound far too weak; replaced by Arb certifier |
| 1 | certify.py v1: convex tangent plane at box centre + mean-value form, lambda-mix of G and G^-1 terms, S={1.327152} (+dual) | none | local: t=5e-4 on mcc +-0.0234 covered (6271 boxes, 12 s) | keep | positive control passed |
| 2 | negative control t=1e-3 on same box | - | not covered (cap 65k boxes, 98.6% open) | keep (control) | must fail, does |
| 3 | global domain, t=3e-4 (root a>=0.66, b<=2.36, abc<=3.65) | - | 113k boxes, 139 closed, 84% volume open at depth 16 | discard as global | open count doubles per level |
| 4 | H2e: + order a<=b<=c, Minkowski sign conditions, 1D Poisson closing of primal and dual, cut 1e-8 | 84% open | 384k boxes, 13 closed, 72% open | discard | domain pruning gave nothing; box count still doubles per level |
| 5 | local, t=6e-4, mcc +-0.0234 | 5e-4 | covered (35911 boxes, 45 s) | keep | best fully covered t |
| 6 | local, t=6.8e-4, same box | 6e-4 | NOT covered at 515k-box cap, open volume 6.6e-4 of the box | discard | converging; needs more boxes |
| 7 | local, t=6.84e-4 | 6e-4 | not covered, 15.7% open at 199k boxes | discard | stop: above 3 iterations without gain; F_min(S)=6.8454e-4 (Tier X) |
| 8 | local, larger box mcc +-0.0625, t=5e-4 | - | not covered at 171k boxes, 0.8% open | discard | |

Stop reason: global metric did not improve for 3 iterations (rows 3, 4, 7/8). Diagnosis (Tier X data): over the
reduced domain F_S has median 0.05, 1st percentile 0.007, and |grad F|_1 ~ 0.1-0.5, so box-width ~0.1 would suffice
for an exact-minimum certifier; but the bound used loses the cancellation between u.dG and its curvature
(c = N/D has second derivatives ~20), so widths ~0.01 are needed and the box count is ~1e7-1e8. Multi-scale S
did not help (float test: median F_S 0.050 -> 0.062 for 3-8 scales). Untested next steps: a Hessian-minorant
(covariance) quadratic bound, or a Rust/Arb-free scheme with a justified rigorous float interval.

## Session 2026-12-14 (evening): iterations 9-15 (cert2.py, Hessian certifier). Metric unchanged: NO global t > 0.

Cores 2,3 were shared with other sessions (throughput fell ~3x during runs 12-14: 190 -> ~70 boxes/s).

| id | single change | metric before | metric after | keep/discard | note |
|---|---|---|---|---|---|
| 9 | H2e: cert2.py. Second-order Taylor of Phi = lam f_G + (1-lam) f_I with Lagrange remainder; Hessian lower bound = (pi beta)^2 A^T C_lo A + sum u_k G''_k with C_lo the Loewner-lower covariance from lower weights (lemma in the docstring), certified lambda_min by Arb LDL, closed-form box minimum. Weights by mean-value form in p (not interval G). | local t=6e-4 on mcc+-0.0234: 35 911 boxes | 7 181 boxes (31 s); t=6.84e-4 covered (46 371 boxes, 198 s; before: not covered at 199k) | keep | local only; sampled soundness test 60+ boxes, 0 violations (LB <= min of 160 samples, median slack 4e-3) |
| 10 | global t=3e-4 probe with cert2 (grad split) | 72-84% open at 384k boxes | 195 367 boxes, 5.7% of volume open | keep (better, not closed) | open-box growth 1.55x per level; first global cover not reached |
| 11 | controls: tight negative t=6.9e-4 (mcc box); planted fault (logF lowered by 2e-4, t=6.9e-4) | - | negative: NOT covered (62k boxes, 0.16% open); fault: covered in 2 527 boxes, 9.5 s (sound certifier wrongly closes) | keep (controls) | planted fault is detected as sensitivity of the control; it must never be used for a bound |
| 12 | global t=6.8e-4 (grad split), run to level 22 | - | 499 651 boxes, 3.3% open, still x1.5 boxes/level; killed (cost ~1 h per further level) | discard as incomplete | |
| 13 | diagnosis of open boxes (3 125 sampled at level 19, Tier X float F): centre F median 0.028, 50% have max width > 0.39 | - | the 'grad' split rule leaves coordinates unsplit | - | motivates 14 |
| 14 | split rule 'width' (widest coordinate relative to root range) instead of gradient score | 8.9% open at 74k boxes (120k: 7.2%) | 5.6% open at 53k boxes | keep | ~3x fewer boxes at equal open volume; still not closing |
| 15 | H2f (many scales / adaptive S), H2g (Rust / outward-rounded floats) | - | NOT run | - | H2f: earlier float test gave median F_S 0.050 -> 0.062 only, bulk difficulty is the Hessian enclosure, not F_S; H2g: no written rigour argument for float outward rounding, so Arb kept (it would give ~30x at best, but 1e7+ boxes remain) |
| 16 | H2h (symmetry) | - | domain reduction written in DOMAIN.md (M1 Minkowski/Seeber reduction, M2 Minkowski second theorem, Tier L); duality G<->G^-1 gives no usable shrink | discard (no gain) | the old 'abc <= 2 det' not used |

Stop: three consecutive iterations (12, 14->15, 16) without a closed global cover; global t certified: none.
Estimated remainder: width-split run has 5.6% of the root volume open after 53k boxes, boxes growing x1.7 per level while the open volume
falls x0.85 per level, so a closed cover needs >= 1e6-1e7 more boxes (not reached). Uncovered remainder at the last run: 5.6e-2 of the root box volume.
Next steps if resumed: (i) run split='width' with maxboxes 1e7 detached with checkpointing on an idle machine (4 ms/box -> hours),
(ii) per-box adaptive lam over 3 values, (iii) tighter weights (Taylor centred ratios) to cut the Hessian-enclosure radius, which is what limits boxes at width > 0.05.

## Round 3 (2026-12-14, after the independent verification VERIFY_cert2.md)
| # | single change | before | after | keep/discard | note |
|---|---|---|---|---|---|
| 17 | fix verifier findings F1, F2 in cert2.py: Gershgorin fallback computed in Arb (was float); negative lower weights clamped to 0; if the summed lower weight is not certified > 0 the Hessian enclosure is set to [+/- inf] (box cannot close) | 2 non-rigorous paths, fired on global boxes, never on a closed box | no float path left in the bound | keep | the earlier local Tier B statement did not use either path (verifier instrumentation, VERIFY_cert2.md 2.4) |
| 18 | controls re-run with the fixed code | - | planted fault: complete, 2 527 boxes (identical to row 11); tight negative t=6.9e-4: NOT covered (34 503 boxes, 4.4% open at cap) | keep | runs/fix_ctl_* |
| 19 | per-level checkpoint and resume (LL-7) | - | stop at 509 boxes + resume = 2 527 boxes, complete (identical to uninterrupted run) | keep | key 'checkpoint' in the config |
| 20 | global t=3e-4, split width, maxboxes 5e6, detached, checkpointed | - | running | - | runs/h4_global_t3e-4_fixed*; an earlier unpatched run (h3_global_*) was stopped at level 18 and is not used |
| 21 | local certificate t=6.84e-4 (box mcc +-0.0234) re-run with the fixed code (runs/fix_local_6.84e-4.*) | complete, 46 371 boxes, 23 186 closed (unfixed code) | complete, 46 371 boxes, 23 186 closed, 0 failed (fixed code) | keep | identical counts: the local Tier B statement no longer rests on the float fallback |
| 22 | global t=3e-4 (fixed + checkpointed cert2.py, split width, beta 1.327152) | 5.6% open (row 14, t=6.8e-4, 53k boxes) | COMPLETE: 1 950 815 boxes, 546 059 closed, 429 349 infeasible, 0 failed, covered 2^35/2^35, 35 levels, 4 797 s | keep, PENDING independent verification | claims Phi_3 >= 3e-4 globally. Code that ran = cert2.py at commit bc621bc except two comment lines (verifier date) edited after launch. Config sha256 23676ddc..., runs/h4_global_t3e-4_fixed* |
| 23 | two independent verifiers of row 22 (VERIFY_global_math.md, VERIFY_global_code.md) | - | both accept_with_notes: chain, domain, 6 infeasibility tests, coverage and second-order maths confirmed; replay reproduces levels 0-19; 300 closed + 300 infeasible boxes and 5 800 adversarial points, no refutation | keep | notes: G1 fallback 5mu/2 needs mu<=0 (error <1e-23); G2 threshold was double(3e-4) = 3e-4 - 2.6e-20; G3 exact code bytes of row 22 not provable (comment edit 70 s after launch); domain lemmas Tier L |
| 24 | fixes G1 (clip mu at 0 in fallback), G2 (exact rational threshold t_exact = 3/10000), G3 (sha256 of the script printed and stored in the output); clean re-run of the global cover with the committed file (sha256 df5d4de4...) | row 22 | COMPLETE: 1 950 815 boxes, 546 059 closed, 429 349 infeasible, 0 failed, 2^35/2^35, 4 613 s, t = [3e-4 +/- 6.2e-28], code sha256 in output = committed file | keep: GLOBAL CERTIFICATE | fault control unchanged: 2 527 boxes |
