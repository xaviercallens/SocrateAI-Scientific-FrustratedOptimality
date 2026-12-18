# F18c — independent verification (first filter)

Verifier: Claude (Fable 5.2) sub-agent, 2026-12-18. I wrote nothing in round F18c. Same model family as the producer:
by LL-19 §4 this is a **first filter**, not a cross-family check.
Audited commit: `1b1fcbb` (result); prereg tag `prereg/F18-c` = `5780e36`. Scripts and outputs: `verify_c/`.
Scratch: `/mnt/data/xdev-cache/f18cverify/`. Nothing pushed, committed or tagged. No tier is promoted here.

## Verdict: **accept_with_notes**

- The run reproduces from a fresh clone at the tag: JSON byte-identical, stdout identical, dry run identical.
- I found no gap in the hand proof of c.1 (image circle, arcsin bound, sharpness, r < 1/3, monotonicity, sum of
  principal logarithms). The circle identities hold exactly on 2000 random rational points.
- My own computation (mpmath 40 digits, two formulas, L from Hurwitz zeta, no python-flint) puts A′(1.05), A′(1.132),
  A′(1.133), A′(1.14), A′(3) inside the producer's balls. Root of A′(σ) = π: σ = 1.13249256958.
- 80 001 points on Re s = 1.133 (t ≤ 2000, step 0.025): max |arg H| = 2.4620 < A′(1.133) = 3.1375 < π; min |F| = 0.2540.
- The three unsound mutants of `VERIFY_b.md` and my four on the joint-bound line are now caught by C5 or C6.
  Five mutants still pass C1–C6 (two of them matter: N1, N2).
- The "Remark, not claimed" is right as stated. The RESULT bullet built on it is safe with two small rewordings (N5).

What is established and at what level: **A′(1.133) < π and A′(1.132) > π are Arb statements** (reproduced and
recomputed). **"No zero with Re s ≥ 1.133" = that statement + the hand proofs b.1 and c.1**, which two same-family
readers have checked and no kernel has seen.

## 1. Provenance

| Check | Finding |
|---|---|
| tag on origin | `git ls-remote --tags origin`: `prereg/F18-c` → `5780e36` (lightweight tag, so no tag date; the time of the push cannot be read from git, and `gh api` had no valid credentials here) |
| order | script last written 18:01:43.44; `dry_output.txt` 18:01:43.86 (the dry run takes 0.35 s); commit `5780e36` (PREREG section + script + dry output + SHA256SUMS) 18:02:02; `E6/start.txt` 18:02:04; output 18:02:05; result commit `1b1fcbb` 18:02:25 |
| frozen files | `git diff 5780e36 1b1fcbb` touches none of `PREREG.md`, `E6/f18_e6.py`, `E6/dry_output.txt` |
| single run | one `start.txt`; one JSON in `/mnt/data/xdev-cache/f18c/`, identical to the committed one; no addendum. Files cannot prove that nothing else ran before |
| SHA256SUMS | the seven `E6/*` lines are OK |
| dry run | archived this time (N1 of `VERIFY_b.md` is fixed). `--dry` runs C1, C2, C4, C5 (σ = 3), C6, prints A′(3), exits before C3 and the grid. My dry re-run is identical to `E6/dry_output.txt`. A′ is not evaluated in the grid range. One nuance: C6 evaluates the 5-part alone at σ = 1.13 in float (N3) |
| was the outcome blind? | No, and the PREREG does not say it was: `verify_b/vb1_output.txt` (committed at 17:06) already held A′(1.135) = 3.12165926055956, A′(1.136) = 3.11380774778931 and the root 1.13249257 (N3) |

Re-run (fresh shallow clone at the tag, HEAD = `5780e36`, script identical to the working copy):
```
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 600 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I clone/experiments/F18_beyond_lattices/E6/f18_e6.py /mnt/data/xdev-cache/f18cverify/out.json
```
1.6 s, rc 0. `out.json` is **byte-identical** to `E6/e6_results.json`; `verify_c/rerun_output.txt` is identical to
`E6/e6_output.txt` (elapsed line included). python-flint 0.9.0, mpmath 1.4.1.

