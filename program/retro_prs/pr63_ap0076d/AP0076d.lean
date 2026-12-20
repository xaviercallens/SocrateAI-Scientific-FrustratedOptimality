import Mathlib

/-!
# AP-007.6d: kernel-checked elementary steps of §2 and §3

Independent formalisation of elementary steps of §2 (doubled products) and §3 (sliced lower bound) of
`research/foundations-rebuild/composition-of-quadratic-forms-at-finite-precision.md`
(upstream commit 60de95b). No statement of that note is assumed.

Pin: Lean v4.34.0-rc2, Mathlib 85e3a25e006c35636f0e53b0e9296caca2685bc0.
-/

open scoped RealInnerProductSpace

namespace AP0076d

/-! ## §2. Doubled products -/


/-- The bit-flip step of §2, with `j = i + 3`: if `u² ≡ −7 (mod 2^j)` then `u` or `u + 2^(j−1)`
solves the congruence modulo `2^(j+1)`. -/
theorem bitflip_step (i : ℕ) (u : ℤ) (hu : (2 : ℤ) ^ (i + 3) ∣ u ^ 2 + 7) :
    (2 : ℤ) ^ (i + 4) ∣ u ^ 2 + 7 ∨ (2 : ℤ) ^ (i + 4) ∣ (u + 2 ^ (i + 2)) ^ 2 + 7 := by
  obtain ⟨k, hk⟩ := hu
  rcases Int.even_or_odd u with ⟨r, rfl⟩ | ⟨v, rfl⟩
  · exfalso
    have e : 2 * (2 * r ^ 2 + r * 0 + 3) + 1 = 2 * (2 ^ (i + 2) * k) := by
      rw [show 2 * (2 ^ (i + 2) * k) = (2 : ℤ) ^ (i + 3) * k by ring, ← hk]; ring
    generalize 2 * r ^ 2 + r * 0 + 3 = a at e
    generalize (2 : ℤ) ^ (i + 2) * k = b at e
    omega
  · rcases Int.even_or_odd k with ⟨m, rfl⟩ | ⟨m, rfl⟩
    · left; exact ⟨m, by rw [hk]; ring⟩
    · right
      refine ⟨m + v + 1 + 2 ^ i, ?_⟩
      have : (2 * v + 1 + 2 ^ (i + 2)) ^ 2 + 7
          = ((2 * v + 1) ^ 2 + 7) + 2 ^ (i + 3) * (2 * v + 1) + 2 ^ (2 * i + 4) := by ring
      rw [this, hk]; ring

/-- `−7` is a square modulo every `2^j`, `j ≥ 3`. -/
theorem neg_seven_sq (i : ℕ) : ∃ u : ℤ, (2 : ℤ) ^ (i + 3) ∣ u ^ 2 + 7 := by
  induction i with
  | zero => exact ⟨1, by norm_num⟩
  | succ i ih =>
    obtain ⟨u, hu⟩ := ih
    rcases bitflip_step i u hu with h | h
    · exact ⟨u, h⟩
    · exact ⟨u + 2 ^ (i + 2), h⟩

/-- `−1` is a sum of four squares modulo every power of two, as `2² + 1² + 1² + u²` with `u² ≡ −7`
(smaller moduli by reduction). -/
theorem neg_one_four_squares_int (j : ℕ) :
    ∃ u : ℤ, (2 : ℤ) ^ j ∣ 2 ^ 2 + 1 ^ 2 + 1 ^ 2 + u ^ 2 + 1 := by
  obtain ⟨u, hu⟩ := neg_seven_sq j
  refine ⟨u, ?_⟩
  have e : (2 : ℤ) ^ 2 + 1 ^ 2 + 1 ^ 2 + u ^ 2 + 1 = u ^ 2 + 7 := by ring
  rw [e]; exact (pow_dvd_pow 2 (by omega : j ≤ j + 3)).trans hu

