# F18b — independent verification (third party)

Verifier: Claude (Fable 5.2) sub-agent, 2026-12-18. I wrote nothing in round F18b and I am not the author of note N4
of `VERIFY.md`. Same model family as the producer: by LL-19 §4 this is a first filter, not a cross-family check.
Audited commit: `9e218c3` (result), prereg tag `prereg/F18-b` = `db37da4`. Scripts and outputs: `verify_b/`.
Scratch: `/mnt/data/xdev-cache/f18bverify/`. Nothing pushed, committed or tagged. No tier is promoted here.

## Verdict: **accept_with_notes**

- The run reproduces byte for byte from a fresh clone at the tag.
- I found no gap in the hand proof of b.1 and no error in the enclosures of b.2.
- My own computation (mpmath, other formula, no python-flint) gives A(1.135), A(1.136), A(1.15), A(1.1733), A(1.05)
  inside the producer's balls, with 15 to 17 digits on my side.
- 100 001 points on four lines (t ≤ 2000) and 2 882 targeted points up to t = 2·10⁵ show no violation of |arg H| ≤ A(σ)
  and no sign of a zero with Re s ≥ 1.136.
- Notes: the controls C1–C4 do not test how A is assembled (three unsound mutants pass all four, N2); a few wordings
  (N3–N5); the dry run has no trace (N1). None of them changes a number.

What is established and at what level: **A(1.136) < π and A(1.135) > π are Arb statements** (reproduced). **"No zero with
Re s ≥ 1.136" = that Arb statement + the hand proof b.1**, which I checked line by line but which no kernel has seen.

## 1. Provenance

| Check | Finding |
|---|---|
| tag on origin | `git ls-remote --tags origin`: `prereg/F18-b` → `db37da4`; `prereg/F18` → `e620d90` |
| order | script mtime 16:28:48; commit `db37da4` (PREREG section + script) 16:29:15; `E5/start.txt` 16:29:17; output 16:29:41; result commit `9e218c3` 16:29:57 |
| frozen files | `git diff db37da4 9e218c3` touches neither `PREREG.md` nor `E5/f18_e5.py` |
| single run | one `start.txt`, one JSON in `/mnt/data/xdev-cache/f18b/` (identical to the committed one), no addendum. I cannot prove from files that nothing else was executed before |
| `--dry` branch | read: C1, C2 (P_in(3)), C4 (s = 3 + 2i), then A(3) and `sys.exit(0)` before C3 and the grid. No value in 1.05–1.18 is touched |
| dry run itself | claimed in PREREG, **no log kept** (N1) |
| SHA256SUMS | the six `E5/*` lines are OK |

Re-run (fresh shallow clone at the tag, HEAD = `db37da4`, script identical to the working copy):
```
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 600 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I clone/experiments/F18_beyond_lattices/E5/f18_e5.py out.json
```
4.6 s. `out.json` is **byte-identical** to `E5/e5_results.json`. The stdout (`verify_b/rerun_output.txt`) differs from
`E5/e5_output.txt` only in the last line (elapsed 4.3 s against 4.7 s). python-flint 0.9.0, mpmath 1.4.1.

## 2. Proof of b.1, line by line

1. **Factorisation.** L(s, χ) = Π_p (1 − χ(p)p^{−s})^{−1}, ζ(s) = Π_p (1 − p^{−s})^{−1}, both absolutely convergent for
   σ > 1. So L/ζ = Π_p (1 − p^{−s})/(1 − χ(p)p^{−s}). χ = (·/5): χ(p) = 1 for p ≡ ±1 (factor 1), χ(p) = −1 for
   p ≡ ±2 (this includes 2 and 3; factor (1 − p^{−s})/(1 + p^{−s})), χ(5) = 0 (factor 1 − w). Correct.
2. **Equivalence.** F = ½ζ·[(1 + 3w) + L/ζ]. For σ > 1: ζ(s) ≠ 0 (Euler product) and |3w| ≤ 3·5^{−1} < 1, so
   1 + 3w ≠ 0. Hence F = 0 ⇔ L/ζ = −(1 + 3w) ⇔ G·(1 − w)/(1 + 3w) = −1. Correct, both divisions are legitimate.
