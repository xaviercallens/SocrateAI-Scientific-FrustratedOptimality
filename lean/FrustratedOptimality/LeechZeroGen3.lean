/-
  LeechZeroGen3.lean — Leech track, milestone M3': the split certificate of `LeechZeroGen2.lean`
  with the τ series cut after any Nt ≤ 170 (second half of the τ table check here).
  The definitions and proofs below are those of `LeechZeroGen2.lean` with `tauZ'` (n ≤ 100)
  replaced by `tauZ3` (n ≤ 170).

  No `native_decide`. STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechTau170

open Complex Finset Metric Set ArithmeticFunction LSeries
open scoped ArithmeticFunction.sigma

namespace FrustratedOptimality.ZeroGen

open FrustratedOptimality.Leech FrustratedOptimality.Encl FrustratedOptimality.EM
open FrustratedOptimality.Zero1

theorem tauCheck3_b : (List.range' 141 30).all tauCheck3 = true := by decide +kernel

theorem tau_eq3 {n : ℕ} (h1 : 1 ≤ n) (h170 : n ≤ 170) : tau n = (tauZ3 n : ℂ) := by
  rcases (show n ≤ 100 ∨ 100 < n by omega) with h | h
  · have e : tauZ3 n = tauZ' n := by
      unfold tauZ3 tauZ'
      rw [List.getD_append _ _ _ _ (by
        have : tauList100.length = 100 := rfl
        omega)]
    rw [e]
    exact tau_eq' h1 h
  · have hc : tauCheck3 n = true := by
      rcases (show n < 141 ∨ 141 ≤ n by omega) with h' | h'
      · exact List.all_eq_true.mp tauCheck3_a n (by rw [List.mem_range'_1]; omega)
      · exact List.all_eq_true.mp tauCheck3_b n (by rw [List.mem_range'_1]; omega)
    have hz := of_decide_eq_true hc
    have hC := congrArg (fun z : ℤ => (z : ℂ)) hz
    push_cast at hC
    have h := tau_formula (n := n) h1
    linear_combination (691 / 762048 : ℂ) * h - (1 / 762048 : ℂ) * hC

theorem sum_term_tau3 {Nt : ℕ} (hNt : Nt ≤ 170) (s : ℂ) :
    ∑ n ∈ range (Nt + 1), term tau s n
      = ∑ n ∈ Finset.Ico 1 (Nt + 1), (tauZ3 n : ℂ) * (n : ℂ) ^ (-s) := by
  rw [range_eq_Ico, sum_eq_sum_Ico_succ_bot (by omega : 0 < Nt + 1), term_zero, zero_add]
  refine sum_congr rfl fun n hn => ?_
  rw [Finset.mem_Ico] at hn
  rw [term_of_ne_zero (by omega), tau_eq3 hn.1 (by omega), Complex.cpow_neg, div_eq_mul_inv]

/-- The ball of `zBallN`, computed along the list `l` of the powers n^(-w), n = 1, …, N. -/
def zBallL3 (p N Nt Ms Mw : ℕ) (a b : ℤ) (d : ℕ) (l : List Ball) : Ball :=
  let fs : ℕ → Ball → Ball := fun n B => divNat B (n ^ 11)
  force (l.getD (N - 1) ⟨0, 0, 0⟩) fun G =>
  force (widen p (emCore p N (a + 11 * d) b d (sumIdx fs 1 (l.take (N - 1)) ⟨0, 0, 0⟩) (fs N G))
    (emNumG Ms) (emDenG N 11)) fun A =>
  force (widen p (emCore p N a b d (sumIdx (fun _ B => B) 1 (l.take (N - 1)) ⟨0, 0, 0⟩) G)
    (emNumG Mw) (emDenG N 0)) fun B =>
  force (widen p (sumIdx (fun n B => mul p (ofInt p (tauZ3 n)) (fs n B)) 1 (l.take Nt)
    ⟨0, 0, 0⟩) 6 (25 * Nt ^ 5)) fun T =>
    mul p (ofFrac p 65520 0 691) (add (mul p A B) (neg p T))

theorem mem_zBallL3 {p N Nt Ms Mw : ℕ} (hN : 0 < N) (hNt : 1 ≤ Nt) (hNt170 : Nt ≤ 170)
    (hNtN : Nt ≤ N) (a b : ℤ) {d : ℕ} (hd : 0 < d) {w : ℂ}
    (hw : w = ((a : ℂ) + (b : ℂ) * I) / (d : ℂ)) (hre : 1 < w.re)
    (hq : 0 < (a - (d : ℤ)) * (a - d) + b * b)
    (hq' : 0 < (a + 11 * d - (d : ℤ)) * (a + 11 * d - d) + b * b)
    (hMw : a.natAbs + b.natAbs ≤ Mw * d) (hMs : (a + 11 * d).natAbs + b.natAbs ≤ Ms * d)
    {l : List Ball} (hl : l.length = N)
    (hg : ∀ n, 1 ≤ n → n ≤ N → Mem p (l.getD (n - 1) ⟨0, 0, 0⟩) ((n : ℂ) ^ (-w))) :
    Mem p (zBallL3 p N Nt Ms Mw a b d l) (LSeries leechCoeff (w + 11)) := by
  set s : ℂ := w + 11 with hs
  have hsre : s.re = w.re + 11 := by simp [hs]
  have hdC : (d : ℂ) ≠ 0 := by exact_mod_cast hd.ne'
  have hs' : s = (((a + 11 * d : ℤ) : ℂ) + (b : ℂ) * I) / (d : ℂ) := by
    rw [hs, hw, div_add' _ _ _ hdC]
    push_cast
    ring
  have hgs : ∀ n, 1 ≤ n → n ≤ N →
      Mem p (divNat (l.getD (n - 1) ⟨0, 0, 0⟩) (n ^ 11)) ((n : ℂ) ^ (-s)) := by
    intro n h1 h2
    have h := (hg n h1 h2).divNat (m := n ^ 11) (pow_pos (by omega) _)
    have hn0 : (n : ℂ) ≠ 0 := by exact_mod_cast (by omega : n ≠ 0)
    have e : (n : ℂ) ^ (-s) = (n : ℂ) ^ (-w) / ((n ^ 11 : ℕ) : ℂ) := by
      rw [hs, neg_add, ← sub_eq_add_neg, Complex.cpow_sub _ _ hn0,
        show (11 : ℂ) = ((11 : ℕ) : ℂ) by norm_num, Complex.cpow_natCast, Nat.cast_pow]
    rw [e]
    exact h
  have hk : N - 1 ≤ l.length := by omega
  have hSw := mem_sumIdx_take (p := p) (f := fun _ B => B) (z := fun n => (n : ℂ) ^ (-w)) hk
    (fun n h1 h2 => hg n h1 (by omega))
  have hSs := mem_sumIdx_take (p := p) (f := fun n B => divNat B (n ^ 11))
    (z := fun n => (n : ℂ) ^ (-s)) hk (fun n h1 h2 => hgs n h1 (by omega))
  rw [Nat.sub_add_cancel hN] at hSw hSs
  have hA := mem_emCore (p := p) hN (a + 11 * d) b hd hq' hs' hSs (hgs N hN le_rfl)
  have hB := mem_emCore (p := p) hN a b hd hq hw hSw (hg N hN le_rfl)
  have hw1 : w ≠ 1 := by
    intro h
    rw [h, Complex.one_re] at hre
    exact lt_irrefl _ hre
  have hs1 : s ≠ 1 := by
    intro h
    have := congrArg Complex.re h
    rw [hsre, Complex.one_re] at this
    linarith
  have hMs' : ‖s‖ ≤ Ms := norm_le_of_parts hd hs' hMs
  have hMw' : ‖w‖ ≤ Mw := norm_le_of_parts hd hw hMw
  have eA := norm_zeta_sub_emMainG (w := s) (N := N) (e := 11) hN
    (by rw [hsre]; push_cast; linarith) hs1 hMs'
  have eB := norm_zeta_sub_emMainG (w := w) (N := N) (e := 0) hN
    (by push_cast; linarith) hw1 hMw'
  have hden : ∀ e, 0 < emDenG N e := fun e => by unfold emDenG; positivity
  have hZA := mem_widen (z := riemannZeta s) hA (num := emNumG Ms) (hden 11) eA
  have hZB := mem_widen (z := riemannZeta w) hB (num := emNumG Mw) (hden 0) eB
  have hT := mem_sumIdx_take (p := p)
    (f := fun n B => mul p (ofInt p (tauZ3 n)) (divNat B (n ^ 11)))
    (z := fun n => (tauZ3 n : ℂ) * (n : ℂ) ^ (-s)) (k := Nt) (by omega)
    (fun n h1 h2 => (mem_ofInt p (tauZ3 n)).mul (hgs n h1 (by omega)))
  have eT := norm_tau_tail_gen hNt (s := s) (by rw [hsre]; linarith)
  rw [sum_term_tau3 hNt170] at eT
  have hZT := mem_widen (z := LSeries tau s) hT (num := 6) (den := 25 * Nt ^ 5)
    (by positivity) (by push_cast; exact eT)
  have hK := mem_ofFrac p 65520 0 (d := 691) (by norm_num)
  have hfin := hK.mul ((hZA.mul hZB).add (mem_neg hZT))
  have e : LSeries leechCoeff s
      = (((65520 : ℤ) : ℂ) + ((0 : ℤ) : ℂ) * I) / ((691 : ℕ) : ℂ)
        * (riemannZeta s * riemannZeta w + -LSeries tau s) := by
    rw [leech_LSeries_eq_zeta_sub_tau (s := s) (by rw [hsre]; linarith),
      show s - 11 = w by rw [hs]; ring, ← sub_eq_add_neg]
    norm_num
  unfold zBallL3
  simp only [force_eq]
  rw [e]
  exact hfin

/-- The power table at w = (a + b i)/d and the value ball of Z(w + 11), compared with `B`. -/
def pointOK3 (N Nt Ms Mw : ℕ) (a b : ℤ) (d : ℕ) (B : Ball) : Bool :=
  powsGo 100 30 a b d (stepsAll.take N) [] fun l => ballEq (zBallL3 100 N Nt Ms Mw a b d l) B

theorem mem_of_pointOK3 {N Nt Ms Mw : ℕ} (hNt : 1 ≤ Nt) (hNt170 : Nt ≤ 170) (hNtN : Nt ≤ N)
    (hNs : N ≤ stepsAll.length) (a b : ℤ) {d : ℕ} (hd : 0 < d) {w : ℂ}
    (hw : w = ((a : ℂ) + (b : ℂ) * I) / (d : ℂ)) (hre : 1 < w.re)
    (hq : 0 < (a - (d : ℤ)) * (a - d) + b * b)
    (hq' : 0 < (a + 11 * d - (d : ℤ)) * (a + 11 * d - d) + b * b)
    (hMw : a.natAbs + b.natAbs ≤ Mw * d) (hMs : (a + 11 * d).natAbs + b.natAbs ≤ Ms * d)
    {B : Ball} (h : pointOK3 N Nt Ms Mw a b d B = true) :
    Mem 100 B (LSeries leechCoeff (w + 11)) := by
  have hg0 : Good 100 w [] := fun i hi => by simp at hi
  obtain ⟨l, gl, len, k⟩ := powsGo_spec (p := 100) (Ne := 30) (by norm_num) a b hd hw _ [] _
    hg0 h
  have hlen : (stepsAll.take N).length = N := by rw [List.length_take]; omega
  rw [List.length_nil, Nat.zero_add, hlen] at len
  have hN : 0 < N := by omega
  have hg : ∀ n, 1 ≤ n → n ≤ N → Mem 100 (l.getD (n - 1) ⟨0, 0, 0⟩) ((n : ℂ) ^ (-w)) := by
    intro n h1 h2
    have := gl (n - 1) (by omega)
    rwa [Nat.sub_add_cancel h1] at this
  rw [← eq_of_ballEq k]
  exact mem_zBallL3 hN hNt hNt170 hNtN a b hd hw hre hq hq' hMw hMs len hg

/-- The rational side conditions, τ cut up to 170. -/
def ZeroCert.shape3 (C : ZeroCert) : Bool :=
  decide (0 < C.D ∧ 0 < C.q ∧ C.q * C.Hd = C.D ∧ 0 < C.Rd ∧ 0 < C.Dd ∧ 0 < C.Ed ∧ 0 < C.ηd ∧
    0 < C.αd ∧ 1 ≤ C.Nt ∧ C.Nt ≤ 170 ∧ C.Nt ≤ C.N ∧ C.N ≤ stepsAll.length ∧
    3 / (C.Dd : ℚ) ≤ ((C.A : ℚ) - 12 * C.D) / C.D - 1 / C.Rd ∧
    3 / (C.Dd : ℚ) ≤ ((C.A : ℚ) - 12 * C.D) / C.D - 1 / C.Hd ∧
    0 < (C.A - 11 * (C.D : ℤ) - C.D) * (C.A - 11 * C.D - C.D) + C.B * C.B ∧
    0 < (C.A - 11 * (C.D : ℤ) + C.q - C.D) * (C.A - 11 * C.D + C.q - C.D) + C.B * C.B ∧
    0 < (C.A - 11 * (C.D : ℤ) + 11 * C.D - C.D) * (C.A - 11 * C.D + 11 * C.D - C.D) + C.B * C.B ∧
    0 < (C.A - 11 * (C.D : ℤ) + C.q + 11 * C.D - C.D) * (C.A - 11 * C.D + C.q + 11 * C.D - C.D)
      + C.B * C.B ∧
    (C.A - 11 * (C.D : ℤ)).natAbs + C.B.natAbs ≤ C.Mw * C.D ∧
    (C.A - 11 * (C.D : ℤ) + C.q).natAbs + C.B.natAbs ≤ C.Mw * C.D ∧
    (C.A - 11 * (C.D : ℤ) + 11 * C.D).natAbs + C.B.natAbs ≤ C.Ms * C.D ∧
    (C.A - 11 * (C.D : ℤ) + C.q + 11 * C.D).natAbs + C.B.natAbs ≤ C.Ms * C.D ∧
    (1 : ℚ) / C.Ed < ((C.αn : ℚ) / C.αd
      - ((C.M : ℚ) / C.Rd + ((C.M : ℚ) / C.Hd + (C.ηn : ℚ) / C.ηd))) / C.Rd)

def certOK3 (C : ZeroCert) (B0 B1 : Ball) : Bool :=
  C.shape3 && valOKG C.Ed B0 && slopeOKG C (slopeBallG C.Hd B0 B1)

/-- **Generic zero certificate, split form, τ cut up to 170.** If `pointOK3` holds for both points and `certOK3 C B0 B1` holds, `LSeries leechCoeff` has exactly one zero in
the closed disk of centre (A + B i)/D and radius 1/Rd; it lies in the open disk and the series
converges there. -/
theorem zero_of_cert3 (C : ZeroCert) (B0 B1 : Ball)
    (hp0 : pointOK3 C.N C.Nt C.Ms C.Mw (C.A - 11 * C.D) C.B C.D B0 = true)
    (hp1 : pointOK3 C.N C.Nt C.Ms C.Mw (C.A - 11 * C.D + C.q) C.B C.D B1 = true)
    (hC : certOK3 C B0 B1 = true) :
    ∃ z : ℂ, ‖z - ((C.A : ℂ) + (C.B : ℂ) * I) / (C.D : ℂ)‖ < 1 / (C.Rd : ℝ) ∧
      LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z ∧
      ∀ y ∈ closedBall (((C.A : ℂ) + (C.B : ℂ) * I) / (C.D : ℂ)) (1 / (C.Rd : ℝ)),
        LSeries leechCoeff y = 0 → y = z := by
  unfold certOK3 at hC
  simp only [Bool.and_eq_true] at hC
  obtain ⟨⟨hsh, hk1⟩, hk2⟩ := hC
  unfold ZeroCert.shape3 at hsh
  obtain ⟨hD, hq, hqH, hRd, hDd, hEd, hηd, hαd, hNt1, hNt170, hNtN, hNsteps, hdisk, hstep,
    hq0, hq1, hq0', hq1', hMw0, hMw1, hMs0, hMs1, hfin⟩ := of_decide_eq_true hsh
  set a0 : ℤ := C.A - 11 * C.D with ha0
  set a1 : ℤ := C.A - 11 * C.D + C.q with ha1
  set w0 : ℂ := ((a0 : ℂ) + (C.B : ℂ) * I) / (C.D : ℂ) with hw0
  set w1 : ℂ := ((a1 : ℂ) + (C.B : ℂ) * I) / (C.D : ℂ) with hw1
  set c : ℂ := ((C.A : ℂ) + (C.B : ℂ) * I) / (C.D : ℂ) with hc
  have hDR : (0 : ℝ) < C.D := by exact_mod_cast hD
  have hDC : (C.D : ℂ) ≠ 0 := by exact_mod_cast hD.ne'
  have hDdR : (0 : ℝ) < C.Dd := by exact_mod_cast hDd
  have hRdR : (0 : ℝ) < C.Rd := by exact_mod_cast hRd
  have hEdR : (0 : ℝ) < C.Ed := by exact_mod_cast hEd
  have hHd : 0 < C.Hd := by
    rcases Nat.eq_zero_or_pos C.Hd with h | h
    · rw [h, mul_zero] at hqH; omega
    · exact h
  have hHdR : (0 : ℝ) < C.Hd := by exact_mod_cast hHd
  -- real forms of the rational conditions
  have hdiskR : 3 / (C.Dd : ℝ) ≤ ((C.A : ℝ) - 12 * C.D) / C.D - 1 / C.Rd := by
    have h := (Rat.cast_le (K := ℝ)).mpr hdisk
    push_cast at h
    exact h
  have hstepR : 3 / (C.Dd : ℝ) ≤ ((C.A : ℝ) - 12 * C.D) / C.D - 1 / C.Hd := by
    have h := (Rat.cast_le (K := ℝ)).mpr hstep
    push_cast at h
    exact h
  have hfinR : (1 : ℝ) / C.Ed < ((C.αn : ℝ) / C.αd
      - ((C.M : ℝ) / C.Rd + ((C.M : ℝ) / C.Hd + (C.ηn : ℝ) / C.ηd))) / C.Rd := by
    have h := (Rat.cast_lt (K := ℝ)).mpr hfin
    push_cast at h
    exact h
  have hcre : c.re = (C.A : ℝ) / C.D := re_of_parts _ _ _
  have hcre' : ((C.A : ℝ) - 12 * C.D) / C.D = c.re - 12 := by
    rw [hcre]; field_simp
  rw [hcre'] at hdiskR hstepR
  -- the two points
  have hcw0 : w0 + 11 = c := by
    rw [hw0, hc, ha0]; push_cast; field_simp; ring
  have hhq : (((1 / (C.Hd : ℝ)) : ℝ) : ℂ) = (C.q : ℂ) / (C.D : ℂ) := by
    have hqHR : (C.q : ℝ) * C.Hd = C.D := by exact_mod_cast hqH
    have : (1 / (C.Hd : ℝ)) = (C.q : ℝ) / C.D := by rw [← hqHR]; field_simp
    rw [this]; push_cast; ring
  have hcw1 : w1 + 11 = c + ((1 / (C.Hd : ℝ) : ℝ) : ℂ) := by
    rw [hhq, hw1, hc, ha1]; push_cast; field_simp; ring
  have hw0re : 1 < w0.re := by
    have : w0.re = c.re - 11 := by rw [← hcw0]; simp
    have : (0 : ℝ) < 3 / (C.Dd : ℝ) := by positivity
    have : (0 : ℝ) < 1 / (C.Rd : ℝ) := by positivity
    linarith
  have hw1re : 1 < w1.re := by
    have : w1.re = c.re - 11 + 1 / C.Hd := by
      have e1 : w1 = c + ((1 / (C.Hd : ℝ) : ℝ) : ℂ) - 11 := by rw [← hcw1]; ring
      rw [e1]; simp; ring
    have : (0 : ℝ) < 1 / (C.Hd : ℝ) := by positivity
    have : (0 : ℝ) < 3 / (C.Dd : ℝ) := by positivity
    have : (0 : ℝ) < 1 / (C.Rd : ℝ) := by positivity
    linarith
  have z0 := mem_of_pointOK3 hNt1 hNt170 hNtN hNsteps a0 C.B hD hw0 hw0re hq0 hq0' hMw0 hMs0 hp0
  have z1 := mem_of_pointOK3 hNt1 hNt170 hNtN hNsteps a1 C.B hD hw1 hw1re hq1 hq1' hMw1 hMs1 hp1
  rw [hcw0] at z0
  rw [hcw1] at z1
  set h : ℝ := 1 / (C.Hd : ℝ) with hh
  have hh0 : 0 < h := by rw [hh]; positivity
  set r : ℝ := 1 / (C.Rd : ℝ) with hr
  have hr0 : 0 < r := by rw [hr]; positivity
  set M : ℝ := (C.M : ℝ) with hM
  have hMeq : M = 259 * (1 + (C.Dd : ℝ)) * C.Dd * C.Dd := by
    rw [hM]; unfold ZeroCert.M; push_cast; ring
  have hM0 : 0 ≤ M := by rw [hMeq]; positivity
  have hreg : ∀ z : ℂ, ∀ R : ℝ, R ≤ max r h → dist z c ≤ R → 12 + 3 / (C.Dd : ℝ) ≤ z.re := by
    intro z R hR hz
    have := re_ge_of_dist hz
    rcases le_total r h with hrh | hrh
    · rw [max_eq_right hrh] at hR; linarith
    · rw [max_eq_left hrh] at hR; linarith
  have h2bd : ∀ z : ℂ, 12 + 3 / (C.Dd : ℝ) ≤ z.re →
      ‖deriv (deriv (LSeries leechCoeff)) z‖ ≤ M :=
    fun z hz => by rw [hMeq]; exact norm_deriv2_leech_le_gen hDd hz
  have h12 : ∀ z : ℂ, 12 + 3 / (C.Dd : ℝ) ≤ z.re → 12 < z.re := fun z hz => by
    have : (0 : ℝ) < 3 / (C.Dd : ℝ) := by positivity
    linarith
  -- value and slope
  have hval := norm_value_leG hEd z0 hk1
  have hDsl : Mem 100 (slopeBallG C.Hd B0 B1)
      ((LSeries leechCoeff (c + h) + -LSeries leechCoeff c) * ((C.Hd : ℤ) : ℂ)) :=
    (z1.add (mem_neg z0)).mul (mem_ofInt 100 C.Hd)
  obtain ⟨a, ha, hα⟩ := slope_dataG C hηd hαd hDsl hk2
  have han : AnalyticOnNhd ℂ (LSeries leechCoeff) (closedBall c h) := fun z hz =>
    analytic_leech z (h12 z (hreg z h (le_max_right r h) (mem_closedBall.mp hz)))
  have h2 : ∀ z ∈ closedBall c h, ‖deriv (deriv (LSeries leechCoeff)) z‖ ≤ M :=
    fun z hz => h2bd z (hreg z h (le_max_right r h) (mem_closedBall.mp hz))
  have hs := norm_slope_sub_le hh0 hM0 han h2
  have hhC : (h : ℂ) ≠ 0 := by exact_mod_cast hh0.ne'
  have hinv : ((C.Hd : ℤ) : ℂ) = (h : ℂ)⁻¹ := by
    rw [hh]; push_cast; rw [one_div, inv_inv]
  have hslope : ‖deriv (LSeries leechCoeff) c -
      (LSeries leechCoeff (c + h) + -LSeries leechCoeff c) * ((C.Hd : ℤ) : ℂ)‖ ≤ M * h := by
    have e : deriv (LSeries leechCoeff) c -
        (LSeries leechCoeff (c + h) + -LSeries leechCoeff c) * ((C.Hd : ℤ) : ℂ)
        = -((LSeries leechCoeff (c + h) - LSeries leechCoeff c
            - deriv (LSeries leechCoeff) c * h) / h) := by
      rw [hinv]
      field_simp
      ring
    rw [e, norm_neg, norm_div, Complex.norm_real, Real.norm_of_nonneg hh0.le,
      div_le_iff₀ hh0]
    exact hs
  set η : ℝ := M * h + (C.ηn : ℝ) / C.ηd with hη
  have hηa : ‖deriv (LSeries leechCoeff) c - a‖ ≤ η :=
    (norm_sub_le_norm_sub_add_norm_sub _ _ a).trans (add_le_add hslope ha)
  set K : ℝ := M * r + η with hK
  have hanb : AnalyticOnNhd ℂ (LSeries leechCoeff) (ball c r) := fun y hy =>
    analytic_leech y (h12 y (hreg y r (le_max_left r h) (mem_ball.mp hy).le))
  have hKb : ∀ z ∈ ball c r, ‖deriv (LSeries leechCoeff) z - a‖ ≤ K := by
    intro z hz
    have h1 : ‖deriv (LSeries leechCoeff) z - deriv (LSeries leechCoeff) c‖ ≤ M * ‖z - c‖ :=
      (convex_ball c r).norm_image_sub_le_of_norm_deriv_le (𝕜 := ℂ)
        (fun y hy => (hanb.deriv y hy).differentiableAt)
        (fun y hy => h2bd y (hreg y r (le_max_left r h) (mem_ball.mp hy).le))
        (mem_ball_self hr0) hz
    have h3 : ‖z - c‖ ≤ r := by rw [← dist_eq_norm]; exact (mem_ball.mp hz).le
    calc ‖deriv (LSeries leechCoeff) z - a‖
        = ‖(deriv (LSeries leechCoeff) z - deriv (LSeries leechCoeff) c)
            + (deriv (LSeries leechCoeff) c - a)‖ := by ring_nf
      _ ≤ ‖deriv (LSeries leechCoeff) z - deriv (LSeries leechCoeff) c‖
            + ‖deriv (LSeries leechCoeff) c - a‖ := norm_add_le _ _
      _ ≤ M * r + η := add_le_add (h1.trans (mul_le_mul_of_nonneg_left h3 hM0)) hηa
  have hfin' : 1 / (C.Ed : ℝ) < ((C.αn : ℝ) / C.αd - K) * r := by
    have e : ((C.αn : ℝ) / C.αd - K) * r = ((C.αn : ℝ) / C.αd
        - ((C.M : ℝ) / C.Rd + ((C.M : ℝ) / C.Hd + (C.ηn : ℝ) / C.ηd))) / C.Rd := by
      simp only [hK, hη, hr, hh, hM]
      ring
    rw [e]
    exact hfinR
  have hε0 : (0 : ℝ) < 1 / (C.Ed : ℝ) := by positivity
  have hKα : K < (C.αn : ℝ) / C.αd := by
    by_contra hc
    have := mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr (not_lt.mp hc)) hr0.le
    linarith
  have hKa : K < ‖a‖ := lt_of_lt_of_le hKα hα
  have hε : 1 / (C.Ed : ℝ) < (‖a‖ - K) * r :=
    lt_of_lt_of_le hfin' (mul_le_mul_of_nonneg_right (by linarith) hr0.le)
  have h12c : 12 < c.re - r := by
    have : (0 : ℝ) < 3 / (C.Dd : ℝ) := by positivity
    rw [hr]
    linarith
  obtain ⟨z, -, h0, hsum, hd, hu⟩ :=
    leech_exists_unique_zero_of_deriv_approx hr0 h12c hval hKb hKa hε.le
  refine ⟨z, ?_, h0, hsum, hu⟩
  have hgap : 0 < ‖a‖ - K := sub_pos.mpr hKa
  calc ‖z - c‖ ≤ 1 / (C.Ed : ℝ) / (‖a‖ - K) := hd
    _ < r := by
      rw [div_lt_iff₀ hgap]
      linarith

end FrustratedOptimality.ZeroGen
