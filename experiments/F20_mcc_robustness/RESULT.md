# F20 RESULT, round 1 (2026-12-18, producer report)

Producer: Claude. **Not independently verified** (producer ≠ verifier). No tier is promoted here; the reachable tier
after verification is B (Arb point values) for the 120 listed points only. Protocol: `PREREG.md` §6, frozen at tag
`prereg/F20` before the run. Run: `LOG.md`. Raw output: `E1/e1_output.txt`, `E1/e1_results.json`.

**Question.** Add a third scale to the self-dual two-Gaussian potential: T = T_a + δ·T_b (a > a_c, 1 < b < a_c, δ ≥ 0).
How large can δ get before m.c.c. (i) stops beating FCC/BCC (δ_FB), (ii) stops being a strict local minimiser (δ_loc)?

## Controls: all pass

| Control | Result |
|---|---|
| C1, δ = 0 reproduces F9-H2 at a = 12 (D = 9.804381e-21; Hessian/(T−2) = 13.6193, 657.719, 1945.15) | pass |
| C2, b ↔ 1/b identity for D and the five diagonal Hessian entries, b = 2, 5 (Arb balls) | pass |
| C3, off-diagonal Hessian entries and gradient at m.c.c. below 1e-60 relative, at all 25 scales | pass |
| C4, Bain second derivative of T_12 + δT_3 by finite differences of the certified theta (independent of `hess.py`) | +3.758e-20 at 0.99·δ_loc, −3.758e-20 at 1.01·δ_loc: pass |

## H-meta (main): holds at all 120 points

M1 (falsified) = 0, M2 (undecided) = 0. At every grid point, upper(δ_FB) < lower(δ_loc): for every δ in the window
(δ_FB, δ_loc), m.c.c. is a certified strict local minimiser among covolume-one lattices but FCC and BCC have lower
energy, i.e. at these points m.c.c. is **metastable before it is destabilised**. **This is a grid property, not a property of the family: the verifier showed it fails for a ≳ 48.33 (see the correction below and `VERIFY.md` §4b).** When finite, δ_loc is always reached in the Bain
direction; for b ∈ {10, 10.5, 10.7} (b > a_h = 9.861…) the Hessian of T_b at m.c.c. is positive definite, so δ_loc = +∞.

Ratio δ_FB/δ_loc (window margin; < 1 means H-meta holds):

| a \ b | 1 | 1.5 | 2 | 3 | 4 | 6 | 8 | 9 | 9.5 | 9.8 | ≥10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10.8 | 0.053 | 0.053 | 0.052 | 0.052 | 0.051 | 0.048 | 0.040 | 0.029 | 0.017 | 0.004 | 0 (δ_loc = ∞) |
| 11 | 0.202 | 0.200 | 0.199 | 0.197 | 0.195 | 0.184 | 0.152 | 0.111 | 0.065 | 0.014 | 0 |
| 12 | 0.526 | 0.523 | 0.519 | 0.515 | 0.510 | 0.479 | 0.398 | 0.289 | 0.170 | 0.038 | 0 |
| 13 | 0.643 | 0.639 | 0.634 | 0.629 | 0.623 | 0.585 | 0.486 | 0.353 | 0.207 | 0.046 | 0 |
| 16 | 0.757 | 0.753 | 0.746 | 0.741 | 0.734 | 0.689 | 0.572 | 0.416 | 0.244 | 0.054 | 0 |
| 20 | 0.794 | 0.789 | 0.783 | 0.777 | 0.769 | 0.723 | 0.600 | 0.436 | 0.256 | 0.057 | 0 |
| 24 | 0.807 | 0.803 | 0.796 | 0.790 | 0.782 | 0.735 | 0.610 | 0.443 | 0.260 | 0.058 | 0 |
| 30 | 0.827 | 0.823 | 0.816 | 0.810 | 0.802 | 0.754 | 0.625 | 0.454 | 0.267 | 0.059 | 0 |

(Columns 1.25 and 5 are in `E1/e1_output.txt`.) M3 = max ratio = 0.827, at (a, b) = (30, 1): the margin is smallest
at large a and at b = 1.

## H-scale (secondary): FALSIFIED as stated

The absolute spread of δ_FB over the grid is 1.7e45 (> 1e10, as predicted), but the spread of the normalised
threshold δ_FB·(T_b(mcc) − 2)/(T_a(mcc) − 2) is 4.5e4 (from 0.028 at (10.8, 6) to 1259 at (30, 10.7)), **not below
1e3**. The prediction was extrapolated from a = 12 only (it02 column); the normalisation removes about 41 of the 45 orders
of magnitude, but the remaining spread comes from a (D(a)/(T_a − 2) grows from about 1e-3 at a = 10.8 to order 1 at
a = 30) and from b → a_c (D(b) → 0). So "the fragility is a scale mismatch" is supported only qualitatively; the
preregistered quantitative form fails, and is reported as failed.

