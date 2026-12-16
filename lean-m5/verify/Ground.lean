/-
  Verify/Ground.lean (verifier's file): the bridge restated with no TauCeti definition in the statement.
  The 12x12 block below is the one whose weight enumerator tools/golay_leech.py checked.
-/
import LeechM5.Bridge

open Matrix TauCeti

namespace LeechVerify

def P : Matrix (Fin 12) (Fin 12) (ZMod 2) :=
  !![0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1;
     1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0;
     1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 1;
     1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 1, 1;
     1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0;
     1, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1;
     1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 1;
     1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 1, 1;
     1, 0, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0;
     1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0, 0;
     1, 1, 0, 1, 1, 0, 1, 1, 1, 0, 0, 0;
     1, 0, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1]

/-- Construction B of the code with generator [I | P]. -/
def InB (x : Fin 24 → ℚ) : Prop :=
  ∃ z : Fin 24 → ℤ, (∀ i, (z i : ℚ) = x i) ∧
    (∃ a : Fin 12 → ZMod 2, Fin.append a (a ᵥ* P) = fun i => (z i : ZMod 2)) ∧ 4 ∣ ∑ i, z i

def s : Fin 24 → ℚ := fun i => if i = 0 then -(3 / 2) else 1 / 2

def Lam : Set (Fin 24 → ℚ) := {x | InB x ∨ InB (x - s)}

lemma P_eq : P = BinaryGolay.block := by
  ext i j; fin_cases i <;> fin_cases j <;> rw [BinaryGolay.block_apply] <;> decide +kernel

lemma InB_iff (x : Fin 24 → ℚ) : InB x ↔ x ∈ BinaryGolay.constructionBLattice.carrier := by
  rw [BinaryGolay.constructionBLattice_carrier, ConstructionB.mem_lattice, ConstructionA.mem_lattice]
  constructor
  · rintro ⟨z, hz, ⟨a, ha⟩, k, hk⟩
    refine ⟨⟨z, ?_, funext hz⟩, k, ?_⟩
    · rw [Submodule.mem_toAddSubgroup, BinaryGolay.mem_code_iff, ← P_eq]; exact ⟨a, ha⟩
    · simp_rw [← hz]; exact_mod_cast hk
  · rintro ⟨⟨z, hc, hz⟩, k, hk⟩
    rw [Submodule.mem_toAddSubgroup, BinaryGolay.mem_code_iff, ← P_eq] at hc
    refine ⟨z, fun i => congrFun hz i, hc, k, ?_⟩
    subst hz; beta_reduce at hk; exact_mod_cast hk

theorem count_eq (n : ℚ) :
    TauCeti.leechLattice.representationNumber n =
      {x : Fin 24 → ℚ | x ∈ Lam ∧ (∑ i, x i ^ 2) / 2 = n}.ncard := by
  rw [IntegralLattice.representationNumber_def,
    ← Set.ncard_image_of_injective _ Subtype.val_injective]
  congr 1
  have hmem : ∀ x, x ∈ Lam ↔ x ∈ TauCeti.leechLattice.carrier := fun x => by
    rw [mem_leechLattice_carrier_iff]
    exact or_congr (InB_iff x) (InB_iff _)
  have hnorm : ∀ x : Fin 24 → ℚ, TauCeti.leechLattice.norm x = (∑ i, x i ^ 2) / 2 := fun x => by
    rw [IntegralLattice.norm_apply, leechLattice_form, ConstructionA.form_apply]
    simp [dotProduct, pow_two]
  ext x
  simp only [Set.mem_image, Set.mem_ofPred_eq, IntegralLattice.mem_vectorsOfNorm]
  constructor
  · rintro ⟨y, hy, rfl⟩
    exact ⟨(hmem _).mpr y.2, by rw [← hnorm]; exact hy⟩
  · rintro ⟨hx, hn⟩
    exact ⟨⟨x, (hmem x).mp hx⟩, by rw [← hn]; exact hnorm x, rfl⟩

/-- The bridge with every object spelled out. -/
theorem ground {m : ℕ} (hm : 1 ≤ m) :
    FrustratedOptimality.Leech.leechCoeff m =
      ({x : Fin 24 → ℚ | x ∈ Lam ∧ (∑ i, x i ^ 2) / 2 = 2 * (m : ℚ)}.ncard : ℂ) := by
  rw [FrustratedOptimality.Leech.leechCoeff_eq_representationNumber hm, count_eq]

/-- Cross-check: TauCeti's representation number at norm 2 is zero, and at norm 4 is 196560. -/
theorem norm_four : TauCeti.leechLattice.representationNumber 4 = 196560 := by
  have h := FrustratedOptimality.Leech.leechCoeff_eq_representationNumber (m := 2) (by norm_num)
  rw [FrustratedOptimality.Leech.leechCoeff_small.2.1] at h
  norm_num at h
  exact_mod_cast h.symm

end LeechVerify

#print axioms LeechVerify.ground
#print axioms LeechVerify.count_eq
#print axioms LeechVerify.norm_four
