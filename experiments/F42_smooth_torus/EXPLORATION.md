# F42 exploration (2026-12-20): breaking the F34 wall with smooth truncation and a second-order bound — f64 only, no claim

Producer: Claude (Opus 5.5). **Status: exploration, tier X (f64, not interval), nothing certified, nothing preregistered yet.** These runs were made *before* any preregistration and are disclosed as such (LL-20): the F42 preregistration, if written, must fix strips, M, N, cap and controls without reusing the σ = 2.315 point chosen here as a free parameter.

## The wall (F34)
With the main sum over n ≤ M and an absolute bound on M < n ≤ N plus the Z³ tail, the truncation slack for CsCl and zinc blende equals the minimum of |Z_M| on the Bohr torus (F34 run 2: cscl 0.119–0.135 against 0.121–0.133). Confirmed here: cscl, M = 50, N = 3000, σ = 2.315, first and second order alike: minimum seen 0.0921 against slack 0.0928.

## Two changes in `rust/frustopt/src/bin/torus.rs` (old mode unchanged)
1. **`smooth`**: the main sum runs over all M-smooth n ≤ N (every prime factor ≤ M), which still lie on the same torus of dimension π(M); the slack keeps only the non-smooth n ≤ N and the Z³ tail beyond N. All n ≤ M are M-smooth, so without the flag nothing changes.
2. **`o2`**: second-order bound. With u = conj Z(c)/|Z(c)|, |Z(c+d)| ≥ Re(u Z(c+d)) ≥ |Z(c)| − Σ_j |g_j| h_j − ½ Σ_i |w_i| (K_i·h)², g_j = Re(u ∂Z/∂θ_j)(c); valid for any unit u; the maximum with the first-order bound is used. Near a minimum of |Z| the gradient term vanishes and the loss is quadratic in the box size.
3. Output gains `certified_volume` (Σ 2^−depth over closed leaves), and the certificate JSON records `smooth` and `o2`.

Checks run:
- Regression, old mode: `torus nacl 40 4000 2.30 2.30 0.1 3000000 0.20` gives nodes = 7143, slack = 0.6147, CERT_NO_ZERO(f64), identical to before the change.
- `torus selftest-o2` (in the binary): 400 random boxes in dimension 15 (cscl, M = 50, N = 3000, 473 smooth terms), 300 sampled points each: neither bound ever exceeds the sampled minimum (closest gap 4.4e-6 for o2, 2.0e-4 for first order); o2 is tighter on all 400 boxes.
- Mutation: with the quadratic remainder removed, the self-test fails at the first box (bound 0.893 above sampled minimum 0.846).

## Margins (cscl, σ = 2.315, N = 20000 for the slack)
Minimum of |Z_S| estimated by Adam descent from random starts (`E0/minsearch2.py`, N = 3000, 200–300 starts; an *upper* bound on the true minimum, f64; the coefficient routine in `E0/minsearch.py` is a separate re-implementation matched to the Rust one only by the term count 473):

| M | dim | slack (smooth) | min \|Z_S\| (descent) | margin |
|---|---|---|---|---|
| 13 | 6 | 0.0830 | 0.107 | ≈ 0.024 |
| 19 | 8 | 0.0434 | 0.081 | ≈ 0.037 |
| 23 | 9 | 0.0413 | 0.080 | ≈ 0.039 |
| 29 | 10 | 0.0391 | 0.078 | ≈ 0.039 |
| 37 | 12 | 0.0366 | 0.077 | ≈ 0.040 |
| 50 | 15 | 0.0296 | 0.073 | ≈ 0.043 |

Old mode at M = 50 had a margin ≤ 0. In smooth mode it is positive for every M tried.

## Branch and bound (cscl, σ = 2.315, N = 20000, smooth + o2, pad 0)
| M | dim | nodes | certified volume | verdict (f64) | time |
|---|---|---|---|---|---|
| 13 | 6 | 375 247 | 1.000000 | **CERT_NO_ZERO(f64)** | 90 s |
| 19 | 8 | 2 000 000 (cap) | 0.330 | undecided | 13 min |
| 50 | 15 | 1 000 000 (cap, N = 3000) | 0.00025 | undecided | 4.5 min |

Reading: at small dimension the search now closes at a point between the observed rebel zero (Re ≈ 2.01) and the dominance bound (2.363). This is **not** a result: f64, one σ point, no σ-strip widening bound, no pad, and no interval re-check.

## What a preregistered F42 would need
- An Arb checker that knows `smooth` and `o2` (the F33/F34 checker re-verifies first-order leaves over n ≤ M only); the cost per leaf grows to all smooth n ≤ N (about 1700 terms at M = 50, fewer at M = 13).
- Strips fixed in advance (F34 used cscl [2.31, 2.36], zns [2.15, 2.21]), the strip-widening term, the planted-zero and dropped-leaf controls of F33, zinc blende as well as CsCl.
- Run after F40 finishes (one heavy job at a time).
