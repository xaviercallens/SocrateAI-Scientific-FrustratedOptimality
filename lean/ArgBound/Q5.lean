/-
ArgBound.Q5 — the real q = 5 function  F(s) = 1/2 (1 + 3·5^{-s}) ζ(s) + 1/2 L(s, (·/5))  has no zero in
Re s > 1 as soon as the numerical hypothesis `hA` (a sum over the inert primes of arcsin p^{-σ}) holds.
Hand proof: b.1 of experiments/F18_beyond_lattices/PREREG.md.  hA stays a hypothesis; nothing numerical is proved here.

Proof scheme.  With w_p = p^{-s}, a_p = w_p (p inert or p = 5) else 0, b_p = -w_p (p inert), -3 w_5 (p = 5), else 0:
  (1 - χ(p) w_p)^{-1} (1 - b_p) = (1 - w_p)^{-1} (1 - a_p) c_p,   c_5 = 1 + 3 w_5, c_p = 1 otherwise,
so L · B = ζ · A · (1 + 3·5^{-s}) with A = ∏(1 - a_p) = exp Σ Log(1 - a_p), B likewise (Euler products of Mathlib +
`Complex.hasProd_of_hasSum_log`), hence F = c (1 + exp Λ), c = 1/2 ζ (1 + 3·5^{-s}), and `ne_zero_of_euler_ratio` applies.
-/
import Mathlib
import ArgBound.OnePrime
import ArgBound.Criterion
import ArgCriterion

namespace ArgBound
open Complex

instance fact_prime_five' : Fact (Nat.Prime 5) := ⟨by norm_num⟩

/-- Legendre symbol mod 5 as a Dirichlet character. -/
noncomputable def χ5 : DirichletCharacter ℂ 5 :=
  (quadraticChar (ZMod 5)).ringHomComp (Int.castRingHom ℂ)

lemma χ5_eq (x : ZMod 5) : χ5 x = ((quadraticChar (ZMod 5) x : ℤ) : ℂ) := by
  unfold χ5; simp [MulChar.ringHomComp_apply]

lemma qv0 : quadraticChar (ZMod 5) ((0 : ℕ) : ZMod 5) = 0 := by decide
lemma qv1 : quadraticChar (ZMod 5) ((1 : ℕ) : ZMod 5) = 1 := by decide
lemma qv2 : quadraticChar (ZMod 5) ((2 : ℕ) : ZMod 5) = -1 := by decide
lemma qv3 : quadraticChar (ZMod 5) ((3 : ℕ) : ZMod 5) = -1 := by decide
lemma qv4 : quadraticChar (ZMod 5) ((4 : ℕ) : ZMod 5) = 1 := by decide

lemma natCast_zmod5 (p : ℕ) : (p : ZMod 5) = ((p % 5 : ℕ) : ZMod 5) := (ZMod.natCast_mod p 5).symm

lemma χ5_split (p : ℕ) (h : p % 5 = 1 ∨ p % 5 = 4) : χ5 (p : ZMod 5) = 1 := by
  rw [χ5_eq, natCast_zmod5]
  rcases h with h | h <;> rw [h]
  · rw [qv1]; simp
  · rw [qv4]; simp

lemma χ5_inert (p : ℕ) (h : p % 5 = 2 ∨ p % 5 = 3) : χ5 (p : ZMod 5) = -1 := by
  rw [χ5_eq, natCast_zmod5]
  rcases h with h | h <;> rw [h]
  · rw [qv2]; simp
  · rw [qv3]; simp

lemma χ5_zero (p : ℕ) (h : p % 5 = 0) : χ5 (p : ZMod 5) = 0 := by
  rw [χ5_eq, natCast_zmod5, h, qv0]; simp

lemma prime_mod5 (p : ℕ) (hp : p.Prime) :
    p = 5 ∨ p % 5 = 1 ∨ p % 5 = 4 ∨ p % 5 = 2 ∨ p % 5 = 3 := by
  have h5 : p % 5 < 5 := Nat.mod_lt _ (by norm_num)
  by_cases h0 : p % 5 = 0
  · left
    have : 5 ∣ p := Nat.dvd_of_mod_eq_zero h0
    exact ((Nat.prime_dvd_prime_iff_eq (by norm_num) hp).mp this).symm
  · right; omega

