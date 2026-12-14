import Triangular.Poisson2Coset

/-!
# A4 Round 3, gap (a), generic part: Poisson on a plane lattice `L` for Gaussian superpositions, in the form `ShiftedPoisson` consumes

For `X` compact, `u, z : C(X, ℂ)` with `Re z > 0`, `Λ : C(X, ℂ) →L[ℂ] ℂ` and a `ℤ`-basis `b` of `L`:
with the complex functions `F(x) = Λ(t ↦ u(t) e^{-π z(t) ‖x‖²})` and `F̂(ξ) = Λ(t ↦ u(t) z(t)⁻¹ e^{-π ‖ξ‖²/z(t)})`,
`lattice_poisson_clm`:  `Σ_{l ∈ L} F(c + l) = (1/covol L) Σ_{p ∈ ℤ²} F̂(ξ_p) e^{2πi⟨ξ_p, c⟩}` for every `c ∈ Plane`, together with
the summability of both sides.  This is the complex form of the three clauses of `ShiftedPoisson`
(the real-part / realness step for the upstream `f_α` is NOT done here).
-/

namespace TriangularPeriodic.Poisson2

open scoped RealInnerProductSpace
open Real MeasureTheory

section inst

variable {X : Type*} [TopologicalSpace X] [CompactSpace X] (u z : C(X, ℂ))

/-- The atom `t ↦ u(t) exp(-π z(t) ‖x‖²)`. -/
noncomputable def atomX (x : Plane) : C(X, ℂ) :=
  ⟨fun t => u t * Complex.exp (-π * z t * ((‖x‖ ^ 2 : ℝ) : ℂ)), by
    have := u.continuous; have := z.continuous; fun_prop⟩

/-- The Fourier-side atom `t ↦ u(t) z(t)⁻¹ exp(-π ‖ξ‖² / z(t))`. -/
noncomputable def dualX (hz : ∀ t, 0 < (z t).re) (ξ : Plane) : C(X, ℂ) :=
  ⟨fun t => u t * (1 / z t) * Complex.exp (-π / z t * ((‖ξ‖ ^ 2 : ℝ) : ℂ)), by
    have hne : ∀ t, z t ≠ 0 := fun t h => by simpa [h] using hz t
    have := u.continuous; have := z.continuous
    have hinv : Continuous (fun t => 1 / z t) := continuous_const.div z.continuous hne
    exact (u.continuous.mul hinv).mul
      (Complex.continuous_exp.comp ((continuous_const.div z.continuous hne).mul continuous_const))⟩

theorem atomX_apply (x : Plane) (t : X) :
    atomX u z x t = u t * Complex.exp (-π * z t * ((‖x‖ ^ 2 : ℝ) : ℂ)) := rfl

theorem dualX_apply (hz : ∀ t, 0 < (z t).re) (ξ : Plane) (t : X) :
    dualX u z hz ξ t = u t * (1 / z t) * Complex.exp (-π / z t * ((‖ξ‖ ^ 2 : ℝ) : ℂ)) := rfl

section coords

variable (L : Submodule ℤ Plane) [DiscreteTopology L] [IsZLattice ℝ L] (b : Module.Basis (Fin 2) ℤ L)

/-- Every plane vector is a real combination of the basis vectors of a lattice. -/
theorem exists_coords (c : Plane) :
    ∃ s₁ s₂ : ℝ, c = s₁ • ((b 0 : L) : Plane) + s₂ • ((b 1 : L) : Plane) := by
  have hspan : Submodule.span ℝ (L : Set Plane) = ⊤ := IsZLattice.span_top
  have hle : Submodule.span ℝ (L : Set Plane) ≤
      Submodule.span ℝ {((b 0 : L) : Plane), ((b 1 : L) : Plane)} := by
    apply Submodule.span_le.2
    intro l hl
    have := lat_decomp L b ⟨l, hl⟩
    simp only at this
    rw [this, latPt]
    exact Submodule.add_mem _ (Submodule.smul_mem _ _ (Submodule.subset_span (by simp)))
      (Submodule.smul_mem _ _ (Submodule.subset_span (by simp)))
  have hc : c ∈ Submodule.span ℝ {((b 0 : L) : Plane), ((b 1 : L) : Plane)} := by
    apply hle; rw [hspan]; trivial
  obtain ⟨s₁, s₂, h⟩ := Submodule.mem_span_pair.1 hc
  exact ⟨s₁, s₂, h.symm⟩

