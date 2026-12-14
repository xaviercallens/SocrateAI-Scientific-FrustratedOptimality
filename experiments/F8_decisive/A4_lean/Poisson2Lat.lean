import Triangular.Poisson2Mix
import Triangular.PeriodicConfig

/-!
# A4 Round 3, gap (b): a `ℤ`-basis of a plane lattice, Gram determinant, covolume, dual lattice

For `L : Submodule ℤ Plane` (discrete, `IsZLattice ℝ L`) and a `ℤ`-basis `b : Basis (Fin 2) ℤ L`, with `e₀ = b 0`, `e₁ = b 1`:

* `gram_eq_covolume_sq`: `‖e₀‖² ‖e₁‖² - ⟪e₀,e₁⟫² = (ZLattice.covolume L)²` (the Gram determinant `D` of `Poisson2Mix`);
* `latCoord`: the bijection `ℤ × ℤ ≃ L`, `p ↦ p₁ e₀ + p₂ e₁`;
* `mem_dual_iff`: `ξ ∈ L*` (`∀ l ∈ L, ⟪ξ, l⟫ ∈ ℤ`) iff `ξ = dualVec e₀ e₁ p₁ p₂` for some `p ∈ ℤ × ℤ`;
  `dualVec_injective`: `p ↦ dualVec p` is injective on `ℤ × ℤ`.
-/

namespace TriangularPeriodic.Poisson2

open scoped RealInnerProductSpace
open MeasureTheory

/-- Gram determinant of two plane vectors in coordinates. -/
theorem gram_coord (x y : Plane) :
    ‖x‖ ^ 2 * ‖y‖ ^ 2 - (inner ℝ x y) ^ 2 = (x 0 * y 1 - x 1 * y 0) ^ 2 := by
  simp only [EuclideanSpace.norm_sq_eq, Fin.sum_univ_two, Real.norm_eq_abs, sq_abs,
    PiLp.inner_apply, RCLike.inner_apply, conj_trivial]
  ring

section basis

variable (L : Submodule ℤ Plane) [DiscreteTopology L] [IsZLattice ℝ L]

/-- The covolume of `L` is `|e₀ ∧ e₁|` for any `ℤ`-basis. -/
theorem covolume_eq_abs_det (b : Module.Basis (Fin 2) ℤ L) :
    ZLattice.covolume L = |((b 0 : L) : Plane) 0 * ((b 1 : L) : Plane) 1 -
      ((b 0 : L) : Plane) 1 * ((b 1 : L) : Plane) 0| := by
  classical
  let OB := EuclideanSpace.basisFun (Fin 2) ℝ
  rw [ZLattice.covolume_eq_det_mul_measureReal L volume b OB.toBasis]
  have hvol : volume.real (ZSpan.fundamentalDomain OB.toBasis) = 1 := by
    rw [measureReal_congr (ZSpan.fundamentalDomain_ae_parallelepiped OB.toBasis volume),
      OrthonormalBasis.coe_toBasis, measureReal_def, OB.volume_parallelepiped]
    simp
  rw [hvol, mul_one, Module.Basis.det_apply, Matrix.det_fin_two]
  simp [Module.Basis.toMatrix_apply, OB]
  rw [mul_comm (((b 1 : L) : Plane) 0)]

/-- **Gram determinant = covolume².** -/
theorem gram_eq_covolume_sq (b : Module.Basis (Fin 2) ℤ L) :
    ‖((b 0 : L) : Plane)‖ ^ 2 * ‖((b 1 : L) : Plane)‖ ^ 2 - (inner ℝ ((b 0 : L) : Plane) ((b 1 : L) : Plane)) ^ 2 =
      (ZLattice.covolume L) ^ 2 := by
  rw [gram_coord, covolume_eq_abs_det L b, sq_abs]

/-- The Gram determinant is positive. -/
theorem gram_pos (b : Module.Basis (Fin 2) ℤ L) :
    0 < ‖((b 0 : L) : Plane)‖ ^ 2 * ‖((b 1 : L) : Plane)‖ ^ 2 -
      (inner ℝ ((b 0 : L) : Plane) ((b 1 : L) : Plane)) ^ 2 := by
  rw [gram_eq_covolume_sq L b]
  exact pow_pos (ZLattice.covolume_pos L volume) 2