**Diff E5 → E6.** The docstring says "the only changes are in A(), the controls C5-C6, the grid and the verdicts".
`diff` shows exactly: the docstring header; `A()` (two arcsin replaced by the joint one); C5, C6 and their print; the dry
line (A(3) now computed once for C5); the grid 1.120–1.140 in place of 1.100–1.180; the removal of the extra point
A(1.1733); the verdicts HF1, HF2. Nothing in the sieve, `Pinert`, `Sin`, C1–C4, precision, N or K. So yes, with one
item the sentence does not name (the 1.1733 point) and two stale lines inherited in the docstring: the usage line still
says `f18_e5.py` and "--dry: controls C1, C2, C4 and A(3) only" (N6).

## 2. Proof of c.1

M(w) = (1 − w)/(1 + 3w), |w| = r < 1/3.

1. **Image circle.** M has real coefficients and its pole −1/3 lies outside the closed disc |w| ≤ r, so the image of
   the circle is a circle symmetric about the real axis, with diameter [M(r), M(−r)] = [(1 − r)/(1 + 3r), (1 + r)/(1 − 3r)].
   Centre c = ½·[(1 − r)(1 − 3r) + (1 + r)(1 + 3r)]/(1 − 9r²) = (1 + 3r²)/(1 − 9r²); radius
   R = ½·[(1 + r)(1 + 3r) − (1 − r)(1 − 3r)]/(1 − 9r²) = 4r/(1 − 9r²). As stated.
2. **0 outside, real part positive.** c − R = (1 − r)/(1 + 3r) > 0: the whole closed image disc lies in Re > 0. So the
   principal argument is the continuous one and |arg M(w)| < π/2.
3. **Bound.** The largest argument on a circle of centre c > 0 and radius R < c is arcsin(R/c) = arcsin(4r/(1 + 3r²)).
   R/c < 1 ⇔ 3r² − 4r + 1 > 0 ⇔ (3r − 1)(r − 1) > 0 ⇔ r < 1/3 (for r < 1). Correct.
4. **Sharpness.** The two tangent points from 0 are on the image circle, hence are M(w) for some |w| = r: equality is
   reached, at both signs. There |M|² = c² − R² = (1 − r²)/(1 − 9r²) > 1 (used in §8).
5. **r = 5^{−σ}.** For σ > 1, r < 1/5 < 1/3. At a point s with Re s = σ, |w| = r exactly, so the circle suffices.
6. **Monotonicity.** d/dr [4r/(1 + 3r²)] = 4(1 − 3r²)/(1 + 3r²)² > 0 for r < 1/√3, arcsin is increasing, r = 5^{−σ}
   decreases: the 5-part decreases in σ. The inert sum decreases term by term (item 6 of `VERIFY_b.md` §2). So
   A′(σ0) < π gives A′(σ) < π for σ ≥ σ0. The PREREG states "decreasing" without this line; it is true.
7. **Combination with the inert product.** Λ′ := Σ_inert Log((1 − z_p)/(1 + z_p)) + Log M(w), all principal, each factor
   in Re > 0; the series converges absolutely; exp Λ′ = G·M(w). At a zero exp Λ′ = −1, so Im Λ′ ∈ π + 2πZ, |Im Λ′| ≥ π;
   and |Im Λ′| ≤ Σ 2 arctan(p^{−σ}) + arcsin(4r/(1 + 3r²)) = A′(σ). Legitimate: it is the argument of b.1 with the two
   logarithms Log(1 − w) − Log(1 + 3w) replaced by the single Log M(w) (they are equal, both arguments being < π/2 in
   absolute value with a difference in (−π, π), but the proof does not need it).
8. **A′ ≤ A.** arcsin(4r/(1 + 3r²)) is the exact maximum of |arg M|, arcsin r + arcsin 3r an upper bound of it. Numbers:
   0.642247 against 0.667828 at σ = 1.133.

Machine checks (`verify_c/vc2_mobius_circle.py`, exit code 0): with `fractions`, for 2000 random rational r ∈ (0, 1/3)
and rational points of |w| = r: |M(w) − c|² = R², c − R = (1 − r)/(1 + 3r), c + R = (1 + r)/(1 − 3r),
R/c = 4r/(1 + 3r²), c² − R² = (1 − r²)/(1 − 9r²), Re M > 0: **0 failures, exact**. With mpmath (30 digits), 200 001
phases at r = 0.01, 0.1, 5^{−1.133}, 5^{−1.05}, 0.2, 0.3, 0.333: sampled maximum below the bound by 4e-13 to 2e-10,
never above; the tangent point pulled back has |w| − r = 0 to 1e-31.

No gap found in c.1.

