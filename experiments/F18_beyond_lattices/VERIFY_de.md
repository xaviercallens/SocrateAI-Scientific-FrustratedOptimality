# VERIFY_de — verification of rounds F18d and F18e (support-function criterion, q = 5)

Verifier: Claude (Opus 5.5), subagent, **same model family as the producer: this is a first filter, not the
cross-family verification** (LL-19 §4). I wrote none of the audited code. No tier is promoted. Date 2026-12-18.
Audited: tags `prereg/F18-d` (d6ee142), `prereg/F18-d2` (9beced8), `prereg/F18-e` (0209db0), results 4757000 and
e8fd1e1. `lean/ArgCriterion.lean` (added in e8fd1e1) is **not** covered.

## Verdict: **accept_with_notes**

The F18e claim is reproduced bit for bit and independently; the hand proof d.1 and the branch and bound are sound as
far as I can check. With d.1 accepted (still Tier C, hand proof), F has no zero with Re s ≥ 1.1323. The notes concern
the controls (one unsound mutant that flips HH2 passes all of them), provenance details that cannot be proved from
timestamps, and wording.

## 1. Provenance

- Tags on origin (`git ls-remote`): prereg/F18-d = d6ee142, prereg/F18-d2 = 9beced8, prereg/F18-e = 0209db0, equal to
  the local tags. Lightweight tags (no tagger date); push times not checked.
- Order (commit times, `start*.txt`, file mtimes):

| event | time |
|---|---|
| E7 dry run (no C7) written | 20:04:04 |
| commit/tag prereg/F18-d | 20:04:46 |
| run 1 start (`E7/start.txt`) | 20:04:48 |
| run 1 output (rc 2, 74 s) | 20:06:03 |
| `f18_e7b.py` written / dry run 2 written (76 s) | 20:06:24 / 20:07:40 |
| commit/tag prereg/F18-d2 (addendum d.5, run-1 output, e7b, dry2) | 20:07:57 |
| run 2 start (`E7/start2.txt`) | 20:07:59 |
| run 2 output (3129 s) | 21:00:08 |
| `phi_side.py`, `delta.py`, `E8/f18_e8.py` (same mtime) | 21:03:14 |
| E8 dry run written (73 s) | 21:04:27 |
| F18d result commit / prereg/F18-e | 21:04:47 / 21:04:59 |
| E8 run start / output (637 s) | 21:05:04 / 21:15:42 |
| F18e result commit | 21:16:01 |

  d.5 was committed and tagged before run 2 started. Each dry run ends ≈ its duration after the script's mtime, so it
  ran on the committed script. Run 1 is archived and reported as NO VERDICT.
- Diffs: e7 → e7b = docstring, `tail_lower`, C7 block (the C7 block also lost `if not DRY:`, which is how C7 entered
  the dry run), as d.5 says. e7b → e8 = docstring, path of the second-hand JSON, φ grid (π/2 + j/1000, j = 0..80
  step 5), C7 grid (π/2 + j/100, j = −40..40 step 8), σ grid 1.1320..1.1326, labels, verdict keys, as PREREG F18e says.
  Nothing else changed. `f18_e7.py`, `second_hand_*`, `prereg_guard.py` are identical between prereg/F18-d and
  prereg/F18-e, and the audited files at HEAD are identical to the tag.
- Dry runs: `E7/dry_output.txt` (controls without C7), `dry2_output.txt` and `E8/dry_output.txt` (all controls, C7
  included) compute only σ ∈ {1.5, 2.0, 3, 1.10, 1}. None is in the metric range.
- **Re-run** (fresh `git clone` at prereg/F18-e = origin SHA 0209db0, command from the brief, 724.6 s internal, rc 0):
  `out.json` is **byte-identical** to `E8/e8_results.json` (sha256 202d6a9f…). stdout is identical except for
  timings. Files: `verify_de/rerun/`.

## 2. Proof d.1 (read line by line)

1. **Factorisation.** L/ζ = (1 − w)Π_inert(1 − z_p)/(1 + z_p) (round b, already checked). So
   F = ½ζ[(1 + 3w) + (1 − w)Π] = ½ζ(1 + 3w)(1 + e^Λ). This holds for any choice of branches, because e^{Σ Log} = Π.
   ζ ≠ 0 and 1 + 3w ≠ 0 (|3w| < 1) for σ > 1, so F = 0 ⇔ e^Λ = −1 ⇔ Λ ∈ iπ(2ℤ + 1). ✓ Correct.
