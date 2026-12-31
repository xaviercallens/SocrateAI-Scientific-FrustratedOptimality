-- NEW MUTANT M6 (expected to fail): off-by-one vertex index in `cycleForm` closing bond
-- (`φ (n - 1) - φ 0` instead of `φ n - φ 0`), testing sensitivity of the theorem to the definition.
-- Counterexample: n = 2, w = (1, 1), a = 1: mutated `cycleForm` equals `(φ 2 - φ 1)^2 ≥ 0` for all `φ`
-- (LHS True), while `1 * (1/1 + 1/1) = 2 ≤ 1` is False (RHS False).
import Mathlib

open Finset

namespace Convergence

theorem series_criterion (n : ℕ) (w : ℕ → ℝ) (hw : ∀ j < n, 0 < w j) (a : ℝ) (ha : 0 ≤ a) :
    (∀ d : ℕ → ℝ, a * (∑ j ∈ range n, d j) ^ 2 ≤ ∑ j ∈ range n, w j * d j ^ 2) ↔
      a * ∑ j ∈ range n, 1 / w j ≤ 1 := by
  have hpos : ∀ j ∈ range n, 0 < 1 / w j := fun j hj => one_div_pos.mpr (hw j (mem_range.mp hj))
  constructor
  · intro h
    have hS : ∑ j ∈ range n, w j * (1 / w j) ^ 2 = ∑ j ∈ range n, 1 / w j := by
      refine sum_congr rfl fun j hj => ?_
      have := (hw j (mem_range.mp hj)).ne'
      field_simp
    have h1 := h (fun j => 1 / w j)
    rw [hS] at h1
    rcases (sum_nonneg fun j hj => (hpos j hj).le : 0 ≤ ∑ j ∈ range n, 1 / w j).lt_or_eq with hS0 | hS0
    · have : a * (∑ j ∈ range n, 1 / w j) * (∑ j ∈ range n, 1 / w j)
          ≤ 1 * ∑ j ∈ range n, 1 / w j := by nlinarith
      exact le_of_mul_le_mul_right this hS0
    · rw [← hS0]; simp
  · intro hcrit d
    rcases n.eq_zero_or_pos with hn | hn
    · subst hn; simp
    have hSpos : 0 < ∑ j ∈ range n, 1 / w j :=
      sum_pos hpos ⟨0, mem_range.mpr hn⟩
    have hT := sq_sum_div_le_sum_sq_div (range n) d hpos
    have hR : ∑ j ∈ range n, d j ^ 2 / (1 / w j) = ∑ j ∈ range n, w j * d j ^ 2 := by
      refine sum_congr rfl fun j hj => ?_
      have := (hw j (mem_range.mp hj)).ne'
      field_simp
    rw [hR, div_le_iff₀ hSpos] at hT
    have hQ : 0 ≤ ∑ j ∈ range n, w j * d j ^ 2 :=
      sum_nonneg fun j hj => mul_nonneg (hw j (mem_range.mp hj)).le (sq_nonneg _)
    calc a * (∑ j ∈ range n, d j) ^ 2
        ≤ a * ((∑ j ∈ range n, w j * d j ^ 2) * ∑ j ∈ range n, 1 / w j) :=
          mul_le_mul_of_nonneg_left hT ha
      _ = (∑ j ∈ range n, w j * d j ^ 2) * (a * ∑ j ∈ range n, 1 / w j) := by ring
      _ ≤ (∑ j ∈ range n, w j * d j ^ 2) * 1 := mul_le_mul_of_nonneg_left hcrit hQ
      _ = ∑ j ∈ range n, w j * d j ^ 2 := mul_one _

noncomputable def cycleForm (n : ℕ) (w : ℕ → ℝ) (a : ℝ) (φ : ℕ → ℝ) : ℝ :=
  ∑ j ∈ range n, w j * (φ (j + 1) - φ j) ^ 2 - a * (φ (n - 1) - φ 0) ^ 2

theorem cycle_certificate_psd_iff (n : ℕ) (w : ℕ → ℝ) (hw : ∀ j < n, 0 < w j)
    (a : ℝ) (ha : 0 ≤ a) :
    (∀ φ : ℕ → ℝ, 0 ≤ cycleForm n w a φ) ↔ a * ∑ j ∈ range n, 1 / w j ≤ 1 := by
  rw [← series_criterion n w hw a ha]
  constructor
  · intro h d
    have h1 := h (fun k => ∑ j ∈ range k, d j)
    simp only [cycleForm, sum_range_succ_sub_sum, range_zero, sum_empty, sub_zero] at h1
    linarith
  · intro h φ
    have h1 := h (fun j => φ (j + 1) - φ j)
    simp only [sum_range_sub (fun k => φ k)] at h1
    simp only [cycleForm]
    linarith

end Convergence