**The "Remark, not claimed".** "A′(σ) is the exact supremum of |Im log| over the Bohr torus (each prime contributes
its own maximum), so this argument criterion cannot be improved by sharper argument bounds; a better bound must use
the modulus as well." Right as stated:
- The torus function depends on the phases of 5 and of the inert primes only (split primes cancel in L/ζ). These
  phases are independent coordinates of the torus; for the line Re s = σ itself this is Kronecker's theorem with the
  linear independence of the log p over Q (unique factorisation).
- Each inert factor reaches ±2 arctan(p^{−σ}) at z_p = ∓i·p^{−σ}; the 5-part reaches ±arcsin(4r/(1 + 3r²)) at its
  tangent point. Choosing all signs equal gives Im Λ′ = A′(σ) at one torus point (a maximum, the series being uniformly
  convergent). On the line itself it is a supremum over t, approached and in general not attained.
- So no bound on |Im Λ′| depending on σ alone is smaller than A′(σ). Numerical confirmation by a third route
  (`vc5_torus_optimum.py`: direct maximisation factor by factor, inert p ≤ 5000, first-order tail): 3.137529880 at
  σ = 1.133 and 3.145550649 at 1.132, the producer's values to 10 digits.
- "must use the modulus": at the torus point where Im Λ′ = A′, the inert factors have modulus 1 and the 5-part has
  modulus √((1 − r²)/(1 − 9r²)) ≈ 1.128, so Re Λ′ = 0.1205 ≠ 0 there: at the root of A′ = π the value is not −1. The
  argument criterion alone is therefore not the truth, and the missing condition is the modulus. See §8 for its size.

## 3. Independent recomputation (`verify_c/vc1_recompute.py`, 156 s)

mpmath only, 40 digits, own sieve (141 613 inert primes ≤ 4·10⁶). L(s, χ) from Hurwitz zeta,
5^{−s}(ζ(s, 1/5) − ζ(s, 2/5) − ζ(s, 3/5) + ζ(s, 4/5)), checked against the series at s = 3 (7.5e-22), the closed form
4π²/(25√5) at s = 2 (0 at 40 digits) and 2 log φ/√5 at 1 + 10^{−30} (3.6e-31, 90 digits).
- **Method I** (no prime-zeta formula): Σ_inert 2 atanh(p^{−a}) = log ζ(a) − log L(a, χ) + log(1 − 5^{−a}), plus the direct
  sum of [2 atan − 2 atanh](p^{−a}) over p ≤ 4·10⁶, tail in [−(4/3)X^{1−3a}/((3a − 1)(1 − X^{−4})), 0].