3. **|arg((1 − z)/(1 + z))| ≤ 2 arctan|z|.** For |z| = r < 1 the image of the circle is the circle with centre
   (1 + r²)/(1 − r²) and radius 2r/(1 − r²); it lies in Re > 0 and the largest argument is arcsin(2r/(1 + r²)) = 2 arctan r,
   reached at z = ±ir. The bound is correct and sharp (it equals the arcsin form used in N4). The maximum over the
   disc is on the boundary (maximum principle for the harmonic function Im Log).
4. **arcsin bounds.** 1 − w and 1 + 3w lie in discs of centre 1 and radii |w| < 1, 3|w| < 1: arguments at most
   arcsin|w| and arcsin(3|w|). Correct. Each one is sharp alone; together they are not, because they use the same w
   (see §8).
5. **Sum of principal logarithms.** Λ := Σ_inert Log((1 − z_p)/(1 + z_p)) + Log(1 − w) − Log(1 + 3w) converges absolutely
   (|Log((1 − z)/(1 + z))| ≤ 2|z|/(1 − |z|), Σ p^{−σ} < ∞) and exp(Λ) = G(1 − w)/(1 + 3w) by continuity of exp. At a zero
   exp(Λ) = −1, so Im Λ ∈ π + 2πZ and |Im Λ| ≥ π. Also |Im Λ| ≤ A(σ). So a zero on Re s = σ needs A(σ) ≥ π. Correct.
   The "positive real part" remark is true for each of the three kinds of factor but is only needed to name the logs.
6. **Monotonicity.** Each term of A is a decreasing function of σ (arctan and arcsin increasing, p^{−σ} decreasing,
   3·5^{−σ} < 1 for σ > 0.683), the series converges for σ > 1. So A(σ0) < π gives A(σ) < π for all σ ≥ σ0. Correct.
   The script's `monotone_on_grid` is only a consistency check; the proof does not use it.

No gap found. The statement is the same as N4 of `VERIFY.md` with the inert bound written as 2 arctan.

## 3. Enclosures of b.2

- **Möbius formula.** With P_ψ(s) = Σ_p ψ(p)p^{−s}: log L(s, ψ) = Σ_m P_{ψ^m}(ms)/m, hence
  Σ_k μ(k)/k·log L(ks, ψ^k) = Σ_n P_{ψ^n}(ns)/n · Σ_{k|n} μ(k) = P_ψ(s). For ψ = χ quadratic: χ^k = χ (k odd), χ0 (k even),
  L(s, χ0) = ζ(s)(1 − 5^{−s}). Correct, and coded that way (`if k % 2`).
- **P_in.** P − 5^{−a} − P_χ = Σ_{p ≠ 5} (1 − χ(p))p^{−a} = 2Σ_inert p^{−a}. Correct.
- **Truncation.** For x ≥ 2: 0 ≤ log ζ(x) ≤ ζ(x) − 1 ≤ 2^{−x}(1 + 2/(x − 1)) ≤ 3·2^{−x}; |log L(x, χ)| ≤ log ζ(x); and
  0 ≤ log(ζ(x)(1 − 5^{−x})) ≤ log ζ(x). Tail over k > 200 with a ≥ 1: ≤ Σ_{k ≥ 201} 3·2^{−k}/201 = 3·2^{−200}/201, well
  below the 6·2^{−201} = 3·2^{−200} used. Correct (generous by a factor 201). The two error balls are added
  independently in `Pinert`: correct.
- **Remainder.** arctan x = x − x³/3 + x⁵/5 − … alternating with decreasing terms on 0 ≤ x ≤ 1, so
  r(x) = 2 arctan x − 2x ∈ [−(2/3)x³, 0]. Tail: Σ_{p > N} p^{−3a} ≤ ∫_N^∞ t^{−3a}dt = N^{1−3a}/(3a − 1). Correct.
