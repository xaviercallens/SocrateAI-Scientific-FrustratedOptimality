# LEECH_M4_SCOUT — infinitely many zeros of `LSeries leechCoeff` just right of Re s = 12

Scout for milestone M4 (`LEECH_TOOLS.md` §2, M4 row; §6c). Written 16 Dec 2026, 21:05–21:35 CET, by Claude Code
(producer). **Nothing here is in the library and no tier is proposed or promoted.** The Lean text in §4 is
*candidate code*: it compiled in a scratch file (rc=0, details in §3), and it needs an independent verifier and
a decision from Xav before anything moves into `FrustratedOptimality/`.

## 0. Result in one paragraph

The cheapest route is **Bohr almost periodicity plus the one certified zero**, with no Diophantine constants,
no Rouché, no Kronecker and no Euler product. (1) Pigeonhole on the compact torus gives, for any finite set of
unit complex numbers, a common power q ≥ 1 close to 1. Applied to n^(−iT), n ≤ M, this gives heights τ = qT ≥ T
with every |n^(−iτ) − 1| < η. (2) With the tail of Σ‖a(n)‖n^(−σ) cut at M, this gives
‖Z(s + iτ) − Z(s)‖ ≤ δ uniformly on Re s ≥ σ (Bohr 1922). (3) The M3 zero z0 is isolated because Z ≠ 0 at
13.412 + 0i and the half-plane is connected (identity theorem). So ‖Z‖ has a positive minimum m on a small circle
around z0. With δ = m/3, the minimum-modulus criterion `ZeroExist.exists_zero_of_approx_on_sphere` (already in
`LeechZeroExist.lean`) gives a zero of Z(· + iτ) inside the circle. Steps 1–3 compiled at our pin. The result is a
candidate statement for the σ-formula series:

```lean
theorem M4Scout.leech_LSeries_zeros_unbounded (T : ℝ) :
    ∃ s : ℂ, 12.36 < s.re ∧ s.re < 12.41 ∧ T < s.im ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s
-- 'M4Scout.leech_LSeries_zeros_unbounded' depends on axioms: [propext, Classical.choice, Quot.sound]
```

This is the shape of the frozen F1.2 (`∀ T, ∃ s, 12.36 < s.re ∧ T < s.im ∧ LSeries a s = 0`) with
`a := leechCoeff`. F1.2 itself is stated for `LeechZeros.a`, which is still `sorry`. Matching the two is the
same human gate as for F1.1/M3; it is not touched here. With M5 (`leechCoeff m` = number of Leech vectors of
norm 2m, proposed tier A, other package) this would be the lattice statement.

The constants are never computed. The argument needs no explicit Dirichlet bound, because only the existence
of some τ ≥ T is used, not its size or density. Positive density of the zeros, as in Nakamura–Pańkowski, would
need the quantitative version (relatively dense almost periods) and is **not** claimed.

## 1. Literature (part A)

Read in full by me: Nakamura–Pańkowski (arXiv:1501.02045v5, all 12 pages through alphaXiv). The other entries
are citations I checked at the bibliographic level only, as marked.