theorem neg_one_four_squares (j : ℕ) :
    ∃ c : Fin 4 → ZMod (2 ^ j), ∑ k, c k ^ 2 = -1 := by
  obtain ⟨u, hu⟩ := neg_one_four_squares_int j
  refine ⟨![2, 1, 1, (u : ZMod (2 ^ j))], ?_⟩
  have h := (ZMod.intCast_zmod_eq_zero_iff_dvd _ (2 ^ j)).2 (by exact_mod_cast hu)
  push_cast at h
  simp [Fin.sum_univ_four]
  linear_combination h

/-- The doubled-product rule in any commutative ring in which `−1` is a sum of four squares:
`2fg = (f+g)² + Σ (cₖ f)² + Σ (cₖ g)²`, nine squares. -/
theorem doubled_product {R : Type*} [CommRing R] (c : Fin 4 → R) (hc : ∑ k, c k ^ 2 = -1)
    (f g : R) : 2 * f * g = (f + g) ^ 2 + ∑ k, (c k * f) ^ 2 + ∑ k, (c k * g) ^ 2 := by
  have h1 : ∑ k, (c k * f) ^ 2 = (∑ k, c k ^ 2) * f ^ 2 := by
    rw [Finset.sum_mul]; exact Finset.sum_congr rfl fun k _ => by ring
  have h2 : ∑ k, (c k * g) ^ 2 = (∑ k, c k ^ 2) * g ^ 2 := by
    rw [Finset.sum_mul]; exact Finset.sum_congr rfl fun k _ => by ring
  rw [h1, h2, hc]; ring

