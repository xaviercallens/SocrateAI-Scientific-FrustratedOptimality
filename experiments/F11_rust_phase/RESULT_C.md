# F11 Stage C -- RESULT (2026-12-15)

**Verification (added 2026-12-15): independently verified, accept_with_notes, see VERIFY_C.md** (re-runs identical,
binary sha256 reproduced, Arb audit of ~60 000 points in closed and local boxes: 0 violations). Notes: ratio-test
factor rounded (~2e-16, no effect); grad = 0 at mcc rests on the hand proof F9-H2 Theorem A [C]; domain lemmas and
Poisson summation cited [L]; the point-sampling audit has low power when the claim is true. Novelty: see
experiments/LIT_REVIEW_2026-12 (mcc phase not found in the literature; not a proof of novelty).


## Status in one paragraph
The registered main run covers the whole reduced root box: metric C = 0 uncovered volume (target 0; F10-S1 baseline
3.372e-4). This proves the following statement, assuming the cited lemmas [L] and Theorem A of F9-H2 [C].
For every lattice L in R^3 of covolume one, E_16(L) >= E_16(mcc), with equality only when L is the m.c.c. lattice
up to rotation. Kill C was not triggered, and every control C passed, including the Rust reproduction of the F8 global
certificate Phi_3 > 3e-4. **The result is not yet independently verified.** PREREG requires an independent verifier
(producer != verifier) to re-run the controls and audit closed boxes with Arb before any claim enters the paper. That
verification has NOT been done; this file is the producer's report. The literature review decides whether the result
is new (PREREG "Not claimed in advance").

## Statement (exact scope)
f_16(r^2) = e^{-16 pi r^2} + 16^{-3/2} e^{-pi r^2/16}, E_16(L) = sum_{x in L, x != 0} f_16(|x|^2), covol L = 1.
Poisson summation [L] gives E_16 = T_16 - 1 - 16^{-3/2} with T_16(L) = theta_L(16) + theta_{L*}(16). The certified
inequality is therefore
  Phi(L) := log(T_16(L) - 2) = log sum_{z != 0} [e^{-16 pi z.Gz} + e^{-16 pi z.G^{-1}z}]
         >= Phi* := log(2 (theta_mcc(16) - 1)) = -57.90320095187578507356... ,
for every positive definite G with det G = 1. G is a Gram matrix of L and G^{-1} is a Gram matrix of L*.
- Only at a = 16. Nothing is claimed for any other a.
- Only lattices. Periodic configurations with more than one point per cell are not covered (universal optimality
  questions are out of scope).
- Equality case. Phi > Phi* on every closed box (strict lower bound). On each local box, Hess Phi is positive definite
  and grad Phi(p*) = 0, so Phi > Phi* off p*. The three p* are Gram charts of mcc (identified exactly as U^T G_mcc U).

## What rests on what
| ingredient | status | tier |
|---|---|---|
| Domain: Minkowski reduction in dim 3 (diag = successive minima, inequalities of DOMAIN.md), Minkowski's second theorem (abc <= (6/pi)^2 < 3.65, g11 <= 1.5394) | cited (F8 DOMAIN.md M1, M2) | [L] |
| Poisson summation theta_L(1/a) = a^{3/2} theta_{L*}(a); G^{-1} is the Gram matrix of the dual basis | cited | [L] |
| Analytic exclusion g11 < 1.1640625 (vector e1 alone: Phi >= log 2 - 16 pi g11 > Phi*) | interval check printed by the run | [B] |
| Root box g11 in [1.1640625, 1.54296875], g22 <= 1.78125, g12, g13 in [0, 0.7734375], abs(g23) <= 0.890625 contains every reduced form with g11 >= 1.1640625 | elementary from M1, M2 (re-checked by the F10 verifier) | [C] given [L] |
| Comparator Phi* (BCT theta formula, enclosed tails) = [-57.903200951875881, -57.903200951875704], contains the Arb value | interval | [B] |
| Box tests: infeasibility (exact or interval comparisons), zeroth order (e1; mean-value enclosure of every q), **tangent test** (new, below), second order (Loewner lower Hessian via the covariance lemma, isotropic bound of cert2 + **full-matrix box-QP bound**, new) | interval arithmetic of interval.rs, lemmas stated in cert.rs | [B] + [C] |
| grad Phi(p*) = 0 at the mcc representatives | Theorem A of F9-H2 (isoduality + symmetry); interval gradient at p* enclosed in abs(.) < 1e-9 (unit test) | [C] |
| Hess Phi (TRUE function: pool abs(z_i) <= 4 + tail bound for abs(z)_inf >= 5, enclosed over the whole box, C3) Loewner-PD on the three local boxes (half-widths 5.8e-6 .. 2.7e-5) | interval, mu >= 6.52 (whole boxes), >= 11.09 (on the 96 sub-boxes used by the run) | [B] |
| Exact volume bookkeeping: leaf of level d = 2^-d of the root, covered = 2^80 / 2^80 (u128 integers) | exact integers | [C] |