- **Method II** (the producer's formula, my code): 2P_in(a) by the Möbius formula (K = 150) + direct remainder.
mpmath rounding is not rigorous; the widths are the tail bounds only.

| σ | producer (Arb ball) | verifier, Method I | I − II | inside the ball |
|---|---|---|---|---|
| 1.05 | 4.15763620627 ± 6.96e-12 | [4.157636206268327932, 4.157636206268331896] | < 7e-17 | yes |
| 1.132 | 3.145550649375 ± 5.65e-13 | [3.145550649375552174, 3.145550649375552258] | < 2e-18 | yes |
| 1.133 | 3.137529879785 ± 3.79e-13 | [3.137529879785366746, 3.137529879785366827] | < 2e-18 | yes |
| 1.14 | 3.082941777752 ± 5.42e-13 | [3.082941777751668089, 3.082941777751668147] | < 1e-18 | yes |
| 3 | 0.3621878911449593537366 ± 2.89e-23 | 0.3621878911449593537365712 | 0 | yes |

A′(1.133) − π = −0.00406277380; A′(1.132) − π = +0.00395799579. The claim's "3.137529879785" and "3.14555" are right.
A′(3) by my own direct sum over p ≤ 4·10⁶: 0.36218789114495736 (2e-15 below, the missing tail).
**Root of A′(σ) = π: σ = 1.13249256958** (secant, then bracketed: A′(root ∓ 10^{−10}) − π = ±8.0e-10). `VERIFY_b.md` had
1.13249257 in float.

## 4. Mutants (`verify_c/vc4_mutants.py`, text patches of the frozen script, each run in full)

"(A)": patched in `A()` only. "(all)": the same wrong formula wherever the script writes it (A, the C5 direct sum, C6).

| Mutant | Kind | Controls | U_arg | A′(1.133) | Caught by |
|---|---|---|---|---|---|
| V0 identity | — | all pass | 1.133 | 3.137529879785 | — |
| V1 5-part dropped (A) | unsound | **C5 fails** | 1.12 | 2.4953 | C5 |
| **V1c 5-part dropped (A and C5 direct sum)** | unsound | **all pass** | 1.12 | 2.4953 | recomputation only |
| V2 x for arcsin x (A) | unsound | C5 fails | 1.128 | 3.0943 | C5 |
| V2c x for arcsin x (all) | unsound | C6 fails | 1.128 | 3.0943 | C6 |
| V3a 2x for 2 arctan x | conservative | C5 fails | none | 3.2101 | C5 |
| V3b arctan counted once (Sin) | unsound | C3, C5 fail | 1.12 | 1.8899 | C3, C5 |
| V3c arctan counted once (Sin and C5 direct sum) | unsound | C3 fails | 1.12 | 1.8899 | C3 |
| W1 4r/(1 + 3r) (A) | unsound | C5 fails | 1.12 | 2.9454 | C5 |
| W1c 4r/(1 + 3r) (all) | unsound | C6 fails | 1.12 | 2.9454 | C6 |
| W2 4r/(1 − 9r²), radius for sine (A) | conservative | C3, C5 fail | none | 3.4997 | C3, C5 |
| W2c 4r/(1 − 9r²) (all) | conservative | C3, C6 fail | none | 3.4997 | C3, C6 |
| W3 arctan for arcsin (A) | unsound | C5 fails | 1.12 | 3.0350 | C5 |
| W3c arctan for arcsin (all) | unsound | C6 fails | 1.12 | 3.0350 | C6 |
| W4 4r/(1 + 9r²) (A) | unsound | C5 fails | 1.121 | 3.0458 | C5 |
| W4c 4r/(1 + 9r²) (all) | unsound | C6 fails | 1.121 | 3.0458 | C6 |
| W5 old split bound (A) | conservative | C5 fails | 1.136 | 3.1631 | C5 |
| W10 r = 5^{−(σ+0.01)} in the 5-part (A) | unsound | C5 fails | 1.132 | 3.1273 | C5 |
| **W6 grid evaluated at σ + 0.003, labels unchanged** | unsound | **all pass** | 1.13 | 3.1138 | recomputation only |
| **W7 π replaced by 3.15** | unsound | **all pass** | 1.132 | 3.137529879785 | reading only (the ball is right, the comparison is wrong) |
| **W8 tail sign (M7 of VERIFY_b)** | unsound by 2e-13 | **all pass** | 1.133 | ball moved up | recomputation at 1e-13 |
| **W9 truncation error 0 (M9 of VERIFY_b)** | harmless (1e-60) | **all pass** | 1.133 | same | nothing |

**Answer to the producer's question.** The three unsound mutants of `VERIFY_b.md` (5-part dropped, x for arcsin x,
arctan as x or counted once) are now caught, by C5 when the edit is in `A()` and by C6 when the wrong formula is
written everywhere. So are my four on the joint-bound line (W1–W4) in both variants, and W5, W10.
**Still passing C1–C6: V1c, W6, W7, W8, W9.** V1c needs the same omission twice (C5's direct sum is written by the same
hand as `A()`, and C6 tests the formula, not its presence in A). W6 and W7 are outside the assembly of A: no control
ties the grid labels to the evaluation points beyond C3, and none ties `PI` to π. The frozen script has none of these
faults: §3 fixes its values at five points to 12+ digits and its π is `arb.pi()`.

Side observation from the mutant runs: with a failed control the script still prints U_arg and
`"HF1_A(1.133)_lt_pi": true`, and exits with code 0 (N4).

## 5. Sampling on Re s = 1.133 (`verify_c/vc3_scan.py`, python-flint 64 bits, 474 s)

H = (L/ζ)/(1 + 3w), L from Hurwitz zeta (checked against `dirichlet_l` at three heights to 1e-12), continuous argument
unwrapped from t = 0. t ∈ [0, 2000], **step 0.025, 80 001 points**. Largest step of the argument between samples
0.203 rad (unwrapping safe). At the maximum the unwrapped value −2.46196 agrees with the truncated sum of principal
logarithms over inert p ≤ 10⁵ (−2.46209): right branch.

| quantity | value | at t | compare |
|---|---|---|---|
| max \|arg H\| | **2.46196** | 822.5 | A′(1.133) = 3.13753; π = 3.14159 |
| min \|F\| | **0.25401** | 1379.625 | — |
| min \|1 + H\| | 0.64416 | 822.575 | — |
| max \|arg M(w)\| (5-part) | 0.642247061178 | — | bound 0.642247061825 |

