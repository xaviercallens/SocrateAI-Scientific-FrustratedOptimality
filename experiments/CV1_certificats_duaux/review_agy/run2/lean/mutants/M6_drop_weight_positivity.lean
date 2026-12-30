-- NEW VERIFIER MUTANT M6 (expected to fail):
-- Relaxes strict weight positivity `0 < w j` to `0 ≤ w j` in `series_criterion` and `cycle_certificate_psd_iff`.
-- Because Lean defines `1 / (0 : ℝ) = 0` by total division, this mutated theorem is genuinely FALSE!
-- Counterexample: n = 1, w 0 = 0, a = 1:
--   RHS in Lean: 1 * (1 / 0) = 1 * 0 = 0 ≤ 1 (True in Lean!),
--   LHS at φ 0 = 0, φ 1 = 1: 0*(1-0)^2 - 1*(1-0)^2 = -1 < 0 (False!).
import Mathlib

open Finset

namespace ConvergenceMutantM6

theorem series_criterion_zero_weight (n : ℕ) (w : ℕ → ℝ) (hw : ∀ j < n, 0 ≤ w j) (a : ℝ) (ha : 0 ≤ a) :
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
      sum_nonneg fun j hj => mul_nonneg (hw j (mem_range.mp hj)) (sq_nonneg _)
    calc a * (∑ j ∈ range n, d j) ^ 2
        ≤ a * ((∑ j ∈ range n, w j * d j ^ 2) * ∑ j ∈ range n, 1 / w j) :=
          mul_le_mul_of_nonneg_left hT ha
      _ = (∑ j ∈ range n, w j * d j ^ 2) * (a * ∑ j ∈ range n, 1 / w j) := by ring
      _ ≤ (∑ j ∈ range n, w j * d j ^ 2) * 1 := mul_le_mul_of_nonneg_left hcrit hQ
      _ = ∑ j ∈ range n, w j * d j ^ 2 := mul_one _

end ConvergenceMutantM6