/-- `‖e₀‖² > 0`. -/
theorem norm_sq_pos (b : Module.Basis (Fin 2) ℤ L) : 0 < ‖((b 0 : L) : Plane)‖ ^ 2 := by
  have h := gram_pos L b
  by_contra hc
  have h0 : ‖((b 0 : L) : Plane)‖ ^ 2 = 0 := le_antisymm (not_lt.1 hc) (sq_nonneg _)
  rw [h0] at h
  nlinarith [sq_nonneg (inner ℝ ((b 0 : L) : Plane) ((b 1 : L) : Plane)), sq_nonneg ‖((b 1 : L) : Plane)‖]

/-- Integer coordinates: the lattice point `p₁ e₀ + p₂ e₁`. -/
noncomputable def latPt (b : Module.Basis (Fin 2) ℤ L) (p : ℤ × ℤ) : Plane :=
  (p.1 : ℝ) • ((b 0 : L) : Plane) + (p.2 : ℝ) • ((b 1 : L) : Plane)

theorem latPt_eq (b : Module.Basis (Fin 2) ℤ L) (p : ℤ × ℤ) :
    latPt L b p = (((p.1 • b 0 + p.2 • b 1 : L)) : Plane) := by
  simp [latPt, Int.cast_smul_eq_zsmul]

/-- `ℤ × ℤ ≃ L`, `p ↦ p₁ e₀ + p₂ e₁`. -/
noncomputable def latCoord (b : Module.Basis (Fin 2) ℤ L) : ℤ × ℤ ≃ L where
  toFun p := p.1 • b 0 + p.2 • b 1
  invFun l := (b.repr l 0, b.repr l 1)
  left_inv p := by simp
  right_inv l := by
    apply b.repr.injective
    ext i
    fin_cases i <;> simp

theorem latCoord_coe (b : Module.Basis (Fin 2) ℤ L) (p : ℤ × ℤ) :
    (((latCoord L b p : L)) : Plane) = latPt L b p := (latPt_eq L b p).symm


theorem lat_decomp (b : Module.Basis (Fin 2) ℤ L) (l : L) :
    (l : Plane) = latPt L b (b.repr l 0, b.repr l 1) := by
  rw [← latCoord_coe]
  congr 1
  exact ((latCoord L b).apply_symm_apply l).symm

theorem inner_latPt (b : Module.Basis (Fin 2) ℤ L) (η : Plane) (p : ℤ × ℤ) :
    inner ℝ η (latPt L b p) =
      (p.1 : ℝ) * inner ℝ η ((b 0 : L) : Plane) + (p.2 : ℝ) * inner ℝ η ((b 1 : L) : Plane) := by
  simp only [latPt, inner_add_right, real_inner_smul_right]

/-- Reindexing a sum over `L` by `ℤ × ℤ`. -/
theorem tsum_lattice_eq {M : Type*} [AddCommMonoid M] [TopologicalSpace M] (b : Module.Basis (Fin 2) ℤ L)
    (g : Plane → M) : ∑' l : L, g (l : Plane) = ∑' p : ℤ × ℤ, g (latPt L b p) := by
  rw [← (latCoord L b).tsum_eq]
  exact tsum_congr fun p => by rw [latCoord_coe]

theorem summable_lattice_iff {M : Type*} [AddCommMonoid M] [TopologicalSpace M] (b : Module.Basis (Fin 2) ℤ L)
    (g : Plane → M) : Summable (fun l : L => g (l : Plane)) ↔ Summable (fun p : ℤ × ℤ => g (latPt L b p)) := by
  rw [← (latCoord L b).summable_iff]
  exact summable_congr fun p => by simp [latCoord_coe]

/-- `dualVec` is injective on `ℤ × ℤ` (it is recovered by pairing with `e₀, e₁`). -/
theorem dualVec_pair (b : Module.Basis (Fin 2) ℤ L) (p : ℤ × ℤ) (i : Fin 2) :
    inner ℝ (dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) (p.1 : ℝ) (p.2 : ℝ)) ((b i : L) : Plane) =
      if i = 0 then (p.1 : ℝ) else (p.2 : ℝ) := by
  have hD := gram_pos L b
  fin_cases i
  · have := inner_dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) hD (p.1 : ℝ) (p.2 : ℝ) 1 0
    simpa using this
  · have := inner_dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) hD (p.1 : ℝ) (p.2 : ℝ) 0 1
    simpa using this

