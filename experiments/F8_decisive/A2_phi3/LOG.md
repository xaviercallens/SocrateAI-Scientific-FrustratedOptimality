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