2. **k ≥ 0.** χ is real, so F(s̄) = conj F(s). The principal Log commutes with conjugation on Re > 0, so
   Λ(s̄) = conj Λ(s). A zero with k < 0 gives the zero s̄, with k′ = −k − 1 ≥ 0 and the same real part. ✓ Correct.
3. **Inequality.** Re(e^{−iφ}·iπ(2k+1)) = (2k+1)π sin φ. Since sin φ > 0 on (0, π), this is ≥ π sin φ on **both**
   sides of π/2. p^{−s} lies on the circle of radius p^{−σ} (and 5^{−s} on radius 5^{−σ}), so each term is ≤ its
   maximum over the circle, and Re(e^{−iφ}Λ) ≤ R(σ, φ). The series converges because h_p ≤ |g| ≤ 2 artanh p^{−σ}.
   ✓ Correct. Remark: h ≥ u(0) = 0, so a separating direction necessarily has sin φ > 0. The criterion is then
   exactly the separation of iπ from the closed convex hull of the value set over the Bohr torus, as d.1 says.
4. **Monotonicity in σ.** u = Re(e^{−iφ}G) is harmonic on |z| < 1 for G = g (and on |w| < 1/3 for g5, with
   5^{−σ} < 1/3 for σ > 0.683). By the maximum principle, max_{|z|=ρ} u = max_{|z|≤ρ} u, which is nondecreasing in
   ρ. When σ grows, ρ = p^{−σ} decreases, so h decreases. The same φ is used for every σ ≥ σ0. ✓ Correct.
5. **Tail upper bound.** g(z) = −2 artanh z = −2Σ z^{2n+1}/(2n+1), so |g| ≤ 2 artanh ρ ≤ 2ρ + (2/3)ρ³/(1 − ρ²).
   For the sum over p > N: ρ_p³/(1 − ρ_p²) ≤ p^{−3σ}/(1 − N^{−2σ}), and Σ_{n>N} n^{−3σ} ≤ ∫_N^∞ = N^{1−3σ}/(3σ − 1).
   This matches `tail()`. ✓ Correct.
6. **Tail lower bound (C7).** Take z = −ρe^{iφ}. Then e^{−iφ}g(z) = 2ρ + e^{−iφ}·(−2)(z³/3 + …), and its real part
   is ≥ 2ρ − (2/3)ρ³/(1 − ρ²). So h_p ≥ that. `tail_lower` uses lo(main) minus the upper bound of the cubic sum.
   ✓ Correct.
7. P_in (Möbius inversion, K = 200, error 6·2^{−201}) is the same as in round b (checked in VERIFY_b). I recomputed it
   independently, see §4.

## 3. Branch and bound (`maxdir`)

- f″ = −Re(e^{−iφ}(zG′ + z²G″)), so |f″| ≤ |zG′| + |z²G″|.
  - "in": G′ = −2/(1 − z²) and G″ = −4z/(1 − z²)², with |1 − z²| ≥ 1 − ρ². This gives
    B = 2ρ/(1 − ρ²) + 4ρ³/(1 − ρ²)². ✓
  - "5": G′ = −1/(1 − w) − 3/(1 + 3w) and G″ = −1/(1 − w)² + 9/(1 + 3w)². This gives
    B = ρ(1/(1−ρ) + 3/(1−3ρ)) + ρ²(1/(1−ρ)² + 9/(1−3ρ)²). ✓
  - The code's f′ (`rot·i·z·G′`) is correct for both kinds. Taylor with remainder gives
    f(θ) ≤ f(m) + |f′(m)|d + Bd²/2 on |θ − m| ≤ d. ✓
- Covering: 16 intervals at level 4 cover [0, 2π]. A child at level j + 1 has half-width π/2^{j+1} and midpoint
  2π(2k+1)/2^{j+1}. ✓
- Rigour of the returned bound: every leaf, whether pruned by `bound ≤ best + TOL`, by an undecided Arb comparison,
  or by reaching j = 60, adds its own bound to `done`. So the max over the circle ≤ max over leaves ≤ `done`. This also
  holds at j = 60 (looser, but still valid). `best` collects lo(f(m)), so it is a valid lower bound. An undecided
  comparison only leads to pruning-with-bound, which is safe. ✓
- `m` is a ball containing the true midpoint, so f, f′ evaluated on that ball enclose the true values.
  `up(x) = arb(x.upper())` and `lo(x) = arb(x.lower())` give exact endpoint balls, and B is replaced by up(B).
  φ = π/2 + fmpq is a ball, and both π sin φ and R are enclosures valid for the true φ. D > 0 is decided on the lower
  endpoint. ✓ I found no unsound rounding.