theorem dualVec_injective (b : Module.Basis (Fin 2) ℤ L) :
    Function.Injective (fun p : ℤ × ℤ => dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) (p.1 : ℝ) (p.2 : ℝ)) := by
  intro p q h
  have h0 := dualVec_pair L b p 0
  have h1 := dualVec_pair L b p 1
  have h0' := dualVec_pair L b q 0
  have h1' := dualVec_pair L b q 1
  simp only at h
  rw [h] at h0 h1
  simp at h0 h1 h0' h1'
  exact Prod.ext (by exact_mod_cast h0.symm.trans h0') (by exact_mod_cast h1.symm.trans h1')

/-- **The dual lattice is exactly the set of dual-basis points.** `ξ ∈ L*` iff `ξ = ξ_p`, `p ∈ ℤ²`. -/
theorem mem_dual_iff (b : Module.Basis (Fin 2) ℤ L) (ξ : Plane) :
    (∀ l ∈ L, ∃ m : ℤ, inner ℝ ξ l = (m : ℝ)) ↔
      ∃ p : ℤ × ℤ, ξ = dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) (p.1 : ℝ) (p.2 : ℝ) := by
  have hD := gram_pos L b
  constructor
  · intro h
    obtain ⟨m0, hm0⟩ := h _ (b 0).2
    obtain ⟨m1, hm1⟩ := h _ (b 1).2
    refine ⟨(m0, m1), ?_⟩
    -- ξ - ξ_p is orthogonal to L, hence to span ℝ L = ⊤
    set η := ξ - dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) (m0 : ℝ) (m1 : ℝ) with hη
    have hdual0 := dualVec_pair L b (m0, m1) 0
    have hdual1 := dualVec_pair L b (m0, m1) 1
    simp at hdual0 hdual1
    have hη0 : inner ℝ η ((b 0 : L) : Plane) = 0 := by
      rw [hη, inner_sub_left, hm0, hdual0]; ring
    have hη1 : inner ℝ η ((b 1 : L) : Plane) = 0 := by
      rw [hη, inner_sub_left, hm1, hdual1]; ring
    have hall : ∀ l ∈ L, inner ℝ η l = 0 := by
      intro l hl
      have := lat_decomp L b ⟨l, hl⟩
      simp only at this
      rw [this, inner_latPt, hη0, hη1]; ring
    have hzero : η = 0 := by
      have hspan : Submodule.span ℝ (L : Set Plane) = ⊤ := IsZLattice.span_top
      have : η ∈ (Submodule.span ℝ (L : Set Plane))ᗮ := by
        rw [Submodule.mem_orthogonal]
        intro u hu
        refine Submodule.span_induction (p := fun u _ => inner ℝ u η = 0) ?_ ?_ ?_ ?_ hu
        · intro x hx; rw [real_inner_comm]; exact hall x hx
        · simp
        · intro x y _ _ hx hy; rw [inner_add_left, hx, hy]; simp
        · intro a x _ hx; rw [real_inner_smul_left, hx]; simp
      rw [hspan, Submodule.top_orthogonal_eq_bot] at this
      simpa using this
    exact sub_eq_zero.1 hzero
  · rintro ⟨p, rfl⟩ l hl
    have key : ∀ l' : L, inner ℝ (dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) (p.1 : ℝ) (p.2 : ℝ))
        (l' : Plane) = ((p.1 * b.repr l' 0 + p.2 * b.repr l' 1 : ℤ) : ℝ) := by
      intro l'
      rw [lat_decomp L b l', latPt]
      have := inner_dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) hD (p.1 : ℝ) (p.2 : ℝ)
        (b.repr l' 0 : ℝ) (b.repr l' 1 : ℝ)
      rw [this]; push_cast; ring
    exact ⟨_, key ⟨l, hl⟩⟩

end basis

end TriangularPeriodic.Poisson2

#print axioms TriangularPeriodic.Poisson2.gram_eq_covolume_sq
#print axioms TriangularPeriodic.Poisson2.gram_pos
#print axioms TriangularPeriodic.Poisson2.tsum_lattice_eq
#print axioms TriangularPeriodic.Poisson2.dualVec_injective
#print axioms TriangularPeriodic.Poisson2.mem_dual_iff