Everything above that is marked [B] comes from interval arithmetic. The only float (Tier X) choices are which vectors
enter the truncated sum, the split coordinate, the candidate lambda in lam_lower (certified afterwards by an interval LDL^T),
and the point D* of the box-QP bound. Any choice is valid for these: the bound holds for every vector subset, every
D* and every candidate. The following are NOT certified: the float multistart evidence of Stage E, the audit evaluator
(numpy), and the completeness of the list of mcc representatives (not needed for soundness: a missing representative
would have blocked closure).

## Interval layer (C1)
- interval.rs: every +, -, *, /, sqrt is rounded to nearest and then widened by one ulp (next_down / next_up) [C].
  exp and ln are built from series with explicit remainders:
  - exp: Cody-Waite reduction, degree-16 Taylor polynomial evaluated by float Horner with Higham's error bound
    (`exp_fast`, the version Iv::exp uses), plus an all-interval variant `exp_point` kept as a cross-check;
  - ln: atanh series.
  pi = [PI, next_up(PI)] and ln 2 = LN2_HI + LN2_LO + eps with 0 < eps < 2e-26; both constants are checked in Arb at
  300 bits.
- Property test against Arb: 0 violations. It caught one real bug during development, in the overflow branch of exp
  for x in (709, 709.8] (LOG C1a).

## New ingredients (C2, C3) and why the F10-S1 obstruction disappeared
1. Tangent test: Phi_trunc is convex as a function of X = (G, G^{-1}) in R^12, because it is a log-sum-exp of linear
   functions of X. Hence Phi_trunc(p) >= Phi_trunc(p0) + U(p0).(X(p) - X(p0)), where U(p0) is the point gradient.
   The scalar function U(p0).X(p) has Hessian sum_l U_l(p0) H_l(xi). Only the chart curvature varies over the box, not
   the exponential weights. This alone took the pilot from 2.1e-2 to 1.6e-3 open volume at about 65k boxes (LOG C2a/C2b).
2. Full-matrix box-constrained quadratic bound. Write M = Mmid + E with |E_ij| <= Rad_ij, and M' = Mmid - sI, which is
   PSD (s = min(certified lam_min, 0)). Then for every D in the box:
   g.D + 1/2 D^T M D >= -1/2 D*^T M' D* - sum_j |g_j + (M'D*)_j| h_j + s/2 |h|^2 - 1/2 h^T Rad h.
   This is the tangent plane of the convex part at a float D*. It replaces the isotropic mu of cert2 near mcc, which
   was the obstruction diagnosed by F10-S1. Unit test: 200 random matrices x 2000 points, the bound is never above
   the sampled value.
3. Split rule v2: split the widest relative side when it is more than 8 times the side chosen by the gradient score.
   With the gradient rule alone, a run (LOG C2c-0) left 221k slabs 1.78 wide in g23 whose centres are 3 to 25 above
   Phi*. The gradient is 0 at the symmetric centre g12 = g13 = g23 = 0, so the gradient score never picks that side.
4. Rust interval arithmetic (C1). On the same algorithm it is about 11x faster than Python Arb (Phi3 cross-check:
   418 s, then 298 s with the fast exp, against 4613 s).

## Metric C, controls C, kill C (PREREG, unchanged)
- **Metric C = 0** (complete = true, covered = 2^80/2^80, failed = 0). Volume split of the root box: closed by value
  0.13388, outside the reduced domain 0.86612, local 7.9e-23. Counts: 280743 boxes (85816 closed, 54460 infeasible,
  96 local), 50 s on cores 2,3.
- Kill C NOT triggered. Audit (audit_c.py, an independent numpy evaluator with abs(z_i) <= 6 and its own chart code)
  on 20000 closed boxes, a uniform reservoir sample of all 85816, plus the 3 local boxes: 860129 points
  (10 random + 32 corners + centre per box). Points with Phi < Phi*: 0. Minimum of Phi - Phi*: 5.25e-9, in a local
  box. Points where the certified box lower bound exceeds the sampled Phi: 0 (minimum of Phi - LB: 1.6e-9).
- Cross-check of the interval layer (control C): the Rust port of F8 cert2.py reproduces **Phi_3 > 3e-4** (complete
  cover, 2^35 levels, 1784073 boxes, 0 failed), both with the first binary and with the final binary.
- Tight negative control (claim Phi* + 1e-4, above the true minimum, around mcc representative 3, no local boxes):
  the run does NOT close. 1376 of 2001 sampled open centres really lie below the claim. NC 0.02 (the F10 repetition)
  does not close either.
