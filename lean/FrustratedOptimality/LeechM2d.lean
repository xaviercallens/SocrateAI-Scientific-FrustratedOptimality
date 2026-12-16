/-
  LeechM2d.lean — Leech track, milestone M2d of `lean/ROADMAP_LEECH.md` (route of `LEECH_TOOLS.md` §2, §6c).

  The Dirichlet series Σ a(n) n^{-s} (`LSeries leechCoeff`, a(n) given by the σ-formula) has no zero
  in Re s ≥ 13.412 = 3353/250.

  One real point σ₀ = 3353/250. Since a(n) ≥ 0, a(1) = 0, a(2) = 196560, for σ = Re s ≥ σ₀
    ‖Z(s)‖ ≥ 2^{-σ} (196560 − Σ_{n≠2} a(n)(2/n)^σ) ≥ 2^{-σ} (2·196560 − 2^{σ₀} Z(σ₀)),
  so it suffices that Z(σ₀) < 393120 · 2^{-σ₀}. Z(σ₀) is enclosed with the machinery of
  `LeechZero1` (Z = (65520/691)(ζ(σ₀) ζ(σ₀ − 11) − L(Δ, σ₀)), ζ by Euler–Maclaurin N = 30 order 10,
  τ series cut after n = 30 with the `norm_tau_le` tail, ball arithmetic at 100 bits), checked by
  `decide +kernel` (no `native_decide`). Error budget: `lean/LEECH_M2D_BUDGET.md`
  (margin 0.016, total error 1.5·10⁻⁶).

  The statement is about `leechCoeff`. `LeechZeros.lean` (frozen, human gate) is not touched.

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechZero1
import FrustratedOptimality.LeechM2b

open Complex Finset LSeries

namespace FrustratedOptimality.M2d

open FrustratedOptimality.Leech FrustratedOptimality.Encl FrustratedOptimality.EM
  FrustratedOptimality.Zero1

/-! ### 1. `zBall` at a real point with 1 < w ≤ 3 -/