## 4. Independent recomputation (`verify_de/indep_D.py`, mpmath 40 digits, 721 s)

Own code, written from d.1: float scan → mpmath Newton on f′ with analytic f″ (checked: f″ < 0 and value ≥ scan max).
P_in comes from `mpmath.primezeta` and my own Möbius inversion for P_χ with `mpmath.dirichlet`. The tail uses
h_p ∈ 2ρ ± (2/3)ρ³/(1−ρ²).

Checks:
- P_in(3) against the direct sum over p ≤ 10^6: difference 1.7e-14, which is the size of the omitted tail.
- L(1, χ): exact to 40 digits.
- R over p ≤ 2000 at (1.5, π/2) and at (1.5, 1.2): equal to the second-hand values to all 20 digits.
- R(3, π/2) with the tail = 0.36218789114495935374, which is A′(3) of round c.

| quantity (p ≤ 10^5 exact, tail error ≤ 2.9e-13) | verifier (mpmath) | producer (Arb, lower bound of D) |
|---|---|---|
| D(1.1323, π/2 + 0.035) | **+0.000467275509** | +0.000467271153 |
| D(1.1322, π/2 + 0.035) | −0.000334755553 | −0.000334759923 |
| D(1.1323, π/2) | −0.001545702483 | −0.001545706869 |
| D(1.1322, π/2) | −0.002349220577 | −0.002349224972 |

Every producer value lies 4.4e-9 below mine. This is expected: Rup contains the cubic tail bound (≈ 3.4e-9 for
p > 2000) and the B&B slack. The margin at 1.1323 is 1e5 times larger than these effects.

φ scan (p ≤ 2000 exact, tail error 3.4e-9; coarse step 2e-3 over [π/2, π/2 + 0.08], then **step 1e-4** over ±0.006
around the best, then golden section):
- σ = 1.1322: optimum φ = π/2 + 0.03341, **max D = −0.000330200**. None of the 121 fine points is positive.
  **No φ certifies 1.1322.** HH2 is a property of the criterion, not only of the grid.
- σ = 1.1323: optimum φ = π/2 + 0.03340, max D = +0.000471894 (vs +0.000467275 at π/2 + 0.035). All 121 fine points
  are positive.
- Threshold of the criterion (max_φ D = 0, bisection): **σ* ∈ [1.132241156, 1.132241162]** (float, Tier C). So 1.1323
  is the best point of a 1e-4 grid. On a finer grid, 1.13225 would pass.
- This σ* agrees with the root 1.13224 of I₀(σ) = π in `VERIFY_c.md` §8. Its Lagrange multiplier λ* = −0.0334 is
  cot φ*, the same direction π/2 + 0.0334. As expected, the Lagrangian dual there is the support function here.

## 5. Mutants (`verify_de/make_mutants.py`, `run_mutants.sh`; outputs `verify_de/mutants/`)

Each mutant is a copy of `E8/f18_e8.py` at the tag, with the full controls and a reduced metric grid (φ = π/2 +
35/1000; σ = 1.1322, 1.1323). M0 is the unmodified baseline with the same reduced grid. It reproduces the archived D
values exactly.

| mutant | sound? | controls | rc | effect on verdict |
|---|---|---|---|---|
| M1 B halved | no (in principle) | all pass | 0 | D moves by ≈ 4e-11; HH1, HH2 unchanged |
| M13 B × 0.01 | no | all pass | 0 | D moves by ≈ 1e-10; unchanged |
| M2 tail upper bound dropped | no | **C6 FAIL** | 2 | NO VERDICT |
| M3 rotation e^{+iφ} instead of e^{−iφ} | **equivalent** (g has real coefficients ⇒ h(φ) = h(−φ)) | pass | 0 | unchanged (D within 3e-11: different B&B path) |
| M4 5-part = arcsin(r) + arcsin(3r) (round b) | no for φ ≠ π/2 | **C5 ×3, C6 FAIL** | 2 | NO VERDICT |
| M5 π instead of π sin φ (target term) | **no** | **all pass** | 0 | **HH2 flips: 1.1322 "certified" (D = +0.00159)** |
| M6 second-hand R(1.5, 1.2) + 1e-6 | (control data) | **C5 FAIL** | 2 | NO VERDICT |
| M7 5-part removed | no | **C5 ×3, C6, C7 FAIL** | 2 | NO VERDICT |
| M8 C7 without tail lower bound (run-1 C7) | (control) | **C7 FAIL** (+0.0366) | 2 | NO VERDICT |
| M9 TOL = 1e-4 | sound but loose | **C5 ×3, C6 FAIL** (width test) | 2 | NO VERDICT |
| M10 cubic tail term dropped | no (≈ 3.4e-9) | all pass | 0 | unchanged |
| M11 lower instead of upper bound of R in D | no (≈ 1e-9) | all pass | 0 | unchanged |
| M12 sin(π − φ) in the target | **equivalent** (identity) | pass | 0 | identical output |