| Reference | What it gives for M4 | Checked |
|---|---|---|
| T. Nakamura, Ł. Pańkowski, *Value distribution for the derivatives of the logarithm of L-functions from the Selberg class in the half-plane of absolute convergence*, J. Math. Anal. Appl. 433 (2016); arXiv:1501.02045 | Cor. 1.6 and the remark after it: ζ(s; L24) = (65520/691)(ζ(s)ζ(s−11) − L(s, Δ)) has infinitely many zeros (≫ T up to height T) in 12 < σ < 12 + δ, for every δ > 0. Proof: Cassels-type construction of a point where a "random" Euler product takes the value (Lemma 2.3, needs Landau, prime counting with \|a(p)\| > p^−ε, Ramanujan–Deligne bound), then **Lemma 2.4: Rouché + Kronecker** gives positive density of τ. §3 quotes Bohr's almost-periodicity theorem and uses it in Prop. 3.2 exactly as in our step 2 | read in full |
| H. Bohr, *Über eine quasi-periodische Eigenschaft Dirichletscher Reihen mit Anwendung auf die Dirichletschen L-Funktionen*, Math. Ann. 85 (1922) 115–122 | Every Dirichlet series with finite abscissa of absolute convergence σa is almost periodic on σ ≥ σa + δ: for each ε, every interval of some length l contains a τ with \|f(s+iτ) − f(s)\| < ε for all such s. **This is our step 2** (we prove only "unbounded set of τ", which is weaker and enough) | statement as quoted in NP §3 |
| H. Davenport, H. Heilbronn, *On the zeros of certain Dirichlet series I, II*, J. London Math. Soc. 11 (1936) 181–185, 307–312 | Hurwitz ζ(s, α) has infinitely many zeros in σ > 1 for α rational ≠ 1/2, 1 or transcendental; the Epstein case (II). Method: one zero from a value argument, then translation by almost periodicity + Rouché | citation (NP ref. [9]) |
| J. W. S. Cassels, *Footnote to a note of Davenport and Heilbronn*, J. London Math. Soc. 36 (1961) 177–184 | Extends DH to algebraic irrational α; source of the construction in NP Lemma 2.3 | citation (NP ref. [7]) |
| E. Saias, A. Weingartner, *Zeros of Dirichlet series with periodic coefficients*, Acta Arith. 140 (2009) 335–344 | Periodic-coefficient series with no zero in σ > 1 is P(s)L(s, χ). Existence via Kronecker, not constructive | citation (NP ref. [26]) |
| A. R. Booker, F. Thorne, *Zeros of L-functions outside the critical strip*, Algebra & Number Theory 8 (2014) 2027–2042; arXiv:1306.6362 | Generalises Saias–Weingartner to combinations of Euler products | citation |
| M. Righetti, *Zeros of combinations of Euler products for σ > 1*, Monatsh. Math. (2016); arXiv:1412.6331. Also *On the density of zeros of linear combinations of Euler products for σ > 1*, arXiv:1506.05716 | Same, with density of zeros; non-constructive | citation (seen in search results) |
| Ł. Pańkowski, M. Righetti, arXiv:1909.08301 | already listed in `LEECH_TOOLS.md` §1 | earlier scout |
| E. Bombieri, A. Ghosh, *Around the Davenport–Heilbronn function*, Russian Math. Surveys 66:2 (2011) 221–270 (Uspekhi Mat. Nauk 66:2, 15–66) | Survey of DH-type functions and zeros of Dirichlet series off the line; background only | bibliographic record (mathnet.ru) |
| N. V. Proskurin, *On the zeros of the zeta function of the Leech lattice*, Zap. Nauchn. Sem. POMI 404 (2012); J. Math. Sci. (N.Y.) 193 (2013) 124–128 | Numerical zeros of ζ(s; L24) in σ > 12, no certificates (the first is our M3 zero) | citation (NP ref. [24]) |
| J. Steuding, *Value-Distribution of L-functions*, LNM 1877, Springer 2007 | Lemma 1.8 (Kronecker), Thm 8.1 (Rouché), §9.5 (almost periodicity), as used by NP | citation |

**Which argument maps best onto Lean, given M3.** The classical "one zero, then infinitely many" proof
(Davenport–Heilbronn, and NP Lemma 2.4 with χ(p) = p^(−iτ0)) is: almost periodicity + Rouché at a known zero.
Rouché is not needed: the minimum-modulus criterion that M3 already uses is enough once ‖Z‖ has a positive lower
bound on a circle around the zero. That bound does not need numerics: it comes from the isolated-zeros theorem
(Z is not identically 0 because M2d proves Z ≠ 0 for Re s ≥ 13.412) and compactness. Kronecker
(inhomogeneous, needs linear independence of log p) is not needed either: the target vector is (1, …, 1), so
the homogeneous Dirichlet/pigeonhole principle suffices. No explicit constants are required for the
"infinitely many" statement; explicit constants (Dirichlet bound Q^N on q) would only matter for a counting
version ≫ T, which none of the frozen statements asks for.

Two simplifications relative to the §6c sketch in `LEECH_TOOLS.md`: (i) no circle lower bound from
`norm_sub_sub_mul_le` and no numbers: isolated zeros + compactness replace them; (ii) no explicit
`simultaneous_dirichlet`: pigeonhole on a finite ε/2-cover of the compact unit polydisc
(`finite_cover_balls_of_compact` + `Finite.exists_ne_map_eq_of_infinite`) gives the common power directly.

## 2. Lean tools (part B)

Our pin: Lean `v4.34.0-rc2`, Mathlib `85e3a25e006c35636f0e53b0e9296caca2685bc0` (`lakefile.lean`; there is no
`lake-manifest.json` in `lean/`, builds use `lc_leech.sh`). TauCeti: local clone at tag `v4.36.0` =
`d91980bdc255e6e50506be147ad9bcb88eb9fcc0`, Lean `v4.36.0`, text search only.