- **Tail as coded.** `tail = (...).upper()` is an upper bound T; `half = T/2`; `- half + arb(0, 1)*half`.
  In python-flint `arb(0, 1)` is midpoint 0, radius 1, i.e. [−1, 1]; the expression is [−T, 0]. Correct sign and size
  (mutant M7 with the other sign is rejected by my value, §6).
- **Character.** `verify_b/vb4_char_check.py`: `dirichlet_char(5, 4)` takes the values 1, −1, −1, 1 at 1, 2, 3, 4
  (numbers 2 and 3 are the two order-4 characters); `acb.dirichlet_l` agrees with `mpmath.dirichlet` and the explicit
  table [0, 1, −1, −1, 1] to better than 1e-40 at s = 1, 1.136, 2, 3 + 2i, 1.136 + 100i. C1 is the class number formula
  for Q(√5) (h = 1, ε = (1 + √5)/2). `Lchi` takes the real part after asserting that the imaginary ball contains 0: fine,
  the true value is real.

## 4. Independent recomputation (`verify_b/vb1_recompute.py`, 250 s)

mpmath only, 40 digits, own sieve, no prime-zeta/Möbius formula. From the Euler product at a real point:
Σ_inert 2 atanh(p^{−a}) = log ζ(a) − log L(a, χ) + log(1 − 5^{−a}), and
D(a) = Σ_inert [2 atan − 2 atanh](p^{−a}) (terms of size (4/3)p^{−3a}) summed directly over the 332 442 inert primes
≤ 10⁷, tail in [−(4/3)·X^{1−3a}/(3a − 1), 0]. mpmath rounding is not rigorous; the stated width is the tail bound only.

| σ | producer (Arb ball) | verifier interval | width | inside the ball |
|---|---|---|---|---|
| 1.05 | 4.19608878230 ± 3.58e-12 | [4.196088782301711103, 4.196088782301711656] | 5.5e-16 | yes |
| 1.135 | 3.146990744625 ± 5.60e-13 | [3.146990744624691522, 3.146990744624691530] | 8.1e-18 | yes |
| 1.136 | 3.139015633578 ± 4.96e-13 | [3.139015633577746750, 3.139015633577746758] | 7.7e-18 | yes |
| 1.15 | 3.0328434557727 ± 8.72e-14 | [3.032843455772780722, 3.032843455772780726] | 3.9e-18 | yes |
| 1.1733 | 2.8753760206103 ± 7.30e-14 | [2.875376020610370130, 2.875376020610370131] | 1.2e-18 | yes |

Agreement: every digit the producer prints (12 to 14 significant). π − A(1.136) = 0.00257702; A(1.135) − π = 0.00539809.
A second, crude route (direct Σ 2 arctan over p ≤ 10⁷ plus the tail estimate E₁((σ − 1) log 10⁷), not a bound) gives
3.1390154 at 1.136 and 3.1469905 at 1.135: 7 digits, same side of π. Root of A(σ) = π: σ ≈ 1.135676 (float).

## 5. Attempt to break the inequality

`verify_b/vb2_arg_scan.py` (python-flint 64 bits, 626 s): H = (L/ζ)/(1 + 3w), continuous argument unwrapped from t = 0,
t ≤ 2000. Largest step of the argument between samples 0.65 rad, so the unwrapping is safe.

| σ | step | points | max \|arg H\| (at t) | A(σ) | π | min \|F\| (at t) | min \|1 + H\| |
|---|---|---|---|---|---|---|---|
| 1.136 | 0.05 | 40 001 | 2.4521 (822.5) | 3.1390 | 3.1416 | 0.25853 (1379.6) | 0.6543 |
| 1.15 | 0.1 | 20 001 | 2.4069 (822.5) | 3.0328 | | 0.27362 (1379.6) | 0.6923 |
| 1.2 | 0.1 | 20 001 | 2.2538 (822.5) | (2.867, N4) | | 0.32611 (1379.6) | 0.8090 |
| 1.3 | 0.1 | 20 001 | 1.9837 (822.5) | (2.286, N4) | | 0.42138 (1379.7) | 0.9920 |

The min |F| on 1.15 and 1.3 are those of E4 and of `VERIFY.md` §3.3 (0.27362367, 0.42137599).