theorem mem_zBall_real {p : ℕ} (a : ℤ) {d : ℕ} (hd : 0 < d) {w : ℂ}
    (hw : w = ((a : ℂ) + ((0 : ℤ) : ℂ) * I) / (d : ℂ))
    (hq : 0 < (a - (d : ℤ)) * (a - d) + 0 * 0)
    (hq' : 0 < (a + 11 * d - (d : ℤ)) * (a + 11 * d - d) + 0 * 0)
    (hre : 1 < w.re) (hre' : w.re ≤ 3) (him : w.im = 0)
    {g : ℕ → Ball} (hg : ∀ n, 1 ≤ n → n ≤ 30 → Mem p (g n) ((n : ℂ) ^ (-w))) :
    Mem p (zBall p a 0 d g) (LSeries leechCoeff (w + 11)) := by
  set s : ℂ := w + 11 with hs
  have hsre : s.re = w.re + 11 := by simp [hs]
  have hsim : s.im = w.im := by simp [hs]
  have hdC : (d : ℂ) ≠ 0 := by exact_mod_cast hd.ne'
  have hs' : s = (((a + 11 * d : ℤ) : ℂ) + ((0 : ℤ) : ℂ) * I) / (d : ℂ) := by
    rw [hs, hw, div_add' _ _ _ hdC]
    push_cast
    ring
  have hgs : ∀ n, 1 ≤ n → n ≤ 30 → Mem p (divNat (g n) (n ^ 11)) ((n : ℂ) ^ (-s)) := by
    intro n h1 h2
    have h := (hg n h1 h2).divNat (m := n ^ 11) (pow_pos (by omega) _)
    have hn0 : (n : ℂ) ≠ 0 := by exact_mod_cast (by omega : n ≠ 0)
    have e : (n : ℂ) ^ (-s) = (n : ℂ) ^ (-w) / ((n ^ 11 : ℕ) : ℂ) := by
      rw [hs, neg_add, ← sub_eq_add_neg, Complex.cpow_sub _ _ hn0,
        show (11 : ℂ) = ((11 : ℕ) : ℂ) by norm_num, Complex.cpow_natCast, Nat.cast_pow]
    rw [e]
    exact h
  have hA := mem_emBall (p := p) (a + 11 * d) 0 hd hq' hs' hgs
  have hB := mem_emBall (p := p) a 0 hd hq hw hg
  have hw1 : w ≠ 1 := by
    intro h
    rw [h, Complex.one_re] at hre
    exact lt_irrefl _ hre
  have hs1 : s ≠ 1 := by
    intro h
    have := congrArg Complex.re h
    rw [hsre, Complex.one_re] at this
    linarith
  have hMs : ‖s‖ ≤ (27 : ℕ) := norm_le_of_sq (by
    rw [hsre, hsim, him]
    push_cast
    nlinarith)
  have hMw : ‖w‖ ≤ (24 : ℕ) := norm_le_of_sq (by
    rw [him]
    push_cast
    nlinarith)
  have eA := norm_zeta_sub_emMain30 (w := s) (by rw [hsre]; linarith) hs1 hMs
  have eB := norm_zeta_sub_emMain30 hre.le hw1 hMw
  have hden : 0 < emDen := by unfold emDen; positivity
  have hZA := mem_widen (z := riemannZeta s) hA (num := emNum 27) hden eA
  have hZB := mem_widen (z := riemannZeta w) hB (num := emNum 24) hden eB
  have hT := mem_sumB (p := p) (g := fun n => mul p (ofInt p (tauZ n)) (divNat (g n) (n ^ 11)))
    (z := fun n => (tauZ n : ℂ) * (n : ℂ) ^ (-s)) 30
    (fun n h1 h2 => (mem_ofInt p (tauZ n)).mul (hgs n h1 h2))
  have eT := norm_tau_tail (s := s) (by rw [hsre]; linarith)
  rw [sum_term_tau] at eT
  have hZT := mem_widen (z := LSeries tau s) hT (num := 6) (den := 25 * 30 ^ 5) (by norm_num)
    (by exact_mod_cast eT)
  have hK := mem_ofFrac p 65520 0 (d := 691) (by norm_num)
  have hfin := hK.mul ((hZA.mul hZB).add (mem_neg hZT))
  have e : LSeries leechCoeff s
      = (((65520 : ℤ) : ℂ) + ((0 : ℤ) : ℂ) * I) / ((691 : ℕ) : ℂ)
        * (riemannZeta s * riemannZeta w + -LSeries tau s) := by
    rw [leech_LSeries_eq_zeta_sub_tau (s := s) (by rw [hsre]; linarith),
      show s - 11 = w by rw [hs]; ring, ← sub_eq_add_neg]
    norm_num
  unfold zBall
  simp only [force_eq]
  rw [e]
  exact hfin

/-! ### 2. The certificate at σ₀ = 3353/250 (w = 603/250) -/

/-- 2^11 · (upper bound of ‖Z(σ₀)‖) < 393120 · (lower bound of 2^{-w}), all scaled by 2^100. -/
def certOK (Z G : Ball) : Bool :=
  decide (((Z.x.natAbs + Z.y.natAbs + Z.r : ℕ) : ℤ) * 2 ^ 11 < 393120 * (G.x - (G.r : ℤ)))

def certificate : Bool :=
  powsGo 100 30 603 0 250 steps [] fun l =>
  force (zBall 100 603 0 250 fun n => l.getD (n - 1) ⟨0, 0, 0⟩) fun B =>
    certOK B (l.getD 1 ⟨0, 0, 0⟩)

theorem certificate_ok : certificate = true := by decide +kernel

/-- The point w = σ₀ − 11 = 603/250 in the form used by the ball code. -/
noncomputable def w0 : ℂ := (((603 : ℤ) : ℂ) + ((0 : ℤ) : ℂ) * I) / ((250 : ℕ) : ℂ)

theorem w0_eq : w0 = ((603 / 250 : ℝ) : ℂ) := by
  unfold w0; push_cast; ring

theorem certificate_values : ∃ B G : Ball, Mem 100 B (LSeries leechCoeff (w0 + 11)) ∧
    Mem 100 G ((2 : ℂ) ^ (-w0)) ∧ certOK B G = true := by
  have h := certificate_ok
  unfold certificate at h
  have hg0 : Good 100 w0 [] := fun i hi => by simp at hi
  have re0 : w0.re = 603 / 250 := by rw [w0_eq, Complex.ofReal_re]
  have im0 : w0.im = 0 := by rw [w0_eq, Complex.ofReal_im]
  obtain ⟨l, gl, len, k⟩ := powsGo_spec (p := 100) (Ne := 30) (by norm_num) 603 0
    (d := 250) (by norm_num) (t := w0) rfl steps [] _ hg0 h
  simp only [force_eq] at k
  have hlen : steps.length = 30 := rfl
  rw [List.length_nil, Nat.zero_add, hlen] at len
  have get : ∀ n, 1 ≤ n → n ≤ 30 → Mem 100 (l.getD (n - 1) ⟨0, 0, 0⟩) ((n : ℂ) ^ (-w0)) := by
    intro n h1 h2
    have := gl (n - 1) (by omega)
    rwa [Nat.sub_add_cancel h1] at this
  have z := mem_zBall_real (p := 100) 603 (d := 250) (by norm_num) (w := w0) rfl (by norm_num)
    (by norm_num) (by rw [re0]; norm_num) (by rw [re0]; norm_num) im0 get
  have g2 := get 2 (by norm_num) (by norm_num)
  rw [Nat.cast_ofNat] at g2
  exact ⟨_, _, z, g2, k⟩

/-! ### 3. Real form of Z(σ₀) and the inequality 2^{σ₀} Z(σ₀) < 393120 -/

/-- σ₀ = 13.412. -/
noncomputable def σ₀ : ℝ := 3353 / 250

theorem term_real (x : ℝ) (n : ℕ) :
    term leechCoeff (x : ℂ) n = ((‖term leechCoeff (x : ℂ) n‖ : ℝ) : ℂ) := by
  rcases eq_or_ne n 0 with rfl | hn
  · simp
  have e : term leechCoeff (x : ℂ) n = (((a3 n : ℝ) / 3 / (n : ℝ) ^ x : ℝ) : ℂ) := by
    rw [term_of_ne_zero hn, leechCoeff_eq_ofReal, Complex.ofReal_div _ ((n : ℝ) ^ x),
      Complex.ofReal_cpow (Nat.cast_nonneg n), Complex.ofReal_natCast]
  rw [e, Complex.norm_real, Real.norm_of_nonneg (by positivity)]

theorem norm_LSeries_real (x : ℝ) :
    ‖LSeries leechCoeff (x : ℂ)‖ = ∑' n, ‖term leechCoeff (x : ℂ) n‖ := by
  have e : LSeries leechCoeff (x : ℂ) = ((∑' n, ‖term leechCoeff (x : ℂ) n‖ : ℝ) : ℂ) := by
    rw [Complex.ofReal_tsum, LSeries]
    exact tsum_congr fun n => term_real x n
  rw [e, Complex.norm_real, Real.norm_of_nonneg (tsum_nonneg fun n => norm_nonneg _)]

theorem two_cpow_neg_w0 : (2 : ℂ) ^ (-w0) = (((2 : ℝ) ^ (-(603 / 250 : ℝ)) : ℝ) : ℂ) := by
  rw [w0_eq, Complex.ofReal_cpow (by norm_num), Complex.ofReal_neg, Complex.ofReal_ofNat]

theorem w0_add : w0 + 11 = ((σ₀ : ℝ) : ℂ) := by
  rw [w0_eq, σ₀]; push_cast; ring

/-- The certified inequality: ‖Z(σ₀)‖ < 393120 · 2^{-σ₀}. -/
theorem norm_Z_sigma0_lt : ‖LSeries leechCoeff (σ₀ : ℂ)‖ < 393120 / (2 : ℝ) ^ σ₀ := by
  obtain ⟨B, G, hB, hG, hc⟩ := certificate_values
  rw [w0_add] at hB
  rw [two_cpow_neg_w0] at hG
  have h1 := hB.norm_scaled_le
  -- lower bound of 2^{-w} from the ball G
  set q : ℝ := (2 : ℝ) ^ (-(603 / 250 : ℝ)) with hq
  have hq0 : 0 < q := by positivity
  have hS : (0 : ℝ) < 2 ^ 100 := by positivity
  have hG' : (G.x : ℝ) - G.r ≤ q * 2 ^ 100 := by
    have h2 := hG.abs_re_le
    rw [Complex.ofReal_re, abs_le] at h2
    have h3 := h2.1
    have h4 : ((G.x : ℝ) - G.r) / 2 ^ 100 ≤ q := by
      rw [sub_div]; linarith
    rwa [div_le_iff₀ hS] at h4
  have hc' := of_decide_eq_true hc
  have hc'' : ((B.x.natAbs + B.y.natAbs + B.r : ℕ) : ℝ) * 2 ^ 11
      < 393120 * ((G.x : ℝ) - G.r) := by
    have h := (Int.cast_lt (R := ℝ)).mpr hc'
    simp only [Int.cast_mul, Int.cast_natCast, Int.cast_sub, Int.cast_pow, Int.cast_ofNat] at h
    exact h
  have hpow : (2 : ℝ) ^ σ₀ = 2 ^ 11 / q := by
    rw [hq, Real.rpow_neg (by norm_num), div_inv_eq_mul, σ₀,
      show (3353 / 250 : ℝ) = ((11 : ℕ) : ℝ) + 603 / 250 by norm_num,
      Real.rpow_add (by norm_num), Real.rpow_natCast]
  rw [hpow, div_div_eq_mul_div, lt_div_iff₀ (by positivity)]
  have k1 : (‖LSeries leechCoeff (σ₀ : ℂ)‖ * 2 ^ 11) * 2 ^ 100
      < (393120 * q) * 2 ^ 100 := by nlinarith
  exact lt_of_mul_lt_mul_right k1 hS.le

/-! ### 4. The theorem -/

theorem norm_term_le_shift {s : ℂ} (hs : σ₀ ≤ s.re) (n : ℕ) (hn : n ≠ 2) :
    ‖(if n = 2 then 0 else term leechCoeff s n)‖
      ≤ (if n = 2 then 0 else ‖term leechCoeff (σ₀ : ℂ) n‖) * 2 ^ σ₀ / 2 ^ s.re := by
  simp only [hn, ↓reduceIte]
  have h2s : (0 : ℝ) < (2 : ℝ) ^ s.re := by positivity
  rw [norm_term_eq, norm_term_eq]
  split_ifs with hn0
  · simp
  · rw [Complex.ofReal_re, norm_leechCoeff]
    rcases (by omega : n = 1 ∨ 3 ≤ n) with rfl | hn3
    · rw [a3_small.1]; simp
    have hnR : (2 : ℝ) ≤ n := by exact_mod_cast (by omega : 2 ≤ n)
    have hn0' : (0 : ℝ) < n := by linarith
    have ha : (0 : ℝ) ≤ (a3 n : ℝ) / 3 := by positivity
    have hd : 0 ≤ s.re - σ₀ := by linarith
    have hmono : (2 : ℝ) ^ (s.re - σ₀) ≤ (n : ℝ) ^ (s.re - σ₀) :=
      Real.rpow_le_rpow (by norm_num) hnR hd
    have e1 : (n : ℝ) ^ s.re = (n : ℝ) ^ σ₀ * (n : ℝ) ^ (s.re - σ₀) := by
      rw [← Real.rpow_add hn0']; ring_nf
    have e2 : (2 : ℝ) ^ s.re = (2 : ℝ) ^ σ₀ * (2 : ℝ) ^ (s.re - σ₀) := by
      rw [← Real.rpow_add (by norm_num)]; ring_nf
    have hnσ : (0 : ℝ) < (n : ℝ) ^ σ₀ := by positivity
    have hns : (0 : ℝ) < (n : ℝ) ^ s.re := by positivity
    have h2σ : (0 : ℝ) < (2 : ℝ) ^ σ₀ := by positivity
    have h2d : (0 : ℝ) < (2 : ℝ) ^ (s.re - σ₀) := by positivity
    calc (a3 n : ℝ) / 3 / (n : ℝ) ^ s.re
        = (a3 n : ℝ) / 3 / ((n : ℝ) ^ σ₀ * (n : ℝ) ^ (s.re - σ₀)) := by rw [e1]
      _ ≤ (a3 n : ℝ) / 3 / ((n : ℝ) ^ σ₀ * (2 : ℝ) ^ (s.re - σ₀)) := by gcongr
      _ = (a3 n : ℝ) / 3 / (n : ℝ) ^ σ₀ * 2 ^ σ₀ / 2 ^ s.re := by
          rw [e2]
          field_simp

/-- **M2d.** The Dirichlet series Σ a(n) n^{-s} (σ-formula coefficients) has no zero in
Re s ≥ 13.412 = 3353/250. It converges absolutely there (`leechCoeff_LSeriesSummable`), so the
statement is not a junk-value artefact. -/
theorem leech_LSeries_ne_zero_of_3353_div_250_le_re {s : ℂ} (hs : 3353 / 250 ≤ s.re) :
    LSeries leechCoeff s ≠ 0 := by
  have hs' : σ₀ ≤ s.re := hs
  have hsum : LSeriesSummable leechCoeff s := leechCoeff_LSeriesSummable (by linarith)
  have hsum0 : LSeriesSummable leechCoeff (σ₀ : ℂ) :=
    leechCoeff_LSeriesSummable (by rw [Complex.ofReal_re, σ₀]; norm_num)
  set t0 : ℕ → ℝ := fun n => ‖term leechCoeff (σ₀ : ℂ) n‖ with ht0
  have ht0s : Summable t0 := hsum0.norm
  set r : ℕ → ℂ := fun n => if n = 2 then 0 else term leechCoeff s n with hr
  set u : ℕ → ℝ := fun n => (if n = 2 then 0 else t0 n) * 2 ^ σ₀ / 2 ^ s.re with hu
  have hsplit : LSeries leechCoeff s = term leechCoeff s 2 + ∑' n, r n :=
    hsum.tsum_eq_add_tsum_ite 2
  have hite : Summable fun n => if n = 2 then 0 else t0 n :=
    ht0s.of_nonneg_of_le (fun n => by split_ifs <;> simp [ht0])
      (fun n => by split_ifs <;> simp [ht0])
  have hus : Summable u := (hite.mul_right _).div_const _
  have hr_le : ∀ n, ‖r n‖ ≤ u n := by
    intro n
    by_cases h : n = 2
    · simp [hr, hu, h]
    · exact norm_term_le_shift hs' n h
  have hrs : Summable fun n => ‖r n‖ := hus.of_nonneg_of_le (fun n => norm_nonneg _) hr_le
  have htail : ‖∑' n, r n‖ ≤ ∑' n, u n :=
    (norm_tsum_le_tsum_norm hrs).trans (hrs.tsum_le_tsum hr_le hus)
  have hu_eq : ∑' n, u n = (∑' n, t0 n - t0 2) * 2 ^ σ₀ / 2 ^ s.re := by
    rw [hu, tsum_div_const, tsum_mul_right, ht0s.tsum_eq_add_tsum_ite 2]
    ring
  have h2σ : (0 : ℝ) < (2 : ℝ) ^ σ₀ := by positivity
  have h2s : (0 : ℝ) < (2 : ℝ) ^ s.re := by positivity
  have ht02 : t0 2 = 196560 / 2 ^ σ₀ := by
    simp only [ht0]
    rw [norm_term_eq, leechCoeff_small.2.1, Complex.ofReal_re]
    norm_num
  have hterm2 : ‖term leechCoeff s 2‖ = 196560 / (2 : ℝ) ^ s.re := by
    rw [norm_term_eq, leechCoeff_small.2.1]
    norm_num
  have hZ0 : ∑' n, t0 n < 393120 / 2 ^ σ₀ := by
    rw [← norm_LSeries_real]
    exact norm_Z_sigma0_lt
  intro hzero
  rw [hzero] at hsplit
  have heq : term leechCoeff s 2 = -∑' n, r n := by
    linear_combination hsplit.symm
  have hle : 196560 / (2 : ℝ) ^ s.re ≤ (∑' n, t0 n - t0 2) * 2 ^ σ₀ / 2 ^ s.re := by
    rw [← hterm2, heq, norm_neg, ← hu_eq]
    exact htail
  rw [div_le_div_iff_of_pos_right h2s, ht02] at hle
  have : (∑' n, t0 n) * 2 ^ σ₀ < 393120 := by
    rw [lt_div_iff₀ h2σ] at hZ0
    exact hZ0
  have e : (∑' n, t0 n - 196560 / 2 ^ σ₀) * 2 ^ σ₀ = (∑' n, t0 n) * 2 ^ σ₀ - 196560 := by
    field_simp
  rw [e] at hle
  linarith

/-- The same with the decimal bound of the milestone text. -/
theorem leech_LSeries_ne_zero_of_13_412_le_re {s : ℂ} (hs : 13.412 ≤ s.re) :
    LSeries leechCoeff s ≠ 0 :=
  leech_LSeries_ne_zero_of_3353_div_250_le_re (by norm_num at hs ⊢; linarith)

end FrustratedOptimality.M2d
