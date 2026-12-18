/-
ArgBound.TailInt — T3a: tail of Σ n^(-σ) over the integers, σ > 1, by series-integral comparison.
  Σ_{n > N} n^(-σ) ≤ N^(1-σ) / (σ - 1)   (N ≥ 1 natural).
Honest scope: this is the INTEGER tail. Used as a bound for a sum over primes it is far too loose near σ = 1
(N = 10^5, σ = 1.13: N^(1-σ)/(σ-1) ≈ 1.4, while the primes' tail is about 0.3). The version T3 of the design note
(primes, from Chebyshev's bound in Mathlib and Abel summation) is NOT done here. For σ ≥ 2 this lemma suffices.
-/
import Mathlib

open MeasureTheory intervalIntegral

namespace ArgBound

theorem sum_range_rpow_le (N : ℕ) (hN : 1 ≤ N) (σ : ℝ) (hσ : 1 < σ) (M : ℕ) :
    ∑ i ∈ Finset.range M, ((N : ℝ) + ((i + 1 : ℕ) : ℝ)) ^ (-σ) ≤ (N : ℝ) ^ (1 - σ) / (σ - 1) := by
  have hNpos : (0 : ℝ) < N := by exact_mod_cast hN
  have hanti : AntitoneOn (fun x : ℝ => x ^ (-σ)) (Set.Icc (N : ℝ) (N + M)) := by
    intro x hx y hy hxy
    exact Real.rpow_le_rpow_of_nonpos (by linarith [hx.1]) hxy (by linarith)
  have h1 := AntitoneOn.sum_le_integral (x₀ := (N : ℝ)) (a := M) (f := fun x : ℝ => x ^ (-σ)) hanti
  have hint : ∫ x in (N : ℝ)..(N : ℝ) + M, x ^ (-σ) = (((N : ℝ) + M) ^ (-σ + 1) - (N : ℝ) ^ (-σ + 1)) / (-σ + 1) := by
    apply integral_rpow
    right
    refine ⟨by linarith, ?_⟩
    rw [Set.uIcc_of_le (by linarith [(Nat.cast_nonneg M : (0 : ℝ) ≤ M)])]
    intro h; exact absurd h.1 (by linarith)
  have hpos : 0 < ((N : ℝ) + M) ^ (-σ + 1) := Real.rpow_pos_of_pos (by positivity) _
  calc _ ≤ ∫ x in (N : ℝ)..(N : ℝ) + M, x ^ (-σ) := h1
    _ = (((N : ℝ) + M) ^ (-σ + 1) - (N : ℝ) ^ (-σ + 1)) / (-σ + 1) := hint
    _ = ((N : ℝ) ^ (1 - σ) - ((N : ℝ) + M) ^ (1 - σ)) / (σ - 1) := by
        have e : -σ + 1 = -(σ - 1) := by ring
        have hne : σ - 1 ≠ 0 := by linarith
        rw [e, div_neg, ← neg_div, neg_sub]
        congr 2 <;> ring_nf
    _ ≤ (N : ℝ) ^ (1 - σ) / (σ - 1) := by
        have : 0 ≤ ((N : ℝ) + M) ^ (1 - σ) := Real.rpow_nonneg (by positivity) _
        apply div_le_div_of_nonneg_right _ (by linarith)
        linarith

/-- The tail Σ_{i ≥ 0} (N + i + 1)^(-σ) is summable and at most N^(1-σ)/(σ-1). -/
theorem tsum_tail_rpow_le (N : ℕ) (hN : 1 ≤ N) (σ : ℝ) (hσ : 1 < σ) :
    ∑' i : ℕ, ((N : ℝ) + ((i + 1 : ℕ) : ℝ)) ^ (-σ) ≤ (N : ℝ) ^ (1 - σ) / (σ - 1) := by
  have hnn : ∀ i : ℕ, 0 ≤ ((N : ℝ) + ((i + 1 : ℕ) : ℝ)) ^ (-σ) := fun i => Real.rpow_nonneg (by positivity) _
  exact Real.tsum_le_of_sum_range_le hnn (sum_range_rpow_le N hN σ hσ)

end ArgBound

#print axioms ArgBound.sum_range_rpow_le
#print axioms ArgBound.tsum_tail_rpow_le
