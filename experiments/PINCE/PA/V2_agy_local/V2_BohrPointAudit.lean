/-
V2_BohrPointAudit.lean — Independent verifier (VR-21, V2_agy) audit, satisfiability proof,
abstract infinite-prime equality lemma, and new mutants for `Harmonic.BohrPoint`.
28 Dec 2026.  Verifier: Antigravity (Gemini family).  No existing file modified; no tier promoted.

Contents:
1. `infinite_prime_real_part_uniqueness`: formalizes the infinite-prime real-part equality step of
   `PA.md` §2(ii) (and §4 item 3): if `w : Nat.Primes → ℝ` is summable with `∀ p, 0 < w p`, then on
   the unit torus `∀ p, ‖z p‖ = 1`, `∑' p, w p * (1 - (z p).re) = 0` forces `z p = 1` for every prime `p`
   (or with sign flip at `p = 2`, forces `z = θ*`).
2. `not_attained_hypotheses_jointly_satisfiable`: proves non-vacuous joint satisfiability of `hlift`
   (strengthened to `↔`) and `huniq`, together with `∃ z_torus, F z_torus = 0`.
3. `V2_M4_commensurable_eight_four_false`: new mutant of `no_real_time` with commensurable composite
   bases `(8, 4) = (2^3, 2^2)` of opposite exponent parity (`8^(-it) = -1 ∧ 4^(-it) = 1`), refuted at `t = π / log 2`.
4. `V2_M5_not_attained_conjugate_pair_false`: new mutant of `not_attained` where `hlift` holds AND every
   torus zero of `F` has `z_2 = -1` AND `F` has only a single conjugate pair `{z⁺, z⁻}` of torus zeros
   (matching the `σ < σ*` fold / `PA.md` §4.4 arm (2)), yet `Z` DOES vanish on `Re s = σ`!
   Proves that odd-prime uniqueness (`z_3 = 1`), not merely `z_2 = -1`, is indispensable in `not_attained`.
5. `V2_M6_not_attained_righetti_factor_false`: new mutant of `not_attained` formalizing the Euler-quotient
   factor `Z₀(s) = 1 - 2^(2 - s)`, `F₀(z) = 1 - z_2` of Righetti (`arXiv:1506.05716v2`, p. 4) at `σ = 2`:
   `hlift` holds as `↔`, yet because odd primes cancel (`c_{p,1} = 0` for `p ≥ 3`) and the forced phase at `2`
   is `+1` instead of `-1`, `σ = 2` IS attained at `ρ = 2`.
-/
import Mathlib

open Complex

namespace Harmonic.BohrPoint.V2Audit

/-- The extremal Leech Bohr-torus point `θ* = (z_2 = -1, z_p = +1 for p ≥ 3)`. -/
def thetaStar : Nat.Primes → ℂ :=
  fun p => if (p : ℕ) = 2 then (-1 : ℂ) else 1

lemma norm_thetaStar (p : Nat.Primes) : ‖thetaStar p‖ = 1 := by
  unfold thetaStar
  split_ifs <;> simp

lemma unit_re_eq_one_iff {u : ℂ} (hu : ‖u‖ = 1) : u.re = 1 ↔ u = 1 := by
  constructor
  · intro hre
    have hsq : u.re * u.re + u.im * u.im = 1 := by
      have h1 : Complex.normSq u = 1 := by
        rw [Complex.normSq_eq_norm_sq, hu, one_pow]
      simpa [Complex.normSq_apply] using h1
    have him2 : u.im * u.im = 0 := by nlinarith [hre]
    have him : u.im = 0 := mul_self_eq_zero.mp him2
    apply Complex.ext
    · simpa using hre
    · simpa using him
  · rintro rfl; simp

