# F13-T1 RESULT: C3 sharp on [a_c + 0.05, 24]: mcc is the unique lattice ground state of f_a (2026-12-15)

Producer report. **Not independently verified** (PREREG: producer != verifier; a separate verifier is still needed).
Tiers as in F12-H4: [C] proved by hand (lemmas below or cited files), [B] certified with Arb (python-flint, 200 bits),
[B*] certified with outward-rounded float64 interval arithmetic in Rust (not Arb; Arb re-checks on samples only),
[L] cited, [X] float evidence. No novelty claim.

## 1. Statement obtained

Notation of F12-H4: V_a(L) = (theta_L(a) - 1) + (theta_{L*}(a) - 1), theta_L(a) = sum_{x in L} e^{-pi a |x|^2},
L a lattice of R^3 of covolume one, mcc = BCT(sqrt2, 2); Phi_a = log V_a; Phi*(a) = Phi_a(mcc).

**Theorem T1.** For every a in [10.79296875, 24] and every lattice L of R^3 of covolume one,
V_a(L) >= V_a(mcc), with equality only if L is isometric to mcc.

10.79296875 = 1105/2^10 < a_c + 0.05 = 10.79452094..., where a_c = 10.74452094275914230... is the certified crossing
of FCC/BCC and mcc (F9-H2, bracket width 7.3e-41). So the theorem contains the PREREG range [a_c + 0.05, 24].
By Poisson summation [L] and f_{1/a} = a^{3/2} f_a (as in F12-H4) the same holds for the lattice energy of the
self-dual two-scale Gaussian f_a, and for a in [1/24, 1/10.79296875].

**With F12-H4** (a >= 24; verified accept_with_notes): mcc is the unique lattice ground state of f_a for every
a >= 10.79296875 (and every a <= 1/10.79296875). Together with F9-H2 Theorem B (FCC and BCC beat mcc for
a < a_c) the only part of C3 sharp still open is the window (a_c, 10.79296875), width 0.0484.

**Metric (one, PREREG):** measure of the set of a in [a_c + 0.05, 24] covered by complete certificates =
**13.2054790572 = all of it** (target met).

Tier of the theorem: [C] lemmas R, A1-A4 below and F12-H4 lemmas 1, 4-6, 8 (verified there) + [B*] the eight
a-interval branch-and-bound runs + [B] the near-zone certificate at a0 = 10.79296875 + [L] Minkowski reduction.

Kill (PREREG): a closed box whose Arb audit shows V_a(L) < V_a(mcc) for a sampled (L, a). **Not triggered**
(16 000 sampled (L, a) in closed boxes and 3 000 in the near zone, 0 violations; section 4).

## 2. Proof structure

The reduced domain (5 Gram parameters g11, g22, g12, g13, g23 of a Minkowski-reduced basis with g12, g13 >= 0;
g33 fixed by det = 1) times an a-interval A = [alo, ahi] is covered by branch and bound. Each leaf is one of:
- infeasible: contains no reduced covolume-one form (exact or interval comparisons, as F11-C) [B*];
- closed: Phi_a > Phi*(a) for all (p, a) in the box x A, by A3, A4 or A2 [B*] + [C];
- near zone: every Gram matrix of the box is exp(S/2) mcc with S in the zone |tau| <= 0.4, |d|, |alpha|, |beta|,
  |gamma| <= 1 (F12-H4 Lemma 1 + Lemma 8 chart test, 6 charts = 2 bases x 3 mcc representatives) or in the centre
  region max|X_k| <= 0.04 (Lemma 6). There V_a(L) > V_a(mcc) for S != 0 and every a >= 10.79296875 by the Arb near
  certificate at a0 = 10.79296875 (it06) and F12-H4 Lemmas 4-6 (one a0 is enough for all a >= a0).
No local Hessian boxes are used (they cannot be certified uniformly on a-intervals; LOG it04, it05).

