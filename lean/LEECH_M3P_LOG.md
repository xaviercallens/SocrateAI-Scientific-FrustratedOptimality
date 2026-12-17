# LEECH_M3P_LOG — milestone M3′ (51 zeros, disk form) and F6, 16–17 Dec 2026 (night)

Producer agent (Claude Code). Nothing here is accepted: every theorem is **proposed tier A (awaiting review)**.
The "squares" form of F1-bis/F5 (exactly one zero in each square of half-side 0.01 / 0.001 / 0.0001) is **not**
claimed: the statement choice is Xav's. What is proved is the **disk form** below.

Attribution: as in `LEECH_M3_ZERO_LOG.md` (Nakamura–Pańkowski 2016 prove infinitely many zeros in Re s > 12;
Proskurin 2012 computed such zeros without certificates). This file adds kernel-checked certificates for the 51
zeros of the repository's list `experiments/F1_leech_zeros/zeros_1000.json` (F1-bis/F5, 0 < Im s < 985).

## Result

**Reached: F6 and M3′ (disk form), 51 of 51 zeros.** (Producer's result; proposed tier A (awaiting review).)

```lean
theorem leech_LSeries_zeros_M3p : ∃ S : Finset ℂ, S.card = 51 ∧
    ∀ z ∈ S, LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z ∧ 12 < z.re

theorem boxes_zero : ∀ e ∈ boxes, ∃ z : ℂ, ‖z - centre e‖ < radius e ∧
    LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z ∧
    ∀ y ∈ closedBall (centre e) (radius e), LSeries leechCoeff y = 0 → y = z

theorem leech_LSeries_zero_F6 :
    ∃ s : ℂ, 12.6961 < s.re ∧ s.re < 12.6966 ∧ 875.0110 < s.im ∧ s.im < 875.0115 ∧
      LSeries leechCoeff s = 0 ∧ LSeriesSummable leechCoeff s

theorem leech_LSeries_zero_re_gt_F6 :
    ∃ s : ℂ, 12.6864 < s.re ∧ LSeries leechCoeff s = 0 ∧ LSeriesSummable leechCoeff s
```

`boxes` lists the 51 disks (centre (A + B i)/D, radius 1/Rd, radii from 4·10⁻¹¹ to 1.9·10⁻⁴); for each, exactly one zero in the closed disk, and it lies in the open disk. `boxes_sepQ` (decide +kernel) checks r_e + r_f ≤ |Im c_e − Im c_f| for every pair, so the 51 zeros are distinct and `S.card = 51` is a real count. F6 is the zero #45 (c = 12.696350753612… + 875.011242135889… i, r = 1/6150).

Not claimed: one zero in each **square** of F1-bis/F5 (Xav's statement choice); no statement about zeros outside the 51 disks (the list being complete up to height 985 is not proved).

## Files

| File | Content |
|---|---|
| `LeechZeroGen.lean` | generic certificate `ZeroCert`, `certOK`, theorem `zero_of_cert`; explicit sup bound ‖Z‖ ≤ 259(1+D) on Re s ≥ 12 + 1/D and Cauchy bounds ‖Z″‖ ≤ 259(1+D)D² on Re s ≥ 12 + 3/D; Euler–Maclaurin of order 10 with any cut N (`norm_zeta_sub_emMainG`); τ(n), n ≤ 100, checked against `tau_formula`; τ tail 6/(25 Nt⁵) after any Nt (`norm_tau_tail_gen`); recipe `stepsAll` for n^(−w), n ≤ 750 |
| `LeechZeroGen2.lean` | same arithmetic, sums along the power list (`sumIdx`), each of the two values Z(c), Z(c+h) checked in its own declaration (`pointOK`), theorem `zero_of_cert2` (used when N > 500) |
| `LeechTau170.lean`, `LeechZeroGen3.lean` | τ(n), 101 ≤ n ≤ 170, and `zero_of_cert3` (τ cut up to 170), for zero #17 only |
| `LeechZeros51_A … _J, _M` | certificates of the zeros with N ≤ 500 (several per file) |
| `LeechZeros51_Z<k>` | one zero each (k = 17, 30, 41, 42, 43, 44, 46, 47, 48, 49, 50), split form |
| `LeechZeros51.lean` | `boxes` (centre, radius of the 51 disks), `boxes_zero`, disjointness `boxes_sepQ`, `leech_LSeries_zeros_M3p` (count), F6 theorems |
| `leech_m3p_dryrun.py`, `leech_m3p_emu.py`, `leech_m3p_gen.py` | dry run (Arb Newton refinement of each zero, parameter choice), exact Python emulation of the Lean ball arithmetic, generator of all `LeechZeros51*.lean` files (reproduces them byte for byte) |

`LeechZeros.lean` is not touched. No file of `LeechZero1.lean` (M3) is changed; its `powsGo`, `sumB`, `widen`,
`invBall`, `bernoulli_small`, `norm_slope_sub_le` are reused.

## Method (per zero)

Centre c = (A + B i)/10¹⁸ from a 300-bit Newton refinement of the listed zero (Arb, `x.zeta()`), radius r = 1/Rd,
step h = 1/Hd, distance δ = 1/Dd ≤ (Re c − 12)/3.1 to the abscissa.

* ‖Z‖ ≤ S = 259 (1 + Dd) on Re s ≥ 12 + δ (Σ n^(−1−δ) ≤ 1 + 1/δ by an integral comparison), then Cauchy on circles
  of radius δ twice: ‖Z″‖ ≤ M = S·Dd² on Re s ≥ 12 + 3δ, which contains the disk and the step.
* Z(c), Z(c+h) in ball arithmetic at 100 bits: Z = (65520/691)(ζ(s) ζ(s−11) − Σ τ(n) n^(−s)), ζ by Euler–Maclaurin
  of order 10 with cut N (remainder Π_{i<10}(M_w + i)·(5/66)/(10!·N^(10+e)·(10+e)), e = 0 for s − 11, e = 11 for s),
  τ series cut after Nt ∈ {30, 100, 170} with tail 6/(25 Nt⁵), powers n^(−w) from prime logarithms (`expBall`).
* ‖Z(c)‖ ≤ ε = 1/Ed; slope ball (Z(c+h) − Z(c))·Hd within ηn/ηd of a, ‖a‖ ≥ αn/αd; then ‖Z′(c) − a‖ ≤ Mh + η,
  ‖Z′(z) − a‖ ≤ K = Mr + Mh + η on the disk, and ε < (α − K) r. `leech_exists_unique_zero_of_deriv_approx` (R3)
  gives exactly one zero in the closed disk, within ε/(‖a‖ − K) < r of c.
* All rational side conditions are one Boolean `ZeroCert.shape`, checked inside the same `decide +kernel`.

Dry-run choice: ε target 0.01 |Z′|²/M, h = √(2ε/M) rounded to a divisor of 10¹⁸, r = (α − Mh − η)/(2M); N the
smallest cut (bisection) with margin (rhs/ε) > 3 in the emulation. Margins, N, Nt, r per zero:
`/mnt/data/xdev-cache/leech-olean/logs/m3p_dryrun_v2.txt` (copied below).

```
0 12.384015 23.33 Dd 9 M 2.10e+05 eps_t 1.9e-05 N 40 Nt 30 ok True margin 360.68 r 4.0e-05 0.1s
1 12.350433 38.415 Dd 9 M 2.10e+05 eps_t 3.6e-05 N 40 Nt 30 ok True margin 453.83 r 5.7e-05 0.1s
2 12.222456 52.45 Dd 14 M 7.61e+05 eps_t 2.0e-05 N 40 Nt 30 ok True margin 33.07 r 2.1e-05 0.1s
3 12.047291 57.113 Dd 66 M 7.56e+07 eps_t 3.4e-07 N 100 Nt 100 ok True margin 1473.25 r 2.9e-07 0.1s
4 12.01576 71.66 Dd 197 M 1.99e+09 eps_t 1.9e-08 N 110 Nt 100 ok True margin 35.99 r 1.2e-08 0.1s
5 12.422646 85.856 Dd 8 M 1.49e+05 eps_t 4.2e-05 N 60 Nt 30 ok True margin 43.94 r 6.8e-05 0.1s
6 12.059175 98.76 Dd 53 M 3.93e+07 eps_t 1.1e-06 N 110 Nt 100 ok True margin 169.84 r 7.2e-07 0.1s
7 12.014652 101.712 Dd 212 M 2.48e+09 eps_t 1.5e-08 N 135 Nt 100 ok True margin 6.78 r 7.9e-09 0.1s
8 12.078664 113.508 Dd 40 M 1.70e+07 eps_t 1.3e-06 N 110 Nt 100 ok True margin 46.29 r 1.1e-06 0.1s
9 12.387241 132.54 Dd 9 M 2.10e+05 eps_t 3.7e-05 N 82 Nt 30 ok True margin 12.24 r 4.7e-05 0.1s
10 12.459 147.952 Dd 7 M 1.02e+05 eps_t 6.6e-05 N 80 Nt 30 ok True margin 3.23 r 6.8e-05 0.1s
11 12.038607 160.906 Dd 81 M 1.39e+08 eps_t 2.5e-07 N 156 Nt 100 ok True margin 6.55 r 1.3e-07 0.1s
12 12.021276 177.624 Dd 146 M 8.12e+08 eps_t 2.9e-08 N 210 Nt 100 ok True margin 4.76 r 1.8e-08 0.2s
13 12.371142 194.046 Dd 9 M 2.10e+05 eps_t 3.9e-05 N 112 Nt 30 ok True margin 4.92 r 4.0e-05 0.1s
14 12.020816 209.67 Dd 149 M 8.63e+08 eps_t 4.5e-08 N 231 Nt 100 ok True margin 3.17 r 1.9e-08 0.2s
15 12.563374 223.359 Dd 6 M 6.53e+04 eps_t 9.9e-05 N 120 Nt 30 ok True margin 8.44 r 1.3e-04 0.1s
16 12.422929 256.942 Dd 8 M 1.49e+05 eps_t 5.6e-05 N 142 Nt 30 ok True margin 5.19 r 5.8e-05 0.1s
17 12.002653 269.769 Dd 1169 M 4.14e+11 eps_t 9.8e-11 N 624 Nt 170 ok True margin 3.24 r 4.1e-11 0.8s
18 12.151213 285.796 Dd 21 M 2.51e+06 eps_t 5.8e-06 N 195 Nt 30 ok True margin 3.73 r 4.2e-06 0.2s
19 12.385664 303.587 Dd 9 M 2.10e+05 eps_t 4.6e-05 N 170 Nt 30 ok True margin 5.30 r 4.5e-05 0.1s
20 12.267824 318.839 Dd 12 M 4.85e+05 eps_t 2.1e-05 N 193 Nt 30 ok True margin 4.77 r 1.9e-05 0.2s
21 12.546518 332.976 Dd 6 M 6.53e+04 eps_t 1.1e-04 N 172 Nt 30 ok True margin 5.49 r 1.2e-04 0.1s
22 12.376943 348.111 Dd 9 M 2.10e+05 eps_t 4.5e-05 N 195 Nt 30 ok True margin 5.24 r 4.4e-05 0.2s
23 12.604187 394.557 Dd 6 M 6.53e+04 eps_t 8.2e-05 N 209 Nt 30 ok True margin 5.80 r 1.1e-04 0.2s
24 12.287961 428.306 Dd 11 M 3.76e+05 eps_t 3.9e-05 N 240 Nt 30 ok True margin 4.03 r 2.8e-05 0.2s
25 12.142572 441.308 Dd 22 M 2.88e+06 eps_t 5.7e-06 N 297 Nt 30 ok True margin 3.16 r 3.8e-06 0.2s
26 12.074279 456.975 Dd 42 M 1.96e+07 eps_t 8.7e-07 N 371 Nt 100 ok True margin 3.33 r 5.6e-07 0.3s
27 12.068207 474.239 Dd 46 M 2.58e+07 eps_t 1.1e-06 N 379 Nt 100 ok True margin 4.20 r 5.9e-07 0.3s
28 12.689062 503.666 Dd 5 M 3.88e+04 eps_t 1.2e-04 N 256 Nt 30 ok True margin 6.00 r 1.7e-04 0.2s
29 12.37942 518.696 Dd 9 M 2.10e+05 eps_t 5.2e-05 N 287 Nt 30 ok True margin 5.82 r 4.9e-05 0.2s
30 12.015744 532.493 Dd 197 M 1.99e+09 eps_t 1.9e-08 N 635 Nt 100 ok True margin 3.53 r 8.5e-09 0.4s
31 12.631612 565.521 Dd 5 M 3.88e+04 eps_t 1.5e-04 N 280 Nt 30 ok True margin 5.34 r 1.9e-04 0.2s
32 12.217069 595.061 Dd 15 M 9.32e+05 eps_t 1.8e-05 N 358 Nt 30 ok True margin 4.26 r 1.3e-05 0.3s
33 12.368802 612.944 Dd 9 M 2.10e+05 eps_t 4.3e-05 N 336 Nt 30 ok True margin 3.71 r 4.0e-05 0.3s
34 12.320116 628.565 Dd 10 M 2.85e+05 eps_t 3.2e-05 N 358 Nt 30 ok True margin 4.17 r 3.0e-05 0.3s
35 12.441199 674.903 Dd 8 M 1.49e+05 eps_t 3.9e-05 N 373 Nt 30 ok True margin 3.41 r 4.4e-05 0.3s
36 12.267973 703.69 Dd 12 M 4.85e+05 eps_t 2.2e-05 N 412 Nt 30 ok True margin 3.38 r 1.8e-05 0.3s
37 12.149538 720.518 Dd 21 M 2.51e+06 eps_t 7.5e-06 N 474 Nt 30 ok True margin 3.54 r 4.6e-06 0.3s
38 12.557527 750.345 Dd 6 M 6.53e+04 eps_t 1.6e-04 N 358 Nt 30 ok True margin 3.01 r 1.3e-04 0.3s
39 12.304025 765.368 Dd 11 M 3.76e+05 eps_t 3.0e-05 N 436 Nt 30 ok True margin 4.13 r 2.6e-05 0.3s
40 12.214307 783.608 Dd 15 M 9.32e+05 eps_t 1.3e-05 N 483 Nt 30 ok True margin 3.67 r 1.0e-05 0.3s
41 12.112762 799.576 Dd 28 M 5.89e+06 eps_t 2.4e-06 N 580 Nt 100 ok True margin 3.13 r 1.7e-06 0.4s
42 12.082076 812.504 Dd 38 M 1.46e+07 eps_t 1.1e-06 N 637 Nt 100 ok True margin 3.56 r 7.7e-07 0.5s
43 12.086639 845.422 Dd 36 M 1.24e+07 eps_t 1.2e-06 N 658 Nt 100 ok True margin 3.52 r 8.6e-07 0.5s
44 12.226156 860.335 Dd 14 M 7.61e+05 eps_t 1.9e-05 N 514 Nt 30 ok True margin 3.84 r 1.4e-05 0.4s
45 12.696351 875.011 Dd 5 M 3.88e+04 eps_t 1.3e-04 N 428 Nt 30 ok True margin 3.77 r 1.6e-04 0.3s
46 12.068849 894.038 Dd 46 M 2.58e+07 eps_t 1.5e-06 N 683 Nt 100 ok True margin 3.65 r 6.7e-07 0.5s
47 12.238016 908.466 Dd 14 M 7.61e+05 eps_t 2.6e-05 N 521 Nt 30 ok True margin 3.55 r 1.6e-05 0.4s
48 12.081058 921.856 Dd 39 M 1.58e+07 eps_t 8.1e-07 N 743 Nt 100 ok True margin 3.23 r 6.1e-07 0.5s
49 12.276722 955.325 Dd 12 M 4.85e+05 eps_t 3.6e-05 N 530 Nt 30 ok True margin 3.04 r 2.2e-05 0.4s
50 12.388193 984.375 Dd 8 M 1.49e+05 eps_t 4.8e-05 N 530 Nt 30 ok True margin 3.47 r 4.9e-05 0.4s
```

Zero #17 (Re ≈ 12.0027) fails with Nt ≤ 100 (the τ tail 6/(25·100⁵) ≈ 2.4·10⁻¹¹ is above ε/4); with Nt = 170 the margin is 3.24 (Nt = 150 gives only 1.1). `leech_m3p_dryrun.py` tries Nt = 30, 100, 170 in this order; the other 50 certificates are byte-identical to the first run without 170.

## Build

Plain `lean` (no lake) at the pin, `-j1`, `ulimit -v 40 GB`, `taskset -c 1-6`, `nice -n 19`, `ionice -c3`, one Lean process at a time (`flock`). All rc = 0, no warning, no error. Wall time (s):

| File | zeros | s |
|---|---|---|
| `LeechZeroGen` | — | 157 |
| `LeechZeroGen2` | — | 33 |
| `LeechZeros51_A` | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 143 |
| `LeechZeros51_B` | 9, 10, 11, 12, 13, 14 | 162 |
| `LeechZeros51_C` | 15, 16, 18, 19, 20 | 143 |
| `LeechZeros51_D` | 21, 22, 23, 24 | 161 |
| `LeechZeros51_E` | 25, 26, 27 | 328 |
| `LeechZeros51_F` | 28, 29 | 133 |
| `LeechZeros51_G` | 31, 32, 33 | 294 |
| `LeechZeros51_H` | 34, 35, 36 | 367 |
| `LeechZeros51_I` | 37, 38 | 306 |
| `LeechZeros51_J` | 39, 40 | 346 |
| `LeechZeros51_M` | 45 | 165 |
| `LeechZeros51_Z17` | 17 | 234 |
| `LeechZeros51_Z30` | 30 | 240 |
| `LeechZeros51_Z41` | 41 | 198 |
| `LeechZeros51_Z42` | 42 | 231 |
| `LeechZeros51_Z43` | 43 | 251 |
| `LeechZeros51_Z44` | 44 | 159 |
| `LeechZeros51_Z46` | 46 | 272 |
| `LeechZeros51_Z47` | 47 | 163 |
| `LeechZeros51_Z48` | 48 | 331 |
| `LeechZeros51_Z49` | 49 | 172 |
| `LeechZeros51_Z50` | 50 | 173 |
| `LeechZeros51` |  | 24 |
| `LeechTau170` |  | 166 |
| `LeechZeroGen3` |  | 245 |

Total ≈ 5597 s ≈ 93 min (< 2 h); largest file 367 s (< 10 min). Peak RSS: about 18 GB for the old (non-split) form at N = 683 (an earlier `M` with zeros 45 + 46, now in `scratchpad/stale`), hence the split form for N > 500; the split files peak at about 10.5 GB.

Negative controls (`/mnt/data/xdev-cache/leech-olean/mutants_m3p/`): control file with zero #0 alone: rc = 0 (10 s); Ed × 1000 (ε 1000 times smaller): kernel rejects `certOK`; centre shifted by 10⁻⁴: kernel rejects `certOK`; one bit of the literal ball for Z(c) of zero #44 changed: kernel rejects `pointOK`. 3/3 mutants fail.

## `#print axioms`

`/mnt/data/xdev-cache/leech-olean/AuditM3p.lean`: `#print axioms` on every `theorem` of the 27 new Lean files (171 theorems, including the 51 `zero<k>`). 168 give `[propext, Classical.choice, Quot.sound]`; the others:

```
'FrustratedOptimality.ZeroGen.getD_take' depends on axioms: [propext]
'FrustratedOptimality.ZeroGen.eq_of_ballEq' depends on axioms: [propext]
'FrustratedOptimality.Zeros51.boxes_length' does not depend on any axioms
```

Main ones, verbatim:

```
'FrustratedOptimality.ZeroGen.zero_of_cert' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroGen.zero_of_cert2' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroGen.tau_eq3' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroGen.zero_of_cert3' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zeros51.boxes_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zeros51.leech_LSeries_zeros_M3p' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zeros51.leech_LSeries_zero_F6' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zeros51.leech_LSeries_zero_re_gt_F6' depends on axioms: [propext, Classical.choice, Quot.sound]
```

`grep` for `sorry`, `admit`, `native_decide` (outside comments), `axiom`, `opaque`, `unsafe`, `implemented_by`, `extern`, `set_option`: no hit in code.

## Left open

- Square form of F1-bis/F5 (exactly one zero per square of half-side 0.01): statement choice for Xav; would need Rouché/argument principle (I5/I6) or a covering argument.
- Completeness of the list (no other zero with Re s > 12, Im s < 985): not attempted.
- The F6 statement is an existence statement (sup Re ≥ 12.6961 over the zeros), not an upper bound.
- `ROADMAP_LEECH.md` / `LEECH_TOOLS.md` still say M3′ open: not edited by the producer; update after review.
- **Independent verification requested** (other agent or Xav): fresh rebuild of the 27 files, `leanchecker`, rerun of `AuditM3p.lean`, own mutants, and an independent Arb check that each disk contains a zero of Z(s) (e.g. `x.zeta()` Newton from the centre).
