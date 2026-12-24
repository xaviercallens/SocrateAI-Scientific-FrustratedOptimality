import Mathlib.Algebra.Group.Hom.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Tauto

/-! The exact integral half-sum contradiction in CP408. The model
and the dimension/saturation assertions are established separately. -/

namespace CP408DisjointSwap

theorem halfSum_obstruction {P : Type*} [AddCommGroup P]
    (word₁ word₂ : P →+ ℤ) (a q : P →+ P) (x z h : P)
    (diag : ∀ y, q y = y → (word₁ y : ZMod 2) = word₂ y)
    (invariant : q h = h)
    (w₁a : word₁ (a z) = word₁ z) (w₂a : word₂ (a z) = word₂ z)
    (w₁q : word₁ (q x) = word₁ x) (w₂q : word₂ (q x) = word₂ x)
    (hx : (word₁ x : ZMod 2) ≠ word₂ x)
    (half : a z - z - (q x + x) = h + h) : False := by
  have H₁ := congrArg word₁ half
  have H₂ := congrArg word₂ half
  simp only [map_sub, map_add, w₁a, w₁q, w₂a, w₂q] at H₁ H₂
  have h₁ : word₁ x = -word₁ h := by omega
  have h₂ : word₂ x = -word₂ h := by omega
  apply hx
  simpa only [h₁, h₂, Int.cast_neg] using congrArg Neg.neg (diag h invariant)


end CP408DisjointSwap

/-! Arithmetic lemmas for the normalized CP409 covering argument.
Lattice existence and its successive-minimum bounds are not formalized. -/
namespace CP409Covering

theorem cube_half_cancel (s : ℝ) (hs : 0 < s) (h : s^3 = 2) :
    s - 1/s^2 = s/2 ∧ 2*s*(s-1/s^2)^2 = 1 := by
  have hsq : s^2 ≠ 0 := by positivity
  have hi : 1/s^2 = s/2 := (div_eq_iff hsq).2 (by nlinarith)
  rw [hi]
  constructor
  · ring
  · calc
      2*s*(s-s/2)^2 = s^3/2 := by ring
      _ = 1 := by rw [h]; norm_num