| Need | Name | Where | At our pin? |
|---|---|---|---|
| finite pigeonhole | `Finset.exists_ne_map_eq_of_card_lt_of_maps_to` | `Mathlib/Data/Finset/Card.lean:470` | yes (not used) |
| infinite pigeonhole | `Finite.exists_ne_map_eq_of_infinite` | `Mathlib/Data/Fintype/Pigeonhole.lean:74` | yes, **used** |
| finite cover of a compact set by balls | `finite_cover_balls_of_compact` (alias `IsCompact.finite_cover_balls`) | `Mathlib/Topology/MetricSpace/Pseudo/Basic.lean:263` | yes, **used** |
| one-dimensional Dirichlet | `Real.exists_int_int_abs_mul_sub_le` | `Mathlib/NumberTheory/DiophantineApproximation/Basic.lean:95` | yes (not used) |
| simultaneous Dirichlet | `TauCeti.simultaneous_dirichlet (α : ι → ℝ) {Q : ℝ} (hQ : 1 < Q) : ∃ x y, 0 < y ∧ y ≤ Q ^ card ι ∧ ∀ i, \|x i − α i * y\| ≤ Q⁻¹` | TauCeti `NumberTheory/DiophantineApproximation/Dirichlet.lean:219` | **no** (TauCeti only, Lean 4.36); not needed |
| \|e^{ix} − 1\| ≤ \|x\| | `Real.norm_exp_I_mul_ofReal_sub_one_le` (namespace `Real`!) | `Mathlib/Analysis/SpecialFunctions/Trigonometric/Bounds.lean:260` | yes, used in G1 |
| \|e^x − 1\| ≤ 2\|x\| | `Complex.norm_exp_sub_one_le` | `Mathlib/Analysis/Complex/Exponential.lean:441` | yes |
| e^{2πik} = 1 | `Complex.exp_int_mul_two_pi_mul_I` | Mathlib | yes, used |
| \|n^s\| = n^{Re s} | `Complex.norm_natCast_cpow_of_pos` | `Mathlib/Analysis/SpecialFunctions/Pow/Real.lean:356` | yes, used |
| x^(n·y) = (x^y)^n | `Complex.cpow_nat_mul` | `Mathlib/Analysis/SpecialFunctions/Pow/Complex.lean:110` | yes, used |
| term comparison across Re | `LSeries.norm_term_le_of_re_le_re`, `LSeriesSummable.of_re_le_re` | `Mathlib/NumberTheory/LSeries/Basic.lean:127, 240` | yes, used |
| tail of a series → 0 | `tendsto_sum_nat_add` (additive of `tendsto_prod_nat_add`), `Summable.sum_add_tsum_nat_add`, `summable_nat_add_iff` | `Mathlib/Topology/Algebra/InfiniteSum/NatInt.lean:221–250` | yes, used |
| tsum comparison | `Summable.tsum_le_tsum`, `norm_tsum_le_tsum_norm`, `Summable.tsum_sub` | `InfiniteSum/Order.lean:132`, `Analysis/Normed/Group/InfiniteSum.lean:149` | yes, used |
| isolated zeros / identity theorem | `AnalyticAt.eventually_eq_zero_or_eventually_ne_zero`, `AnalyticOnNhd.eqOn_zero_of_preconnected_of_eventuallyEq_zero` | `Mathlib/Analysis/Analytic/IsolatedZeros.lean:125`, `Uniqueness.lean:204` | yes, used |
| half-plane connected | `convex_halfSpace_re_gt` | Mathlib | yes, used |
| Rouché / argument principle | none in Mathlib at our pin (grep for `rouche`, `argument_principle`: 0 hits). TauCeti `rouche`, `rouche_symm`, `rouche_symm_exists_eq_zero_iff` (`Analysis/Complex/Conformal/Rouche.lean:227–305`), `hurwitz_eventually_exists_eq_zero` (`Conformal/Hurwitz.lean:128`) | — | **no**; not needed |
| almost periodicity of Dirichlet series | not in Mathlib; TauCeti grep for `almost_periodic`/`AlmostPeriodic`: 0 hits | — | **absent**: proved in §4 as `LSeries_almost_period` |
| minimum-modulus zero criterion | `FrustratedOptimality.ZeroExist.exists_zero_of_approx_on_sphere` | `lean/FrustratedOptimality/LeechZeroExist.lean:77` (ours, proposed tier A) | yes, used |
| M3 zero, analyticity, M2d non-vanishing | `Zero1.leech_LSeries_has_zero_beyond_abscissa`, `Zero1.analytic_leech`, `M2d.leech_LSeries_ne_zero_of_13_412_le_re`, `Leech.leechCoeff_LSeriesSummable` | `LeechZero1.lean:883, 95`, `LeechM2d.lean:292`, `LeechCoeff.lean:164` | yes (ours, proposed tier A), used |

## 3. Hosted provers and compilation (part C)

All Lean runs: `lean/lc_leech.sh <file>` (= `taskset -c 2,3 nice -n 19 lean`, our pin, oleans of the repo modules
from `/mnt/data/xdev-cache/leech-olean`), between 21:05 and 21:26 CET, i.e. before the 21:55 cut-off. Nothing was
written to `lean/FrustratedOptimality/`; scratch files outside the repo.

Subgoals I stated:

- **G1** `‖(n : ℂ) ^ (-(I * t)) - 1‖ ≤ |t * Real.log n - 2 * Real.pi * k|` (n > 0, k : ℤ).
- **G2** for `w : Fin N → ℂ` with `‖w i‖ = 1` and `η > 0`: `∃ q, 0 < q ∧ ∀ i, ‖w i ^ q - 1‖ < η` (pigeonhole
  recurrence; replaces simultaneous Dirichlet).
