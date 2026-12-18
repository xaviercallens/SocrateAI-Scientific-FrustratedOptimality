# F21 VERIFY (2026-12-18, independent verifier)

Verifier: Claude (Fable 5.2), a separate session that wrote nothing in F21. Target: `RESULT.md` at `35144c8`, protocol
`PREREG.md` (tags `prereg/F21` = `608217b`, `prereg/F21-b` = `d9af269`). No tier is promoted here; nothing was committed,
pushed or tagged by the verifier. Scripts and outputs: `verify/`.

## Verdict: **accept_with_notes**

Every number of run 2 is reproduced (bit-identical re-run from a fresh clone, and independent mpmath/numpy
recomputation); the formula Z_h, the four criteria and their monotonicity are correct; no counter-example was found.
The notes concern wording in `RESULT.md` (N2-N5), two impossible clock times in `PREREG.md`/`LOG.md` (N6), and one
finding the producer missed that makes Part B much stronger for h ≥ 5 (N1, verifier's own, uncertified).

## 1. Provenance

| Check | Result |
|---|---|
| Tags on origin (`git ls-remote --tags origin 'prereg/F21*'`) | `prereg/F21` → `608217b`, `prereg/F21-b` → `d9af269`; `main` → `35144c8` |
| Prereg before run 1 | commit `608217b` 11:53:59, `E1/start.txt` 11:53:59, `f21_e1.py` mtime 11:53:21, `e1_output.txt` finished 11:59:18 (314 s). Same second: order inside it not provable, but the first output is 5 min later |
| Addendum + `f21_e1b.py` before run 2 | commit `d9af269` 12:00:51, `start_e1b.txt` 12:00:51, output finished 12:06:42 (346 s) |
| Code difference between the two scripts | 2 lines: docstring and the ladder `((1e-3,16),(1e-4,16),(1e-5,16))` → `((1e-3,64),(1e-3,256),(1e-4,256))` |
| PREREG between the tags | append-only (§7 added, 0 lines deleted); PREREG and both scripts unchanged from `prereg/F21-b` to `HEAD` |
| `SHA256SUMS` for the 15 F21 files | all OK |
| Run 1 disclosed | yes: `e1_output.txt` committed, C1 failure and 2/3 HA1 failures stated in PREREG §7, LOG and RESULT |
| Seen-before-addendum disclosed | yes (Part B and "no candidate for h ≥ 3") |
| Part B, run 1 vs run 2 | identical lines (diff of the `B:` and `A: h=` lines modulo timings: empty) |

**Is the addendum a legitimate fix?** Yes. (a) The argument-principle routine cannot give a false positive whatever the
ladder: it returns a winding only if every segment ball has an Arb enclosure of Z that excludes 0 (a convex set without
0, so the principal argument of Z(b)/Z(a) is the true variation). A finer ladder can only turn "undecided" into
"decided". (b) A preregistered control (C1, a zero proved in Lean) failed, and the PREREG rule "any failure: code
wrong, no verdict" was applied. (c) The diagnosis is confirmed by `verify/v5_contour_closure.py`: at C1, first bottom
segment, |Z(mid)| = 0.027 and the enclosure radius is 0.021 with 16 segments (marginal), 0.0052 with 64. PREREG §7 quotes
"≈ 0.05"; same order, the exact figure depends on the segment. (d) Search, hypotheses and Part B are untouched; Part B
does not call the routine. The lightweight tags carry no date of their own; ordering rests on the commit dates.

## 2. The formula Z_h (from first principles, `verify/v1_theta.py`, exact integers, own τ from the recursion
m·c(m) = −24 Σ σ₁(k) c(m−k))

- M₁₂ = ⟨E₁₂, Δ⟩, E₁₂ = 1 + (65520/691) Σ σ₁₁(n) qⁿ (−2k/B_k with B₁₂ = −691/2730, checked). Constant term 1 and
  coefficient of q equal to the number of roots give θ = E₁₂ + (N_roots − K)Δ; Σ σ₁₁(n) n^{-s} = ζ(s)ζ(s−11). Correct.