/-! ### Local data -/

lemma one_sub_ne_zero {u : ℂ} (h : ‖u‖ < 1) : 1 - u ≠ 0 := by
  intro h0
  have : u = 1 := by linear_combination -h0
  rw [this] at h; simp at h

lemma one_add_ne_zero {u : ℂ} (h : ‖u‖ < 1) : 1 + u ≠ 0 := by
  have := one_sub_ne_zero (u := -u) (by simpa using h)
  simpa using this

/-- `P p`: p is an inert prime. -/
def Pin (p : ℕ) : Prop := p % 5 = 2 ∨ p % 5 = 3

instance (p : ℕ) : Decidable (Pin p) := by unfold Pin; infer_instance

noncomputable def wv (s : ℂ) (p : Nat.Primes) : ℂ := (p : ℂ) ^ (-s)

noncomputable def av (s : ℂ) (p : Nat.Primes) : ℂ :=
  if Pin p then wv s p else if (p : ℕ) = 5 then wv s p else 0

noncomputable def bv (s : ℂ) (p : Nat.Primes) : ℂ :=
  if Pin p then -wv s p else if (p : ℕ) = 5 then -(3 * wv s p) else 0

noncomputable def cv (s : ℂ) (p : Nat.Primes) : ℂ :=
  if (p : ℕ) = 5 then 1 + 3 * wv s p else 1

noncomputable def rv (s : ℂ) (p : Nat.Primes) : ℝ := (p : ℝ) ^ (-s.re)

lemma norm_wv (s : ℂ) (p : Nat.Primes) : ‖wv s p‖ = rv s p := by
  unfold wv rv
  rw [Complex.norm_natCast_cpow_of_pos p.2.pos]; simp

lemma rv_lt_one {s : ℂ} (hs : 1 < s.re) (p : Nat.Primes) : rv s p < 1 := by
  unfold rv
  apply Real.rpow_lt_one_of_one_lt_of_neg
  · exact_mod_cast p.2.one_lt
  · linarith

lemma rv_nonneg (s : ℂ) (p : Nat.Primes) : 0 ≤ rv s p := by
  unfold rv; exact Real.rpow_nonneg (by positivity) _

lemma rv5 {s : ℂ} (hs : 1 < s.re) : 3 * (5 : ℝ) ^ (-s.re) < 1 := by
  have h : (5 : ℝ) ^ (-s.re) < (5 : ℝ) ^ (-1 : ℝ) :=
    Real.rpow_lt_rpow_of_exponent_lt (by norm_num) (by linarith)
  rw [Real.rpow_neg_one] at h
  linarith

lemma rv_five (s : ℂ) (p : Nat.Primes) (hp : (p : ℕ) = 5) : rv s p = (5 : ℝ) ^ (-s.re) := by
  unfold rv; rw [hp]; norm_num

lemma pin_ne_five {p : ℕ} (h : Pin p) : p ≠ 5 := by
  rintro rfl; unfold Pin at h; omega

lemma norm_av_le {s : ℂ} (p : Nat.Primes) : ‖av s p‖ ≤ rv s p := by
  unfold av
  split_ifs <;> simp [norm_wv, rv_nonneg]

lemma norm_bv_le {s : ℂ} (p : Nat.Primes) : ‖bv s p‖ ≤ 3 * rv s p := by
  unfold bv
  have := rv_nonneg s p
  split_ifs <;> simp [norm_wv, abs_of_nonneg, this] <;> linarith

lemma norm_av_lt {s : ℂ} (hs : 1 < s.re) (p : Nat.Primes) : ‖av s p‖ < 1 :=
  lt_of_le_of_lt (norm_av_le p) (rv_lt_one hs p)

lemma norm_bv_lt {s : ℂ} (hs : 1 < s.re) (p : Nat.Primes) : ‖bv s p‖ < 1 := by
  unfold bv
  split_ifs with h1 h2
  · simpa [norm_wv] using rv_lt_one hs p
  · rw [norm_neg, norm_mul, norm_wv, rv_five s p h2]
    simpa using rv5 hs
  · simp

