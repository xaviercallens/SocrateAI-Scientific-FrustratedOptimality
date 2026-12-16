# F15-W VERIFY (independent adversarial verifier, 2026-12-15)

Status: FINISHED. **Verdict: accept with notes.** I found no error in Lemma W2s, the chart test, the new certifier code
or the runs. I found no counterexample. The tiers the producer states are correct. One part is now stronger than claimed:
the FCC basin is certified directly in Arb by my own code, so it no longer rests on the [C] duality step alone.
I did not modify any producer file. My scripts are in `verify/`; large outputs are in `scratch/verify/` (git-ignored).
All runs used cores 2,3 (`taskset -c 2,3 nice -n 10`, `ulimit -v 4000000`), single thread.

## 0. What I read
PREREG.md section W; STRUCTURING_HYPOTHESIS.md (context only); W/RESULT.md, W/LOG.md; F13-T1 VERIFY.md.
Code: the full diff of `frustopt_w/src/certa.rs` and `src/bin/cert_a.rs` against F13-T1 `frustopt_t1` (no other source
file differs); `w2/w2s_basin.py`, `w2/audit_w2s.py`, `w1/w1_check.py`; `near/` (`near_bb.py` and `cert_near.py` are
identical to T1's); `runs/w3.*`, `runs/fb1.*`, `audit/it10_audit_w3_output.txt`.

## 1. Proofs and code, line by line

| item | checked | result |
|---|---|---|
| Lemma W2s (i) | F(S) = Psi(e^S, e^-S). Psi is a log-sum-exp of linear forms, so it is convex. Along the segment, q_v(t) = q_v(0) + t delta_v is affine, so F(1) - F(0) = F'(0) + int (1-t) F''(t) dt, where F'' = pi^2 a^2 Var_w(t)(delta). The segment stays PD (convex combination of I and e^{+-S}) | correct |
| (ii) first order | The derivative at 0 is tr(G S) with G symmetric and invariant under O_h (the point group of both BCC and its dual). So G = cI and tr(cI S) = 0 for traceless S. The second-order term is +S^2/2 on both sides. The remainder bound is sigma^3 e^sigma / 6. Collecting gives (pi a/2)\|\|Mbar\|\| s^2 + pi a tr(Mbar) s^2 sigma0 e^sigma0 / 6, which matches the bracket term "tr(Mbar) sigma0 e^sigma0 / 3" inside (s^2/2)[...] | correct |
| (iii) weight ratio | Restricting the variance to S0 gives a lower bound. min ratio times W Var_S0 is fine (the S0 mean minimises). log Z(t) is convex in t, so Z(t) <= Z0^{1-t} Z1^t. On S0, \|s_v\| <= pi a \|y\|^2 (e^sigma - 1) = span/2. Off S0, q_v(S) >= \|y\|^2 e^{-sigma}. The factor e^{span/2} >= e^{min s} makes the off-S0 term fit. s_v - min s <= span. int (1-t) e^{-tx} = (x - 1 + e^{-x})/x^2 | correct |
| (iv) | (u+e)^2 >= (1-eta) u^2 - (1/eta - 1) e^2, applied to the centred u, e. Var(E) <= max E^2. \|E_v\| <= \|y\|^2 (sigma^2/2 + sigma^3 e^sigma/6). sigma^4 <= s^2 sigma0^2. Replacing rho by a lower bound is valid because W Var(delta) >= 0 | correct |
| w2s_basin.py | Weights are scaled by e^{pi a qref}, which cancels. The tail count (12 n^2 + 1 <= 13 n^2 pairs per side) is correct. lambda_min >= 4/tr^2 holds for det 1. Mbar gets a tail radius. The row-sum norm bounds the op norm. Cw = sum w (l - lbar)(l - lbar)^T in an orthonormal basis of Sym_0. tau' uses a_lo, which is valid because N e^{-sigma} - qref > 0 off S0. rho is taken at x upper. The PD test is Weyl plus an Arb LDL of the exact midpoint | correct; nit: the tail sum stops at n = R + 29 with no remainder bound (the first missing term is about e^{-6000}). My own code (section 2) has a geometric remainder, so the [B] status stands. nit: the docstring writes tau' with "e^{0}", but the code and RESULT use e^{span/2} (the code is right) |
| chart test in_s_ball | With C = B_rep^{-1}, G = B_rep (I+K) B_rep^T = (B_rep e^{S/2})(B_rep e^{S/2})^T, so L is isometric to L_rep e^{S/2}. det G = 1 on the det-1 slice, so S is traceless. \|\|log(I+K)\|\|_F <= sum k^n/n <= k + k^2/(2(1-k)). Entries use mag(), so the bound is an upper bound. The 0.05 centre filter can only reject. B_BCT with x = y = 2^{1/3} is the lemma's B0. For FCC, x = 2^{1/6} and y = 2^{2/3} gives BCT with c/a = sqrt2. FCC* = BCC0 R with R orthogonal, so (FCC e^{S/2})* = BCC0 e^{-R S R^T/2} R with the same norm | correct |
| a-bisection split_a | Midpoints are exact (checked). Sub-interval chords use phistar(mid).hi plus shift. A sub-interval closes only if its endpoint tests pass. The athr gate is only a heuristic and has no soundness role | correct |
| process() order | wbasin and local are empty in W3 (no wbasin option; nolocal = 1). Then come the infeasible tests, A3, near zone, S-ball, the T1 tests, and a-bisection. An S-ball leaf is used only for a in (a_c, ahi], through W1 | correct |
| bookkeeping | W3: leaves 311 248 + 224 352 + 18 892 = 554 492, and evaluated = 2 x leaves - 1 = 1 108 983. Local = 10 657 S-ball + 8 235 near zone. fb1: 445 606 leaves, 891 211 = 2 x 445 606 - 1. Both are self-consistent despite the fb1 restart and overlap noted in LOG | correct |
| A and the window | alo = 11813725711446/2^40 is exactly the double 10.744520942758754 used in w3.sh. alo < a_c. The window measure is 10.79296875 - a_c = 0.0484478072 | correct |
| near zone W4 | Its a0 = 10.744140625 <= alo. H4 Lemmas 4-6 hold for t0 > 5 (T1 VERIFY) | correct |

## 2. Re-runs and own independent checks

| what | result |
|---|---|
| fresh build of `cert_a` from the producer's source (copy in scratch/verify/crate) | **byte-identical** to the binary `scratch/cert_a_w3` that ran W3 |
| cargo test --lib (own copy) | 26/26 pass |
| **full W3 re-run** (verify/rerun_w3.sh, own checkpoint and output) | complete, **identical counts**: 1 108 983 boxes, 311 248 closed (1 675 a-bisected), 224 352 infeasible, 18 892 local (10 657 S-ball), 0 failed, 0 open, 2^61/2^61; 1087 s |
| producer's w1_check.py | PASSED again: D(lo) = -2.70e-59 < 0 < D(hi) = 3.18e-59; D' > 0 on 40 pieces; same g values |
| **own W1** (verify/v_w1.py: direct 3D lattice sums in Arb from Gram matrices, other bases, geometric tail; not the product formula) | g(alo) = -9.6371e-15; g(a_c - 1e-9) < 0 < g(a_c + 1e-9) (+-2.48e-11); g(10.76) = 3.8501624e-4; g(10.7744) = 7.4427455e-4; g(10.79296875) = 1.2090726e-3; g(10.744140625) = -9.44e-6. All match the producer |
| producer's w2s_basin.py (1/128, 8 pieces) | CERTIFIED again, smallest pivot 0.1633 (eta = 1/16) |
| **own W2s bracket** (verify/v_w2s.py: different bases, base lattice FCC or BCC, \|z\|_inf <= 5 with a geometric tail from the exact cubic eigenvalues, op norm by the bound tr/3 + sqrt(2/3 \|\|dev\|\|_F^2), Cholesky directly on the Arb ball matrix, 32 a-pieces, eta scanned) | **CERTIFIED for BCC and for FCC directly**, sigma0 = 1/128, a in [alo, 10.79296875]: smallest pivot 0.528 (eta = 1/32). sigma0 = 3/256 is NOT certified (rho 0.735), as the producer reports. The bracket is thin: about 0.6 out of about 14 (the binding direction is the 2-dimensional diagonal-traceless E block of Cw, lambda = 0.0167) |
| producer's near certificate (W4) re-run | leaves file **identical**; NEAR CERTIFICATE PASSED, 5179 leaves, 0 failures, exact coverage, centre margin 0.003421262533 |
| **own chart points** (verify/v_sball.py: all U in GL3(Z) with entries in [-2, 2], reduced-domain filter) | exactly the producer's 7 points (1 BCC, 6 FCC) |
| **S-ball audit** (new leaf type; the producer did not sample it). Own Rust example `examples/vsb.rs` in my copy calls the producer's `in_s_ball` on 200 000 random boxes near the 7 points; 1906 are accepted. For 160 of them (32 corners + 8 interior points each): own chart (Cholesky of the rep), S = log(I+K) by eigendecomposition (mpmath, 40 digits) | 6400 points: max \|\|S\|\|_F = 0.007643 <= 1/128, **0 outside the ball**. 80 energy checks (direct sums, random a in A): 0 below BCC, min log V(G) - log V(BCC) = 1.92e-4. Tier [X], high precision. These are random accepted boxes, not the actual W3 leaves |
| own counterexample search (verify/v_search.py, float, Nelder-Mead from 25 random starts, a = 10.7445215, 10.75, 10.77, 10.79296875) | every end is mcc (r = 0 to 1e-14) or BCC/FCC (r = g(a) > 0). 0 ends below -1e-12. No counterexample |

## 3. Planted faults and negative controls

| fault | expected | result |
|---|---|---|
| P0 control: BCC probe cell (radius 0.008) with S-balls, window A (as it07) | closes | closes, 117 415 boxes, identical to it07 |
| P1: same cell, **no S-ball leaves** (uniform B&B on the window) | does not close | not closed at a cap of 3e5 boxes (21 054 open). The S-balls are load-bearing |
| P2: same cell, S-balls kept, A = [10.6953125, 10.71875] < a_c (there BCC beats mcc) | does not close | not closed at the 3e5 cap (192 448 open; 4 423 S-ball leaves were accepted, but the ring around them fails). So the window result depends on W1, as it should |
| P3: same cell, S-balls, window A, Phi* raised by 3e-4 | does not close | not closed at the 3e5 cap (85 772 open) |
| S-ball audit sensitivity: boxes accepted with sigma0 = 1/32, then audited against 1/128 | flagged | all 240 points of 6 boxes flagged as outside (max \|\|S\|\|_F = 0.0206) |
| own W2s code at sigma0 = 3/256 | not certified | not certified |

A note on P1 and P3: "not closed under a cap" is not a proof that a run never closes. It only shows that the false or
unsupported claims do not close where the true one closes with fewer boxes (117 415 < 3e5).

## 4. Arb audit of closed boxes with a different seed
I ran the producer's `audit/audit_t1.py` (its own Arb code, T1 audit) on the closed sample of **my** re-run. I used all
3000 sampled boxes (the producer used 1500), 2 points each, and seed 5 (other points and other a in A):
**6000 points, 0 violations, smallest margin 8.53e-5** (scratch/verify/audit_w3v_seed5.txt). The reservoir sampler in
the Rust code has a fixed seed, so the box sample is probably the producer's, but the points and scales are new. This is
still a pointwise audit, not a whole-box Arb certificate.

## 5. Notes (none of them changes the verdict)

1. [gap, disclosed] W3 is [B*]: float64 outward-rounded intervals, one author (frustopt interval.rs, as in T1). My
   re-run reproduces it exactly, and the binary is the source. Arb sees only samples (producer 6000 points; mine in
   section 4). The S-ball chart test is also [B*].
2. [upgrade] The FCC basin no longer rests only on the [C] duality step. My own Arb code certifies the W2s bracket with
   FCC as the base lattice directly, so that part is [B] (with Lemma W2s [C], which I checked line by line).
3. [new lemma, now checked once] Lemma W2s is [C]. I checked every step (section 1) and found no error. It has one
   verifier (me), not a formal proof.
4. [nit] w2s_basin.py drops the tail beyond n = R + 29 without a remainder. Numerically this has no effect, and my own
   code has a remainder bound. Also nit: its docstring has "e^{0}" where the code has e^{span/2}.
5. [minor] LOG.md header: the target "0.0484790572" is wrong. The window measure is 0.0484478072 (RESULT is right,
   and PREREG says 0.0485).
6. [minor] Iteration count: the LOG has 11 rows (it01-it10 plus fb1); the producer says 10. Both are within the cap
   of 12.
7. [scope, disclosed] Nothing is stated at a = a_c (both are minimisers there). There is nothing about which lattice
   is the ground state below a_c beyond F9-H2. Non-lattice configurations, u != 1 and Lean are not covered. The
   extension "for every a > a_c and a < 1/a_c" inherits F13-T1 ([B*], accept with notes) and F12-H4 ([B*] far zone).
8. [route] The prereg's W2 route ("Hessian + Taylor remainder") was replaced by the convexity lemma W2s, and W4 was
   certified at a0 < a_c instead of at a_c. Both changes are disclosed, and both are at least as strong.
9. Novelty: not assessed. The producer makes no novelty claim.

## 6. Headline as verified
For every a in (a_c, 10.79296875] and every covolume-one lattice L of R^3, V_a(L) >= V_a(mcc), with equality only for
L isometric to mcc. Tiers: the branch and bound W3 and its S-ball chart test are [B*] (re-run with identical counts,
Arb-sampled). W1 is [B] (two independent codes). The W2s bracket is [B] for BCC and FCC (two independent codes). Lemma
W2s is [C] (checked by me). W4 is [B] (re-run). The T1/H4 lemmas are [C] (verified earlier), and Minkowski reduction is
[L]. Together with F13-T1 and F12-H4, mcc is the unique lattice ground state of f_a for a > a_c and for a < 1/a_c, at
the same tiers.

## 7. Reproduction (from experiments/F15_night/W)
    ulimit -v 4000000; ARB=/mnt/data/xdev-cache/venv-arb/bin/python; PY=/mnt/data/xdev-cache/venv-jax-uv/bin/python
    cp -r frustopt_w scratch/verify/crate && cp verify/vsb.rs scratch/verify/crate/examples/   # verify-only example
    (cd scratch/verify/crate && CARGO_TARGET_DIR=../target taskset -c 2,3 nice -n 10 cargo build --release --bin cert_a -j 1)
    cmp scratch/verify/target/release/cert_a scratch/cert_a_w3
    verify/rerun_w3.sh            # detached in practice (setsid nohup); outputs scratch/verify/w3v.*
    verify/planted.sh; verify/planted2.sh
    taskset -c 2,3 nice -n 10 $ARB -I verify/v_w1.py
    taskset -c 2,3 nice -n 10 $ARB -I verify/v_w2s.py FCC 1 128 32 5    # and BCC; 3/256 for the negative case
    (cd scratch/verify/crate && CARGO_TARGET_DIR=../target cargo build --release --example vsb -j 1)
    scratch/verify/target/release/examples/vsb 200000 1 128 scratch/verify/vsb_1_128.txt
    (cd verify && taskset -c 2,3 nice -n 10 $ARB -I v_sball.py ../scratch/verify/vsb_1_128.txt 0.0078125 12 160)
    (cd verify && OMP_NUM_THREADS=1 taskset -c 2,3 nice -n 10 $PY -I v_search.py 25 7 10.7445215 10.75 10.77 10.79296875)
Outputs: verify/v_w1_output.txt, verify/v_w2s_output.txt, verify/v_sball_output.txt, verify/v_sball_planted_output.txt,
verify/v_search_output.txt, scratch/verify/{w3v,p0,p1,p2,p3}.*, scratch/verify/audit_w3v_seed5.txt.