- N_roots = 24h: checked on the 23 root systems (rank 24, one Coxeter number per system, Σ roots = 24h), which give
  exactly the producer's list of 24 values and 19 distinct h.
- a_h(n) compared for n ≤ 12 with theta series built independently: E8³ = E₄³ (1 + 720q + 179280q² + …); Leech
  (0, 196560, 16773120, 398034000); D24⁺ from (θ₃²⁴ + θ₄²⁴ + θ₂²⁴)/2 (1104 roots); the Niemeier lattice D12² from its
  glue code {(0,0),(s,v),(v,s),(c,c)} (528 roots); A1²⁴ glued by the binary Golay code (48 roots). All match.
- a_h(n) is an integer ≥ 0 for all 19 h and n ≤ 3000.

## 3. Re-run from a fresh clone

```
git clone --branch prereg/F21-b https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality clone   # d9af269
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 1800 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I clone/experiments/F21_niemeier/E1/f21_e1b.py out.json
```
rc 0, 343.3 s. `out.json` is **byte-identical** to `E1/e1b_results.json` (sha256 `aff8e1d9…666f4e`); stdout identical to
`E1/e1b_output.txt` after removing the `[..s]` timings. Copies: `verify/rerun_output.txt`, `verify/rerun_results.json`.

## 4. Independent recomputation (`verify/v2_zeros_U.py`, mpmath 50 digits, 3000-term series, own τ)

Newton on Z_h with the analytic derivative, started at the producer's centre + (0.004 − 0.003i), i.e. outside the
square. Winding = sum of 64 argument increments on the producer's square. "Rouché" = max over the 64 boundary points of
|Z(s) − Z′(ρ)(s − ρ)| / |Z′(ρ)(s − ρ)| (must be < 1).

| h | producer centre | verifier zero ρ | |ρ − centre| | |Z′(ρ)| | winding | Rouché |
|---|---|---|---|---|---|---|
| 0 (C1) | 12.3840149465 + 23.3299595748 i | 12.38401494645008 + 23.32995957480583 i | 5.0e-11 | 19.80 | 1 | 0.0014 |
| 2 | 12.366224027678609 + 14.008192766624866 i | 12.36622402767861 + 14.00819276662487 i | 9.0e-16 | 37.02 | 1 | 0.0006 |
| 2 | 12.0487729928454 + 49.441283194600246 i | 12.0487729928454 + 49.44128319460025 i | 9.4e-16 | 35.27 | 1 | 0.0014 |
| 2 | 12.192354941527364 + 95.01424491414078 i | 12.19235494152737 + 95.01424491414078 i | 4.5e-15 | 29.21 | 1 | 0.0006 |
| 2 | 12.436035142558033 + 1083.4179207316556 i | 12.43603514255803 + 1083.417920731656 i | 5.2e-15 | 36.54 | 1 | 0.0005 |
| 2 | 12.372720460902466 + 946.9446230940662 i | 12.37272046090247 + 946.9446230940662 i | 3.2e-14 | 39.13 | 1 | 0.0007 |
| 0 | 12.726345226155058 + 1401.9757059715387 i | 12.72634522615506 + 1401.975705971539 i | 7.3e-14 | 23.54 | 1 | 0.0019 |
| 0 | 12.696350753612004 + 875.0112421358893 i | 12.696350753612 + 875.0112421358894 i | 8.1e-14 | 22.56 | 1 | 0.0019 |
| 0 | 12.69440630179926 + 1045.8970643065265 i | 12.69440630179926 + 1045.897064306527 i | 5.6e-14 | 22.52 | 1 | 0.0019 |

All nine zeros lie in the producer's squares (half-side 1e-3), are simple (|Z′| between 19 and 40, |Z(ρ)| < 1e-46, and
< 2e-20 with a 2000-term series), winding 1 to 20 digits; the C3 square has winding 0 (8e-55).