**Lemma R (root box) [C given L].** Phi_a(p) >= log 2 - pi a g11 (the pair +-e1). If log 2 - pi a g - Phi*(a) > 0 at
a = alo and a = ahi it is > 0 on A (concave in a, by A1), so forms with g11 < g are excluded on A. The run takes the
largest g in steps of 1/256 that passes (g = 1.14453125 on [10.79296875, 11.79296875], 1.171875 on [19.25, 23.25]),
and the root box g11 in [g, 1.54296875], g22 <= g22max(g), g12, g13 in [0, 0.7734375], |g23| <= g22max/2 contains
every reduced form with g11 >= g (same lemma as F11-C RESULT_C line 39, with g as a parameter).
**Lemma A1 [C].** a -> Phi*(a) is convex (log of a sum of exponentials of affine functions of a), so on A it lies
below its chord; the chord uses upper ends of interval enclosures of Phi*(alo), Phi*(ahi) (BCT product formula).
**Lemma A2 [C].** Psi(Y) = log sum_v 2 e^{-pi m_v . Y} is convex; with Y = a X(p) and u0 the gradient at (am, p0),
Phi_trunc(a, p) >= lp + (a/am) Lq + (a - am) K, Lq a box-QP lower bound of u0.(X(p) - X0) (F11 Hessian enclosure),
K = u0.X0/am. The bound is affine in a, so beating the chord at alo and ahi beats Phi* on A. Truncation drops
positive terms.
**Lemma A3 [C].** Zeroth order with e1: concave minus convex, minimum at an endpoint of A.
**Lemma A4 [C].** a -> log sum 2 e^{-pi a qhi_v} is convex, hence above its tangent at am (affine in a).
These are stated in frustopt_t1/src/certa.rs (header) and checked here by the producer only.

## 3. Certificates (runs/sweep_log.jsonl, lines with "complete": true)

| A | boxes | closed | infeasible | near zone | failed | open | covered | s (2 threads) |
|---|---|---|---|---|---|---|---|---|
| [10.79296875, 11.79296875] | 944 877 | 269 051 | 194 274 | 9 114 | 0 | 0 | 2^55/2^55 | 460 |
| [11.79296875, 13.79296875] | 445 747 | 124 081 | 90 767 | 8 026 | 0 | 0 | 2^43/2^43 | 212 |
| [13.79296875, 16] | 282 055 | 76 528 | 57 887 | 6 613 | 0 | 0 | 2^41/2^41 | 123 |
| [16, 16.25] | 203 289 | 54 748 | 42 236 | 4 661 | 0 | 0 | 2^39/2^39 | 85 |
| [16.25, 17.25] | 207 423 | 55 755 | 43 111 | 4 846 | 0 | 0 | 2^39/2^39 | 98 |
| [17.25, 19.25] | 200 977 | 53 647 | 42 014 | 4 828 | 0 | 0 | 2^39/2^39 | 52 |
| [19.25, 23.25] | 190 971 | 51 146 | 39 307 | 5 033 | 0 | 0 | 2^39/2^39 | 52 |
| [23.25, 24] | 143 211 | 38 572 | 29 447 | 3 587 | 0 | 0 | 2^38/2^38 | 45 |

Contiguity of the eight intervals checked with exact rationals. Covered fractions are exact integer bookkeeping.
The log also holds 19 failed attempts (complete: false, "local test failed") from a relaunch that forgot nolocal=1
(LOG it08); they certify nothing and the resume logic reads only complete lines.
Near certificate (it06, [B]): 4 984 leaves (99 centre, 4 885 tangent), exact coverage of the zone, 0 Arb failures,
centre margin 0.00567 > 0 (near/it06_cert_near_output.txt).

## 4. Controls, audits, step 0

- Step 0 (hardening required by the F12-H4 verifier): 6/6 unit tests of the far-zone interval type; Arb property test
  90 000 operation evaluations from 54 000 inputs, 0 violations, planted corruption caught 6/6 (it01). H4 far zone at
  a0 = 24 re-run with identical counts and a 10.0% leaf sample (240 295 leaves); all 240 295 confirmed in Arb
  (14 needed the exact inf-sup re-audit because ball arithmetic is looser on wide boxes; smallest margin 1.0000053)
  (it02, it02b). [B]