## Observation made after the run (not preregistered, exact algebra, Tier C until checked)

When δ_loc is reached in the Bain direction (all finite cases here), the ratio factorises:
δ_FB/δ_loc = g(a)/g(b), with g(c) = D(c)/h_Bain(c) (h_Bain = Bain entry of the Hessian of T_c at m.c.c.; for b < a_h
both D(b) and h_Bain(b) are < 0, so g(b) > 0). The table is indeed a product of a row factor and a column factor. Hence
H-meta for ALL a > a_c and ALL b ∈ (1/a_h, a_h) would be equivalent to (provided, for all such a and b, H_a stays PD, D(b) < 0 and the non-Bain entries of H_b stay > 0 — checked only at grid points) **sup_{a > a_c} g(a) < inf_{1/a_h < b < a_h} g(b)**, two
one-variable statements. Since T_{1/b} = b^{3/2}T_b, g(1/b) = g(b), so b = 1 is a critical point of g in log b; the grid
says inf g(b) is near b = 1 and that g(a) increases with a (ratio 0.053 → 0.827). ~~Whether lim_{a→∞} g(a) < g(1) … is the open point~~ — **refuted by the verifier, see below.**

## Correction after verification (2026-12-18, from `VERIFY.md` §4b; exploratory, mpmath floating point, not Arb)

The producer's open point is answered **negatively**. g(a) has no finite limit: it grows exponentially (0.0041 at
a = 30, 0.0061 at 60, 0.77 at 200, 6.2e3 at 400), because T(FCC) = θ_FCC + θ_BCC contains BCC, whose squared minimal norm
3·2^{2/3}/4 = 1.1906 is below m.c.c.'s (2√2 + 2)/4 = 1.2071, so D(a)/(T_a − 2) grows like e^{πa·0.0165} while
h_Bain/(T_a − 2) grows like a². The ratio δ_FB/δ_loc reaches 1 at b = 1 for a* ∈ [48.3295, 48.3296], and H-meta fails
(computed directly, not via the factorisation) at (50, 1), (60, 1), (60, 3), (100, 9). There, as δ grows, m.c.c.
becomes a Bain saddle while it still beats FCC/BCC, so a Bain-path BCT lattice beats it first.

So the reading "m.c.c. stops being the global winner before it stops being a local minimum" is **false for the
family** and true only on the preregistered window a ≤ 30 (where it holds at all 120 points). The commit title of
`59856cc` ("m.c.c. metastable before destabilised") overstates in the same way; it is corrected here rather than by
rewriting history. The planned round 2 (certify g on intervals plus a bounded large-a tail) is withdrawn as designed:
the natural object is now the crossover curve a*(b), above which the order of the two thresholds reverses.

Producer's lesson: the extrapolation "g(a) increases slowly, the limit is probably below g(1)" was written from 8
values of a without checking the shortest-vector asymptotics, which a one-line computation settles.

## What this says and does not say

- Says (Tier B after verification): at the 120 listed points, for the perturbation f_a + δ·f_b among lattices, there
  is a non-empty window of δ where m.c.c. is a strict local minimiser that loses to FCC/BCC.
- Does not say: anything between grid points; anything for b ≥ a_c, non-self-dual or alternating-sign perturbations
  (round 2 of the PREREG), non-lattice periodic sets; that δ_FB is the true global flip threshold (it is an upper
  bound: another lattice could win earlier).
- No novelty claim. Related, cited: Bétermin-Petrache arXiv:1806.02233 (Question 1.6, 2D); F11-E3 (f_{a,u}); F15-N
  (configuration-side stability).

**Verification request.** An independent verifier should re-run `E1/f20_e1.py` from a fresh clone at tag
`prereg/F20`, recompute δ_FB and δ_loc at a sample of points with independent code (e.g. mpmath theta sums and finite
differences, not `hess.py`), check the factorisation algebra, and write `VERIFY.md`. Tier decisions are Xav's.

---

# F20 RESULT, round 2 (2026-12-18, producer report, not independently verified)

Protocol: `PREREG.md` §7 (tag `prereg/F20-r2`) and addendum §7b (tag `prereg/F20-r2b`, written after the §7 run
timed out, before any re-run). Outputs: `E2/e2_output.txt` (§7 run, timeout after Part A, no JSON),
`E2/e2b_output.txt`, `E2/e2b_results.json`. No tier promoted; reachable after verification: B at the listed points and
brackets.

**Controls.** C1 (R(30, 1) = 0.827339029022298, round 1) pass in both runs. C3 (independent of `hess.py`) pass: at
(60, 1), δ = (δ_loc + δ_FB)/2, the Bain second derivative of T_60 + δT_1 at m.c.c. is −4.792e-96 < 0 while
T(FCC) − T(mcc) = +2.375e-98 > 0. (The Arb ball encloses the finite-difference quotient at h = 1e-25, not the derivative itself, and the sign also follows from δ_loc < δ < δ_FB; so C3 is a consistency check, not an independent certificate that m.c.c. is a Bain saddle there.)

