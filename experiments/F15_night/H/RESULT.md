# F15-H RESULT: hardening of the [B*] certificates (F13-T1 a-interval runs, F12-H4 far zone)

Producer report, 2026-12-15/16. **Not independently verified** (PREREG: producer != verifier). Tiers: [A] Lean,
[B] Arb / exact-rational certified, [B*] float64 outward-rounded intervals, [C] hand proof, [L] cited, [X] float.
No novelty claim.

## 1. Statement

**H1 (soundness tests of rust/frustopt/src/interval.rs, the Iv type used by cert_a).** Every operation of Iv was
evaluated on 5 693 727 random and edge-case inputs (subnormals, +-0, MAX, random bit patterns, exp arguments within
32 ulps of (k + 1/2) ln 2, the 709 / -720 cut-offs) and checked against exact rationals (add, sub, mul, div, scale,
addf, sqr, recip, neg, abs, powi, ball) or Arb at 300/1200 bits (sqrt, exp, exp_slow, exp_fast, exp_point, ln,
ln_point, pi, ln 2, sqrt 2): **0 violations**. A planted control (12 outputs shrunk inward) was caught 12/12. The
hard-coded constants (ln 2 split, pi bracket, Taylor/series error constants, 3.65 > 36/pi^2) hold in Arb.
Tier: [X] evidence for the code (a test, not a proof); the constants are [B].

**H2 (independent re-certification of the stored leaves).**

| run | closed leaves re-certified | infeasible | near zone | tiling |
|---|---|---|---|---|
| T1 [10.79296875, 11.79296875] | 269 051 / 269 051 (100%) | 194 274 / 194 274 | 9 114 / 9 114 | exact |
| T1 [11.79296875, 13.79296875] | 124 081 / 124 081 (100%) | 90 767 / 90 767 | 8 026 / 8 026 | exact |
| T1 [13.79296875, 16] | 76 528 / 76 528 (100%) | 57 887 / 57 887 | 6 613 / 6 613 | exact |
| T1 [16, 16.25] | 54 748 / 54 748 (100%) | 42 236 / 42 236 | 4 661 / 4 661 | exact |
| T1 [16.25, 17.25] | 55 755 / 55 755 (100%) | 43 111 / 43 111 | 4 846 / 4 846 | exact |
| T1 [17.25, 19.25] | 53 647 / 53 647 (100%) | 42 014 / 42 014 | 4 828 / 4 828 | exact |
| T1 [19.25, 23.25] | 51 146 / 51 146 (100%) | 39 307 / 39 307 | 5 033 / 5 033 | exact |
| T1 [23.25, 24] | 38 572 / 38 572 (100%) | 29 447 / 29 447 | 3 587 / 3 587 | exact |
| H4 far zone, a0 = 24 | far criterion: 1 854 765 / 1 854 765 (100%; 170 of them only with the exact inf-sup audit) | 412 683 / 412 683 | 135 508 / 135 508 (chart test) | exact |

**Metric (PREREG: fraction of stored closed leaves re-certified independently, per run):** 100% for each of the
eight T1 runs (723 528 / 723 528 in total); 100% for the H4 far zone at a0 = 24 (all 2 402 956 leaves; before: 10%).
Kill (one leaf that the independent arithmetic cannot close after refinement): **not triggered**.

