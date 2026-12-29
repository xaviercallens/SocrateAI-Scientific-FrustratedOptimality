-- NEW VERIFIER MUTANT M4 (expected to fail):
-- Confuses series resistance (sum of 1/w_j) with parallel conductance (1 / sum of w_j),
-- claiming PSD iff a ≤ ∑_{j<n} w_j (the naive triangle/polygon weight-sum condition).
-- Counterexample: n = 2, w 0 = 1, w 1 = 1, a = 1 (equal-weight frustrated 3-cycle):
--   RHS: 1 ≤ 1 + 1 = 2 (True),
--   LHS at φ = (0, 1, 2): 1*(1-0)^2 + 1*(2-1)^2 - 1*(2-0)^2 = 2 - 4 = -2 < 0 (False).
import Mathlib

open Finset

namespace ConvergenceMutantM4

noncomputable def cycleForm (n : ℕ) (w : ℕ → ℝ) (a : ℝ) (φ : ℕ → ℝ) : ℝ :=
  ∑ j ∈ range n, w j * (φ (j + 1) - φ j) ^ 2 - a * (φ n - φ 0) ^ 2

theorem cycle_certificate_psd_iff_parallel_wrong (n : ℕ) (w : ℕ → ℝ) (hw : ∀ j < n, 0 < w j)
    (a : ℝ) (ha : 0 ≤ a) :
    (∀ φ : ℕ → ℝ, 0 ≤ cycleForm n w a φ) ↔ a ≤ ∑ j ∈ range n, w j := by
  constructor
  · intro h
    have h1 := h (fun k => (k : ℝ))
    simp only [cycleForm] at h1
    linarith
  · intro h φ
    simp only [cycleForm]
    nlinarith

end ConvergenceMutantM4