end coords

section main

variable (L : Submodule ℤ Plane) [DiscreteTopology L] [IsZLattice ℝ L] (b : Module.Basis (Fin 2) ℤ L)

/-- **Lattice Poisson for a Gaussian superposition, complex form** (all `c ∈ Plane`). -/
theorem lattice_poisson_clm (hz : ∀ t, 0 < (z t).re) (Λ : C(X, ℂ) →L[ℂ] ℂ) (c : Plane) :
    Summable (fun l : L => Λ (atomX u z (c + (l : Plane)))) ∧
    Summable (fun p : ℤ × ℤ => Λ (dualX u z hz (xi L b p)) *
      Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) c : ℝ) : ℂ))) ∧
    ∑' l : L, Λ (atomX u z (c + (l : Plane))) =
      ((1 / ZLattice.covolume L : ℝ) : ℂ) * ∑' p : ℤ × ℤ, Λ (dualX u z hz (xi L b p)) *
        Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) c : ℝ) : ℂ)) := by
  obtain ⟨s₁, s₂, hc⟩ := exists_coords L b c
  set e₁ : Plane := ((b 0 : L) : Plane) with he₁
  set e₂ : Plane := ((b 1 : L) : Plane) with he₂
  have hD := gram_pos L b
  have ha := norm_sq_pos L b
  have hcovpos := ZLattice.covolume_pos L volume
  have hsq : Real.sqrt (‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) = ZLattice.covolume L := by
    rw [he₁, he₂, gram_eq_covolume_sq L b]
    exact Real.sqrt_sq hcovpos.le
  have hd : 0 < ‖e₂‖ ^ 2 := by nlinarith [sq_nonneg (inner ℝ e₁ e₂)]
  have hA : ∀ p : ℤ × ℤ, atomC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ p =
      atomX u z (c + latPt L b p) := by
    intro p
    ext t
    rw [atomC_apply_norm, atomX_apply, hc]
    rfl
  have hB : ∀ p : ℤ × ℤ, dualC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ hz hd hD p =
      (((1 / ZLattice.covolume L : ℝ) : ℂ) *
        Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) c : ℝ) : ℂ))) • dualX u z hz (xi L b p) := by
    intro p
    ext t
    rw [dualC_apply_norm e₁ e₂ u z s₁ s₂ hz ha hD, ContinuousMap.smul_apply, smul_eq_mul, dualX_apply, hsq]
    have hz0 : z t ≠ 0 := fun h => by simpa [h] using hz t
    have hcov0 : ((ZLattice.covolume L : ℝ) : ℂ) ≠ 0 := by exact_mod_cast hcovpos.ne'
    have hic : inner ℝ (dualVec e₁ e₂ p.1 p.2) (s₁ • e₁ + s₂ • e₂) = inner ℝ (xi L b p) c := by
      rw [← hc]; rfl
    rw [hic]
    rw [Complex.exp_add]
    push_cast
    field_simp
    rfl
  have sA : Summable (fun p : ℤ × ℤ => Λ (atomC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ p)) :=
    (Λ.hasSum (summable_atomC u z _ _ _ s₁ s₂ hz ha hD).hasSum).summable
  have sB : Summable (fun p : ℤ × ℤ =>
      Λ (dualC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ hz hd hD p)) :=
    (Λ.hasSum (summable_dualC u z _ _ _ s₁ s₂ hz ha hd hD).hasSum).summable
  have hB' : ∀ p : ℤ × ℤ, Λ (dualC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ hz hd hD p) =
      ((1 / ZLattice.covolume L : ℝ) : ℂ) * (Λ (dualX u z hz (xi L b p)) *
        Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) c : ℝ) : ℂ))) := by
    intro p
    rw [hB, map_smul, smul_eq_mul]; ring
  have hcovC : ((1 / ZLattice.covolume L : ℝ) : ℂ) ≠ 0 := by
    have : (1 / ZLattice.covolume L : ℝ) ≠ 0 := one_div_ne_zero hcovpos.ne'
    exact_mod_cast this
  have sB' : Summable (fun p : ℤ × ℤ => Λ (dualX u z hz (xi L b p)) *
      Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) c : ℝ) : ℂ))) := by
    have := (summable_mul_left_iff hcovC).1 (sB.congr hB')
    exact this
  have sA' : Summable (fun l : L => Λ (atomX u z (c + (l : Plane)))) := by
    rw [summable_lattice_iff L b (fun x => Λ (atomX u z (c + x)))]
    exact sA.congr fun p => by rw [hA]
  refine ⟨sA', sB', ?_⟩
  rw [tsum_lattice_eq L b (fun x => Λ (atomX u z (c + x)))]
  have hmix := mix_lattice_poisson e₁ e₂ u z s₁ s₂ hz ha hD Λ
  simp only [hA, hB'] at hmix
  rw [hmix, tsum_mul_left]

/-- **Bridge to `ShiftedPoisson`.** If real functions `f, f̂` are the real values of `Λ(atom_x)` and `Λ(dual_ξ)`, then
`ShiftedPoisson L b f f̂` holds (summabilities and the identity come from `lattice_poisson_clm`). -/
theorem shiftedPoisson_of_clm (hz : ∀ t, 0 < (z t).re) (Λ : C(X, ℂ) →L[ℂ] ℂ) (f fh : Plane → ℝ)
    (hf : ∀ x, Λ (atomX u z x) = (f x : ℂ)) (hfh : ∀ ξ, Λ (dualX u z hz ξ) = (fh ξ : ℂ)) :
    ShiftedPoisson L b f fh := by
  refine ⟨fun c => ?_, fun c => ?_, fun c => ?_⟩
  · have := (lattice_poisson_clm u z L b hz Λ c).1
    simp only [hf] at this
    exact Complex.summable_ofReal.1 this
  · have := (lattice_poisson_clm u z L b hz Λ c).2.1
    simpa only [hfh] using this
  · have h := (lattice_poisson_clm u z L b hz Λ c).2.2
    simp only [hf, hfh] at h
    rw [Complex.ofReal_tsum]
    exact h

end main

section gauss

/-- **Positive control (instantiation, `X = Unit`).** The plain Gaussian `x ↦ e^{-π α ‖x‖²}` and its transform
`ξ ↦ α⁻¹ e^{-π ‖ξ‖²/α}` satisfy `ShiftedPoisson` on every plane lattice with a `ℤ`-basis. -/
theorem shiftedPoisson_gauss (L : Submodule ℤ Plane) [DiscreteTopology L] [IsZLattice ℝ L]
    (b : Module.Basis (Fin 2) ℤ L) {α : ℝ} (hα : 0 < α) :
    ShiftedPoisson L b (fun x => Real.exp (-π * α * ‖x‖ ^ 2))
      (fun ξ => α⁻¹ * Real.exp (-π * α⁻¹ * ‖ξ‖ ^ 2)) := by
  let u : C(Unit, ℂ) := ContinuousMap.const _ 1
  let zz : C(Unit, ℂ) := ContinuousMap.const _ (α : ℂ)
  have hz' : ∀ t, 0 < (zz t).re := fun _ => by simpa [zz] using hα
  refine shiftedPoisson_of_clm u zz L b hz' (ContinuousMap.evalCLM ℂ ()) _ _ (fun x => ?_) (fun ξ => ?_)
  · simp [atomX_apply, u, zz]
  · have hα0 : (α : ℂ) ≠ 0 := by exact_mod_cast hα.ne'
    simp [dualX_apply, u, zz, Complex.ofReal_exp]
    left
    congr 1
    push_cast
    ring

end gauss

end inst

end TriangularPeriodic.Poisson2

#print axioms TriangularPeriodic.Poisson2.exists_coords
#print axioms TriangularPeriodic.Poisson2.lattice_poisson_clm
#print axioms TriangularPeriodic.Poisson2.shiftedPoisson_of_clm
#print axioms TriangularPeriodic.Poisson2.shiftedPoisson_gauss