U(h), own evaluation of ζ, L(Δ, σ), m, M on the grid 12 + k/1000 (bisection, then k and k − 1 checked): **all 19 values
of U and every "first σ" of every criterion printed by the producer agree** (e.g. h = 0: i0 at 13.412; h = 2: ii
12.582, i 13.178; h = 3: ii 12.199, i 12.893; h = 4: ii 12.008, i 12.723; h = 8: i 12.413; h = 46: i 12.083, iii 12.102).
Smallest margins at U: h = 5 (1.0e-4 in m − |w|), h = 4 (2.2e-4), h = 2 (2.6e-4); they are negative at U − 0.001.
Monotonicity of m, M, Z_h(σ), 2^σ Z₀(σ) holds on 56 grid samples.

## 5. Proofs of PREREG §3 (read line by line)

- **Z = 0 ⇔ G = w_h**: needs L(Δ, s) ≠ 0 for Re s > 12 (absolutely convergent Euler product for σ > 13/2). Fine.
- **(i)** |Z_h(s)| ≥ 24h − Σ_{n≥2} a_h(n) n^{-σ} = 48h − Z_h(σ): correct once a_h(n) ≥ 0 for **all** n. Two reasons:
  (1) a_h(n) counts vectors of norm 2n of a lattice that exists for each of the 19 h (Niemeier's classification;
  literature, not re-read by me); (2) elementary, independent of lattices: |τ(n)| ≤ d(n) n^{11/2} ≤ 2n⁶ (Deligne) and
  |24h − K| ≤ 24·46 − K < 1010 give a_h(n) ≥ K n¹¹ − 2020 n⁶ > 0 for n ≥ 2 (n⁵ ≥ 32 > 21.3). Z_h(σ) is then decreasing,
  so the criterion propagates to σ ≥ σ0.
- **(i0)** |Z₀(s)| ≥ 2a(2)2^{-σ} − Z₀(σ) (a(1) = 0). Monotonicity is not written in the PREREG; it holds: the condition is
  2^σ Z₀(σ) < 2a(2) and 2^σ Z₀(σ) = a(2) + Σ_{n≥3} a(n)(2/n)^σ decreases.
- **(ii)** |1 − p^{-s}|^{-1} ≥ (1 + p^{-σ})^{-1} and Π_p (1 + p^{-x})^{-1} = ζ(2x)/ζ(x) for x = σ and x = σ − 11 > 1;
  |L_p(s)| ≤ (1 − p^{11/2−σ})^{-2} by |α_p| = |β_p| = p^{11/2}. So |G| ≥ m; each factor of m is increasing. Correct.
- **(iii)** |ζ(s)| ≤ ζ(σ), |L_p(s)| ≥ (1 + p^{11/2−σ})^{-2}, product (ζ(2σ−11)/ζ(σ−11/2))². So |G| ≤ M; ζ(x)/ζ(2x) =
  Π(1 + p^{-x}) and ζ are decreasing. Correct.
- **Code vs proof**: the series tail 2N^{7−σ}/(σ−7) follows from |τ(n)| ≤ 2n⁶; `sig_min` is below the real part of every
  ball; Arb comparisons are true only when certified; the polygon is exactly closed in floating point (corner gap 0 on
  all 80 sides, `verify/v5`); `re_lower_bound = re − hs` is the left edge actually used.

**Attempts to break them** (`verify/v3_sample.py`, own numpy code with own Euler-Maclaurin ζ; 35 lines σ ∈ [12.0005,
13.412] including every U(h), t = 0.02k ≤ 1500, 2.6 million points): 0 violation.
- m(σ) ≤ min|G| and max|G| ≤ M(σ) on every line (e.g. σ = 12.008: 0.0127 ≤ 0.2979, 46.9 ≤ 128.6; σ = 12.582:
  0.4940 ≤ 0.5471, 2.344 ≤ 2.373; σ = 13.412: 0.7498 ≤ 0.7628, 1.381 ≤ 1.390).
