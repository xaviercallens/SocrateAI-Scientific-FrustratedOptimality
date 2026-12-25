/-
Article 2 (Kneser neighbours): proofs of the statements of `Statements.lean`. Written with AI assistance (Claude Code).
-/
import Statements

namespace Article2Kneser

open Finset Statements

theorem selfAdjoint : SelfAdjoint := by
  intro X _ w N hb f g
  calc ∑ x, w x * (∑ y, N x y * f y) * g x
      = ∑ x, ∑ y, w x * N x y * f y * g x := by
        refine Finset.sum_congr rfl fun x _ => ?_
        rw [Finset.mul_sum, Finset.sum_mul]
        exact Finset.sum_congr rfl fun y _ => by ring
    _ = ∑ x, ∑ y, w y * N y x * f y * g x := by
        refine Finset.sum_congr rfl fun x _ => Finset.sum_congr rfl fun y _ => ?_
        rw [hb x y]
    _ = ∑ y, ∑ x, w y * N y x * f y * g x := Finset.sum_comm
    _ = ∑ y, w y * f y * (∑ x, N y x * g x) := by
        refine Finset.sum_congr rfl fun y _ => ?_
        rw [Finset.mul_sum]
        exact Finset.sum_congr rfl fun x _ => by ring

theorem constantEigen : ConstantEigen := by
  intro X _ N c h x
  simpa using h x

theorem complementStable : ComplementStable := by
  intro X _ w N c hb hc f hf
  have h := selfAdjoint X w N hb f (fun _ => 1)
  simp only [mul_one] at h
  rw [h]
  have : ∀ x, w x * f x * ∑ y, N x y = c * (w x * f x) := by
    intro x; rw [hc x]; ring
  rw [Finset.sum_congr rfl fun x _ => this x, ← Finset.mul_sum, hf, mul_zero]

theorem harmonyEqMassShare : HarmonyEqMassShare := by
  intro X _ _ w hw x
  have hW : 0 < ∑ y, w y := Finset.sum_pos (fun y _ => hw y) ⟨x, Finset.mem_univ x⟩
  have h1 : ∑ y, w y * (if y = x then (1 : ℝ) else 0) * 1 = w x := by simp
  have h2 : ∑ y, w y * (if y = x then (1 : ℝ) else 0) ^ 2 = w x := by simp
  have h3 : ∑ y, w y * (1 : ℝ) ^ 2 = ∑ y, w y := by simp
  rw [h1, h2, h3]
  refine ⟨?_, hw x, hW⟩
  field_simp

theorem frustrationPythagoras : FrustrationPythagoras := by
  intro X _ _ w hw x
  have hW : 0 < ∑ y, w y := Finset.sum_pos (fun y _ => hw y) ⟨x, Finset.mem_univ x⟩
  set W := ∑ z, w z with hWdef
  constructor
  · have : ∀ y, w y * ((if y = x then (1 : ℝ) else 0) - w x / W) = (if y = x then w y else 0) - w y * (w x / W) := by
      intro y; split_ifs <;> ring
    rw [Finset.sum_congr rfl fun y _ => this y, Finset.sum_sub_distrib, ← Finset.sum_mul]
    simp only [Finset.sum_ite_eq', Finset.mem_univ, ite_true]
    rw [← hWdef]; field_simp; ring
  · have : ∀ y, w y * ((if y = x then (1 : ℝ) else 0) - w x / W) ^ 2
        = (if y = x then w y * (1 - 2 * (w x / W)) else 0) + w y * (w x / W) ^ 2 := by
      intro y; split_ifs <;> ring
    rw [Finset.sum_congr rfl fun y _ => this y, Finset.sum_add_distrib, ← Finset.sum_mul]
    simp only [Finset.sum_ite_eq', Finset.mem_univ, ite_true]
    rw [← hWdef]; field_simp; ring

theorem massSharesSumToOne : MassSharesSumToOne := by
  intro X _ _ w hw
  have hW : 0 < ∑ y, w y := Finset.sum_pos (fun y _ => hw y) Finset.univ_nonempty
  refine ⟨?_, fun x => div_pos (hw x) hW⟩
  rw [← Finset.sum_div]; exact div_self hW.ne'

theorem rank16 : Rank16 := by
  refine ⟨by norm_num, by norm_num, by norm_num, by norm_num, by norm_num, by norm_num, by norm_num,
    fun t => by ring, by norm_num, by norm_num, by norm_num⟩

theorem rank24GenusOne : Rank24GenusOne := by
  refine ⟨fun h => by ring, fun h hh => ?_, ?_⟩
  · have h1 : (h : ℚ) * 691 = 2730 := by
      field_simp at hh; linarith
    have h2 : (h * 691 : ℤ) = 2730 := by exact_mod_cast h1
    omega
  · intro h hh
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hh
    rcases hh with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
      norm_num [abs_le, abs_of_nonneg, abs_of_nonpos, le_abs]

theorem rank24Masses : Rank24Masses := by
  intro l hl
  subst hl
  refine ⟨by norm_num, by norm_num, by norm_num⟩

end Article2Kneser
