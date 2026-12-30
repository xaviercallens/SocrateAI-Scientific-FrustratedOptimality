/-
Machine-checked Lean 4 refutations (`¬ Statement`) proving that all three existing mutants (M1, M2, M3)
and all three new verifier mutants (M4, M5, M6) are genuinely false mathematical statements
(not merely broken proof scripts).
-/
import Mathlib

open Finset

namespace ConvergenceAudit

noncomputable def cycleForm (n : ℕ) (w : ℕ → ℝ) (a : ℝ) (φ : ℕ → ℝ) : ℝ :=
  ∑ j ∈ range n, w j * (φ (j + 1) - φ j) ^ 2 - a * (φ n - φ 0) ^ 2

noncomputable def cycleFormOffByOne (n : ℕ) (w : ℕ → ℝ) (a : ℝ) (φ : ℕ → ℝ) : ℝ :=
  ∑ j ∈ range n, w j * (φ (j + 1) - φ j) ^ 2 - a * (φ (n - 1) - φ 0) ^ 2

/-- M1 is genuinely false: counterexample n = 2, w = (1/2, 1/2), a = 1, witness d = (1, 1). -/
theorem M1_is_false :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 < w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ d : ℕ → ℝ, a * (∑ j ∈ range n, d j) ^ 2 ≤ ∑ j ∈ range n, w j * d j ^ 2) ↔
        a * ∑ j ∈ range n, w j ≤ 1)) := by
  intro h
  have hinst := h 2 (fun _ => (1 / 2 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hrhs : (1 : ℝ) * ∑ j ∈ range 2, (1 / 2 : ℝ) ≤ 1 := by simp
  have hlhs := (hinst.mpr hrhs) (fun _ => (1 : ℝ))
  simp at hlhs

/-- M2 is genuinely false: counterexample n = 1, w 0 = 1, a = 1 (equality boundary). -/
theorem M2_is_false :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 < w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ φ : ℕ → ℝ, 0 ≤ cycleForm n w a φ) ↔ a * ∑ j ∈ range n, 1 / w j < 1)) := by
  intro h
  have hinst := h 1 (fun _ => (1 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hlhs : ∀ φ : ℕ → ℝ, 0 ≤ cycleForm 1 (fun _ => (1 : ℝ)) 1 φ := by
    intro φ
    simp [cycleForm]
  have hrhs := hinst.mp hlhs
  simp at hrhs

/-- M3 is genuinely false: counterexample n = 1, c = 1. -/
theorem M3_is_false :
    ¬ (∀ (n : ℕ), 1 ≤ n → ∀ (c : ℝ), 0 < c →
      ¬ ∀ φ : ℕ → ℝ, 0 ≤ cycleForm n (fun _ => c) c φ) := by
  intro h
  have hinst := h 1 (by decide) 1 (by norm_num)
  apply hinst
  intro φ
  simp [cycleForm]

/-- New mutant M4 (`∀ j < n, a ≤ w j`) is genuinely false: counterexample n = 3, w = 1, a = 1, φ k = k. -/
theorem M4_is_false :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 < w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ φ : ℕ → ℝ, 0 ≤ cycleForm n w a φ) ↔ ∀ j < n, a ≤ w j)) := by
  intro h
  have hinst := h 3 (fun _ => (1 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hrhs : ∀ j < 3, (1 : ℝ) ≤ 1 := by intro _ _; norm_num
  have hlhs := (hinst.mpr hrhs) (fun k => (k : ℝ))
  simp [cycleForm] at hlhs
  norm_num at hlhs

/-- New mutant M5 (`0 ≤ w j` instead of `0 < w j`) is genuinely false because `1 / (0 : ℝ) = 0`:
counterexample n = 1, w 0 = 0, a = 1, d 0 = 1. -/
theorem M5_is_false :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 ≤ w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ d : ℕ → ℝ, a * (∑ j ∈ range n, d j) ^ 2 ≤ ∑ j ∈ range n, w j * d j ^ 2) ↔
        a * ∑ j ∈ range n, 1 / w j ≤ 1)) := by
  intro h
  have hinst := h 1 (fun _ => (0 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hrhs : (1 : ℝ) * ∑ j ∈ range 1, 1 / (0 : ℝ) ≤ 1 := by simp
  have hlhs := (hinst.mpr hrhs) (fun _ => (1 : ℝ))
  simp at hlhs
  linarith

/-- New mutant M6 (off-by-one closing bond `φ (n - 1) - φ 0`) is genuinely false:
counterexample n = 2, w = 1, a = 1. -/
theorem M6_is_false :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 < w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ φ : ℕ → ℝ, 0 ≤ cycleFormOffByOne n w a φ) ↔ a * ∑ j ∈ range n, 1 / w j ≤ 1)) := by
  intro h
  have hinst := h 2 (fun _ => (1 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hlhs : ∀ φ : ℕ → ℝ, 0 ≤ cycleFormOffByOne 2 (fun _ => (1 : ℝ)) 1 φ := by
    intro φ
    simp [cycleFormOffByOne, Finset.sum_range_succ]
    nlinarith [sq_nonneg (φ 2 - φ 1)]
  have hrhs := hinst.mp hlhs
  simp at hrhs

#print axioms M1_is_false
#print axioms M2_is_false
#print axioms M3_is_false
#print axioms M4_is_false
#print axioms M5_is_false
#print axioms M6_is_false

end ConvergenceAudit