lemma unit_re_eq_neg_one_iff {u : ℂ} (hu : ‖u‖ = 1) : u.re = -1 ↔ u = -1 := by
  constructor
  · intro hre
    have hsq : u.re * u.re + u.im * u.im = 1 := by
      have h1 : Complex.normSq u = 1 := by
        rw [Complex.normSq_eq_norm_sq, hu, one_pow]
      simpa [Complex.normSq_apply] using h1
    have him2 : u.im * u.im = 0 := by nlinarith [hre]
    have him : u.im = 0 := mul_self_eq_zero.mp him2
    apply Complex.ext
    · simpa using hre
    · simpa using him
  · rintro rfl; simp

/-- **Abstract infinite-prime real-part equality lemma (`PA.md` §2(ii) & §4.3).**
If positive weights `w p > 0` are summable over `Nat.Primes`, then for any `z` on the infinite torus
`∀ p, ‖z p‖ = 1`, the real-part deficit sum
`∑' p, w p * (if p = 2 then 1 + Re(z_2) else 1 - Re(z_p))`
is well-defined, non-negative, and vanishes if and only if `z = thetaStar`. -/
theorem infinite_prime_real_part_uniqueness
    (w : Nat.Primes → ℝ) (hw_pos : ∀ p, 0 < w p) (hw_sum : Summable w)
    (z : Nat.Primes → ℂ) (hz : ∀ p, ‖z p‖ = 1) :
    (∑' p : Nat.Primes, w p * (if (p : ℕ) = 2 then 1 + (z p).re else 1 - (z p).re)) = 0 ↔
      z = thetaStar := by
  let f : Nat.Primes → ℝ :=
    fun p => w p * (if (p : ℕ) = 2 then 1 + (z p).re else 1 - (z p).re)
  have hf_nonneg : ∀ p, 0 ≤ f p := by
    intro p
    apply mul_nonneg (hw_pos p).le
    have habs := abs_le.mp (abs_re_le_norm (z p))
    rw [hz p] at habs
    split_ifs <;> linarith
  have hf_le : ∀ p, f p ≤ (2 : ℝ) * w p := by
    intro p
    dsimp [f]
    have habs := abs_le.mp (abs_re_le_norm (z p))
    rw [hz p] at habs
    have hfactor : (if (p : ℕ) = 2 then 1 + (z p).re else 1 - (z p).re) ≤ 2 := by
      split_ifs <;> linarith
    nlinarith [hw_pos p]
  have hf_sum : Summable f :=
    Summable.of_nonneg_of_le hf_nonneg hf_le (hw_sum.mul_left 2)
  constructor
  · intro hzero
    funext p
    have hfp0 : f p = 0 := by
      have hle0 : f p ≤ 0 := by
        have hsing := hf_sum.sum_le_tsum ({p} : Finset Nat.Primes) (fun q _ => hf_nonneg q)
        rw [Finset.sum_singleton, hzero] at hsing
        exact hsing
      linarith [hf_nonneg p]
    have hfac0 : (if (p : ℕ) = 2 then 1 + (z p).re else 1 - (z p).re) = 0 :=
      (mul_eq_zero.mp hfp0).resolve_left (hw_pos p).ne'
    unfold thetaStar
    split_ifs with hp2
    · simp only [hp2, ↓reduceIte] at hfac0
      exact (unit_re_eq_neg_one_iff (hz p)).mp (by linarith)
    · simp only [hp2, ↓reduceIte] at hfac0
      exact (unit_re_eq_one_iff (hz p)).mp (by linarith)
  · rintro rfl
    have h0 : f = fun _ => 0 := by
      funext p
      dsimp [f, thetaStar]
      split_ifs <;> simp
    change (∑' p : Nat.Primes, f p) = 0
    rw [h0, tsum_zero]

/-- **Non-vacuous joint satisfiability of `hlift` and `huniq` in `Harmonic.BohrPoint.not_attained`.**
Exhibits explicit `(σ, Z, F)` based on a convergent infinite-prime series such that:
(1) `hlift` holds as an exact equivalence `↔`;
(2) `F` genuinely vanishes at a point on the unit torus (`thetaStar`);
(3) `huniq` holds on the unit torus. -/
theorem not_attained_hypotheses_jointly_satisfiable :
    ∃ (σ : ℝ) (Z : ℂ → ℂ) (F : (Nat.Primes → ℂ) → ℂ),
      (∀ t : ℝ, Z (σ + t * I) = 0 ↔ F (fun p => ((p : ℕ) : ℂ) ^ (-(I * t))) = 0) ∧
      (∃ z : Nat.Primes → ℂ, (∀ p, ‖z p‖ = 1) ∧ F z = 0) ∧
      (∀ z : Nat.Primes → ℂ, (∀ p, ‖z p‖ = 1) → F z = 0 →
        z = fun p : Nat.Primes => if (p : ℕ) = 2 then (-1 : ℂ) else 1) := by
  let w : Nat.Primes → ℝ := fun p => ((1 / 2 : ℝ) ^ (p : ℕ))
  have hw_pos : ∀ p, 0 < w p := fun p => by dsimp [w]; positivity
  have hw_sum : Summable w :=
    (summable_geometric_two).comp_injective Subtype.val_injective
  let F : (Nat.Primes → ℂ) → ℂ := fun z =>
    ((∑' p : Nat.Primes, w p * (if (p : ℕ) = 2 then 1 + (z p).re else 1 - (z p).re) : ℝ) : ℂ)
  let σ : ℝ := 13
  let Z : ℂ → ℂ := fun s =>
    F (fun p => ((p : ℕ) : ℂ) ^ (((σ : ℂ) - s)))
  refine ⟨σ, Z, F, ?_, ?_, ?_⟩
  · intro t
    have hexp : ((σ : ℂ) - ((σ : ℂ) + (t : ℂ) * I)) = -(I * (t : ℂ)) := by ring
    dsimp [Z]
    simp [hexp]
  · refine ⟨thetaStar, norm_thetaStar, ?_⟩
    dsimp [F]
    rw [Complex.ofReal_eq_zero]
    exact (infinite_prime_real_part_uniqueness w hw_pos hw_sum thetaStar norm_thetaStar).mpr rfl
  · intro z hz hFz
    dsimp [F] at hFz
    rw [Complex.ofReal_eq_zero] at hFz
    exact (infinite_prime_real_part_uniqueness w hw_pos hw_sum z hz).mp hFz

/-! ### Verifier Mutants (VR-21, Task 4: at least two new mutants) -/

theorem half_turn : (2 : ℂ) ^ (-(I * ((Real.pi / Real.log 2 : ℝ) : ℂ))) = -1 := by
  have hl : (Real.log 2 : ℂ) ≠ 0 := by exact_mod_cast (Real.log_pos (by norm_num : (1 : ℝ) < 2)).ne'
  have l2 : Complex.log 2 = (Real.log 2 : ℝ) := by rw [Complex.ofReal_log (by norm_num)]; norm_num
  have e : (Real.log 2 : ℂ) * -(I * ((Real.pi / Real.log 2 : ℝ) : ℂ)) = -(Real.pi * I) := by
    rw [Complex.ofReal_div]; field_simp
  rw [cpow_def_of_ne_zero (by norm_num), l2, e, exp_neg, exp_pi_mul_I]; norm_num

/-- **Own Mutant 1 (`V2_M4`)**: Replace `(2, 3)` in `no_real_time` by two composite commensurable bases
`(8, 4) = (2^3, 2^2)` of opposite exponent parity (`8^(-it) = -1 ∧ 4^(-it) = 1`).
Refuted explicitly at `t = π / log 2`. -/
theorem V2_M4_commensurable_eight_four_false :
    ¬ ¬ ∃ t : ℝ, (8 : ℂ) ^ (-(I * t)) = -1 ∧ (4 : ℂ) ^ (-(I * t)) = 1 := by
  have h4 : (4 : ℂ) ^ (-(I * ((Real.pi / Real.log 2 : ℝ) : ℂ))) = 1 := by
    have e4 : (4 : ℂ) = ((2 : ℝ) : ℂ) * ((2 : ℝ) : ℂ) := by norm_num
    rw [e4, mul_cpow_ofReal_nonneg (by norm_num) (by norm_num), Complex.ofReal_ofNat, half_turn]
    norm_num
  have h8 : (8 : ℂ) ^ (-(I * ((Real.pi / Real.log 2 : ℝ) : ℂ))) = -1 := by
    have e8 : (8 : ℂ) = ((4 : ℝ) : ℂ) * ((2 : ℝ) : ℂ) := by norm_num
    rw [e8, mul_cpow_ofReal_nonneg (by norm_num) (by norm_num), Complex.ofReal_ofNat,
      Complex.ofReal_ofNat, h4, half_turn]
    norm_num
  exact not_not.mpr ⟨Real.pi / Real.log 2, h8, h4⟩

/-- **Own Mutant 2 (`V2_M5`)**: Mutant of `not_attained` weakening `huniq` from a single extremal point
to a *conjugate pair* `{z⁺, z⁻}` on `T^∞`, while STILL enforcing `z_2 = -1` for every torus zero of `F`
(matching `PA.md` §4.4 arm (2) and the `σ < σ*` fold regime).
Refuted in Lean: exhibits `(σ, Z, F)` satisfying `hlift`, `z_2 = -1` at every torus zero, and at most two
(conjugate) torus zeros `{z⁺, z⁻}`, yet `Z` HAS a zero on `Re s = σ`! -/
theorem V2_M5_not_attained_conjugate_pair_false :
    ¬ (∀ (σ : ℝ) (Z : ℂ → ℂ) (F : (Nat.Primes → ℂ) → ℂ)
        (zPlus zMinus : Nat.Primes → ℂ),
        (∀ p, zMinus p = starRingEnd ℂ (zPlus p)) →
        (∀ t : ℝ, Z (σ + t * I) = 0 → F (fun p => ((p : ℕ) : ℂ) ^ (-(I * t))) = 0) →
        (∀ z : Nat.Primes → ℂ, (∀ p, ‖z p‖ = 1) → F z = 0 →
          (z ⟨2, Nat.prime_two⟩ = -1 ∧ (z = zPlus ∨ z = zMinus))) →
        ∀ ρ : ℂ, ρ.re = σ → Z ρ ≠ 0) := by
  intro H
  classical
  let t₀ : ℝ := Real.pi / Real.log 2
  let σ : ℝ := 12
  let zPlus : Nat.Primes → ℂ := fun p => ((p : ℕ) : ℂ) ^ (-(I * (t₀ : ℂ)))
  let zMinus : Nat.Primes → ℂ := fun p => starRingEnd ℂ (zPlus p)
  let F : (Nat.Primes → ℂ) → ℂ := fun z => if z = zPlus then 0 else 1
  let Z : ℂ → ℂ := fun s => s - ((σ : ℂ) + (t₀ : ℂ) * I)
  have hconj : ∀ p, zMinus p = starRingEnd ℂ (zPlus p) := fun _ => rfl
  have hlift : ∀ t : ℝ, Z (σ + t * I) = 0 → F (fun p => ((p : ℕ) : ℂ) ^ (-(I * t))) = 0 := by
    intro t ht
    dsimp [Z] at ht
    have hsub : ((t : ℂ) - (t₀ : ℂ)) * I = 0 := by linear_combination ht
    have hteq : (t : ℂ) = (t₀ : ℂ) := by
      have := (mul_eq_zero.mp hsub).resolve_right I_ne_zero
      exact sub_eq_zero.mp this
    have : (fun p : Nat.Primes => ((p : ℕ) : ℂ) ^ (-(I * (t : ℂ)))) = zPlus := by
      funext p; dsimp [zPlus]; rw [hteq]
    dsimp [F]; simp [this]
  have hz2 : zPlus ⟨2, Nat.prime_two⟩ = -1 := by
    dsimp [zPlus, t₀]
    simpa using half_turn
  have huniq_weak : ∀ z : Nat.Primes → ℂ, (∀ p, ‖z p‖ = 1) → F z = 0 →
      (z ⟨2, Nat.prime_two⟩ = -1 ∧ (z = zPlus ∨ z = zMinus)) := by
    intro z _ hFz
    dsimp [F] at hFz
    split_ifs at hFz with hzeq
    · exact ⟨hzeq ▸ hz2, Or.inl hzeq⟩
    · norm_num at hFz
  let ρ : ℂ := (σ : ℂ) + (t₀ : ℂ) * I
  have hre : ρ.re = σ := by simp [ρ]
  have hZ0 : Z ρ = 0 := by dsimp [Z, ρ]; ring
  exact H σ Z F zPlus zMinus hconj hlift huniq_weak ρ hre hZ0

/-- **Own Mutant 3 (`V2_M6`)**: Mutant of `not_attained` corresponding to Righetti's example
(`arXiv:1506.05716v2`, p. 4): `(1 - 2^{-s})ζ(s) - (3/4)ζ(s) = (1/4)(1 - 2^{2-s})ζ(s)` at `σ* = 2`.
Here `Z₀(s) = 1 - 2^(2 - s)` and `F₀(z) = 1 - z_2` satisfy the two-way Bohr lift `hlift` at `σ = 2`,
and `F₀(z) = 0` uniquely pins `z_2 = +1` (leaving odd primes unconstrained), yet `σ = 2` IS attained at `ρ = 2`. -/
theorem V2_M6_not_attained_righetti_factor_false :
    ¬ (∀ (σ : ℝ) (Z : ℂ → ℂ) (F : (Nat.Primes → ℂ) → ℂ),
        (∀ t : ℝ, Z (σ + t * I) = 0 ↔ F (fun p => ((p : ℕ) : ℂ) ^ (-(I * t))) = 0) →
        (∀ z : Nat.Primes → ℂ, (∀ p, ‖z p‖ = 1) → F z = 0 → z ⟨2, Nat.prime_two⟩ = 1) →
        ∀ ρ : ℂ, ρ.re = σ → Z ρ ≠ 0) := by
  intro H
  let σ : ℝ := 2
  let Z₀ : ℂ → ℂ := fun s => 1 - (2 : ℂ) ^ ((2 : ℂ) - s)
  let F₀ : (Nat.Primes → ℂ) → ℂ := fun z => 1 - z ⟨2, Nat.prime_two⟩
  have hlift : ∀ t : ℝ, Z₀ (σ + t * I) = 0 ↔ F₀ (fun p => ((p : ℕ) : ℂ) ^ (-(I * t))) = 0 := by
    intro t
    have hexp : (2 : ℂ) - ((σ : ℂ) + (t : ℂ) * I) = -(I * (t : ℂ)) := by dsimp [σ]; ring
    dsimp [Z₀, F₀]
    simp [hexp]
  have huniq_p2 : ∀ z : Nat.Primes → ℂ, (∀ p, ‖z p‖ = 1) → F₀ z = 0 → z ⟨2, Nat.prime_two⟩ = 1 := by
    intro z _ hF
    dsimp [F₀] at hF
    exact (sub_eq_zero.mp hF).symm
  have hre : ((2 : ℂ)).re = σ := by simp [σ]
  have hZ0 : Z₀ (2 : ℂ) = 0 := by dsimp [Z₀]; simp
  exact H σ Z₀ F₀ hlift huniq_p2 (2 : ℂ) hre hZ0

end Harmonic.BohrPoint.V2Audit

#print axioms Harmonic.BohrPoint.V2Audit.infinite_prime_real_part_uniqueness
#print axioms Harmonic.BohrPoint.V2Audit.not_attained_hypotheses_jointly_satisfiable
#print axioms Harmonic.BohrPoint.V2Audit.V2_M4_commensurable_eight_four_false
#print axioms Harmonic.BohrPoint.V2Audit.V2_M5_not_attained_conjugate_pair_false
#print axioms Harmonic.BohrPoint.V2Audit.V2_M6_not_attained_righetti_factor_false
