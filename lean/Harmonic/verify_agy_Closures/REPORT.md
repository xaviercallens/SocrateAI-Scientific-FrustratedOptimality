# Independent Cross-Model Verification Report — `Harmonic/Closures.lean`

- **Verifier**: Antigravity (Google Gemini model family — independent of the Claude producer)
- **Date**: 2026-12-27
- **File Audited**: `$FO/lean/Harmonic/Closures.lean` (commit `f351cf9`, introduced in `9e4718d`, SHA-256 `e1794f620b6020ce06aaa6a7b4240871e26e611bc669dabe295654c95da7f4b6`)
- **Toolchain**: Lean `v4.34.0-rc2` (`-DautoImplicit=false -j1`, Mathlib `85e3a25e00`) via `lc.sh` (one job at a time)
- **Checkout Integrity**: `$FO` untouched (`git status -s` empty); all verifier files written only inside `$OUT/`.
- **Verdict**: **accept with corrections** *(all proved statements compile cleanly with `rc=0`, zero `sorry`/`admit`, standard axioms only, and full header honesty; minor hardening recommended so `pairs_count` rejects duplicate/incomplete pair lists and `#print axioms` covers all 7 `theorem` declarations).*

---

## 1. Baseline Recompilation & Axiom Audit (Unmodified File)

Command:
`bash $WORK/lc.sh $FO/lean Harmonic/Closures.lean $OUT/compile_00_original.txt`

Result: **`rc=0`** (byte-identical to `fo/lean/Harmonic/Closures_compile_output.txt`). Source scan confirms **zero** `sorry`, **zero** `admit`, **zero** `axiom` / `constant` / `opaque` / `unsafe` declarations, and **zero** `Lean.ofReduceBool` / `Lean.trustCompiler` kernel-bypass axioms. Exact `#print axioms` output:
```text
'Harmonic.Closures.balance_le_one_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Harmonic.Closures.rocksalt_low_pairs' does not depend on any axioms
'Harmonic.Closures.rocksalt_high_pairs' depends on axioms: [propext]
'Harmonic.Closures.bohr_excludes' depends on axioms: [propext, Classical.choice, Quot.sound]
'Harmonic.Closures.mixture_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Harmonic.Closures.landau_skeleton' depends on axioms: [propext, Classical.choice, Quot.sound]
rc=0
```
*(Note: A 7th theorem, `pairs_count` on line 45, is omitted from `#print axioms`; our `compile_c0_control.txt` confirms `'Harmonic.Closures.pairs_count' does not depend on any axioms`.)*

---

## 2. Statement Adequacy & Header Honesty