- Negative control N3 (main root box without local boxes): the run does NOT close. 10 boxes of width 8.5e-7 stay open
  at or next to the mcc points, so closure near mcc rests on the local convexity argument.
- Planted fault (comparator lowered by 0.04, nominal claim Phi* + 0.02, which is false): the certifier "completes"
  only because of the fault, and the audit flags 1720 points, so the fault is detected. Within the faulty run the box
  lower bounds stay below Phi, so the lowered comparator alone explains the false closure.
- Interval property test against Arb (300 bits): 0 violations among 20000 x {exp, ln, *, /, sqrt} and 40000
  x Iv::exp (the fast exp the certifier uses). This test caught one real bug during development: the overflow branch
  of exp for x in (709, 709.8] (LOG C1a).
- Budget: 8 iterations of the 12 allowed (C1a, C1b, C1c, C2a, C2b, C2c-0, C2c, C2d), plus the registered run and the
  controls. Total CPU about 1.2 h on cores 2,3, including the 2 x Phi3 cross-checks and the audits. That is within
  the 3 h budget.

## Doubts and limits (for the verifier)
- Theorem A of F9-H2 (grad = 0 at mcc) is a hand proof [C]. The interval gradient at p* only cross-checks it
  (abs < 1e-9, not exactly 0).
- The domain lemmas M1 and M2 are cited, not machine-checked (same status as F8 and F10).
- f64 intervals are about 1e-13 wide on Phi. The comparator is used through its upper end (target_hi = Phi*.hi), which
  is safe. Boxes within about 1e-12 of Phi* can only be closed by the local argument; N3 shows that this happens only
  next to mcc.
- Not verified independently: the tail-bound lemma in tail_bounds (constants 26 n^2 and 234 n^4, geometric ratio < 1/2)
  and the covariance lemma port (hess_lower). Both are copied from cert2 / cert_s1, which were verified, with the
  F10 D2 fix applied.
- Not every infeasible box is audited. The tests are the same as in F8/F10, where the verifier checked infeasible boxes
  by sampling; here they are evaluated with tighter inf-sup intervals (first differing box checked by hand, LOG X1).
- examples/dbg.rs (property-test dump program) is a new file in the crate. It does not change the library or cert_c.

## Reproduction (cores 2,3)
```
cd rust/frustopt
taskset -c 2,3 nice -n 10 cargo build --release && taskset -c 2,3 nice -n 10 cargo test --release   # 24/24
sha256sum -c ../../experiments/F11_rust_phase/runs_c/sha_s1_main.txt                                # code hash of the final run
R=../../experiments/F11_rust_phase/runs_c; C="taskset -c 2,3 nice -n 10 ./target/release/cert_c"
$C phistar; $C local k=16 s=0
$C s1 out=$R/s1_main.json sample=20000                                                  # main run (metric C)
$C phi3 out=$R/phi3_final.json                                                          # cross-check Phi_3 > 3e-4
NC=root=1.197265625,1.197265625,0.490234375,0.490234375,-0.216796875,1.216796875,1.216796875,0.509765625,0.509765625,-0.197265625
$C s1 out=$R/nc_tight.json $NC nolocal=1 localroot=1 maxboxes=400000 delta=1e-4
$C s1 out=$R/nc_002.json   $NC nolocal=1 localroot=1 maxboxes=400000 delta=0.02
$C s1 out=$R/pf.json       $NC nolocal=1 localroot=1 maxboxes=400000 delta=0.02 fault=0.04
$C s1 out=$R/nc_nolocal.json nolocal=1 maxboxes=1500000
$C ivdump n=20000 out=$R/ivdump.txt
cargo run --release --example dbg -- $R/ivdump_fastexp.txt 40000
cd ../../experiments/F11_rust_phase
/mnt/data/xdev-cache/venv-arb/bin/python -I check_interval_arb.py runs_c/ivdump.txt
/mnt/data/xdev-cache/venv-arb/bin/python -I check_fastexp_arb.py runs_c/ivdump_fastexp.txt
PY=/mnt/data/xdev-cache/venv-jax-uv/bin/python
$PY -I audit_c.py runs_c/s1_main.json 10; $PY -I audit_c.py runs_c/pf.json 10 0.02
$PY -I open_check.py runs_c/nc_tight.json 1e-4; $PY -I open_check.py runs_c/nc_002.json 0.02
```
Code hash of the final run (runs_c/sha_s1_main.txt): cert_c binary sha256
0ccaf93842b30869ac2187f2806c2ed95fe0689cfc21bcd4be7defa78af89076; src/cert.rs 7f99eb6a...7c5f33,
src/interval.rs 10b995b3...7801, src/bin/cert_c.rs 1efa09a4...7e18e7b. The same binary produced s1_main, phi3_final,
all controls N1-N3, P1 and the ivdump.