/-- §2 as used: over any commutative `ZMod (2^j)`-algebra (e.g. polynomials in `x, y` over `ℤ/M`,
`M = 2^j`), twice a product of two elements is a sum of nine squares. -/
theorem doubled_product_nine_squares (j : ℕ) {A : Type*} [CommRing A] [Algebra (ZMod (2 ^ j)) A]
    (f g : A) : ∃ s : Fin 9 → A, 2 * f * g = ∑ k, s k ^ 2 := by
  obtain ⟨c, hc⟩ := neg_one_four_squares j
  let c' : Fin 4 → A := fun k => algebraMap _ A (c k)
  have hc' : ∑ k, c' k ^ 2 = -1 := by
    simp only [c', ← map_pow, ← map_sum, hc, map_neg, map_one]
  refine ⟨![f + g, c' 0 * f, c' 1 * f, c' 2 * f, c' 3 * f, c' 0 * g, c' 1 * g, c' 2 * g, c' 3 * g], ?_⟩
  rw [doubled_product c' hc' f g]
  simp [Fin.sum_univ_succ]
  ring

/-- Negative control (must stay unprovable): `−1` is NOT a sum of three squares modulo 8. -/
theorem neg_one_not_three_squares_mod_8 : ¬ ∃ a b c : ZMod 8, a ^ 2 + b ^ 2 + c ^ 2 = -1 := by
  decide


/-! ## §3. Trace–norm rank inequality -/


/-- The trace–norm rank inequality of §3: for a real square matrix,
`(tr A)² ≤ rk A · ‖A‖_F²`. -/
theorem trace_sq_le_rank_mul_frobenius {m : ℕ} (A : Matrix (Fin m) (Fin m) ℝ) :
    A.trace ^ 2 ≤ (A.rank : ℝ) * ∑ i, ∑ j, A i j ^ 2 := by
  classical
  let E := EuclideanSpace ℝ (Fin m)
  let col : Fin m → E := fun j => WithLp.toLp 2 (fun i => A i j)
  let W : Submodule ℝ E := Submodule.span ℝ (Set.range col)
  -- rank = dim W
  have hrank : Module.finrank ℝ W = A.rank := by
    rw [Matrix.rank_eq_finrank_span_cols]
    let e : (Fin m → ℝ) ≃ₗ[ℝ] E := (WithLp.linearEquiv 2 ℝ (Fin m → ℝ)).symm
    have : W = (Submodule.span ℝ (Set.range A.col)).map (e : (Fin m → ℝ) →ₗ[ℝ] E) := by
      rw [Submodule.map_span, ← Set.range_comp]; rfl
    rw [this, LinearEquiv.finrank_map_eq]
  let b := stdOrthonormalBasis ℝ W
  let r := Module.finrank ℝ W
  have hcol : ∀ j, col j ∈ W := fun j => Submodule.subset_span ⟨j, rfl⟩
  let v : Fin m → W := fun j => ⟨col j, hcol j⟩
  -- coordinates: A i j = Σ_k ⟪b k, v j⟫ (b k) i
  have hcoord : ∀ i j, A i j = ∑ k, ⟪b k, v j⟫ * (b k : E) i := by
    intro i j
    have h := congrArg (fun w : W => (w : E) i) (b.sum_repr' (v j))
    simp only at h
    calc A i j = ((v j : W) : E) i := rfl
      _ = _ := by
        rw [← h, Submodule.coe_sum, WithLp.ofLp_sum, Finset.sum_apply]
        rfl
  have htr : A.trace = ∑ p : Fin m × Fin r, ⟪b p.2, v p.1⟫ * (b p.2 : E) p.1 := by
    rw [Matrix.trace, Fintype.sum_prod_type]
    exact Finset.sum_congr rfl fun j _ => hcoord j j
  have hCS := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ
    (fun p : Fin m × Fin r => ⟪b p.2, v p.1⟫) (fun p => (b p.2 : E) p.1)
  have hF : ∑ p : Fin m × Fin r, ⟪b p.2, v p.1⟫ ^ 2 = ∑ i, ∑ j, A i j ^ 2 := by
    rw [Fintype.sum_prod_type]
    conv_rhs => rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [b.sum_sq_inner_right (v j)]
    have : ‖v j‖ ^ 2 = ‖col j‖ ^ 2 := rfl
    rw [this, EuclideanSpace.norm_sq_eq]
    simp [col]
  have hB : ∑ p : Fin m × Fin r, ((b p.2 : E) p.1) ^ 2 = r := by
    rw [Fintype.sum_prod_type, Finset.sum_comm]
    have : ∀ k, ∑ i, ((b k : E) i) ^ 2 = 1 := by
      intro k
      have h1 : ‖(b k : E)‖ ^ 2 = 1 := by
        have : ‖(b k : E)‖ = ‖b k‖ := rfl
        rw [this, b.orthonormal.1 k, one_pow]
      rw [EuclideanSpace.norm_sq_eq] at h1
      simpa using h1
    simp [this]
  rw [htr]
  calc _ ≤ _ := hCS
    _ = (∑ i, ∑ j, A i j ^ 2) * r := by rw [hF, hB]
    _ = _ := by rw [mul_comm, ← hrank]

/-- Negative control: the inequality fails if the rank is replaced by rank − 1 (identity of size 2). -/
theorem trace_rank_sharp_control : ¬ ((1 : Matrix (Fin 2) (Fin 2) ℝ).trace ^ 2 ≤ 1 * ∑ i, ∑ j, (1 : Matrix (Fin 2) (Fin 2) ℝ) i j ^ 2) := by
  simp [Matrix.trace, Matrix.one_apply]; norm_num


/-! ## §3. Divisibility of the minor -/

open Matrix in



/-- §3, "by multilinearity the minor is divisible by `M^(l−b)`": if an integral `l × l` matrix is
`P Q + M Z` with `P : l × b`, `Q : b × l` (a Gram part of rank at most `b`) and `Z` integral, its
determinant is divisible by `M^(l−b)`. Here `M ≠ 0` (in the note `M = N^d ≥ 2`). The proof uses
the block identity `M^b det(PQ + MZ) = M^l det [[Z, P], [−Q, M·1]]` instead of multilinearity. -/
theorem det_dvd {l b : ℕ} (hlb : b ≤ l) (M : ℤ) (hM : M ≠ 0)
    (P : Matrix (Fin l) (Fin b) ℤ) (Q : Matrix (Fin b) (Fin l) ℤ) (Z : Matrix (Fin l) (Fin l) ℤ) :
    M ^ (l - b) ∣ (P * Q + M • Z).det := by
  set C := fromBlocks Z P (-Q) (M • (1 : Matrix (Fin b) (Fin b) ℤ))
  set B := fromBlocks (M • Z) (M • P) (-Q) (M • (1 : Matrix (Fin b) (Fin b) ℤ))
  -- B = diag(M, 1) * C
  have h1 : B = fromBlocks (M • (1 : Matrix (Fin l) (Fin l) ℤ)) 0 0 1 * C := by
    simp only [B, C, fromBlocks_multiply, Matrix.smul_mul, Matrix.one_mul, Matrix.zero_mul,
      add_zero, zero_add]
  have h2 : B * fromBlocks (M • (1 : Matrix (Fin l) (Fin l) ℤ)) 0 Q 1
      = fromBlocks (M • (P * Q + M • Z)) (M • P) 0 (M • (1 : Matrix (Fin b) (Fin b) ℤ)) := by
    simp only [B, fromBlocks_multiply, Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul,
      Matrix.mul_one, Matrix.mul_zero, zero_add, smul_add, smul_neg,
      neg_add_cancel]
    congr 1; abel
  have dB : B.det = M ^ l * C.det := by
    rw [h1, det_mul, det_fromBlocks_zero₂₁, det_smul, det_one, det_one]; simp
  have dB2 : B.det * M ^ l = M ^ l * (M ^ b * (P * Q + M • Z).det) := by
    have := congrArg det h2
    rw [det_mul, det_fromBlocks_zero₁₂, det_smul, det_one, det_one, det_fromBlocks_zero₂₁,
      det_smul, det_smul, det_one] at this
    simp only [Fintype.card_fin, mul_one] at this
    rw [this]; ring
  have : M ^ l * (M ^ b * (P * Q + M • Z).det) = M ^ l * (M ^ l * C.det) := by rw [← dB2, dB]; ring
  have hl : M ^ l ≠ 0 := pow_ne_zero _ hM
  have hb : M ^ b ≠ 0 := pow_ne_zero _ hM
  have e1 : M ^ b * (P * Q + M • Z).det = M ^ l * C.det := mul_left_cancel₀ hl this
  have e2 : M ^ l = M ^ b * M ^ (l - b) := by rw [← pow_add]; congr 1; omega
  rw [e2, mul_assoc] at e1
  exact ⟨C.det, mul_left_cancel₀ hb e1⟩

/-- Negative control: the exponent `l − b` cannot be raised. With `l = b = 1`, `P = Q = 1`, `Z = 0`,
`M = 2` the determinant is `1`, not divisible by `2^(l − b + 1) = 2`. -/
theorem det_dvd_sharp : ¬ ((2 : ℤ) ^ (1 - 1 + 1) ∣
    ((1 : Matrix (Fin 1) (Fin 1) ℤ) * (1 : Matrix (Fin 1) (Fin 1) ℤ) + (2 : ℤ) • (0 : Matrix (Fin 1) (Fin 1) ℤ)).det) := by
  simp

end AP0076d

#print axioms AP0076d.neg_seven_sq
#print axioms AP0076d.neg_one_four_squares
#print axioms AP0076d.doubled_product
#print axioms AP0076d.doubled_product_nine_squares
#print axioms AP0076d.neg_one_not_three_squares_mod_8
#print axioms AP0076d.trace_sq_le_rank_mul_frobenius
#print axioms AP0076d.trace_rank_sharp_control
#print axioms AP0076d.det_dvd
#print axioms AP0076d.det_dvd_sharp