- **G3** for summable nonnegative `g : ℕ → ℝ`: `∃ N, ∑' n, g (n + N) < ε` (tail bound).
- **G4** the full M4 step (§4), only attempted by hand.

| Tool | Calls | Outcome |
|---|---|---|
| `jepa_leanlm_prove` (MCP) on G1 | 1 | **returned the proof of a different theorem** (`ucb1_sample_threshold_bounds_bonus`, a `Nat` division lemma from `HiveMindSpec.lean`, with free variables `L`, `gap`) under G1's statement, while reporting `triaxial_epistemic_audit.passed: true`, `signature_preserved: true`. It cannot compile (unknown identifiers). Same failure mode as the earlier bench |
| `jepa_leanlm_retrieve` (MCP) | 1 | 5 hits, all from `HiveMindSpec.lean` (UCB, cache, ratchet lemmas), cosine ≈ 0.2, none relevant. The index holds 169 HiveMind spec theorems and no Mathlib |
| `hivemind/jepa-leanlm-v3` (gateway) | 5 (G1 ×1, G2 ×2, G3 ×2) | G1 answered (15 s, 409 tokens) in **Lean 3 syntax** (`begin … end`) calling a non-existent `Complex.norm_le_exp_norm`; cannot parse in Lean 4, not compiled. The other 4 calls: HTTP 502 |
| `hivemind/deepseek-lean` (gateway) | 8 (G1 ×2, G2 ×3, G3 ×3) | 7 × HTTP 502/503 (some after a 120 s wait). One answer on G3 (36 s, 287 tokens): the proof body is `exact?`, a library-search request, not a proof. Not accepted |
| `hivemind/goedel-lean` (gateway) | 7 (G1 ×2, G2 ×2, G3 ×3) | 7 × HTTP 502/503 |

Cost: about 700 tokens billed in total on the gateway (two answered calls with usage reported: 409 + 287
tokens), so at most about 1.4 HMT at the account's price cap of 2 per 1k tokens. Wall time lost to 502/503:
about 10 min. The key was read by a
script from the credentials file and never printed or logged.

**Which tool helped: none of the hosted provers.** G1, G2, G3 (as part of `LSeries_almost_period`) and G4 were
written by hand (Claude Code) and compiled with Lean. Builds:

| File (scratch) | rc | time | note |
|---|---|---|---|
| `M4a.lean` (G2 + height lemma) | 1 | 131 s | one cast mismatch `↑(↑q * T)` vs `↑↑q * ↑T` |
| `M4b.lean` (+ G1, Bohr lemma) | 1 | 46 s | same cast error; G1 needed the `Real.` namespace; Bohr lemma elaborated without error |
| `M4c.lean` | 0 | 44 s | G1, G2, Bohr lemma |
| `M4d.lean` (+ translation theorem, Leech corollary) | 0 | 47 s | first try; only unused-simp-arg lints |
| `M4Scout.lean` = §4 below, sha256 `51cf3285…38bf3` (full hash in the commit message) | **0** | 47 s | no warnings or errors (rebuilt at 21:25 to check); `grep` for `sorry`, `admit`, `native_decide`, `axiom `, `set_option`: 0 hits; `#print axioms` of the four main theorems: `[propext, Classical.choice, Quot.sound]` |
| `M4Scout_mut.lean` (mutant: `12.37 < s.re`) | **1** | 49 s | `linarith failed`, as it should: ε = 0.024 only gives Re s > Re z0 − 0.024 > 12.36 |

Not done: `leanchecker` replay, a fresh-clone build, a review by a second agent.

## 4. Candidate code (not in the library)

Self-contained file; imports `FrustratedOptimality.LeechZero1` and `FrustratedOptimality.LeechM2d` (for the
last theorem only; everything before it needs `LeechZeroExist` only). 262 lines.