Targeted search on Re s = 1.136 (`vb3a_screen.py`, numpy: truncated phase sum over the 25 inert primes < 200 and the
5-part, t ≤ 2·10⁵ step 0.02, 10⁷ points; then `vb3b_exact.py`, python-flint: 262 of the 300 best heights, 11 points
each, 2 882 evaluations, stopped by its 900 s guard): largest |arg H| = **2.5569** at t = 40073.104, smallest
|F| = **0.2260** at t = 141325.98. The truncated model and the exact argument differ by at most 0.036 at the candidates,
so no branch was missed.

No violation of |arg H| ≤ A(σ), no |arg| above 2.56 against π, no |F| below 0.22: **no sign of a zero with
Re s ≥ 1.136**. This is sampling, not a certificate; it only fails to refute.

## 6. Mutants (`verify_b/vb5_mutants.py`, text patches of the frozen script, each run in full)

| Mutant | C1–C4 | U_arg | A(1.136) against §4 | Caught by |
|---|---|---|---|---|
| M0 identity | all pass | 1.136 | contains | — |
| M1a split primes (list and formula) | C3, C4 fail | 1.1 | excludes | controls |
| M1b split primes (formula only) | C2, C3 fail | 1.1 | excludes | controls |
| M2 arctan counted once | C3 fails | 1.1 | excludes | controls |
| **M3 no arcsin(3·5^{−σ})** | **all pass** | 1.1 | excludes (2.636) | recomputation only |
| **M3b no arcsin(5^{−σ})** | **all pass** | 1.117 | excludes (2.978) | recomputation only |
| M4 order-4 character `dirichlet_char(5, 2)` | crash (assert in `Lchi` at C1) | — | — | assertion |
| M5 no parity in P_χ | C2 fails | 1.1 | excludes | controls |
| **M6 remainder dropped (2x for 2 arctan x)** | **all pass** | 1.145 | excludes (3.211) | recomputation only; errs on the safe side |
| **M7 tail sign (+half)** | **all pass** | 1.136 | excludes (ball moved up by T ≈ 2.5e-13) | recomputation only (needs ~1e-14 accuracy) |
| M8 p = 5 not removed from P_in | C2 fails | 1.157 | excludes | controls |
| **M9 truncation error set to 0** | **all pass** | 1.136 | contains | nothing (effect ~1e-60) |
| M10 K = 6 | C2 fails (radius test) | 1.149 | contains (ball ± 0.235) | controls |
| **M11 arcsin x replaced by x** | **all pass** | 1.133 | excludes (3.117) | recomputation only |

Missed by the controls: **M3, M3b, M6, M7, M9, M11**. Of these M3, M3b and M11 are unsound (they lower A and move U_arg
to 1.1, 1.117, 1.133); M7 is unsound by at most 2.5e-13; M6 is conservative; M9 is harmless. My recomputation misses only M9.

## 7. RESULT section: wording

- The headline numbers match the output: A(1.1733), A(1.150), A(1.136), A(1.135), margin 0.0026, 4.9 s
  (`e5_time.txt`: 4.87 s), control figures 2e-12 and 1.5e-12, "N4's estimate about 3.045" (3.005 + 0.04 in `VERIFY.md`).
- "Consequence (if the proof of b.1 is accepted; it is a hand proof, Tier C)": correctly conditioned. The commit title
  says the same. Good.
- "The zeros … (SW Th. 4) lie in 1 < Re s < 1.136": follows from the consequence, given SW Th. 4 as cited in PREREG
  (tier L; I did not re-read Saias–Weingartner). Acceptable inside that conditional bullet.
- "the scan lines σ = 1.15 and 1.3 of E4 could not find anything": correct given the consequence (E4 lines were
  1.01, 1.05, 1.15, 1.3; the first two keep their meaning).
- See N3–N5 for the three places where the wording is stronger or looser than the content.

## 8. Notes

- **N1 (dry run not evidenced).** PREREG says `--dry` was executed before the freeze; no output or timestamp of it is
  archived. The branch is harmless by reading, and the first full run passed, which is what LL-18 wants. For the next
  round, keep the dry-run output next to `start.txt`.