theorem strict_cancel_product (s x y z : ℝ) (hs : 0 < s) (h : s^3 = 2)
    (hy : 0 ≤ y) (hz : 0 ≤ z)
    (hx' : x < s-1/s^2) (hy' : y < s-1/s^2) (hz' : z < 2*s) :
    x*y*z < 1 := by
  have haux := cube_half_cancel s hs h
  have hd : 0 < s-1/s^2 := by rw [haux.1]; positivity
  calc
    x*y*z ≤ (s-1/s^2)*(s-1/s^2)*z :=
      mul_le_mul_of_nonneg_right (mul_le_mul hx'.le hy'.le hy hd.le) hz
    _ < (s-1/s^2)*(s-1/s^2)*(2*s) :=
      mul_lt_mul_of_pos_left hz' (mul_pos hd hd)
    _ = 2*s*(s-1/s^2)^2 := by ring
    _ = 1 := haux.2

theorem cube_root_lower_rational (s b : ℝ) (hs : 0 < s) (h : s^3 = 2) (hb : s ≤ b) :
    (1259/1000 : ℝ) ≤ b := by
  have hr : (1259/1000 : ℝ)^3 < 2 := by norm_num
  have hr' : (1259/1000 : ℝ) < s := by
    by_contra! hle
    have hc : s^3 ≤ (1259/1000 : ℝ)^3 := pow_le_pow_left₀ hs.le hle _
    linarith
  exact hr'.le.trans hb

theorem sum_cubed_lt_480 (a b d : ℝ)
    (ha : 1 ≤ a) (hab : a ≤ b) (hbd : b ≤ d)
    (hprod : a*b*d ≤ 7) (hb : (1259/1000 : ℝ) ≤ b) :
    (a+b+d)^3 < 480 := by
  let r : ℝ := 1259/1000
  have hr0 : 0 < r := by norm_num [r]
  have hb0 : 0 < b := lt_of_lt_of_le zero_lt_one (ha.trans hab)
  have hd1 : 1 ≤ d := ha.trans (hab.trans hbd)
  have hsum : a+d ≤ 1+a*d := by
    have hmul := mul_nonneg (sub_nonneg.mpr ha) (sub_nonneg.mpr hd1)
    nlinarith
  have had : a*d ≤ 7/b := (le_div_iff₀ hb0).2 (by nlinarith only [hprod])
  have hbd0 : b*d ≤ 7 := calc
    b*d ≤ a*(b*d) := by
      have hh := mul_le_mul_of_nonneg_right ha (show 0 ≤ b*d by positivity)
      simpa using hh
    _ ≤ 7 := by nlinarith only [hprod]
  have hbb : b*b ≤ 7 := (mul_le_mul_of_nonneg_left hbd hb0.le).trans hbd0
  have hrb : r*b ≤ 7 := (mul_le_mul_of_nonneg_right hb hb0.le).trans hbb
  have hmono : b + 7/b ≤ r + 7/r := by
    have hp : (b-r)*(r*b-7) ≤ 0 :=
      mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr hb) (sub_nonpos.mpr hrb)
    apply (le_of_mul_le_mul_right ?_ (mul_pos hr0 hb0))
    have hrinv : 7/r*r = 7 := (div_mul_cancel₀ _ hr0.ne')
    have hbinv : 7/b*b = 7 := (div_mul_cancel₀ _ hb0.ne')
    calc
      (b+7/b)*(r*b) = b*(r*b)+7*r := by
        calc
          _ = b*(r*b)+(7/b*b)*r := by ring
          _ = _ := by rw [hbinv]
      _ ≤ r*(r*b)+7*b := by nlinarith only [hp]
      _ = (r+7/r)*(r*b) := by
        calc
          _ = r*(r*b)+(7/r*r)*b := by rw [hrinv]
          _ = _ := by ring
  have hall : a+b+d ≤ 1+r+7/r := by linarith [hsum, had, hmono]
  calc
    (a+b+d)^3 ≤ (1+r+7/r)^3 :=
      pow_le_pow_left₀ (by linarith [ha, hb0, hd1]) hall _
    _ < 480 := by norm_num [r]

theorem coordinate_large (s x y z : ℝ) (hs : 0 < s) (h : s^3 = 2)
    (hy : |y| < s) (hz : |z| < s) (hn : 1 ≤ |x| * |y| * |z|) :
    s/2 < |x| := by
  by_contra! hsmall
  have hyz : |y| * |z| < s*s := calc
    |y| * |z| ≤ s*|z| := mul_le_mul_of_nonneg_right hy.le (abs_nonneg z)
    _ < s*s := mul_lt_mul_of_pos_left hz hs
  have hh : |x| * |y| * |z| < 1 := calc
    |x| * |y| * |z| = |x| * (|y| * |z|) := by ring
    _ ≤ (s/2)*(|y| * |z|) := mul_le_mul_of_nonneg_right hsmall (by positivity)
    _ < (s/2)*(s*s) := mul_lt_mul_of_pos_left hyz (by positivity)
    _ = 1 := by nlinarith
  exact (not_lt_of_ge hn) hh

theorem same_sign_gap (s x y : ℝ) (_hs : 0 < s)
    (hx : s/2 < |x|) (hx' : |x| < s) (hy : s/2 < |y|) (hy' : |y| < s)
    (hxy : 0 ≤ x*y) : |x-y| < s/2 := by
  apply abs_lt.mpr
  by_cases hn : 0 ≤ x
  · rw [abs_of_nonneg hn] at hx hx'
    have hyn : 0 ≤ y := nonneg_of_mul_nonneg_right hxy (by linarith)
    rw [abs_of_nonneg hyn] at hy hy'
    constructor <;> linarith
  · have hn' : x < 0 := lt_of_not_ge hn
    have hyn : y ≤ 0 := nonpos_of_mul_nonneg_right hxy hn'
    rw [abs_of_nonpos hn'.le] at hx hx'
    rw [abs_of_nonpos hyn] at hy hy'
    constructor <;> linarith

theorem all_signs_cancel (s : ℝ) (u v : Fin 3 → ℝ) (hs : 0 < s) (h : s^3 = 2)
    (us : ∀ i, |u i| < s) (vs : ∀ i, |v i| < s)
    (un : 1 ≤ |u 0| * |u 1| * |u 2|) (vn : 1 ≤ |v 0| * |v 1| * |v 2|) :
    ∃ e : ℝ, (e = 1 ∨ e = -1) ∧ |u 0-e*v 0| * |u 1-e*v 1| * |u 2-e*v 2| < 1 := by
  have big (w : Fin 3 → ℝ) (ws : ∀ i, |w i| < s)
      (wn : 1 ≤ |w 0| * |w 1| * |w 2|) : ∀ i, s/2 < |w i| := by
    intro i
    have hi : i = 0 ∨ i = 1 ∨ i = 2 := by omega
    rcases hi with rfl | rfl | rfl
    · exact coordinate_large s _ _ _ hs h (ws 1) (ws 2) wn
    · exact coordinate_large s _ _ _ hs h (ws 0) (ws 2) (by nlinarith only [wn])
    · exact coordinate_large s _ _ _ hs h (ws 0) (ws 1) (by nlinarith only [wn])
  have hg (e : ℝ) (he : e = 1 ∨ e = -1) (i : Fin 3) : |u i - e*v i| < 2*s := by
    have he' : |e*v i| = |v i| := by
      rcases he with rfl | rfl <;> simp
    have ht := abs_sub_le (u i) 0 (e*v i)
    simp only [sub_zero, zero_sub, abs_neg, he'] at ht
    linarith [us i, vs i]
  have hc (e : ℝ) (he : e = 1 ∨ e = -1) (i : Fin 3)
      (hh : 0 ≤ u i*(e*v i)) : |u i-e*v i| < s-1/s^2 := by
    rw [(cube_half_cancel s hs h).1]
    have he' : |e*v i| = |v i| := by
      rcases he with rfl | rfl <;> simp
    exact same_sign_gap s _ _ hs (big u us un i) (us i)
      (by rw [he']; exact big v vs vn i) (by rw [he']; exact vs i) hh
  have hpair (e : ℝ) (he : e = 1 ∨ e = -1)
      (j k l : Fin 3) (hj : 0 ≤ u j*(e*v j)) (hk : 0 ≤ u k*(e*v k)) :
       |u j-e*v j| * |u k-e*v k| * |u l-e*v l| < 1 :=
    strict_cancel_product s _ _ _ hs h (abs_nonneg _) (abs_nonneg _)
      (hc e he j hj) (hc e he k hk) (hg e he l)
  have hchoose (a b c : Prop) [Decidable a] [Decidable b] [Decidable c] :
      (a ∧ b) ∨ (a ∧ c) ∨ (b ∧ c) ∨ (¬a ∧ ¬b) ∨ (¬a ∧ ¬c) ∨ (¬b ∧ ¬c) := by
    tauto
  have hp (i : Fin 3) (hi : 0 ≤ u i*v i) : 0 ≤ u i*((1:ℝ)*v i) := by simpa
  have hn (i : Fin 3) (hi : ¬0 ≤ u i*v i) : 0 ≤ u i*((-1:ℝ)*v i) := by
    simpa using neg_nonneg.mpr (le_of_not_ge hi)
  rcases hchoose (0 ≤ u 0*v 0) (0 ≤ u 1*v 1) (0 ≤ u 2*v 2) with H|H|H|H|H|H
  · exact ⟨1, Or.inl rfl, hpair 1 (Or.inl rfl) 0 1 2 (hp 0 H.1) (hp 1 H.2)⟩
  · exact ⟨1, Or.inl rfl, by nlinarith only [hpair 1 (Or.inl rfl) 0 2 1 (hp 0 H.1) (hp 2 H.2)]⟩
  · exact ⟨1, Or.inl rfl, by nlinarith only [hpair 1 (Or.inl rfl) 1 2 0 (hp 1 H.1) (hp 2 H.2)]⟩
  · exact ⟨-1, Or.inr rfl, hpair (-1) (Or.inr rfl) 0 1 2 (hn 0 H.1) (hn 1 H.2)⟩
  · exact ⟨-1, Or.inr rfl, by nlinarith only [hpair (-1) (Or.inr rfl) 0 2 1 (hn 0 H.1) (hn 2 H.2)]⟩
  · exact ⟨-1, Or.inr rfl, by nlinarith only [hpair (-1) (Or.inr rfl) 1 2 0 (hn 1 H.1) (hn 2 H.2)]⟩

end CP409Covering

namespace CP409

theorem logarithmic_width (t : ℕ) {p c W : ℝ}
    (hc : 0 < c) (hW : 0 < W) (hp : 0 < p) (hwidth : c^t ≤ W^t*p) :
    (t:ℝ)*Real.log c ≤ (t:ℝ)*Real.log W + Real.log p := by
  have hh := Real.log_le_log (show 0 < c^t by positivity) hwidth
  rw [Real.log_mul (by positivity : W^t ≠ 0) (ne_of_gt hp)] at hh
  simpa only [Real.log_pow] using hh

theorem two_prime_log_budget (t : ℕ) (ht : 0 < t)
    {p q K v h R : ℝ} (hq : 0<q) (hK : 0<K)
    (hboost : (80*K^2)^t < q^2)
    (hvl : (t:ℝ)*Real.log v <
      (t:ℝ)*(Real.log (2*K*q)+Real.log p)+Real.log p)
    (hh : 3*h ≤ 2*Real.log v+Real.log 20)
    (hcap : 2*(Real.log p+Real.log q) ≤ 3*R) :
    ((t:ℝ)/((t:ℝ)+1))*h < R := by
  have htR : 0 < (t:ℝ) := by exact_mod_cast ht
  have hB := Real.log_lt_log (show 0 < (80*K^2)^t by positivity) hboost
  simp only [Real.log_pow, Nat.cast_ofNat] at hB
  have h80 : Real.log 80 = 2*Real.log 2 + Real.log 20 := by
    have hr : (80:ℝ) = 2^2*20 := by norm_num
    rw [hr, Real.log_mul (by norm_num) (by norm_num), Real.log_pow]
    norm_num
  have hL : 2*Real.log (2*K*q)+Real.log 20 =
      Real.log (80*K^2)+2*Real.log q := by
    rw [Real.log_mul (by positivity : 2*K≠0) (ne_of_gt hq),
        Real.log_mul (by norm_num : (2:ℝ)≠0) (ne_of_gt hK),
        Real.log_mul (by norm_num : (80:ℝ)≠0) (by positivity : K^2≠0), Real.log_pow,
        h80]
    norm_num
    ring
  have hhT := mul_le_mul_of_nonneg_left hh htR.le
  have hcT := mul_le_mul_of_nonneg_left hcap (show 0 ≤ (t:ℝ)+1 by positivity)
  have htH : 3*(t:ℝ)*h < 3*((t:ℝ)+1)*R := calc
    3*(t:ℝ)*h ≤ (t:ℝ)*(2*Real.log v+Real.log 20) := by nlinarith
    _ < 2*((t:ℝ)+1)*Real.log p+(t:ℝ)*(2*Real.log (2*K*q)+Real.log 20) := by
      nlinarith
    _ = 2*((t:ℝ)+1)*Real.log p+(t:ℝ)*(Real.log (80*K^2)+2*Real.log q) := by rw [hL]
    _ < 2*((t:ℝ)+1)*(Real.log p+Real.log q) := by nlinarith
    _ ≤ 3*((t:ℝ)+1)*R := by nlinarith
  rw [div_mul_eq_mul_div, div_lt_iff₀ (show 0 < (t:ℝ)+1 by positivity)]
  nlinarith

/-- K = 3367 * N(J₀) / c in CP409. Geometry and source hypotheses are not proved here. -/
theorem endpoint_height_budget (t : ℕ) (ht : 0<t)
    {p q c W K v h R : ℝ}
    (hp : 0<p) (hq : 0<q) (hc : 0<c) (hW : 0<W)
    (hK : 0<K) (hv : 0<v)
    (hwidth : c^t ≤ W^t*p)
    (hboost : (80*K^2)^t < q^2)
    (hvbound : v < (2*K*q*p*c)/W)
    (hheight : Real.exp (3*h) ≤ 20*v^2)
    (hcap : 2*(Real.log p+Real.log q) ≤ 3*R) :
    ((t:ℝ)/((t:ℝ)+1))*h < R := by
  have htR : 0 < (t:ℝ) := by exact_mod_cast ht
  have hw := logarithmic_width t hc hW hp hwidth
  have hvLog := Real.log_lt_log hv hvbound
  rw [Real.log_div (by positivity : 2*K*q*p*c≠0) (ne_of_gt hW),
      Real.log_mul (by positivity : 2*K*q*p≠0) (ne_of_gt hc),
      Real.log_mul (by positivity : 2*K*q≠0) (ne_of_gt hp)] at hvLog
  have hvT := mul_lt_mul_of_pos_left hvLog htR
  have hvL : (t:ℝ)*Real.log v <
      (t:ℝ)*(Real.log (2*K*q)+Real.log p)+Real.log p := by nlinarith
  have hh := Real.log_le_log (Real.exp_pos _) hheight
  rw [Real.log_exp, Real.log_mul (by norm_num : (20:ℝ)≠0) (by positivity : v^2≠0)] at hh
  simp only [Real.log_pow,Nat.cast_ofNat] at hh
  exact two_prime_log_budget t ht hq hK hboost hvL (by linarith) hcap
end CP409

namespace VerifierAudit
open CP409Covering CP409 CP408DisjointSwap

/-- Witness for `cube_root_lower_rational` (omitted in Witnesses409.lean). -/
theorem witness_cube_root_lower_rational : (1259 / 1000 : ℝ) ≤ (2 : ℝ) ^ ((1 : ℝ) / 3) := by
  have h0 : 0 < (2 : ℝ) ^ ((1 : ℝ) / 3) := by positivity
  have h3 : ((2 : ℝ) ^ ((1 : ℝ) / 3)) ^ 3 = 2 := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
  exact cube_root_lower_rational _ _ h0 h3 le_rfl

/-- Witness for `same_sign_gap` (not directly called in Witnesses409.lean). -/
theorem witness_same_sign_gap : |(1 : ℝ) - (9 / 10 : ℝ)| < ((2 : ℝ) ^ ((1 : ℝ) / 3)) / 2 := by
  let s : ℝ := (2 : ℝ) ^ ((1 : ℝ) / 3)
  have hs : 0 < s := by positivity
  have h3 : s ^ 3 = 2 := by
    dsimp [s]; rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
  have hlow : (1259 / 1000 : ℝ) ≤ s := cube_root_lower_rational s s hs h3 le_rfl
  have hhi : s < 13 / 10 := by
    by_contra! hge
    have hc : (13 / 10 : ℝ) ^ 3 ≤ s ^ 3 := pow_le_pow_left₀ (by norm_num) hge 3
    linarith
  exact same_sign_gap s 1 (9 / 10) hs (by rw [abs_of_pos (by norm_num)]; linarith)
    (by rw [abs_of_pos (by norm_num)]; linarith)
    (by rw [abs_of_pos (by norm_num)]; linarith)
    (by rw [abs_of_pos (by norm_num)]; linarith) (by norm_num)

/-- Witness for `logarithmic_width` with nontrivial parameters c=3, W=2, t=2, p=5 (9 <= 20). -/
theorem witness_logarithmic_width : (2 : ℝ) * Real.log 3 ≤ (2 : ℝ) * Real.log 2 + Real.log 5 :=
  by simpa using logarithmic_width 2 (p := 5) (c := 3) (W := 2) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

/-- Named witness for `sum_cubed_lt_480` chained with `cube_root_lower_rational` at b = 2^(1/3). -/
theorem witness_sum_cubed_chained : (1 + (2 : ℝ) ^ ((1 : ℝ) / 3) + 5) ^ 3 < 480 := by
  let s : ℝ := (2 : ℝ) ^ ((1 : ℝ) / 3)
  have hs : 0 < s := by positivity
  have h3 : s ^ 3 = 2 := by
    dsimp [s]; rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
  have hlow : (1259 / 1000 : ℝ) ≤ s := cube_root_lower_rational s s hs h3 le_rfl
  have hhi : s ≤ 7 / 5 := by
    by_contra! hgt
    have hc : (7 / 5 : ℝ) ^ 3 ≤ s ^ 3 := pow_le_pow_left₀ (by norm_num) hgt.le 3
    linarith
  exact sum_cubed_lt_480 1 s 5 le_rfl (by linarith) (by linarith) (by linarith) hlow

/-- Realistic prime/positive-h witness for `endpoint_height_budget`:
    t=1, actual primes p=2, q=11 (80 < 121), K=1, c=1, W=1, v=15 (< 44),
    h = Real.log 4500 / 3, R = (2 / 3) * (Real.log 2 + Real.log 11) = Real.log 484 / 3.
    Proves BOTH `R < h` (since 484 < 4500) AND `(1 / (1 + 1)) * h < R` via `endpoint_height_budget`! -/
theorem witness_endpoint_budget_primes_h_gt_R :
    let h : ℝ := Real.log 4500 / 3
    let R : ℝ := (2 / 3 : ℝ) * (Real.log 2 + Real.log 11)
    R < h ∧ ((1 : ℝ) / ((1 : ℝ) + 1)) * h < R := by
  dsimp
  refine ⟨?_, ?_⟩
  · have hlog484 : (2 / 3 : ℝ) * (Real.log 2 + Real.log 11) = Real.log 484 / 3 := by
      have h484 : (484 : ℝ) = 2 ^ (2 : ℕ) * 11 ^ (2 : ℕ) := by norm_num
      rw [h484, Real.log_mul (by norm_num) (by norm_num), Real.log_pow, Real.log_pow]
      norm_num
      ring
    rw [hlog484]
    have hlt : Real.log 484 < Real.log 4500 := Real.log_lt_log (by norm_num) (by norm_num)
    linarith
  · have hexp : Real.exp (3 * (Real.log 4500 / 3)) ≤ 20 * (15 : ℝ) ^ 2 := by
      have h3 : (3 : ℝ) * (Real.log 4500 / 3) = Real.log 4500 := by ring
      rw [h3, Real.exp_log (by norm_num)]
      norm_num
    simpa using endpoint_height_budget 1 one_pos (p := 2) (q := 11) (c := 1) (W := 1) (K := 1) (v := 15)
      (h := Real.log 4500 / 3) (R := (2 / 3 : ℝ) * (Real.log 2 + Real.log 11))
      (by norm_num) (by norm_num) one_pos one_pos one_pos (by norm_num)
      (by norm_num) (by norm_num) (by norm_num) hexp (by linarith)

/-- Non-vacuity of the 8 pre-`half` hypotheses of CP-408 `halfSum_obstruction` on P = ℤ × ℤ,
    together with evenness `∃ w, a z - z - (q x + x) = w + w` (showing `invariant : q h = h` is essential). -/
theorem witness_cp408_halfSum_ambient_satisfiable :
    ∃ (word₁ word₂ : (ℤ × ℤ) →+ ℤ) (a q : (ℤ × ℤ) →+ (ℤ × ℤ)) (x z h w : ℤ × ℤ),
      (∀ y, q y = y → (word₁ y : ZMod 2) = word₂ y) ∧
      q h = h ∧
      word₁ (a z) = word₁ z ∧ word₂ (a z) = word₂ z ∧
      word₁ (q x) = word₁ x ∧ word₂ (q x) = word₂ x ∧
      (word₁ x : ZMod 2) ≠ word₂ x ∧
      a z - z - (q x + x) = w + w := by
  let word₁ : (ℤ × ℤ) →+ ℤ :=
    { toFun := fun p => p.2, map_zero' := rfl, map_add' := fun _ _ => rfl }
  let word₂ : (ℤ × ℤ) →+ ℤ :=
    { toFun := fun _ => 0, map_zero' := rfl, map_add' := fun _ _ => (zero_add 0).symm }
  let a : (ℤ × ℤ) →+ (ℤ × ℤ) :=
    { toFun := fun p => p, map_zero' := rfl, map_add' := fun _ _ => rfl }
  let q : (ℤ × ℤ) →+ (ℤ × ℤ) :=
    { toFun := fun p => (p.1 + 2 * p.2, p.2)
      map_zero' := rfl
      map_add' := fun p₁ p₂ => by ext <;> dsimp <;> omega }
  refine ⟨word₁, word₂, a, q, (0, 1), (0, 0), (1, 0), (-1, -1), ?_, ?_, rfl, rfl, rfl, rfl, ?_, ?_⟩
  · intro y hy
    have hv : y.2 = 0 := by
      have h1 : y.1 + 2 * y.2 = y.1 := congrArg Prod.fst hy
      omega
    simp [word₁, word₂, hv]
  · ext <;> simp [q]
  · decide
  · ext <;> dsimp [a, q]

/-- Named versions of the 3 anonymous `example`s in Witnesses409.lean, to inspect their axioms explicitly. -/
theorem w409_example_sum_cubed : (1 + 1259/1000 + 5 : ℝ) ^ 3 < 480 :=
  sum_cubed_lt_480 1 (1259/1000) 5 le_rfl (by norm_num) (by norm_num) (by norm_num) le_rfl

theorem w409_example_endpoint_budget : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := endpoint_height_budget 1 one_pos (p := 1) (q := 9) (c := 1) (W := 1) (K := 1) (v := 1) (h := 0)
    (R := Real.log 9) one_pos (by norm_num) one_pos one_pos one_pos one_pos (by norm_num) (by norm_num)
    (by norm_num) (by norm_num)
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

theorem w409_example_two_prime_budget : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := two_prime_log_budget 1 one_pos (p := 1) (q := 9) (K := 1) (v := 1) (h := 0) (R := Real.log 9)
    (by norm_num) one_pos (by norm_num)
    (by simp; exact Real.log_pos (by norm_num))
    (by simp; exact Real.log_nonneg (by norm_num))
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

end VerifierAudit

#print axioms VerifierAudit.w409_example_sum_cubed
#print axioms VerifierAudit.w409_example_endpoint_budget
#print axioms VerifierAudit.w409_example_two_prime_budget

#print axioms VerifierAudit.witness_cube_root_lower_rational
#print axioms VerifierAudit.witness_same_sign_gap
#print axioms VerifierAudit.witness_logarithmic_width
#print axioms VerifierAudit.witness_sum_cubed_chained
#print axioms VerifierAudit.witness_endpoint_budget_primes_h_gt_R
#print axioms VerifierAudit.witness_cp408_halfSum_ambient_satisfiable
