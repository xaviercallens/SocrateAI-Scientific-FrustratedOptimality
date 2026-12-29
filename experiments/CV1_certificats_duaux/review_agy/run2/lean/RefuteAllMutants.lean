/-
Machine-checked Lean 4 refutations (`¬ Stmt`) of all three existing mutants (M1, M2, M3)
and all three new verifier mutants (M4, M5, M6), proving in the Lean kernel (zero `sorry`)
that every mutant is a genuinely false mathematical statement, not merely a broken tactic proof.
-/
import Mathlib

open Finset

namespace ConvergenceRefutations

noncomputable def cycleForm (n : ℕ) (w : ℕ → ℝ) (a : ℝ) (φ : ℕ → ℝ) : ℝ :=
  ∑ j ∈ range n, w j * (φ (j + 1) - φ j) ^ 2 - a * (φ n - φ 0) ^ 2

noncomputable def cycleFormMutM5 (n : ℕ) (w : ℕ → ℝ) (a : ℝ) (φ : ℕ → ℝ) : ℝ :=
  ∑ j ∈ range n, w j * (φ (j + 1) - φ j) ^ 2 - a * (φ (n - 1) - φ 0) ^ 2

/-- Formal refutation of Mutant M1 (`a * ∑ w j ≤ 1` instead of `a * ∑ (1 / w j) ≤ 1`):
counterexample `n = 2`, `w = (1/2, 1/2)`, `a = 1`, `d = (1, 1)`. -/
theorem refute_M1 :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 < w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ d : ℕ → ℝ, a * (∑ j ∈ range n, d j) ^ 2 ≤ ∑ j ∈ range n, w j * d j ^ 2) ↔
        a * ∑ j ∈ range n, w j ≤ 1)) := by
  intro hM1
  have h := hM1 2 (fun _ => (1 / 2 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hrhs : (1 : ℝ) * ∑ _j ∈ range 2, (1 / 2 : ℝ) ≤ 1 := by norm_num
  have hlhs := (h.mpr hrhs) (fun _ => (1 : ℝ))
  norm_num [Finset.sum_range_succ] at hlhs

/-- Formal refutation of Mutant M2 (`< 1` instead of `≤ 1`):
counterexample `n = 2`, `w = (2, 2)`, `a = 1` (equality boundary where `Q φ = ((φ 1 - φ 0) - (φ 2 - φ 1))^2 ≥ 0`). -/
theorem refute_M2 :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 < w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ φ : ℕ → ℝ, 0 ≤ cycleForm n w a φ) ↔ a * ∑ j ∈ range n, 1 / w j < 1)) := by
  intro hM2
  have h := hM2 2 (fun _ => (2 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hlhs : ∀ φ : ℕ → ℝ, 0 ≤ cycleForm 2 (fun _ => (2 : ℝ)) 1 φ := by
    intro φ
    simp only [cycleForm, Finset.sum_range_succ, Finset.range_zero, Finset.sum_empty, zero_add]
    nlinarith [sq_nonneg ((φ 1 - φ 0) - (φ 2 - φ 1))]
  have hrhs := h.mp hlhs
  norm_num [Finset.sum_range_succ] at hrhs

/-- Formal refutation of Mutant M3 (`1 ≤ n` instead of `2 ≤ n` in `equal_weights_not_psd`):
counterexample `n = 1`, `c = 1` (2-bond digon where `cycleForm = 0 ≥ 0`). -/
theorem refute_M3 :
    ¬ (∀ (n : ℕ), 1 ≤ n → ∀ (c : ℝ), 0 < c →
      ¬ ∀ φ : ℕ → ℝ, 0 ≤ cycleForm n (fun _ => c) c φ) := by
  intro hM3
  refine hM3 1 (by decide) 1 (by norm_num) ?_
  intro φ
  simp [cycleForm]

/-- Formal refutation of New Verifier Mutant M4 (`a ≤ ∑ w j` parallel-conductance confusion):
counterexample `n = 2`, `w = (1, 1)`, `a = 1`, `φ k = k`. -/
theorem refute_M4 :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 < w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ φ : ℕ → ℝ, 0 ≤ cycleForm n w a φ) ↔ a ≤ ∑ j ∈ range n, w j)) := by
  intro hM4
  have h := hM4 2 (fun _ => (1 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hrhs : (1 : ℝ) ≤ ∑ _j ∈ range 2, (1 : ℝ) := by norm_num
  have hlhs := (h.mpr hrhs) (fun k => (k : ℝ))
  norm_num [cycleForm, Finset.sum_range_succ] at hlhs

/-- Formal refutation of New Verifier Mutant M5 (off-by-one closing bond `φ (n - 1) - φ 0`):
counterexample `n = 2`, `w = (1, 1)`, `a = 1`. -/
theorem refute_M5 :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 < w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ φ : ℕ → ℝ, 0 ≤ cycleFormMutM5 n w a φ) ↔ a * ∑ j ∈ range n, 1 / w j ≤ 1)) := by
  intro hM5
  have h := hM5 2 (fun _ => (1 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hlhs : ∀ φ : ℕ → ℝ, 0 ≤ cycleFormMutM5 2 (fun _ => (1 : ℝ)) 1 φ := by
    intro φ
    simp only [cycleFormMutM5, Finset.sum_range_succ, Finset.range_zero, Finset.sum_empty, zero_add]
    nlinarith [sq_nonneg (φ 2 - φ 1)]
  have hrhs := h.mp hlhs
  norm_num [Finset.sum_range_succ] at hrhs

/-- Formal refutation of New Verifier Mutant M6 (relaxing `0 < w j` to `0 ≤ w j`, exploiting `1 / 0 = 0`):
counterexample `n = 1`, `w = (0)`, `a = 1`, `φ k = k`. -/
theorem refute_M6 :
    ¬ (∀ (n : ℕ) (w : ℕ → ℝ), (∀ j < n, 0 ≤ w j) → ∀ (a : ℝ), 0 ≤ a →
      ((∀ φ : ℕ → ℝ, 0 ≤ cycleForm n w a φ) ↔ a * ∑ j ∈ range n, 1 / w j ≤ 1)) := by
  intro hM6
  have h := hM6 1 (fun _ => (0 : ℝ)) (by intro _ _; norm_num) 1 (by norm_num)
  have hrhs : (1 : ℝ) * ∑ _j ∈ range 1, (1 : ℝ) / 0 ≤ 1 := by norm_num
  have hlhs := (h.mpr hrhs) (fun k => (k : ℝ))
  norm_num [cycleForm] at hlhs

end ConvergenceRefutations

#print axioms ConvergenceRefutations.refute_M1
#print axioms ConvergenceRefutations.refute_M2
#print axioms ConvergenceRefutations.refute_M3
#print axioms ConvergenceRefutations.refute_M4
#print axioms ConvergenceRefutations.refute_M5
#print axioms ConvergenceRefutations.refute_M6