**Consequence (producer's reading, to be verified).** With the T1 lemmas R, A1-A4 [C], the T1 near certificate at
a0 = 10.79296875 [B], F12-H4 lemmas [C] and Minkowski reduction [L], the T1 theorem (mcc is the unique lattice ground
state of f_a for every a in [10.79296875, 24]) no longer depends on float64 interval arithmetic: its computational
part is now [B] (Arb balls + exact rationals). Likewise the F12-H4 far zone at a0 = 24 is now [B] (Arb + exact rationals, root-box numbers checked in Arb), so the
proof for a >= 24 (H4) and for [10.79296875, 24] (T1) has no [B*] part left; it rests on [C] lemmas, [B]
computations and [L] citations. Not formalised.

## 2. How the re-certification works (H2)

1. **Same leaves, exact bookkeeping.** The eight T1 runs were re-run (frustopt_h = copy of the T1 crate; the only change
   is a full leaf dump in cert.rs run(); threads = 1). All eight reproduce the T1 sweep counts exactly. tiling.py then
   checks, in exact arithmetic, that the dumped leaves are the cells of a bisection tree of the root box (they cover it
   and have disjoint interiors). So "every leaf certified" means "the root box certified", whatever program produced
   the leaves. Same for the far zone (far.rs re-run with every leaf written; 2 402 956 leaves, tiling exact).
2. **Run-level facts in Arb** (check_runlevel.py): lemma R inequality at both ends of every A; root box bounds
   (g11 <= 1.54296875, g g22max^2 >= 36/pi^2, ...); Rust phistar(.).hi above the Arb enclosure; exact contiguity of
   the eight intervals over [2763/256, 24]. All true.
3. **Closed leaves (arbleaf.py, written from the lemma statements; no Rust called).** Arb balls at 128 bits; Phi*(a)
   by direct lattice summation with a certified tail (agrees with an independent BCT product formula to 1e-35);
   second-order jets of X(p) = (G, G^{-1}) in the five Gram parameters (self-tested against G G^{-1} = I, det G = 1 and
   finite differences). For a leaf b and A = [alo, ahi], with ch(a) the chord of Phi* through upper ends of its Arb
   enclosures at alo, ahi (Phi* is convex, so Phi* <= ch on A):
   - T3: Phi_a >= ln 2 - pi a g11 (pair +-e1);
   - T2: Psi(Y) = log sum_v 2 e^{-pi m_v . Y} (v in a selected truncation) is convex in Y; with Y0 = am X(p0), u =
     grad Psi(Y0): Phi_a(p) >= Psi(Y0) + (a - am) u.X(p0) + a Qlo, where Qlo is a lower bound of u.(X(p) - X(p0)) over
     b: second-order Taylor about the exact centre with the Hessian enclosed over b, and the larger of (i) a plain
     interval bound, (ii) -g^T (M + lam I)^{-1} g / 2 - lam |D|^2/2 - sum |E_ij| h_i h_j / 2 with M + lam I certified
     positive definite (Sylvester, Arb) and E the Hessian radius. The bound is affine in a: checked > ch at alo, ahi;
   - T4: q_v <= qhi_v on b (mean value form); a -> log sum 2 e^{-pi a qhi_v} is convex, above its tangent at am.
   If none closes, the leaf is bisected (box, or A when the chord gap dominates) and the pieces are tested again
   (cap 10, then 20 for the 5 leaves left). Every comparison is a certain Arb comparison.
   This is a re-implementation of the T1 bound structure (lemmas A1-A4), not a copy: the quadratic bound differs
   from the Rust box-QP (it is weaker; that is why 5.7 % of the closed leaves need refinement).
4. **Infeasible leaves:** the necessary conditions of Minkowski reduction used by cert_a (g11 <= g22 <= g33, sign
   normalisation, 2|g23| <= g22, the four 3-term conditions, g11 g22 g33 <= (6/pi)^2 < 3.65) re-evaluated in EXACT
   rational interval arithmetic (fmpq inf-sup). All confirmed directly.
5. **Near-zone leaves:** the H4 Lemma 1 + Lemma 8 chart test (6 charts C = B0^{-1} U^{-1}, Frobenius bound,
   log-remainder, zone |tau| <= 0.4, others <= 1, centre region xi = 1/25, t0 = pi a0) re-evaluated in Arb; 3.6 % of
   them needed splitting (ball arithmetic is looser than inf-sup on wide boxes), all confirmed.
6. **Far zone (H4, a0 = 24):** far/audit_far_all.py = the check() of F13-T1 step0/audit_far.py, verbatim (Arb, 200
   bits; the H4 far criterion Lemma 7, infeasibility, chart test), streamed over all leaves; leaves not confirmed by
   ball arithmetic are re-audited with exact inf-sup rationals + Arb (far/audit_far_infsup.py, verbatim from T1).

Controls: planted claim Phi >= Phi* + 0.5 on 703 closed leaves: 167 rejected; Phi* + 0.001: 1 rejected (the leaf
whose true margin is below 0.001). Known feasible forms (mcc charts, FCC, BCC) are not called infeasible; boxes 0.05
away from mcc are not called near. H1 planted control 12/12.

## 3. Tiers after this track

- T1 eight a-interval runs: [B*] -> **[B]** (Arb + exact rationals) for the computational part; the lemmas they rely on
  (R, A1-A4 in T1; my T2/T3/T4 are the same statements) stay [C]; Minkowski reduction and Minkowski II stay [L].
- H4 far zone at a0 = 24: [B*] -> **[B]** (all leaves in Arb, 170 with exact inf-sup rationals; the audit code is the
  T1 step-0 audit_far.py check(), verbatim, which is independent of far.rs but not written by me).
- interval.rs: tested (H1), not proved; nothing now depends on it for the T1 statement.

## 4. Not shown

- No independent verifier has checked this track (producer != verifier still needed). In particular my own lemma
  statements (T2 bound with the selected truncation, the quadratic lower bound, the chord) are [C] by me only.
- Arb (python-flint 0.9.0) is trusted as a library ([L]-like); its correctness is not re-proved.
- Nothing is formalised in Lean.
- The near certificate of T1 (Arb, at a0 = 10.79296875) and the H4 near certificate (Arb, a0 = 24) were not re-run
  here; they were [B] already. Only the near-zone membership tests of the leaves were re-checked.
- The window (a_c, 10.79296875) is untouched (track W). Other [B*] uses in the repository (for example F11-C at a = 16,
  F12-H4 at a0 = 20) were not re-checked.
- H1 is a randomised test, not a proof of interval.rs.
- The leaves were produced by the Rust code; their independence comes from the exact tiling check, not from a new
  branch and bound.

## 5. Reproduction (from this directory; cores 2,3; Arb venv /mnt/data/xdev-cache/venv-arb)

    # H1
    cd frustopt_h && CARGO_TARGET_DIR=../scratch/target cargo build --release --offline --bin ivdump --bin cert_a && cd ..
    bash runs/it01_ivcheck.sh                          # runs/it01_ivcheck_seed1{1,2,3}.txt
    scratch/target/release/ivdump 20000 7 planted | $ARB -I ivcheck.py      # planted control
    $ARB -I check_constants.py                         # runs/it01_constants.txt
    $ARB -I selftest.py                                # jets, Phi*, controls (runs/it03_selftest.txt)
    # H2, T1 runs
    bash runs/it02_rerun.sh                            # eight re-runs with full dumps (scratch/leaves_*.bin)
    bash runs/it03_check.sh                            # tiling + Arb leaf checks (runs/tiling_*.txt, runs/check_*.jsonl)
    bash runs/it07_retry.sh                            # leaves left at depth 10, cap 20 (runs/retry_*.jsonl)
    $ARB -I check_runlevel.py                          # runs/it06_runlevel.txt
    $ARB -I summarize.py                               # runs/summary.txt
    # H2, H4 far zone
    rustc -O -C target-cpu=native far/far.rs -o scratch/far
    bash runs/it04_far.sh; bash runs/it05_far_audit.sh   # runs/tiling_far_a24.txt, runs/far_a24_audit.jsonl, runs/far_a24_infsup.txt
    # diagnosis of a leaf left by the checker
    $ARB -I diag_leaf.py scratch/leaves_10.79296875_11.79296875.bin 10.79296875 11.79296875 190715 16
