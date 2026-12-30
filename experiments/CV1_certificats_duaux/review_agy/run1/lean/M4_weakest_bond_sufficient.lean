-- NEW MUTANT M4 (expected to fail): replaces series-resistance criterion `a * ∑ (1 / w j) ≤ 1`
-- by the naive weakest-bond condition `∀ j < n, a ≤ w j`.
-- Counterexample: n = 3, w = (1, 1, 1), a = 1 (CHSH 4-cycle): `∀ j < 3, 1 ≤ 1` holds,
-- but `cycleForm 3 (fun _ => 1) 1 id = 3 - 9 = -6 < 0`.
import Mathlib

open Finset

namespace Convergence

noncomputable def cycleForm (n : ℕ) (w : ℕ → ℝ) (a : ℝ) (φ : ℕ → ℝ) : ℝ :=
  ∑ j ∈ range n, w j * (φ (j + 1) - φ j) ^ 2 - a * (φ n - φ 0) ^ 2

theorem cycle_certificate_psd_iff_mutant_M4 (n : ℕ) (w : ℕ → ℝ) (hw : ∀ j < n, 0 < w j)
    (a : ℝ) (ha : 0 ≤ a) :
    (∀ φ : ℕ → ℝ, 0 ≤ cycleForm n w a φ) ↔ ∀ j < n, a ≤ w j := by
  constructor
  · intro h j hj
    have h1 := h (fun k => if k ≤ j then 0 else 1)
    nlinarith [hw j hj]
  · intro h φ
    simp only [cycleForm]
    nlinarith

end Convergence