- **N2 (controls do not cover the assembly of A).** C1, C2, C4 test the character, P_in and the factorisation; C3
  only tests A(1.05) > π, which survives the loss of a whole arcsin term. Three unsound mutants (M3, M3b, M11) pass
  all four controls and give a smaller U_arg. The frozen script is not affected (§4 fixes its value to 12+ digits),
  but a control of the form "A(σ) by a direct sum at a σ where the tail is negligible" (for instance A(3) against
  Σ_{inert p ≤ 10⁵} 2 arctan(p^{−3}) + both arcsin, 1e-9) would have caught M3, M3b, M6 and M11. The dry run already
  computes A(3) but compares it to nothing except π.
- **N3 ("certified").** The PREREG heading and the script docstring say "certified zero-free half-plane". What Arb
  certifies is A(1.136) < π. The half-plane needs b.1. RESULT says so; the headings are frozen and stay as they are,
  but any text for the paper should use RESULT's wording.
- **N4 (control figure).** "L(1, χ) to 3e-26": 3.30e-26 is the radius printed by `str(25)`, not the accuracy of the
  test. The control compares to 1e-30 and passes. Write "to 1e-30".
- **N5 (range of the supremum).** "the true supremum of Re ρ is somewhere in (1, 1.136]": since A(1.136) < π strictly
  and A is continuous, the criterion already gives sup < 1.136 (its root is ≈ 1.135676). And the sentence assumes zeros
  with Re > 1 exist (SW Th. 4); say so in the same sentence.
- **N6 (a slightly better bound exists; verifier's own, float, tier C, not checked by anyone).** The two arcsin bounds
  use the same w. The image of |w| = r under (1 − w)/(1 + 3w) is the circle of centre (1 + 3r²)/(1 − 9r²) and radius
  4r/(1 − 9r²), so |arg((1 − w)/(1 + 3w))| ≤ arcsin(4r/(1 + 3r²)), which is smaller than arcsin r + arcsin 3r
  (0.6393 against 0.6645 at σ = 1.136). With it A′(1.135) = 3.12166 < π and the root moves to σ ≈ 1.13249
  (`vb1_output.txt`). Small gain; it confirms "not claimed sharp". Not part of this round's claim.
- **N7 (scope).** Same model family as the producer (LL-19 §4). The verification covers `9e218c3` only.

## 9. Commands

```
V=experiments/F18_beyond_lattices/verify_b ; cd /mnt/data/xdev-cache/f18bverify
git clone -q --branch prereg/F18-b --depth 1 https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality clone
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 600 /mnt/data/xdev-cache/venv-arb/bin/python3 -I clone/experiments/F18_beyond_lattices/E5/f18_e5.py out.json > rerun_output.txt
taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I $V/vb1_recompute.py vb1.json   > vb1_output.txt    # 250 s
taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I $V/vb4_char_check.py           > vb4_output.txt
taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I $V/vb2_arg_scan.py vb2.json    > vb2_output.txt    # 626 s
taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I $V/vb5_mutants.py clone/experiments/F18_beyond_lattices/E5/f18_e5.py vb1.json mut > vb5_output.txt  # 57 s
taskset -c 2,3 nice -n 19 python3 -I $V/vb3a_screen.py 200000 vb3_cands.json                          > vb3a_output.txt   # 49 s, system python (numpy 2.3.5)
taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I $V/vb3b_exact.py vb3_cands.json vb3.json > vb3b_output.txt  # 901 s
```
One job at a time, each under 20 min. Outputs copied to `verify_b/`.

## 10. Tiers (recommendation only, no promotion)

A(1.136) < π, A(1.135) > π, A(1.15) < π, A(1.1733) < π: Arb computation, reproduced and recomputed independently;
candidate for B, human decision. "F has no zero with Re s ≥ 1.136": C (hand proof b.1, reviewed here without finding a
gap) + that computation. Verification by another model family, or a Lean statement of b.1, is still open.