- (|Z_h(s)| − bound(σ))/Z_h(σ) ≥ 0.0118 over all lines, t and h (criterion i/i0 inequality).
- On the lines σ ≥ U(h): min_t |G − w_h| stays away from 0 for every h (closest: h = 2, 0.054 at σ = 12.582, t = 1083.42,
  just above the certified zero 12.436 + 1083.418i; h = 0: 0.071 at σ = 13.412).
- Per-prime inequalities for p ≤ 3000 on 2880 phases: slack ≥ −2.2e-16 (rounding).

## 6. The "Reading" section and the by-product

- **Sound for h ≥ 4, and it can be made a criterion (N1).** On all 35 lines, t ≤ 1500: arg G ∈ [−1.54, +1.34], never
  near ±π (the extreme −1.535 is at t → 0, the pole of ζ(s − 11)). Σ_{p ≤ 2·10⁶} arcsin(1/p) = 2.9685 < π: even at
  σ = 12 a zero with w_h < 0 needs the phases of more than 148 933 primes aligned. "Astronomical height" is fair.
- **Sound for h = 3 at t ≤ 1500, overstated beyond.** min |G| over t ≤ 1500 is 0.2939 (σ = 12.0005, t = 1083.24) and
  grows with σ; a zero for h = 3 needs |G| = 0.2407; closest approach min |G − w₃| = 0.058. So no h = 3 zero is expected
  below t = 1500 (numerical, not certified; the strip 12 < σ < 12.0005 is not sampled). But 0.294 against 0.241 is not an
  astronomical gap: with 1/|ζ(1+it)| growing like log log t, a rough extrapolation (mine, heuristic) puts such zeros
  around t ~ 10⁵-10⁷. The arcsin argument does not apply to h = 3 (w₃ > 0). See N3.
- **"Three Drive estimates refuted as sup Re ρ"**: logically correct (no zero with Re s ≥ U(h) < σ*, so sup Re ρ ≤ U(h)),
  under two conditions to state: the criteria proofs are hand proofs (checked here, tier still C), and the Drive σ* is
  the supremum of real parts for the same Z_h; the Drive document is not in the repo and I could not read it. See N1:
  five more values fall under the same argument.
- **Leech by-product**: correct. ρ = 12.72634522615506 + 1401.975705971539i recomputed independently, simple, inside the
  certified square; left edge 12.725345… ≥ 12.7253. The second zero is F1's #45 (`certify_1000_output.txt`:
  12.6963507536 + 875.0112421359i). 12.7253 < 13.412: consistent with the certified bound. See N4 for "12.68635".

## 7. Mutants (`verify/v2_zeros_U.py`, part C): does the comparison catch a wrong formula?

| Mutant | zero squares (C1 h = 0, HA1 h = 2) | U for h = 0, 2, 3, 4, 8, 46 |
|---|---|---|
| sign of the Δ coefficient | both caught (winding 0, |Z| = 190, 94 at the centres) | caught for 0, 2, 8, 46; **not for 3, 4** |
| K → 691/65520 | h = 2 caught; **h = 0 not** | caught for 2, 3, 4, 8, 46 (all 12.001); **not for 0** |
| ζ(s − 12) for ζ(s − 11) | both caught | all six caught |
| 12h roots for 24h | h = 2 caught; **h = 0 not** | caught for 2, 3, 4, 8, 46; **not for 0** |

The misses are equivalent mutants, not blind spots: for h = 0, Z₀ = K(ζζ − L) and K is a global factor, and 12·0 = 24·0;
criterion (ii) depends on |w_h| only, which a sign flip of the Δ term leaves unchanged. Each mutant is caught by at
least five comparisons.

## 8. Notes