```lean
import Mathlib
import FrustratedOptimality.LeechZero1
import FrustratedOptimality.LeechM2d

open Complex Metric

namespace M4Scout

/-- Pigeonhole recurrence on the torus: finitely many unit complex numbers have a common
power `q ≥ 1` close to 1. -/
theorem exists_pow_near_one {N : ℕ} (w : Fin N → ℂ) (hw : ∀ i, ‖w i‖ = 1) {η : ℝ} (hη : 0 < η) :
    ∃ q : ℕ, 0 < q ∧ ∀ i, ‖w i ^ q - 1‖ < η := by
  have hK : IsCompact (closedBall (0 : Fin N → ℂ) 1) := isCompact_closedBall 0 1
  obtain ⟨t, -, ht, hcov⟩ := finite_cover_balls_of_compact hK (half_pos hη)
  have hmem : ∀ k : ℕ, (fun i => w i ^ k) ∈ closedBall (0 : Fin N → ℂ) 1 := by
    intro k
    rw [mem_closedBall_zero_iff, pi_norm_le_iff_of_nonneg zero_le_one]
    intro i
    rw [norm_pow, hw i, one_pow]
  have hc : ∀ k : ℕ, ∃ x ∈ t, (fun i => w i ^ k) ∈ ball x (η / 2) := fun k => by
    simpa using hcov (hmem k)
  choose c hct hcb using hc
  have := ht.to_subtype
  obtain ⟨k, l, hkl, heq⟩ :=
    Finite.exists_ne_map_eq_of_infinite (fun k : ℕ => (⟨c k, hct k⟩ : t))
  have heq' : c k = c l := congrArg Subtype.val heq
  have hd : ∀ a b : ℕ, c a = c b → dist (fun i => w i ^ a) (fun i => w i ^ b) < η := by
    intro a b hab
    calc dist (fun i => w i ^ a) (fun i => w i ^ b)
        ≤ dist (fun i => w i ^ a) (c a) + dist (c a) (fun i => w i ^ b) := dist_triangle _ _ _
      _ < η / 2 + η / 2 := by
          refine add_lt_add (hcb a) ?_
          rw [hab, dist_comm]; exact hcb b
      _ = η := add_halves η
  have key : ∀ a b : ℕ, a < b → dist (fun i => w i ^ a) (fun i => w i ^ b) < η →
      ∃ q : ℕ, 0 < q ∧ ∀ i, ‖w i ^ q - 1‖ < η := by
    intro a b hab h
    refine ⟨b - a, Nat.sub_pos_of_lt hab, fun i => ?_⟩
    have h1 : ‖w i ^ b - w i ^ a‖ < η := by
      rw [← dist_eq_norm, dist_comm]
      exact lt_of_le_of_lt (dist_le_pi_dist (fun i => w i ^ a) (fun i => w i ^ b) i) h
    have h2 : w i ^ b - w i ^ a = w i ^ a * (w i ^ (b - a) - 1) := by
      rw [mul_sub, ← pow_add, Nat.add_sub_cancel' hab.le, mul_one]
    rwa [h2, norm_mul, norm_pow, hw i, one_pow, one_mul] at h1
  rcases lt_or_gt_of_ne hkl with h | h
  · exact key k l h (hd k l heq')
  · exact key l k h (hd l k heq'.symm)

/-- `n ^ (-(I t))` has norm 1 for `n ≥ 1`. -/
theorem norm_natCast_cpow_neg_I_mul {n : ℕ} (hn : 0 < n) (t : ℝ) :
    ‖(n : ℂ) ^ (-(I * t))‖ = 1 := by
  rw [norm_natCast_cpow_of_pos hn]
  simp

/-- Multiples of a height: `n ^ (-(I (q t))) = (n ^ (-(I t))) ^ q`. -/
theorem natCast_cpow_neg_I_mul_nat (n q : ℕ) (t : ℝ) :
    (n : ℂ) ^ (-(I * ((q : ℂ) * t))) = ((n : ℂ) ^ (-(I * t))) ^ q := by
  rw [← cpow_nat_mul]
  congr 1
  ring

/-- Homogeneous simultaneous recurrence for `n ^ (-(I τ))`, `1 ≤ n ≤ N`, with `τ = q T ≥ T`. -/
theorem exists_height_near_one (N : ℕ) {T η : ℝ} (hT : 0 < T) (hη : 0 < η) :
    ∃ τ : ℝ, T ≤ τ ∧ ∀ n : ℕ, 0 < n → n ≤ N → ‖(n : ℂ) ^ (-(I * τ)) - 1‖ < η := by
  obtain ⟨q, hq, h⟩ := exists_pow_near_one (fun i : Fin N => ((i.val + 1 : ℕ) : ℂ) ^ (-(I * T)))
    (fun i => norm_natCast_cpow_neg_I_mul (Nat.succ_pos _) T) hη
  refine ⟨q * T, ?_, fun n hn hnN => ?_⟩
  · have : (1 : ℝ) ≤ q := by exact_mod_cast hq
    nlinarith
  · have := h ⟨n - 1, by omega⟩
    simp only at this
    rw [Nat.sub_add_cancel hn] at this
    rwa [Complex.ofReal_mul, Complex.ofReal_natCast, natCast_cpow_neg_I_mul_nat]

/-- G1: `‖n^(-(I t)) - 1‖ ≤ |t log n - 2π k|` for every integer `k`. -/
theorem norm_natCast_cpow_neg_I_mul_sub_one_le {n : ℕ} (hn : 0 < n) (t : ℝ) (k : ℤ) :
    ‖(n : ℂ) ^ (-(I * t)) - 1‖ ≤ |t * Real.log n - 2 * Real.pi * k| := by
  have hn' : (n : ℂ) ≠ 0 := by exact_mod_cast hn.ne'
  have key : (n : ℂ) ^ (-(I * t)) = exp (I * ((2 * Real.pi * k - t * Real.log n : ℝ) : ℂ)) := by
    rw [cpow_def_of_ne_zero hn', ← Complex.ofReal_natCast,
      ← Complex.ofReal_log (Nat.cast_nonneg n)]
    have h2 : exp (k * (2 * Real.pi * I)) = 1 := Complex.exp_int_mul_two_pi_mul_I k
    rw [show I * (((2 * Real.pi * k - t * Real.log n : ℝ)) : ℂ)
        = ↑(Real.log n) * -(I * ↑t) + k * (2 * Real.pi * I) by push_cast; ring, exp_add, h2,
      mul_one]
  rw [key]
  refine Real.norm_exp_I_mul_ofReal_sub_one_le.trans ?_
  rw [Real.norm_eq_abs, abs_sub_comm]

open LSeries in
theorem term_add_I_mul (f : ℕ → ℂ) (s : ℂ) (τ : ℝ) (n : ℕ) :
    term f (s + I * τ) n = term f s n * (n : ℂ) ^ (-(I * τ)) := by
  rcases eq_or_ne n 0 with rfl | hn
  · simp
  · have hn' : (n : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hn
    rw [term_of_ne_zero hn, term_of_ne_zero hn, cpow_add _ _ hn', cpow_neg, ← div_div,
      div_eq_mul_inv (f n / _)]

open LSeries Filter Topology in
/-- **Bohr almost periodicity (homogeneous form).** An L-series summable at the real point `σ`
has arbitrarily high `δ`-almost periods, uniformly on the closed half-plane `σ ≤ Re s`. -/
theorem LSeries_almost_period {f : ℕ → ℂ} {σ : ℝ} (hf : LSeriesSummable f σ) {δ : ℝ}
    (hδ : 0 < δ) {T : ℝ} (hT : 0 < T) :
    ∃ τ : ℝ, T ≤ τ ∧ ∀ s : ℂ, σ ≤ s.re → ‖LSeries f (s + I * τ) - LSeries f s‖ ≤ δ := by
  set g : ℕ → ℝ := fun n => ‖term f σ n‖ with hg
  have hgs : Summable g := hf.norm
  have hg0 : ∀ n, 0 ≤ g n := fun n => norm_nonneg _
  set S := ∑' n, g n with hSdef
  have hS : 0 ≤ S := tsum_nonneg hg0
  obtain ⟨M, hM⟩ : ∃ M, ∑' k, g (k + M) < δ / 4 :=
    ((tendsto_sum_nat_add g).eventually (gt_mem_nhds (by positivity : (0 : ℝ) < δ / 4))).exists
  set η := δ / (2 * (S + 1)) with hηdef
  have hη : 0 < η := by positivity
  obtain ⟨τ, hτ, hnear⟩ := exists_height_near_one M hT hη
  refine ⟨τ, hτ, fun s hs => ?_⟩
  have hre : (σ : ℂ).re ≤ s.re := by simpa using hs
  have hre' : (σ : ℂ).re ≤ (s + I * τ).re := by simpa using hs
  have hs1 : LSeriesSummable f s := hf.of_re_le_re hre
  have hs2 : LSeriesSummable f (s + I * τ) := hf.of_re_le_re hre'
  set F : ℕ → ℂ := fun n => term f (s + I * τ) n - term f s n with hFdef
  have hF : ∀ n, ‖F n‖ = ‖term f s n‖ * ‖(n : ℂ) ^ (-(I * τ)) - 1‖ := by
    intro n
    simp only [hFdef, term_add_I_mul, ← norm_mul]
    congr 1
    ring
  have hle : ∀ n, ‖term f s n‖ ≤ g n := fun n => norm_term_le_of_re_le_re f hre n
  have hFle2 : ∀ n, ‖F n‖ ≤ 2 * g n := by
    intro n
    rcases eq_or_ne n 0 with rfl | hn
    · simp [hFdef, hg]
    · rw [hF]
      have h2 : ‖(n : ℂ) ^ (-(I * τ)) - 1‖ ≤ 2 := by
        refine (norm_sub_le _ _).trans ?_
        rw [norm_natCast_cpow_neg_I_mul (Nat.pos_of_ne_zero hn), norm_one]
        norm_num
      nlinarith [hle n, norm_nonneg (term f s n), norm_nonneg ((n : ℂ) ^ (-(I * τ)) - 1)]
  have hFs : Summable (fun n => ‖F n‖) :=
    Summable.of_nonneg_of_le (fun _ => norm_nonneg _) hFle2 (hgs.mul_left 2)
  have hdiff : LSeries f (s + I * τ) - LSeries f s = ∑' n, F n :=
    (Summable.tsum_sub hs2 hs1).symm
  rw [hdiff]
  refine (norm_tsum_le_tsum_norm hFs).trans ?_
  rw [← hFs.sum_add_tsum_nat_add M]
  have hA : ∑ i ∈ Finset.range M, ‖F i‖ ≤ η * S := by
    calc ∑ i ∈ Finset.range M, ‖F i‖ ≤ ∑ i ∈ Finset.range M, η * g i := by
          refine Finset.sum_le_sum fun i hi => ?_
          rcases eq_or_ne i 0 with rfl | hi0
          · simp [hFdef]
            exact mul_nonneg hη.le (hg0 0)
          · rw [hF]
            have h1 := hnear i (Nat.pos_of_ne_zero hi0) (Finset.mem_range.mp hi).le
            nlinarith [hle i, norm_nonneg (term f s i), norm_nonneg ((i : ℂ) ^ (-(I * τ)) - 1)]
      _ = η * ∑ i ∈ Finset.range M, g i := (Finset.mul_sum _ _ _).symm
      _ ≤ η * S := mul_le_mul_of_nonneg_left (hgs.sum_le_tsum _ fun i _ => hg0 i) hη.le
  have hB : ∑' k, ‖F (k + M)‖ ≤ 2 * ∑' k, g (k + M) := by
    rw [← tsum_mul_left]
    exact Summable.tsum_le_tsum (fun k => hFle2 _) ((summable_nat_add_iff M).2 hFs)
      (((summable_nat_add_iff M).2 hgs).mul_left 2)
  have hηS : η * S ≤ δ / 2 := by
    rw [hηdef, div_mul_eq_mul_div, div_le_div_iff₀ (by positivity) (by norm_num)]
    nlinarith
  linarith

open Filter Topology in
/-- **Translation of one zero.** An L-series analytic on `σ1 < Re z`, summable at every real
`σ > σ1`, not identically zero there, with one zero `z0` in that half-plane, has zeros with real
part within `ε` of `Re z0` and arbitrarily large imaginary part. -/
theorem LSeries_zeros_unbounded {f : ℕ → ℂ} {σ1 : ℝ}
    (hA : AnalyticOnNhd ℂ (LSeries f) {z : ℂ | σ1 < z.re})
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ)
    {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (T : ℝ) :
    ∃ s : ℂ, |s.re - z0.re| < ε ∧ T < s.im ∧ LSeries f s = 0 := by
  have hUc : IsPreconnected {z : ℂ | σ1 < z.re} := (convex_halfSpace_re_gt σ1).isPreconnected
  have hiso : ∀ᶠ z in 𝓝[≠] z0, LSeries f z ≠ 0 := by
    rcases (hA z0 hz0).eventually_eq_zero_or_eventually_ne_zero with h | h
    · exact absurd (hA.eqOn_zero_of_preconnected_of_eventuallyEq_zero hUc hz0 h hw) hw0
    · exact h
  obtain ⟨r, hr, hball⟩ := Metric.eventually_nhds_iff.mp (eventually_nhdsWithin_iff.mp hiso)
  set ρ := min (r / 2) (min ((z0.re - σ1) / 2) (ε / 2)) with hρdef
  have hρ : 0 < ρ := by
    have : 0 < z0.re - σ1 := by linarith
    positivity
  have hρr : ρ < r := by
    have := min_le_left (r / 2) (min ((z0.re - σ1) / 2) (ε / 2)); linarith
  have hρσ : ρ < z0.re - σ1 := by
    have := (min_le_right (r / 2) _).trans (min_le_left ((z0.re - σ1) / 2) (ε / 2)); linarith
  have hρε : ρ < ε := by
    have := (min_le_right (r / 2) _).trans (min_le_right ((z0.re - σ1) / 2) (ε / 2)); linarith
  have hre : ∀ z ∈ closedBall z0 ρ, z0.re - ρ ≤ z.re := by
    intro z hz
    have h1 := (Complex.abs_re_le_norm (z - z0)).trans (dist_eq_norm z z0 ▸ mem_closedBall.mp hz)
    rw [Complex.sub_re] at h1
    linarith [(abs_le.mp h1).1]
  have hU : ∀ z ∈ closedBall z0 ρ, σ1 < z.re := fun z hz => by linarith [hre z hz]
  have hsph : ∀ z ∈ sphere z0 ρ, LSeries f z ≠ 0 := by
    intro z hz
    refine hball (by rw [mem_sphere.mp hz]; exact hρr) ?_
    intro hzz
    rw [Set.mem_singleton_iff.mp hzz, mem_sphere, dist_self] at hz
    exact hρ.ne hz
  have hcont : ContinuousOn (fun z => ‖LSeries f z‖) (sphere z0 ρ) := fun z hz =>
    (hA z (hU z (sphere_subset_closedBall hz))).continuousAt.norm.continuousWithinAt
  obtain ⟨w1, hw1, hmin⟩ := (isCompact_sphere z0 ρ).exists_isMinOn
    (NormedSpace.sphere_nonempty.mpr hρ.le) hcont
  have hm : 0 < ‖LSeries f w1‖ := norm_pos_iff.mpr (hsph w1 hw1)
  obtain ⟨τ, hτ, hper⟩ := LSeries_almost_period (hS (z0.re - ρ) (by linarith))
    (δ := ‖LSeries f w1‖ / 3) (by positivity) (T := max 1 (T - z0.im + ρ))
    (lt_max_of_lt_left one_pos)
  have hdiff : DiffContOnCl ℂ (fun z => LSeries f (z + I * τ)) (ball z0 ρ) := by
    refine DifferentiableOn.diffContOnCl fun z hz => ?_
    rw [closure_ball z0 hρ.ne'] at hz
    have h1 : (z + I * τ) ∈ {z : ℂ | σ1 < z.re} := by
      show σ1 < (z + I * τ).re
      simpa using hU z hz
    exact ((hA _ h1).differentiableAt.comp z
      (differentiableAt_id.add_const (I * (τ : ℂ)))).differentiableWithinAt
  obtain ⟨z, hz, hfz⟩ := FrustratedOptimality.ZeroExist.exists_zero_of_approx_on_sphere
    (f := fun z => LSeries f (z + I * τ)) (g := LSeries f) (δ := ‖LSeries f w1‖ / 3) hdiff hρ
    (hper z0 (hre z0 (mem_closedBall_self hρ.le)))
    (fun z hz => hper z (hre z (sphere_subset_closedBall hz)))
    (fun z hz => by
      rw [h0, norm_zero]
      have := isMinOn_iff.mp hmin z hz
      linarith)
  refine ⟨z + I * τ, ?_, ?_, hfz⟩
  · have h1 := (Complex.abs_re_le_norm (z - z0)).trans_lt (dist_eq_norm z z0 ▸ mem_ball.mp hz)
    rw [Complex.sub_re] at h1
    simp only [Complex.add_re, Complex.mul_re, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, zero_mul, sub_zero, add_zero, mul_zero]
    simpa using h1.trans hρε
  · have h1 := (Complex.abs_im_le_norm (z - z0)).trans_lt (dist_eq_norm z z0 ▸ mem_ball.mp hz)
    rw [Complex.sub_im] at h1
    have h2 := (abs_lt.mp h1).1
    have h3 : T - z0.im + ρ ≤ τ := (le_max_right _ _).trans hτ
    simp only [Complex.add_im, Complex.mul_im, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, one_mul, mul_zero, zero_add]
    linarith

open FrustratedOptimality.Leech in
/-- Candidate for M4 on the σ-formula series (compare the frozen F1.2, which is stated for
`LeechZeros.a`): zeros with `12.36 < Re s < 12.41` and arbitrarily large imaginary part. -/
theorem leech_LSeries_zeros_unbounded (T : ℝ) :
    ∃ s : ℂ, 12.36 < s.re ∧ s.re < 12.41 ∧ T < s.im ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s := by
  obtain ⟨z0, h1, h2, -, -, h0, -⟩ := FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa
  obtain ⟨s, hs1, hs2, hs3⟩ := LSeries_zeros_unbounded (σ1 := 12)
    FrustratedOptimality.Zero1.analytic_leech
    (fun σ hσ => leechCoeff_LSeriesSummable (by simpa using hσ)) (z0 := z0)
    (by linarith) h0 (w := (14 : ℂ)) (by norm_num)
    (FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_13_412_le_re (by norm_num))
    (ε := 0.024) (by norm_num) T
  have h3 := abs_lt.mp hs1
  refine ⟨s, by linarith [h3.1], by linarith [h3.2], hs2, hs3,
    leechCoeff_LSeriesSummable (by linarith [h3.1])⟩

end M4Scout

#print axioms M4Scout.LSeries_almost_period
#print axioms M4Scout.LSeries_zeros_unbounded
#print axioms M4Scout.leech_LSeries_zeros_unbounded
#print axioms M4Scout.norm_natCast_cpow_neg_I_mul_sub_one_le
```

## 5. What remains before M4 can be proposed

1. Independent verification of §4 (another agent or Xav): rebuild, `#print axioms`, mutants, and reading the
   statements of `LSeries_almost_period` and `LSeries_zeros_unbounded` against Bohr / DH.
2. Statement decision (Xav): F1.2 is for `LeechZeros.a`; §4 proves it for `leechCoeff`. Same gate as F1.1.
3. Where the file goes: a new module `LeechM4.lean` importing `LeechZero1` and `LeechM2d`; one build
   (~1 min), after the kernel-replay job.
4. Optional strengthening, not needed for F1.2: Re s arbitrarily close to Re z0 (already: any ε > 0 in
   `LSeries_zeros_unbounded`); zeros near **every** M3′ certificate (same theorem, one call each);
   density ≫ T (needs relatively dense almost periods, i.e. an explicit bound on q, which
   `TauCeti.simultaneous_dirichlet` would give as q ≤ Q^N).