No violation of |arg H| ≤ A′(σ), nothing near π, no small |F|. Same heights as in `VERIFY_b.md` §5 (822.5, 1379.6).
Sampling, not a certificate: it only fails to refute.

## 6. RESULT section, sentence by sentence

- "1.6 s, single run, no addendum; dry run archived": matches (`e6_time.txt` 1.55 s).
- "C5 … (difference 4e-12)": 0.36218789114495935 − 0.36218789114079285 = 4.17e-12. Right. It is the tail of the direct
  sum, as it should be.
- "C6, sampled maximum 0.64534248594 against the bound 0.64534248595": matches.
- "HF1 holds. A′(1.133) = 3.137529879785 ± 4e-13 < π (margin 0.0041)": matches (0.004063).
- "HF2 holds. U_arg = 1.133; A′(1.132) = 3.14555 > π is certified, so this criterion stops at 1.132": numbers right.
  "stops at 1.132" is the grid statement; the criterion itself stops at its root 1.132493 (N5).
- "Consequence (if the hand proofs b.1 and c.1 are accepted, Tier C)": correctly conditioned, in the bullet and in the
  commit title. No overclaim.
- "Chain of bounds so far: 1.1733 (verifier of F18, float) → 1.136 (F18b, Arb) → 1.133 (this round, Arb)": right, each
  with the same condition on the hand proofs.
- "Why this line of attack ends here": see N5. True in substance, marked Tier C and "not part of the preregistered
  claim". Two words to tighten.
- The section header says "producer report, not independently verified": right at the time of writing.

## 7. Notes