**Part A, H-fail: holds 4/4** (from the §7 run). R = δ_FB/δ_loc certified: 1.0264776 at (50, 1), 1.2322635 at (60, 1),
1.2057146 at (60, 3), 1.9588457 at (100, 9) (all ≥ 1, H_a PD and D(a) > 0 there); reference points 0.8966190 at
(40, 1) and 0.2563329 at (100, 9.8) (< 1). The verifier's floating-point values are confirmed to all printed digits.

**Part B (§7 version: uniqueness via interval covers): withdrawn**, not run to completion (timeout; see §7b).

**B1, existence of the crossover: 7/7.** R − 1 changes sign in a certified bracket of width 8.1e-5, with H_a PD and
D(a) > 0 certified on the whole bracket, so a crossing a*(b) lies in it:

| b | 1 | 2 | 3 | 6 | 9 | 9.5 | 9.8 |
|---|---|---|---|---|---|---|---|
| a*(b) ∈ | [48.329487, 48.329568] | [49.228225, 49.228306] | [49.727569, 49.727650] | [53.968587, 53.968668] | [76.743369, 76.743450] | [95.470061, 95.470142] | [139.339852, 139.339933] |

a*(1) agrees with the verifier's [48.329468, 48.329544] (overlap [48.329487, 48.329544]). As predicted, a*(b) increases
with b; it presumably blows up as b → a_h = 9.861… (h_b → 0, δ_loc → ∞; extrapolation, not computed). My extrapolation "a*(9.8) ≈ 120-130" was
off (139.34).

**B2, point grid: H-cross′ holds 7/7.** On a = 11, 11.5, ..., 200 (379 points per b, all signs certified, none
undecided), R − 1 changes sign exactly once, at the grid step that contains the B1 bracket.

**What this says.** For the self-dual perturbation f_a + δf_b with b ∈ {1, 2, 3, 6, 9, 9.5, 9.8}, among lattices:
- for a below a*(b): increasing δ makes m.c.c. lose to FCC/BCC while it is still a strict local minimiser (window).
  Certified on the round-1 grid (a ≤ 30) and at the reference points of Part A. At the B2 points with a > 30 only the
  sign of R − 1 is certified, not h_a > 0 and D(a) > 0 (the script discards them; R < 1 would also hold if R were
  negative), so there the window was floating-point evidence (verifier, VERIFY_r2.md N1) — **superseded at the B2 points by Addendum 7c below, which certifies h_a > 0 and D(a) > 0 there**;
- for a above a*(b) (certified sign at B2 points; with h_a > 0 and D(a) > 0 also certified at the Part A points),
  δ_loc < δ_FB: as δ grows, the Bain entry turns negative while m.c.c. still beats FCC/BCC, so BCT lattices near
  m.c.c. on the Bain path beat m.c.c., FCC and BCC. Nothing is claimed about which lattice is then globally lowest.

**What it does not say.** Uniqueness of the crossing between grid points (only a sign pattern at 0.5 spacing);
anything for other b, other perturbation directions or non-lattice configurations; the true global threshold
(δ_FB compares with FCC/BCC only; some other lattice could win before FCC/BCC on either side of a*(b)). The §7 side product (H_a PD on all of [10.8, 200]) was dropped with the covers; only brackets and Part A points are certified. Mechanism (squared minimal norms at covolume one: BCC 1.19055 < m.c.c. 1.20711 < FCC 1.25992) is the verifier's explanation; it fits the
data but is not itself certified.

**Verification request.** An independent verifier should re-run both E2 scripts from a fresh clone at the tags,
recompute a*(1) and a*(9.8) and the Part A values with independent code, check that §7b was committed before the
E2b run (git timestamps vs `E2/start_e2b.txt`) and that withdrawing the §7 covers is reported honestly, and write
`VERIFY_r2.md`.

## Addendum 7c (2026-12-18, producer report, not yet verified)

H-grid holds at 379/379 points (tag `prereg/F20-r2c`, `E2/e2c_output.txt`, 3 s): at every a = 11, 11.5, ..., 200 the
five diagonal Hessian entries of T_a at m.c.c. are certified > 0 (smallest entry / (T_a − 2) = 6.54) and D(a) > 0.
With the B2 signs, the round-2 statements are now certified **at the B2 grid points** (note N1 of `VERIFY_r2.md` is
answered there): below a*(b) the window δ_FB < δ < δ_loc exists, and above a*(b) the Bain entry turns negative before
m.c.c. loses to FCC/BCC. Still nothing between grid points, and nothing about the true global minimiser.
