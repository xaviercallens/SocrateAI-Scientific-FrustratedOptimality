/-
Harmonic.R3Summable — the L-series of r₃ (number of representations as a sum of three squares)
converges absolutely for every real σ > 3/2.  SocrateAI Lab, 19 Dec 2026.
Producer: Claude.  PROPOSED, not independently verified; no tier set.

Route: Mathlib `ZLattice.summable_norm_rpow` on the lattice ℤ³ ⊂ ℝ³ (Euclidean norm), pulled back along
an injective map ℤ³ → L; then `summable_partition` over the fibres {x²+y²+z² = n}; each fibre has
`r3 n` points on which the summand is the constant n^(-σ).
No extra hypotheses.  `crystal_infinitely_many_zeros_r3` is `crystal_infinitely_many_zeros` with g := r3.
-/
import Mathlib
import Harmonic.InfiniteZeros

open Complex LSeries

namespace Harmonic.R3Summable

noncomputable section

/-- Solutions of `x²+y²+z² = n`, searched in the box `[-n,n]³`. -/
def sols3 (n : ℕ) : Finset (ℤ × ℤ × ℤ) :=
  (Finset.Icc (-(n:ℤ)) n ×ˢ (Finset.Icc (-(n:ℤ)) n ×ˢ Finset.Icc (-(n:ℤ)) n)).filter
    (fun p => p.1 ^ 2 + p.2.1 ^ 2 + p.2.2 ^ 2 = (n:ℤ))

def r3 (n : ℕ) : ℕ := (sols3 n).card

/-- the sum of three squares of a lattice point -/
def q (p : ℤ × ℤ × ℤ) : ℤ := p.1 ^ 2 + p.2.1 ^ 2 + p.2.2 ^ 2

lemma q_nonneg (p : ℤ × ℤ × ℤ) : 0 ≤ q p := by unfold q; positivity

/-- the summand `(x²+y²+z²)^(-σ)` -/
def F (σ : ℝ) (p : ℤ × ℤ × ℤ) : ℝ := ((q p : ℤ) : ℝ) ^ (-σ)

/-- The lattice ℤ³ inside Euclidean ℝ³. -/
abbrev E3 := EuclideanSpace ℝ (Fin 3)

abbrev L3 : Submodule ℤ E3 :=
  Submodule.span ℤ (Set.range (EuclideanSpace.basisFun (Fin 3) ℝ).toBasis)

def vec (p : ℤ × ℤ × ℤ) : E3 := WithLp.toLp 2 ![(p.1 : ℝ), (p.2.1 : ℝ), (p.2.2 : ℝ)]

lemma vec_mem (p : ℤ × ℤ × ℤ) : vec p ∈ L3 := by
  have h : vec p = p.1 • (EuclideanSpace.basisFun (Fin 3) ℝ).toBasis 0
      + p.2.1 • (EuclideanSpace.basisFun (Fin 3) ℝ).toBasis 1
      + p.2.2 • (EuclideanSpace.basisFun (Fin 3) ℝ).toBasis 2 := by
    ext i
    fin_cases i <;> simp [vec]
  rw [h]
  refine Submodule.add_mem _ (Submodule.add_mem _ ?_ ?_) ?_ <;>
    exact Submodule.smul_mem _ _ (Submodule.subset_span ⟨_, rfl⟩)

lemma norm_vec (p : ℤ × ℤ × ℤ) : ‖vec p‖ = Real.sqrt ((q p : ℤ) : ℝ) := by
  rw [vec, EuclideanSpace.norm_eq]
  simp [Fin.sum_univ_three, q]

def ψ (p : ℤ × ℤ × ℤ) : L3 := ⟨vec p, vec_mem p⟩

lemma ψ_injective : Function.Injective ψ := by
  intro p p' h
  have h' : vec p = vec p' := congrArg Subtype.val h
  have h0 := congrArg (fun v : E3 => v 0) h'
  have h1 := congrArg (fun v : E3 => v 1) h'
  have h2 := congrArg (fun v : E3 => v 2) h'
  simp [vec] at h0 h1 h2
  exact Prod.ext h0 (Prod.ext h1 h2)

lemma F_summable {σ : ℝ} (hσ : 3 / 2 < σ) : Summable (F σ) := by
  have hr : (-2 * σ) < -(Module.finrank ℤ L3 : ℝ) := by
    have : Module.finrank ℤ L3 = 3 := by
      have := ZLattice.rank ℝ L3
      rw [this]
      simp
    rw [this]; push_cast; linarith
  have h := (ZLattice.summable_norm_rpow L3 (-2 * σ) hr).comp_injective ψ_injective
  refine h.congr fun p => ?_
  simp only [Function.comp, ψ, F]
  show ‖vec p‖ ^ (-2 * σ) = _
  rw [norm_vec, Real.sqrt_eq_rpow, ← Real.rpow_mul (by exact_mod_cast q_nonneg p)]
  congr 1
  ring