- **N1 (C5 is not independent of A's author).** The direct sum of C5 repeats the 5-part formula in a second line of
  the same script. An omission made in both lines passes (V1c). C5 does test the assembly of the inert sum against a
  different computation, which was the request of `VERIFY_b.md` N2; for the 5-part it only tests that two lines agree.
  C6 tests the formula itself but not that A uses it. A control that closes this: compare A′(3) with a number, not
  with a second formula (for instance 0.36218789114 from this file), or evaluate C6's bound through `A(σ) − Sin(σ)`.
- **N2 (labels and π).** W6 and W7 pass every control. Cheap guards: assert `abs(PI − 3.14159265358979) < 1e-13`, and
  store the evaluation point next to each grid value.
- **N3 (the round was a confirmation, not a blind test).** Before the freeze, `verify_b/vb1_output.txt` already gave
  A′(1.135), A′(1.136) to 15 digits and the root 1.13249257, which fixes U_arg = 1.133 on the grid. The PREREG says the
  origin (N6, "about 1.1325") and does not pretend otherwise. So "HF1 holds, HF2 holds" mean: the float value of N6 is
  now an Arb enclosure. They could hardly have failed. Also, "no value in the metric range was computed" in the dry
  run is true for A′, with the nuance that C6 computes the 5-part at σ = 1.13 in float (0.6453, printed in
  `dry_output.txt`); it carries no information that N6 had not given.
- **N4 (exit code).** PREREG c.3: "Any control failure: no verdict." The script records `controls_ok: false` but still
  prints U_arg and the HF verdicts and returns 0 (seen on every caught mutant). LL-19 §3 asks for a non-zero exit code
  on failure. No effect on this run (all controls passed).
- **N5 (the bullet "Why this line of attack ends here").** Safe if read as follows; I suggest saying it:
  (i) "the argument" is Im of the sum of principal logarithms, and "no sharper bound exists" means no bound depending
  on σ alone; on the line it is a supremum (Kronecker), not a value shown to be attained.
  (ii) "the remaining gap between 1.133 and the true supremum of Re ρ": 1.133 is a grid point, the criterion's own
  limit is 1.132493; and the sentence assumes that zeros with Re s > 1 exist (SW Th. 4, tier L, not re-read in this
  round either; same remark as N5 of `VERIFY_b.md`).
  (iii) "can only be closed by using the modulus": right (§2, last item). But the gap is small: see §8.
- **N6 (stale docstring lines).** `f18_e6.py` usage line names `f18_e5.py` and lists the dry controls of round b. The
  inherited title "certified zero-free half-plane" was already N3 of `VERIFY_b.md`. Frozen; leave as is.
- **N7 (c.1 wording).** "which does not contain 0" should read "0 lies outside it and its centre is positive, so it
  lies in Re > 0"; and "decreasing in σ" deserves its one-line proof (§2 item 6). Not errors.
- **N8 (scope).** Same model family as the producer. The verification covers `1b1fcbb` only. I did not re-read
  Saias–Weingartner. Push time of the tag not checked (no API access).

## 8. Verifier's own remark (float, heuristic, Tier C, checked by nobody, not part of the round)

How much can the modulus give? On the torus a zero needs Im Λ′ = π **and** Re Λ′ = 0. Let I₀(σ) be the maximum of
Im Λ′ under the constraint Re Λ′ = 0 (Lagrange multiplier λ: every factor maximises Im + λ·Re on its own circle, λ
chosen so that the total real part vanishes; the maximiser is feasible, so there is no duality gap).
`verify_c/vc5_torus_optimum.py`, 36 s:

| σ | A′(σ) | Re Λ′ at the A′-point | λ* | I₀(σ) | A′ − I₀ | I₀ − π |
|---|---|---|---|---|---|---|
| 1.130 | 3.161767409 | 0.121847 | −0.03350 | 3.159727024 | 0.002040 | +0.018134 |
| 1.132 | 3.145550649 | 0.120939 | −0.03343 | 3.143529861 | 0.002021 | +0.001937 |
| 1.133 | 3.137529880 | 0.120488 | −0.03339 | 3.135518839 | 0.002011 | −0.006074 |

Root of I₀(σ) = π: **σ\* ≈ 1.13224** (linear interpolation), against 1.132493 for A′. If the usual Bohr argument is
granted (torus zero at σ ⇔ zeros of F with real parts accumulating at σ; not written out, not checked), the true
supremum of Re ρ would be about 1.1322: the modulus is worth 0.00025 in σ, and the bound 1.133 of this round is within
0.0008 of the truth. Two consequences, both heuristic: the claim of this round is consistent with it (σ\* < 1.133; had
σ\* come out above 1.133 the claim would have been refuted), and a "round d" using the modulus could not lower the
bound on a 0.001 grid: 1.132 would still fail, since I₀(1.132) > π.

## 9. Commands

```
V=experiments/F18_beyond_lattices/verify_c ; PY=/mnt/data/xdev-cache/venv-arb/bin/python3 ; cd /mnt/data/xdev-cache/f18cverify
git clone -q --branch prereg/F18-c --depth 1 https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality clone
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 600 $PY -I clone/experiments/F18_beyond_lattices/E6/f18_e6.py /mnt/data/xdev-cache/f18cverify/out.json > rerun_output.txt
taskset -c 2,3 nice -n 19 $PY -I clone/experiments/F18_beyond_lattices/E6/f18_e6.py dry.json --dry > rerun_dry.txt     # 0.35 s
taskset -c 2,3 nice -n 19 timeout 880 $PY -I $V/vc3_scan.py 1.133 2000 0.025 vc3.json > vc3_output.txt                 # 474 s
taskset -c 2,3 nice -n 19 timeout 800 $PY -I $V/vc1_recompute.py vc1.json > vc1_output.txt                             # 156 s
taskset -c 2,3 nice -n 19 timeout 600 $PY -I $V/vc2_mobius_circle.py > vc2_output.txt                                  # ~4 min
taskset -c 2,3 nice -n 19 timeout 600 $PY -I $V/vc4_mutants.py clone/experiments/F18_beyond_lattices/E6/f18_e6.py vc1.json mut > vc4_output.txt   # ~35 s
taskset -c 2,3 nice -n 19 timeout 800 $PY -I $V/vc5_torus_optimum.py > vc5_output.txt                                  # 36 s
```
One job at a time, each under 15 min. Outputs copied to `verify_c/`. A first launch of `vc1_recompute.py` stopped on
my own check of L near s = 1 (cancellation of the four Hurwitz poles at 40 digits; the check now runs at 90 digits and
a closed-form check at s = 2 was added); no number of this file comes from that first launch.
`SHA256SUMS` is not updated for `VERIFY_c.md` and `verify_c/` (I was asked not to touch other files).

## 10. Tiers (recommendation only, no promotion)

A′(1.133) < π and A′(1.132) > π: Arb computation, reproduced byte for byte and recomputed by two other formulas;
candidate for B, human decision. "F has no zero with Re s ≥ 1.133": C (hand proofs b.1 and c.1, reviewed here without
finding a gap) + that computation. The remark on the Bohr torus: C, correct as far as I can check. §8: C, mine,
unchecked. Still owed: a verification by another model family, or a Lean statement of b.1 and c.1.