1. **`balance_le_one_iff` (lines 26–32)**:
   - *Plain meaning*: For real numbers $a_1, a_2, n_1 > 0$ and $n_1 < n_2$, $\frac{\log(a_2/a_1)}{\log(n_2/n_1)} \le 1 \iff a_2 n_1 \le a_1 n_2$.
   - *Adequacy & honesty*: **Sound and honest.** Uses real logarithm monotonicity (`Real.log_pos`, `Real.log_le_log_iff`) to convert the balance-height inequality $\sigma_0 \le 1$ into cross-multiplication without logarithms. All four hypotheses (`0 < a1`, `0 < a2`, `0 < n1`, `n1 < n2`) are necessary (given Mathlib's conventions `Real.log x = Real.log |x|` and `x / 0 = 0`).
2. **`rocksalt_low_pairs` (lines 35–39) & `rocksalt_high_pairs` (lines 41–43) [+ `pairs_count`, line 45]**:
   - *Plain meaning*: Every 4-tuple $p = (n_1, a_1, n_2, a_2)$ in `lowPairs` satisfies $a_2 n_1 \le a_1 n_2$, every 4-tuple in `highPairs` satisfies $a_1^2 n_2^3 < a_2^2 n_1^3$, and `lowPairs.length + highPairs.length = 15`.
   - *Encoding & pair check*: In Lean, `ℕ × ℕ × ℕ × ℕ` right-associates as `ℕ × (ℕ × (ℕ × ℕ))`, so `p.1 = n1`, `p.2.1 = a1`, `p.2.2.1 = n2`, `p.2.2.2 = a2`. Thus `p.2.2.2 * p.1 ≤ p.2.1 * p.2.2.1` is indeed $a_2 n_1 \le a_1 n_2$ ($\iff \sigma_0 \le 1$), and `p.2.1 ^ 2 * p.2.2.1 ^ 3 < p.2.2.2 ^ 2 * p.1 ^ 3` is indeed $a_1^2 n_2^3 < a_2^2 n_1^3$ ($\iff \sigma_0 > 3/2$ for positive reals with $n_1 < n_2$). For charged rock-salt ($\sum_{\mathbf{v}\in\mathbb{Z}^3\setminus\{0\}} (-1)^{x+y+z}|\mathbf{v}|^{-2s}$), $x^2+y^2+z^2 \equiv x+y+z \pmod 2$ gives shell coefficients $(-1)^n r_3(n) = [-6, 12, -8, 6, -24, 24]$ for $n = 1..6$, so $|a_n| = [6, 12, 8, 6, 24, 24]$ (`verify_encodings.py`). External check confirms `lowPairs` (11 tuples) and `highPairs` (4 tuples) encode all $\binom{6}{2} = 15$ distinct pairs $1 \le n_1 < n_2 \le 6$ with exact $r_3(n)$ magnitudes.
   - *Adequacy caveats (`F1`, `F2`)*: Inside Lean, `lowPairs` and `highPairs` are literal lists not tied to `Harmonic.R3Summable.r3` or `Harmonic.naclCoef` (already in sibling files), `pairs_count` checks only list length (`11 + 4 = 15`, not `Nodup` or pair coverage — see surviving mutant `M6`), and the real-log equivalence $\sigma_0 > 3/2 \iff a_1^2 n_2^3 < a_2^2 n_1^3$ is noted in the header (`in the form a₁² n₂³ < a₂² n₁³`) rather than proved as a companion theorem to `balance_le_one_iff`.
3. **`bohr_excludes` (lines 48–49)**:
   - *Plain meaning*: No $\sigma_a, \sigma_u, \theta, \sigma_0, r \in \mathbb{R}$ satisfy $\sigma_a \le \sigma_u + \frac{1}{2}$, $\sigma_u \le \theta$, $\sigma_a = \frac{3}{2}$, $\theta = \sigma_0 - r$, $r > 0$, and $\sigma_0 \le 1$.
   - *More than linear arithmetic?* **No.** There is no Dirichlet series or complex function in the statement — only five unconstrained real variables closed by `by linarith` ($\frac{3}{2} \le \sigma_0 - r + \frac{1}{2} < \frac{3}{2}$). The header and docstring disclose this with complete honesty (`WHAT IS ONLY LINEAR ARITHMETIC OR LOGIC, WITH THE ANALYSIS AS EXPLICIT HYPOTHESES`).
4. **`mixture_pos` (lines 51–56)**:
   - *Plain meaning*: For any measurable space $\alpha$, non-zero measure $\mu$ on $\alpha$, and $\mu$-integrable $F : \alpha \to \mathbb{R}$ with $\forall x, 0 < F(x)$, the Bochner integral satisfies $0 < \int_\alpha F(x)\,d\mu(x)$.
   - *Satisfiable & non-vacuous?* **Yes.** `mixture_pos` deliberately omits `[IsFiniteMeasure μ]`, so its hypotheses hold both for finite measures (e.g. $\alpha = \text{Unit}$, $\mu = \delta_{()}$, $F \equiv 1$, machine-checked in `c1_root`) and for infinite measures on $\alpha = [0, \infty)$ such as Lebesgue measure or $d\mu(x) = \frac{x^{p-2}}{\Gamma(p-1)}dx$ ($p > 1$) paired with Track ZC's exponentially decaying $F(x) = e_A(x) - e_B(x) = \Theta(e^{-x}) > 0$. Minor note (`F3`): because `hF : ∀ x, 0 < F x` quantifies over all `x : α` (rather than `∀ᵐ x ∂μ` or a set integral), applying it to $x \ge 0$ requires choosing the subtype $\alpha = \text{Set.Ici } (0 : \mathbb{R})$. As the header honestly states, the Tonelli/Fubini sum-integral exchange is outside Lean.
5. **`landau_skeleton` (lines 60–63)**:
   - *Plain meaning*: If `EventuallyOneSigned` implies $\exists \sigma_c \ge \text{re}\rho$ with `realZero σc`, and $\forall \sigma \ge \text{re}\rho, \neg\text{realZero }\sigma$, then `¬ EventuallyOneSigned`.
   - *More than logic?* **No.** `EventuallyOneSigned : Prop` and `realZero : ℝ → Prop` are opaque variables; the proof (`intro h; obtain ⟨σc, hz, hle⟩ := hL h; exact hNo σc hle hz`) is pure constructive first-order logic (`#print axioms` reports `[propext, Classical.choice, Quot.sound]` solely because the type mentions `ℝ` and `LE ℝ`). All analytic content (Mellin integral, complex-zero pole of $\frac{1}{s Z_h(s)}$, Landau's 1905 theorem, removable zero at $s = 12$, and Arb interval certificates) lives inside hypotheses `hL` and `hNo`, exactly as the header states.

---

## 3. Verifier Mutants & Counterexamples

Under host load (`load avg ~15`), `import Mathlib` takes `21m19s`; positive control `c0_root` verified that the 3 actual Mathlib imports (`Log.Basic`, `Integral.Bochner.Basic`, `Tactic.Linarith`) compile unmodified `Closures.lean` with **`rc=0`** and identical `#print axioms` in `90s`. All mutants (`out/m1_root`..`out/m6_root`) were compiled sequentially (one job at a time) via `lc.sh`:

| ID | Mutation in `Closures.lean` | Lean Outcome | Mathematical Truth & Explicit Counterexample / Explanation |
|---|---|---|---|
| **M1** | Replace `(5,24,6,24)` in `lowPairs` by `(3,8,5,24)` | **Rejected (`rc=1`)** (`decide` proved false) | **False.** At $p = (3, 8, 5, 24)$, $a_2 n_1 = 24 \cdot 3 = 72 \not\le 40 = 8 \cdot 5 = a_1 n_2$ (balance height $\frac{\log 3}{\log(5/3)} \approx 2.1507 > 1$). |
| **M2** | Reverse RHS of `balance_le_one_iff` to `a1 * n2 ≤ a2 * n1` | **Rejected (`rc=1`)** (`linarith` failed) | **False.** Counterexample: $a_1 = 1, a_2 = 1, n_1 = 1, n_2 = 2$ ($>0, n_1 < n_2$). LHS $= \frac{\log 1}{\log 2} = 0 \le 1$ holds, but $a_1 n_2 = 2 \not\le 1 = a_2 n_1$. |
| **M3** | Drop `hn : n1 < n2` in `balance_le_one_iff` (keeping `0 < n2`) | **Rejected (`rc=1`)** (`linarith` failed on `n2 ≤ n1`) | **False.** Counterexample 1 ($n_1 > n_2$): $a_1 = 1, a_2 = 1, n_1 = 2, n_2 = 1 \implies \frac{0}{-\log 2} = 0 \le 1$ vs $2 \le 1$. Counterexample 2 ($n_1 = n_2$): $a_1 = 1, a_2 = 2, n_1 = n_2 = 1 \implies \frac{\log 2}{0} = 0 \le 1$ in Mathlib vs $2 \le 1$. |
| **M4** | Drop `hμ : μ ≠ 0` in `mixture_pos` | **Rejected (`rc=1`)** (unsolved goal `⊢ ¬μ = 0`) | **False.** Counterexample: $\alpha = \text{Unit}$, $\mu = 0$ (zero measure), $F \equiv 1$. Then $\forall x, 0 < F(x)$ and `Integrable F 0` hold, but $\int F\,d0 = 0 \not> 0$. |
| **M5** | Weaken `hr : 0 < r` to `hr : 0 ≤ r` in `bohr_excludes` | **Rejected (`rc=1`)** (`linarith` failed) | **False** (tests the exact $\sigma_0 = 1$ boundary of rock-salt pair `(1,2)`). Counterexample: $\sigma_a = \frac{3}{2}, \sigma_u = 1, \theta = 1, \sigma_0 = 1, r = 0$ satisfies all six hypotheses. |
| **M6** | Replace `(1,6,3,8)` in `lowPairs` with duplicate `(1,6,2,12)` (omitting pair `(1,3)`) | **Survived (`rc=0`)** *(spec-gap probe)* | Each entry still satisfies $a_2 n_1 \le a_1 n_2$ ($12 \le 12$) and `lowPairs.length + highPairs.length = 11 + 4 = 15`; survives because `Closures.lean` lacks a `Nodup` / $1 \le n_1 < n_2 \le 6$ / `r3` theorem (`F1`). |

---

## 4. Findings (With Severity)

| ID | Severity | Finding | Recommended Action |
|---|---|---|---|
| **F1** | **Minor** | `lowPairs` and `highPairs` are literal lists without a Lean theorem asserting `(lowPairs ++ highPairs).Nodup`, coverage of $1 \le n_1 < n_2 \le 6$, or `a_i = r3 n_i` (`Harmonic.R3Summable.r3`); duplicate-pair mutant `M6` compiles (`rc=0`). | Add a `decide` theorem asserting `(lowPairs ++ highPairs).Nodup` and checking `1 ≤ n1 < n2 ≤ 6` and `a_i = r3 n_i` (or `|naclCoef n_i|`). |
| **F2** | **Minor** | 7th theorem `pairs_count` (line 45) is omitted from `#print axioms` and the header list; the real-log equivalence $\sigma_0 > 3/2 \iff a_1^2 n_2^3 < a_2^2 n_1^3$ is stated in the header (`in the form ...`) rather than formalized alongside `balance_le_one_iff`. | Add `#print axioms Harmonic.Closures.pairs_count` (and optionally `balance_gt_three_halves_iff`). |
| **F3** | **Minor** | `mixture_pos` assumes `∀ x : α, 0 < F x` on all of `α`; applying it to Track ZC ($x \ge 0$) requires setting `α := Set.Ici (0 : ℝ)` rather than `α := ℝ` with a measure supported on $[0, \infty)$. | Document `α = Set.Ici (0 : ℝ)` in a docstring or generalize `hF` to `∀ᵐ x ∂μ, 0 < F x`. |
| **F4** | **Info** | `import Mathlib` takes ~21 min on 1 `nice -n 19` core under load vs `10–90s` with the 3 actual Mathlib imports (`Log.Basic`, `Integral.Bochner.Basic`, `Tactic.Linarith`). | Optional: narrow imports for faster CI/replay. |

---

## 5. What Was Not Checked

1. **Analytic & numerical theorems explicitly outside `Closures.lean`**: Bohr's 1913 theorem ($\sigma_u \le \theta$), Bohr's inequality ($\sigma_a \le \sigma_u + \frac{1}{2}$), exact divergence of $\sum r_3(n) n^{-3/2}$ giving $\sigma_a = \frac{3}{2}$, Landau's 1905 theorem and the Mellin formula $\int_1^\infty M_L(x)x^{-s-1}dx = \frac{1}{s Z_h(s)}$, Tonelli/Fubini sum-integral exchange for crystal Yukawa mixtures, and external ball-arithmetic certificates (`L3`, `Track ZC`).
2. **Recompilation of sibling Lean modules**: We read `Harmonic/TwoShell.lean`, `Harmonic/TwoLayer.lean`, and `Harmonic/R3Summable.lean` for context, and did not recompile those files in this session.
3. **Full `import Mathlib` runs on mutants `M1`–`M6`**: Unmodified `Closures.lean` was recompiled as-is with full `import Mathlib` (`compile_00_original.txt`, `rc=0`, `21m19s`); mutants `M1`–`M6` were compiled against the validated 3-import header (`c0_root`, `rc=0`) to stay within single-core time limits, accompanied by explicit mathematical counterexamples proving `M1`–`M5` false over Mathlib as well.
4. **External literature / network**: Per hard rules (`no network`), no external queries were executed.