- **N1 (finding, verifier's own, NOT certified, tier C).** For w_h < 0 (h ≥ 4) there is a fourth criterion, the exact
  form of the Reading: a continuous argument of G on Re s = σ satisfies
  |Θ| ≤ A(σ) := Σ_p [arcsin(p^{11−σ}) + arcsin(p^{−σ}) + 2 arcsin(p^{11/2−σ})] (sum of principal logarithms of the Euler
  factors, each |arg(1 − z)| ≤ arcsin|z|), A is decreasing, and A(σ0) < π forces G(s) ∉ (−∞, 0) for Re s ≥ σ0.
  `verify/v4_arg_criterion.py` (mpmath prime zeta, floats): A(12.034) = 3.1624, **A(12.035) = 3.1346 < π**. If confirmed
  in Arb this gives U(h) ≤ 12.035 for every h ≥ 5 instead of 12.083 to 12.525 (h = 4 keeps 12.008), and the Drive values
  for h = 5, 6, 7, 8, 12 (12.167 to 12.177) are then above a zero-free bound too. The U column for h ≥ 5 in RESULT is
  therefore an artefact of the three criteria, not a profile of the family. A new round (preregistration, Arb) is needed
  before any of this is stated as a result.
- **N2 (wording, RESULT "Reading" line 1).** "h = 0 and 2 are ordered 12.73 > 12.44 by certified zeros": two lower
  bounds order nothing. The ordering sup Re ρ(Leech) > sup Re ρ(A1²⁴) is nevertheless established by this run, through
  Lo(0) = 12.7253 > U(2) = 12.582. Say that.
- **N3 (overclaim, RESULT "Reading").** "positive w not too small (h = 0, 2) is reached at low height; the rest needs
  astronomical height" lumps h = 3 with h ≥ 4. Nothing here shows astronomical height for h = 3 (section 6).
- **N4 (precision).** "largest left edge so far 12.68635": for the same zero the Lean theorem
  `leech_LSeries_zero_re_gt_F6` already gives Re s > 12.6961 (`LL.md`, D1). The new zero is still to the right.
- **N5 (wording).** "A3⁸ has the smallest U of the family" is true of the table, but U depends on the criteria and the
  grid; with N1 the gap to the other h shrinks to 12.008 against 12.035. It says nothing on which h has the smallest
  sup Re ρ, as RESULT itself notes ("undecided for the 16 other values").
- **N6 (rule 4, no invented numbers).** PREREG §7 is dated "~12:25 CET" and LOG gives the diagnosis at "~12:20", but
  both are inside commit `d9af269` of 12:00:51 (run 1 ended 11:59:18, so the diagnosis and the addendum took about 90 s).
  The order of events is not affected; the clock times should be corrected in a dated erratum, not by editing §7.
- **N7 (scope of my checks).** Independent recomputation is floating point, not a second certificate; the Arb logic was
  reviewed, not re-implemented. The existence of the 24 lattices and Deligne's bound are taken from the literature.
  The Drive document and its script were not available to me.
- **N8.** HA2 (a certified h = 3 zero) is not met and is reported as such; HB-min is reported undecided for 16 values.
  No tier promoted by the producer. No other overclaim found.

## Commands (verifier)

```
python3 -I verify/v1_theta.py verify/tau_3000.json                                                  # 4 s
venv-arb/bin/python3 -I verify/v2_zeros_U.py verify/tau_3000.json E1/e1b_results.json verify/v2.json     # 341 s
python3 -I verify/v3_sample.py verify/tau_3000.json E1/e1b_results.json verify/v3.json              # 153 s (numpy)
venv-arb/bin/python3 -I verify/v4_arg_criterion.py                                                  # 5 s
venv-arb/bin/python3 -I verify/v5_contour_closure.py verify/tau_3000.json E1/e1b_results.json       # 2 s
```
All under `taskset -c 2,3 nice -n 19`, one at a time, the long ones behind the `flock`; total compute about 15 min
including the 343 s re-run. Outputs: `verify/v1_output.txt` … `v5_output.txt`, `v2.json`, `v3.json`.