The guard works: every caught mutant exits 2 and prints no verdict.

The surviving unsound mutants fall into two groups:
- **Below the control tolerance** (M1, M10, M11, M13; size ≤ 4e-9, tolerance 1e-8). No 1e-8 control can catch these.
  Their absence is established only by the proof review of §2–3, which I did.
- **M5, which matters.** No control tests the target term π sin φ or R at φ > π/2. The C5 points are at φ = π/2, 1.2
  and 0.9, all ≤ π/2. C6 is at π/2. C7 at σ = 1.10 has a margin of 0.297, while M5 adds at most π(1 − cos 0.4) =
  0.248 on the C7 grid. The frozen script does not have this fault: the code reads `PI * ph.sin()`, and my
  independent values agree.

## 6. Wording and overclaims

- **F18d failure description.** Accurate. The output shows best φ = π/2 at every grid point. The PREREG grid did tilt
  to φ < π/2. "Says nothing about the criterion itself" is fair: F18e and my scan show the criterion works on the other
  side. The exploration's gains match the Arb data: 0.002016, 0.002015 and 0.002013 against the stated 0.00201.
- **"Exploration after the run".** Consistent with the mtimes: 21:03:14, three minutes after run 2 ended. But
  `phi_side.py`, `delta.py` and `f18_e8.py` share one mtime to the second, so the timestamps cannot prove the order.
  The PREREG honestly says "not a blind test".
- **"within about 1e-4 of sup Re ρ" (Tier C/X).** Numerically right *under its stated condition*: 1.1323 − 1.132241 =
  6e-5. But the sentence rests on two unproved steps, and both must stay visible:
  - (a) VERIFY_c's I₀ shows that iπ is **not** in the value set for σ > σ*. It does not show that iπ **is** in the set
    for σ < σ*. The slice Re Λ = 0 need not be connected.
  - (b) A Bohr/Rouché argument turning torus points into zeros of F. It is not written out, and SW Th. 4 was not
    re-read.
  RESULT says "not shown here", which is acceptable. My only suggestion is to add (a) and to note that σ* of the
  support criterion is ≈ 1.132241 (float, this verification). So the criterion is essentially exhausted at a 1e-4 grid.
- **"HH2 holds … with this grid"** is too modest rather than wrong: no φ works (§4).
- **"Chain: 1.1733 (float) → 1.136 → 1.133 → 1.1323".** Fine, provided that every link after the first is read as
  "if the hand proofs are accepted".
- **"C7 (non-vacuity at σ = 1.10 over φ = π/2 ± 0.4)".** True, but only 2 of the 11 C7 directions (j = 0, 8) lie in the
  metric φ range. C7 is a weak sanity check, not a test of the 17 search directions.

## 7. Other notes

- N1: "computed beforehand by another agent … without reading the script". `second_hand_values.json` (mtime 20:03:30)
  was written after `f18_e7.py` (19:47). The independence claim cannot be checked from the repository; it is true that
  its method differs (Log of the quotient, scan + findroot).
- N2: the `venv-arb` interpreter has no numpy. My recomputation ran with `~/xdev/AutoevolveAI/.venv/bin/python`
  (mpmath 1.3.0, numpy 2.5.3).
- N3: re-run wall time 13:44, of which ≈ 100 s were spent waiting for the flock; internal time 724.6 s.
- Still owed: a verification by another model family; a human verdict on d.1 before any tier change.

## 8. Commands

```
cd /mnt/data/xdev-cache/f18dverify
git clone -q <repo> clone_e && git -C clone_e checkout -q prereg/F18-e      # SHA 0209db0 = origin tag
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 2700 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I clone_e/experiments/F18_beyond_lattices/E8/f18_e8.py rerun/out.json
cmp rerun/out.json <repo>/experiments/F18_beyond_lattices/E8/e8_results.json          # identical
taskset -c 2,3 nice -n 19 ~/xdev/AutoevolveAI/.venv/bin/python -I verify_de/indep_D.py indep/indep_out.json
/mnt/data/xdev-cache/venv-arb/bin/python3 -I verify_de/make_mutants.py clone_e mut
bash verify_de/run_mutants.sh mut mutout
```
Total compute on cores 2,3: ≈ 12 + 12 + 20 min, run one job at a time.