/-- fibre of `q` over `n : ℕ` -/
def fib (n : ℕ) : Set (ℤ × ℤ × ℤ) := {p | q p = n}

lemma fib_eq (n : ℕ) : fib n = ↑(sols3 n) := by
  ext p
  simp only [fib, sols3, Set.mem_setOf_eq, Finset.coe_filter, Finset.mem_product, Finset.mem_Icc]
  constructor
  · intro h
    have h' : p.1 ^ 2 + p.2.1 ^ 2 + p.2.2 ^ 2 = (n:ℤ) := h
    have a1 : |p.1| ≤ p.1 ^ 2 := by
      rcases abs_cases p.1 with ⟨e, _⟩ | ⟨e, _⟩ <;> rw [e] <;> nlinarith
    have a2 : |p.2.1| ≤ p.2.1 ^ 2 := by
      rcases abs_cases p.2.1 with ⟨e, _⟩ | ⟨e, _⟩ <;> rw [e] <;> nlinarith
    have a3 : |p.2.2| ≤ p.2.2 ^ 2 := by
      rcases abs_cases p.2.2 with ⟨e, _⟩ | ⟨e, _⟩ <;> rw [e] <;> nlinarith
    have := abs_le.mp (a1.trans (by nlinarith [sq_nonneg p.2.1, sq_nonneg p.2.2] : p.1 ^ 2 ≤ (n:ℤ)))
    have := abs_le.mp (a2.trans (by nlinarith [sq_nonneg p.1, sq_nonneg p.2.2] : p.2.1 ^ 2 ≤ (n:ℤ)))
    have := abs_le.mp (a3.trans (by nlinarith [sq_nonneg p.2.1, sq_nonneg p.1] : p.2.2 ^ 2 ≤ (n:ℤ)))
    exact ⟨⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩, h'⟩
  · intro h; exact h.2

lemma card_fib (n : ℕ) : Nat.card (fib n) = r3 n := by
  rw [fib_eq, Nat.card_coe_set_eq, Set.ncard_coe_finset]; rfl

theorem r3_lseries_summable_real {σ : ℝ} (hσ : 3 / 2 < σ) :
    Summable (fun n : ℕ => (r3 n : ℝ) * (n : ℝ) ^ (-σ)) := by
  have hF := F_summable hσ
  have hnn : 0 ≤ F σ := fun p => Real.rpow_nonneg (by exact_mod_cast q_nonneg p) _
  have hs : ∀ p : ℤ × ℤ × ℤ, ∃! j : ℕ, p ∈ fib j := by
    intro p
    refine ⟨(q p).toNat, ?_, ?_⟩
    · show q p = ((q p).toNat : ℤ)
      exact (Int.toNat_of_nonneg (q_nonneg p)).symm
    · intro j hj
      have : q p = j := hj
      omega
  have := ((summable_partition hnn hs).mp hF).2
  refine this.congr fun n => ?_
  have hconst : ∀ i : fib n, F σ i = (n : ℝ) ^ (-σ) := by
    intro i
    have : q i.1 = n := i.2
    simp [F, this]
  rw [tsum_congr hconst, tsum_const, card_fib]
  simp

theorem r3_LSeriesSummable {σ : ℝ} (hσ : 3 / 2 < σ) :
    LSeriesSummable (fun n => (r3 n : ℂ)) σ := by
  have h := r3_lseries_summable_real hσ
  refine Summable.of_norm ?_
  refine h.congr fun n => ?_
  rw [LSeries.norm_term_eq]
  rcases eq_or_ne n 0 with rfl | hn
  · simp only [↓reduceIte, Nat.cast_zero]
    rw [Real.zero_rpow (by linarith)]; simp
  · simp only [hn, ite_false, Complex.norm_natCast, Complex.ofReal_re]
    rw [Real.rpow_neg (Nat.cast_nonneg n)]
    ring

theorem crystal_infinitely_many_zeros_r3 {f : ℕ → ℂ} (hfg : ∀ n, ‖f n‖ ≤ (r3 n : ℝ))
    {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (T : ℝ) :
    ∃ s : ℂ, |s.re - z0.re| < ε ∧ T < s.im ∧ LSeries f s = 0 :=
  Harmonic.InfiniteZeros.crystal_infinitely_many_zeros (g := fun n => (r3 n : ℝ)) hfg
    (fun n => Nat.cast_nonneg _) (fun σ hσ => r3_LSeriesSummable hσ) hz0 h0 hw hw0 hε T

#print axioms F_summable
#print axioms r3_lseries_summable_real
#print axioms r3_LSeriesSummable
#print axioms crystal_infinitely_many_zeros_r3

end

end Harmonic.R3Summable