- Degenerate interval a = [16, 16] reproduces the F11-C main run counts exactly (it03).
- Arb audit of the certificates (it09; own Arb code, no producer Rust): re-runs of [10.79296875, 11.79296875] and
  [19.25, 23.25] reproduce the sweep counts exactly; 3 000 + 1 000 reservoir-sampled closed boxes, 4 (p, a) points
  each: 0 violations, smallest margin 1.43e-3 and 9.07e-2. Near zone: 3 000 random S, random a in [a0, 24]: 0 not
  confirmed (smallest margin 1.6e-13 at S = 0, i.e. mcc itself). Audit-side planted claim Phi >= Phi* + 1: 372/400
  points flagged.
- Negative control (it10), A = [10.6953125, 10.734375] inside [a_c - 0.05, a_c - 0.01]: does NOT close (cap 6e5,
  80 114 open boxes); the stored open boxes lie at the BCC point. Arb: Phi_a(BCC) - Phi*(a) = -1.216e-3 and -2.517e-4
  at the two ends, +1.209e-3 at 10.79296875 (truncations R = 4 and 6 agree to 8 digits; the tail is not bounded in
  that script, so this sign check is [B] up to the omitted tail, ~e^{-30}).
- Planted fault in the certifier (it11): claim Phi >= Phi* + 1 on [16, 16.25] does NOT close (313 840 open boxes).
  One box was accepted by the near-zone test, which ignores the claim shift (it certifies Phi*(a) itself).

## 5. Not shown

- (a_c, 10.79296875): needs a separate local argument at a_c (PREREG: not claimed). The near certificate is not
  valid below its a0, and the BCC margin is only 1.2e-3 at 10.79296875.
- Non-lattice configurations; the two-scale weight u != 1; dimensions other than 3.
- The [B*] parts use float64 outward-rounded intervals (one author, unit tests in step 0 cover the far-zone type of
  F12-H4, not the frustopt interval.rs used by cert_a; interval.rs was reviewed for F11-C). Arb re-checks are
  samples (4 000 closed boxes of 2 intervals, not all 723 528 closed leaves).
- Lemmas R, A1-A4 have no independent verifier yet.
- CPU: this session 1 127 s for the certificates + ~730 s re-runs/controls + ~10 min Arb audits on cores 2,3;
  together with the earlier session (it01-it07) the 75 min budget is about used (not metered exactly).

## 6. Reproduction (from this directory; cores 2,3)

    cd frustopt_t1 && CARGO_TARGET_DIR=../scratch/target2 cargo build --release --bin cert_a && cd ..
    # near certificate at a0 = 10.79296875 (Arb)
    cd near && /mnt/data/xdev-cache/venv-jax-uv/bin/python -I near_bb.py 10.79296875 0.4 1.0 0.04 near_a10p79.npz
    /mnt/data/xdev-cache/venv-jax-uv/bin/python -I export_leaves.py near_a10p79.npz near_a10p79.txt
    /mnt/data/xdev-cache/venv-arb/bin/python -I cert_near.py near_a10p79.txt && cd ..   # near/it06_cert_near_output.txt
    # certificates (resumable; appends to runs/sweep_log.jsonl)
    bash runs/sweep.sh
    # single interval, e.g.
    taskset -c 2,3 nice -n 10 scratch/target2/release/cert_a run alo=10.79296875 ahi=11.79296875 \
        near=10.79296875,0.4,1,0.04 nolocal=1 threads=2 maxboxes=1.2e6
    # re-runs with samples, negative control, planted fault
    bash runs/controls.sh
    # Arb audits
    cd audit && /mnt/data/xdev-cache/venv-arb/bin/python -I audit_t1.py ../runs/it09_lo.json 3000 4 0 11
    /mnt/data/xdev-cache/venv-arb/bin/python -I audit_t1.py ../runs/it09_hi.json 1000 4 0 12
    /mnt/data/xdev-cache/venv-jax-uv/bin/python -I audit_near_split.py gen 10.79296875 0.4 1.0 3000 13 ../scratch/near_pts.json
    /mnt/data/xdev-cache/venv-arb/bin/python -I audit_near_split.py check ../scratch/near_pts.json
    /mnt/data/xdev-cache/venv-arb/bin/python -I neg_point.py

Files: LOG.md (iterations it01-it11), runs/ (all outputs), step0/, near/, audit/, frustopt_t1/ (copy of
rust/frustopt + src/certa.rs + src/bin/cert_a.rs; rust/frustopt itself is unchanged).