lemma norm_wv_lt {s : ℂ} (hs : 1 < s.re) (p : Nat.Primes) : ‖wv s p‖ < 1 := by
  rw [norm_wv]; exact rv_lt_one hs p

/-- per-prime identity -/
lemma local_identity {s : ℂ} (hs : 1 < s.re) (p : Nat.Primes) :
    (1 - χ5 (p : ℕ) * wv s p)⁻¹ * (1 - bv s p) = (1 - wv s p)⁻¹ * (1 - av s p) * cv s p := by
  have hw : 1 - wv s p ≠ 0 := one_sub_ne_zero (norm_wv_lt hs p)
  have hw' : 1 + wv s p ≠ 0 := one_add_ne_zero (norm_wv_lt hs p)
  have e1 : 1 - (-1 : ℂ) * wv s p = 1 + wv s p := by ring
  have e2 : 1 - -wv s p = 1 + wv s p := by ring
  rcases prime_mod5 p p.2 with h5 | h1 | h4 | h2 | h3
  · have hp : (p : ℕ) = 5 := h5
    have hn : ¬ Pin p := by unfold Pin; rw [hp]; omega
    rw [χ5_zero _ (by rw [hp])]
    simp only [bv, av, cv, if_neg hn, if_pos hp]
    field_simp; ring
  · have hn : ¬ Pin p := by unfold Pin; omega
    have hp : (p : ℕ) ≠ 5 := by omega
    rw [χ5_split _ (Or.inl h1)]
    simp only [bv, av, cv, if_neg hn, if_neg hp]
    simp
  · have hn : ¬ Pin p := by unfold Pin; omega
    have hp : (p : ℕ) ≠ 5 := by omega
    rw [χ5_split _ (Or.inr h4)]
    simp only [bv, av, cv, if_neg hn, if_neg hp]
    simp
  · have hn : Pin p := Or.inl h2
    have hp : (p : ℕ) ≠ 5 := by omega
    rw [χ5_inert _ hn]
    simp only [bv, av, cv, if_pos hn, if_neg hp]
    rw [e1, e2, inv_mul_cancel₀ hw', inv_mul_cancel₀ hw]; simp
  · have hn : Pin p := Or.inr h3
    have hp : (p : ℕ) ≠ 5 := by omega
    rw [χ5_inert _ hn]
    simp only [bv, av, cv, if_pos hn, if_neg hp]
    rw [e1, e2, inv_mul_cancel₀ hw', inv_mul_cancel₀ hw]; simp


/-! ### Summability and Euler products -/

lemma summable_rv {s : ℂ} (hs : 1 < s.re) : Summable (rv s) :=
  Nat.Primes.summable_rpow.mpr (by linarith)

lemma summable_av {s : ℂ} (hs : 1 < s.re) : Summable (av s) :=
  Summable.of_norm_bounded (summable_rv hs) norm_av_le

lemma summable_bv {s : ℂ} (hs : 1 < s.re) : Summable (bv s) :=
  Summable.of_norm_bounded ((summable_rv hs).mul_left 3) norm_bv_le

lemma summable_log_av {s : ℂ} (hs : 1 < s.re) :
    Summable fun p => Complex.log (1 - av s p) := by
  have := Complex.summable_log_one_add_of_summable (summable_av hs).neg
  simpa [sub_eq_add_neg] using this

lemma summable_log_bv {s : ℂ} (hs : 1 < s.re) :
    Summable fun p => Complex.log (1 - bv s p) := by
  have := Complex.summable_log_one_add_of_summable (summable_bv hs).neg
  simpa [sub_eq_add_neg] using this

lemma arcsin_le_mul {x : ℝ} (h0 : 0 ≤ x) (h1 : x ≤ 1) : Real.arcsin x ≤ Real.pi / 2 * x := by
  have hy0 : 0 ≤ Real.arcsin x := Real.arcsin_nonneg.mpr h0
  have hy1 := Real.arcsin_le_pi_div_two x
  have h := Real.mul_le_sin hy0 hy1
  rw [Real.sin_arcsin (by linarith) h1] at h
  have hpi := Real.pi_pos
  calc Real.arcsin x = Real.pi / 2 * (2 / Real.pi * Real.arcsin x) := by field_simp
    _ ≤ Real.pi / 2 * x := by gcongr

/-- the two arcsin pieces -/
noncomputable def f1 (s : ℂ) (p : Nat.Primes) : ℝ := if Pin p then Real.arcsin (rv s p) else 0

noncomputable def f2 (s : ℂ) (p : Nat.Primes) : ℝ :=
  if (p : ℕ) = 5 then Real.arcsin ((5 : ℝ) ^ (-s.re)) + Real.arcsin (3 * (5 : ℝ) ^ (-s.re)) else 0

lemma arcsin_split {s : ℂ} (p : Nat.Primes) :
    Real.arcsin ‖av s p‖ + Real.arcsin ‖bv s p‖ = 2 * f1 s p + f2 s p := by
  unfold av bv f1 f2
  by_cases hn : Pin p
  · have hp : (p : ℕ) ≠ 5 := pin_ne_five hn
    simp only [if_pos hn, if_neg hp, norm_neg, norm_wv]; ring
  · by_cases hp : (p : ℕ) = 5
    · simp only [if_neg hn, if_pos hp, norm_neg, norm_mul, norm_wv, rv_five s p hp]
      simp [abs_of_nonneg, Real.rpow_nonneg]
    · simp [hn, hp]

lemma summable_f1 {s : ℂ} (hs : 1 < s.re) : Summable (f1 s) := by
  refine Summable.of_nonneg_of_le (fun p => ?_) (fun p => ?_) ((summable_rv hs).mul_left (Real.pi / 2))
  · unfold f1; split_ifs
    · exact Real.arcsin_nonneg.mpr (rv_nonneg s p)
    · exact le_rfl
  · unfold f1; split_ifs
    · exact arcsin_le_mul (rv_nonneg s p) (rv_lt_one hs p).le
    · exact mul_nonneg (by positivity) (rv_nonneg s p)

/-- the prime 5 -/
def p5 : Nat.Primes := ⟨5, by norm_num⟩

lemma p5_val : (p5 : ℕ) = 5 := rfl

lemma summable_f2 (s : ℂ) : Summable (f2 s) := by
  have : f2 s = fun p => if p = p5 then
      Real.arcsin ((5 : ℝ) ^ (-s.re)) + Real.arcsin (3 * (5 : ℝ) ^ (-s.re)) else 0 := by
    funext p; unfold f2
    by_cases hp : (p : ℕ) = 5
    · have hp' : p = p5 := Subtype.ext hp
      rw [if_pos hp, if_pos hp']
    · have hp' : p ≠ p5 := fun h => hp (by rw [h, p5_val])
      rw [if_neg hp, if_neg hp']
  rw [this]
  exact (hasSum_ite_eq _ _).summable

lemma tsum_f2 (s : ℂ) : ∑' p, f2 s p =
    Real.arcsin ((5 : ℝ) ^ (-s.re)) + Real.arcsin (3 * (5 : ℝ) ^ (-s.re)) := by
  have : f2 s = fun p => if p = p5 then
      Real.arcsin ((5 : ℝ) ^ (-s.re)) + Real.arcsin (3 * (5 : ℝ) ^ (-s.re)) else 0 := by
    funext p; unfold f2
    by_cases hp : (p : ℕ) = 5
    · have hp' : p = p5 := Subtype.ext hp
      rw [if_pos hp, if_pos hp']
    · have hp' : p ≠ p5 := fun h => hp (by rw [h, p5_val])
      rw [if_neg hp, if_neg hp']
  rw [this]
  exact tsum_ite_eq _ _

lemma tsum_f1 (s : ℂ) :
    ∑' p, f1 s p = ∑' p : {p : ℕ // p.Prime ∧ (p % 5 = 2 ∨ p % 5 = 3)}, Real.arcsin ((p : ℝ) ^ (-s.re)) := by
  let S : Set Nat.Primes := {p | Pin p}
  let e : {p : ℕ // p.Prime ∧ (p % 5 = 2 ∨ p % 5 = 3)} ≃ S :=
    { toFun := fun p => ⟨⟨p.1, p.2.1⟩, p.2.2⟩
      invFun := fun q => ⟨q.1.1, q.1.2, q.2⟩
      left_inv := fun p => rfl
      right_inv := fun q => rfl }
  have h1 : ∑' p, f1 s p = ∑' q : S, Real.arcsin (rv s q) := by
    rw [tsum_subtype S (fun p => Real.arcsin (rv s p))]
    congr 1; funext p
    unfold f1; simp only [Set.indicator, S, Set.mem_setOf_eq]
  rw [h1, ← Equiv.tsum_eq e]
  rfl

/-- the ratio of Euler products -/
lemma euler_identity {s : ℂ} (hs : 1 < s.re) :
    ∃ A B : ℂ, HasProd (fun p => 1 - av s p) A ∧ HasProd (fun p => 1 - bv s p) B ∧
      (A = Complex.exp (∑' p, Complex.log (1 - av s p))) ∧
      (B = Complex.exp (∑' p, Complex.log (1 - bv s p))) ∧
      LSeries (fun n => (χ5 n : ℂ)) s * B = riemannZeta s * A * (1 + 3 * (5 : ℂ) ^ (-s)) := by
  refine ⟨_, _, Complex.hasProd_of_hasSum_log (fun p => one_sub_ne_zero (norm_av_lt hs p))
      (summable_log_av hs).hasSum, Complex.hasProd_of_hasSum_log
      (fun p => one_sub_ne_zero (norm_bv_lt hs p)) (summable_log_bv hs).hasSum, rfl, rfl, ?_⟩
  set A := Complex.exp (∑' p, Complex.log (1 - av s p))
  set B := Complex.exp (∑' p, Complex.log (1 - bv s p))
  have hA : HasProd (fun p => 1 - av s p) A :=
    Complex.hasProd_of_hasSum_log (fun p => one_sub_ne_zero (norm_av_lt hs p))
      (summable_log_av hs).hasSum
  have hB : HasProd (fun p => 1 - bv s p) B :=
    Complex.hasProd_of_hasSum_log (fun p => one_sub_ne_zero (norm_bv_lt hs p))
      (summable_log_bv hs).hasSum
  have hL : HasProd (fun p : Nat.Primes => (1 - χ5 (p : ℕ) * (p : ℂ) ^ (-s))⁻¹)
      (LSeries (fun n => (χ5 n : ℂ)) s) :=
    DirichletCharacter.LSeries_eulerProduct_hasProd χ5 hs
  have hZ := riemannZeta_eulerProduct_hasProd hs
  have hc : HasProd (cv s) (1 + 3 * (5 : ℂ) ^ (-s)) := by
    have h := hasProd_ite_eq p5 (1 + 3 * (5 : ℂ) ^ (-s))
    have e : cv s = fun p => if p = p5 then 1 + 3 * (5 : ℂ) ^ (-s)
        else 1 := by
      funext p
      unfold cv wv
      by_cases hp : (p : ℕ) = 5
      · have hp' : p = p5 := Subtype.ext hp
        subst hp'; simp [p5_val]
      · have hp' : p ≠ p5 := fun h => hp (by rw [h, p5_val])
        rw [if_neg hp, if_neg hp']
    rw [e]; exact h
  have hZ' : HasProd (fun p : Nat.Primes => (1 - (p : ℂ) ^ (-s))⁻¹) (riemannZeta s) := hZ
  have h1 := hL.mul hB
  have h2 := (hZ.mul hA).mul hc
  have h3 : (fun p : Nat.Primes => (1 - χ5 (p : ℕ) * (p : ℂ) ^ (-s))⁻¹ * (1 - bv s p)) =
      fun p : Nat.Primes => (1 - (p : ℂ) ^ (-s))⁻¹ * (1 - av s p) * cv s p := by
    funext p; exact local_identity hs p
  rw [h3] at h1
  exact h1.unique h2

-- Main theorem: the real q = 5 function has no zero in Re s > 1 under the numerical hypothesis `hA`.
open Complex in
theorem q5_ne_zero (s : ℂ) (hs : 1 < s.re)
    (hA : 2 * ∑' p : {p : ℕ // p.Prime ∧ (p % 5 = 2 ∨ p % 5 = 3)}, Real.arcsin ((p : ℝ) ^ (-s.re))
          + Real.arcsin ((5 : ℝ) ^ (-s.re)) + Real.arcsin (3 * (5 : ℝ) ^ (-s.re)) < Real.pi) :
    (1 / 2 : ℂ) * (1 + 3 * (5 : ℂ) ^ (-s)) * riemannZeta s
      + (1 / 2 : ℂ) * LSeries (fun n => (χ5 n : ℂ)) s ≠ 0 := by
  obtain ⟨A, B, hAp, hBp, hAdef, hBdef, hkey⟩ := euler_identity hs
  -- c ≠ 0
  have h5 : ‖(3 : ℂ) * (5 : ℂ) ^ (-s)‖ < 1 := by
    have := Complex.norm_natCast_cpow_of_pos (n := 5) (by norm_num) (-s)
    simp only [Nat.cast_ofNat, Complex.neg_re] at this
    rw [norm_mul, this]
    simpa using rv5 hs
  have h1 : (1 : ℂ) + 3 * (5 : ℂ) ^ (-s) ≠ 0 := one_add_ne_zero h5
  have hζ : riemannZeta s ≠ 0 := riemannZeta_ne_zero_of_one_lt_re hs
  have hc : (1 / 2 : ℂ) * (1 + 3 * (5 : ℂ) ^ (-s)) * riemannZeta s ≠ 0 := by
    apply mul_ne_zero (mul_ne_zero (by norm_num) h1) hζ
  -- summability / bound
  have hSum : Summable fun p => Real.arcsin ‖av s p‖ + Real.arcsin ‖bv s p‖ := by
    have : (fun p => Real.arcsin ‖av s p‖ + Real.arcsin ‖bv s p‖) = fun p => 2 * f1 s p + f2 s p :=
      funext arcsin_split
    rw [this]
    exact ((summable_f1 hs).mul_left 2).add (summable_f2 s)
  have hlt : ∑' p, (Real.arcsin ‖av s p‖ + Real.arcsin ‖bv s p‖) < Real.pi := by
    rw [tsum_congr arcsin_split, Summable.tsum_add ((summable_f1 hs).mul_left 2) (summable_f2 s),
      tsum_mul_left, tsum_f1, tsum_f2]
    linarith
  have hmain := ne_zero_of_euler_ratio (c := (1 / 2 : ℂ) * (1 + 3 * (5 : ℂ) ^ (-s)) * riemannZeta s)
    hc (av s) (bv s) (norm_av_lt hs) (norm_bv_lt hs)
    ((summable_log_av hs).sub (summable_log_bv hs)) hSum hlt
  have hB0 : B ≠ 0 := by rw [hBdef]; exact Complex.exp_ne_zero _
  have hexp : Complex.exp (∑' p, (Complex.log (1 - av s p) - Complex.log (1 - bv s p))) = A / B := by
    rw [Summable.tsum_sub (summable_log_av hs) (summable_log_bv hs), Complex.exp_sub, hAdef, hBdef]
  rw [hexp] at hmain
  intro hzero
  apply hmain
  have hL : LSeries (fun n => (χ5 n : ℂ)) s = riemannZeta s * A * (1 + 3 * (5 : ℂ) ^ (-s)) / B := by
    field_simp; linear_combination hkey
  rw [hL] at hzero
  rw [← hzero]
  field_simp

end ArgBound

#print axioms ArgBound.q5_ne_zero
#print axioms ArgBound.local_identity
#print axioms ArgBound.euler_identity
#print axioms ArgBound.χ5_split
#print axioms ArgBound.χ5_inert
#print axioms ArgBound.χ5_zero
