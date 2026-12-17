/-
  LeechZeroGen.lean — Leech track, milestone M3' of `lean/ROADMAP_LEECH.md` (disk form): the
  generic zero certificate used by the files `LeechZeros51_*.lean`.

  `LeechZero1.lean` (M3) is specialised to one zero of height 23.33 (Euler–Maclaurin with N = 30,
  sup bound on Re s ≥ 12.125). This file makes every parameter explicit, so that one Boolean
  certificate per zero, checked by `decide +kernel`, gives a zero of `LSeries leechCoeff` in a disk:

  * sup bound ‖Z‖ ≤ 259 (1 + D) on Re s ≥ 12 + 1/D, hence ‖Z″‖ ≤ 259 (1 + D) D² on
    Re s ≥ 12 + 3/D (Cauchy twice, radius 1/D);
  * ζ(w), ζ(w + 11) by Euler–Maclaurin of order 10 with any cut N (rational remainder);
  * Σ τ(n) n^(−s) cut after any Nt ≤ 100 (τ table checked against `tau_formula`), tail
    6 / (25 Nt⁵);
  * powers n^(−w) from `Zero1.powsGo` (primes by `expBall`, composites by products);
  * Newton–Kantorovich (`leech_exists_unique_zero_of_deriv_approx`): exactly one zero in the
    closed disk, and it lies in the open disk.

  No `native_decide`. STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechZero1

open Complex Finset Metric Set ArithmeticFunction LSeries
open scoped ArithmeticFunction.sigma

namespace FrustratedOptimality.ZeroGen

open FrustratedOptimality.Leech FrustratedOptimality.Encl FrustratedOptimality.EM
open FrustratedOptimality.Zero1

/-! ### 1. Sup bound and Cauchy estimates with an explicit distance 1/D to the abscissa -/

theorem sum_rpow_le_gen {D : ℕ} (hD : 0 < D) (M : ℕ) :
    ∑ i ∈ range M, ((i + 1 : ℕ) : ℝ) ^ (-(1 + 1 / (D : ℝ))) ≤ 1 + D := by
  have hD' : (0 : ℝ) < D := by exact_mod_cast hD
  have hδ : (0 : ℝ) < 1 / (D : ℝ) := by positivity
  cases M with
  | zero => simp; positivity
  | succ K =>
    rw [sum_range_succ']
    have hanti : AntitoneOn (fun x : ℝ => x ^ (-(1 + 1 / (D : ℝ))))
        (Icc (1 : ℝ) (1 + (K : ℝ))) := by
      intro x hx y _ hxy
      exact Real.rpow_le_rpow_of_nonpos (lt_of_lt_of_le one_pos hx.1) hxy (by linarith)
    have h1 := hanti.sum_le_integral
    have h2 : ∫ x in (1 : ℝ)..1 + (K : ℝ), x ^ (-(1 + 1 / (D : ℝ))) ≤ D := by
      have hK : (0 : ℝ) ≤ K := Nat.cast_nonneg K
      rw [integral_rpow (Or.inr ⟨by linarith, by
        rw [Set.uIcc_of_le (by linarith), Set.mem_Icc]
        rintro ⟨h, -⟩
        linarith⟩), Real.one_rpow]
      have h3 : (0 : ℝ) ≤ (1 + (K : ℝ)) ^ (-(1 + 1 / (D : ℝ)) + 1 : ℝ) :=
        Real.rpow_nonneg (by linarith) _
      have e : -(1 + 1 / (D : ℝ)) + 1 = -(1 / (D : ℝ)) := by ring
      rw [e] at h3 ⊢
      rw [div_le_iff_of_neg (by linarith)]
      have : (D : ℝ) * -(1 / (D : ℝ)) = -1 := by field_simp
      linarith
    have e : ∑ i ∈ range K, ((i + 1 + 1 : ℕ) : ℝ) ^ (-(1 + 1 / (D : ℝ)))
        = ∑ i ∈ range K, (1 + ((i + 1 : ℕ) : ℝ)) ^ (-(1 + 1 / (D : ℝ))) := by
      refine sum_congr rfl fun i _ => ?_
      congr 1
      push_cast
      ring
    rw [e, zero_add, Nat.cast_one, Real.one_rpow]
    linarith

theorem norm_leech_le_gen {D : ℕ} (hD : 0 < D) {w : ℂ} (hw : 12 + 1 / (D : ℝ) ≤ w.re) :
    ‖LSeries leechCoeff w‖ ≤ 259 * (1 + D) := by
  have hD' : (0 : ℝ) < D := by exact_mod_cast hD
  have hδ : (0 : ℝ) < 1 / (D : ℝ) := by positivity
  have hs : LSeriesSummable leechCoeff w := leechCoeff_LSeriesSummable (by linarith)
  have hsn : Summable (fun n => ‖term leechCoeff w n‖) := Summable.norm hs
  refine (norm_tsum_le_tsum_norm hsn).trans ?_
  rw [hsn.tsum_eq_zero_add, term_zero, norm_zero, zero_add]
  refine Real.tsum_le_of_sum_range_le (fun n => norm_nonneg _) fun M => ?_
  have h : ∀ i ∈ range M, ‖term leechCoeff w (i + 1)‖
      ≤ 259 * ((i + 1 : ℕ) : ℝ) ^ (-(1 + 1 / (D : ℝ))) := by
    intro i _
    rw [term_of_ne_zero (Nat.succ_ne_zero i), norm_div,
      Complex.norm_natCast_cpow_of_pos (Nat.succ_pos i)]
    have hx : (1 : ℝ) ≤ ((i + 1 : ℕ) : ℝ) := by exact_mod_cast Nat.succ_le_succ (Nat.zero_le i)
    have hx0 : (0 : ℝ) < ((i + 1 : ℕ) : ℝ) := lt_of_lt_of_le one_pos hx
    rw [div_le_iff₀ (Real.rpow_pos_of_pos hx0 _), mul_assoc, ← Real.rpow_add hx0]
    refine (norm_leechCoeff_le (i + 1)).trans (mul_le_mul_of_nonneg_left ?_ (by norm_num))
    rw [← Real.rpow_natCast]
    refine Real.rpow_le_rpow_of_exponent_le hx ?_
    push_cast
    linarith
  refine (sum_le_sum h).trans ?_
  rw [← mul_sum]
  have := sum_rpow_le_gen hD M
  linarith

theorem norm_deriv_leech_le_gen {D : ℕ} (hD : 0 < D) {u : ℂ} (hu : 12 + 2 / (D : ℝ) ≤ u.re) :
    ‖deriv (LSeries leechCoeff) u‖ ≤ 259 * (1 + D) * D := by
  have hD' : (0 : ℝ) < D := by exact_mod_cast hD
  have hR : (0 : ℝ) < 1 / (D : ℝ) := by positivity
  have e2 : 2 / (D : ℝ) = 1 / D + 1 / D := by ring
  have h := norm_deriv_le_of_forall_mem_sphere_norm_le (c := u) (R := 1 / (D : ℝ))
    (C := 259 * (1 + D)) (f := LSeries leechCoeff) hR
    (diffContOnCl_of_re analytic_leech hR (by linarith))
    (fun v hv => norm_leech_le_gen hD (by
      have := re_ge_of_dist (mem_sphere.mp hv).le
      linarith))
  refine h.trans_eq ?_
  field_simp

theorem norm_deriv2_leech_le_gen {D : ℕ} (hD : 0 < D) {z : ℂ} (hz : 12 + 3 / (D : ℝ) ≤ z.re) :
    ‖deriv (deriv (LSeries leechCoeff)) z‖ ≤ 259 * (1 + D) * D * D := by
  have hD' : (0 : ℝ) < D := by exact_mod_cast hD
  have hR : (0 : ℝ) < 1 / (D : ℝ) := by positivity
  have e3 : 3 / (D : ℝ) = 2 / D + 1 / D := by ring
  have h := norm_deriv_le_of_forall_mem_sphere_norm_le (c := z) (R := 1 / (D : ℝ))
    (C := 259 * (1 + D) * D) (f := deriv (LSeries leechCoeff)) hR
    (diffContOnCl_of_re analytic_leech.deriv hR (by
      have : (0 : ℝ) < 2 / (D : ℝ) := by positivity
      linarith))
    (fun v hv => norm_deriv_leech_le_gen hD (by
      have := re_ge_of_dist (mem_sphere.mp hv).le
      linarith))
  refine h.trans_eq ?_
  field_simp

/-! ### 2. τ(n) for n ≤ 100 and the tail of L(Δ, s) after any Nt -/

/-- τ(1), …, τ(100). -/
def tauList100 : List ℤ :=
  [1, -24, 252, -1472, 4830, -6048, -16744, 84480, -113643, -115920, 534612, -370944, -577738,
   401856, 1217160, 987136, -6905934, 2727432, 10661420, -7109760, -4219488, -12830688, 18643272,
   21288960, -25499225, 13865712, -73279080, 24647168, 128406630, -29211840, -52843168,
   -196706304, 134722224, 165742416, -80873520, 167282496, -182213314, -255874080, -145589976,
   408038400, 308120442, 101267712, -17125708, -786948864, -548895690, -447438528, 2687348496,
   248758272, -1696965207, 611981400, -1740295368, 850430336, -1596055698, 1758697920,
   2582175960, -1414533120, 2686677840, -3081759120, -5189203740, -1791659520, 6956478662,
   1268236032, 1902838392, 2699296768, -2790474540, -3233333376, -15481826884, 10165534848,
   4698104544, 1940964480, 9791485272, -9600560640, 1463791322, 4373119536, -6425804700,
   -15693610240, -8951543328, 3494159424, 38116845680, 4767866880, 1665188361, -7394890608,
   -29335099668, 6211086336, -33355661220, 411016992, 32358470760, 45164021760, -24992917110,
   13173496560, 9673645072, -27442896384, -13316478336, -64496363904, 51494658600, -49569988608,
   75013568546, 40727164968, -60754911516, 37534859200]

def tauZ' (n : ℕ) : ℤ := tauList100.getD (n - 1) 0

def tauCheck' (n : ℕ) : Bool :=
  decide (762048 * tauZ' n
    = 65520 * (sigma 11 n : ℤ) + 696528 * (sigma 5 n : ℤ)
      - 691 * 254016 * (conv5 n : ℤ))

theorem tauCheck'_a : (List.range' 1 60).all tauCheck' = true := by decide +kernel
theorem tauCheck'_b : (List.range' 61 20).all tauCheck' = true := by decide +kernel
theorem tauCheck'_c : (List.range' 81 20).all tauCheck' = true := by decide +kernel

theorem tau_eq' {n : ℕ} (h1 : 1 ≤ n) (h100 : n ≤ 100) : tau n = (tauZ' n : ℂ) := by
  have hc : tauCheck' n = true := by
    rcases (show n < 61 ∨ (61 ≤ n ∧ n < 81) ∨ 81 ≤ n by omega) with h | h | h
    · exact List.all_eq_true.mp tauCheck'_a n (by rw [List.mem_range'_1]; omega)
    · exact List.all_eq_true.mp tauCheck'_b n (by rw [List.mem_range'_1]; omega)
    · exact List.all_eq_true.mp tauCheck'_c n (by rw [List.mem_range'_1]; omega)
  have hz := of_decide_eq_true hc
  have hC := congrArg (fun z : ℤ => (z : ℂ)) hz
  push_cast at hC
  have h := tau_formula (n := n) h1
  linear_combination (691 / 762048 : ℂ) * h - (1 / 762048 : ℂ) * hC

theorem norm_tau_tail_gen {Nt : ℕ} (hNt : 1 ≤ Nt) {s : ℂ} (hs : 12 ≤ s.re) :
    ‖LSeries tau s - ∑ n ∈ range (Nt + 1), term tau s n‖ ≤ 6 / (25 * (Nt : ℝ) ^ 5) := by
  have hNtR : (1 : ℝ) ≤ Nt := by exact_mod_cast hNt
  have hsum : LSeriesSummable tau s := tau_LSeriesSummable (by linarith)
  have hsn : Summable (fun n => ‖term tau s n‖) := Summable.norm hsum
  have hsn' : Summable (fun i => ‖term tau s (i + (Nt + 1))‖) :=
    (summable_nat_add_iff (f := fun n => ‖term tau s n‖) (Nt + 1)).mpr hsn
  have e : LSeries tau s - ∑ n ∈ range (Nt + 1), term tau s n
      = ∑' i, term tau s (i + (Nt + 1)) := by
    rw [LSeries, ← Summable.sum_add_tsum_nat_add (Nt + 1) hsum, add_sub_cancel_left]
  rw [e]
  refine (norm_tsum_le_tsum_norm hsn').trans ?_
  refine Real.tsum_le_of_sum_range_le (fun n => norm_nonneg _) fun M => ?_
  set g : ℕ → ℝ := fun i => 6 / 5 * (1 / (5 * ((i : ℝ) + Nt) ^ 5)) with hg
  have h : ∀ i ∈ range M, ‖term tau s (i + (Nt + 1))‖ ≤ g i - g (i + 1) := by
    intro i _
    have hn : i + (Nt + 1) ≠ 0 := by omega
    have hx : (1 : ℝ) ≤ ((i + (Nt + 1) : ℕ) : ℝ) := by exact_mod_cast (by omega : 1 ≤ i + (Nt + 1))
    have hx0 : (0 : ℝ) < ((i + (Nt + 1) : ℕ) : ℝ) := lt_of_lt_of_le one_pos hx
    have h1 : ‖term tau s (i + (Nt + 1))‖ ≤ 6 / 5 * (1 / ((i + (Nt + 1) : ℕ) : ℝ) ^ 6) := by
      rw [term_of_ne_zero hn, norm_div, Complex.norm_natCast_cpow_of_pos (by omega)]
      have hp : ((i + (Nt + 1) : ℕ) : ℝ) ^ (12 : ℕ) ≤ ((i + (Nt + 1) : ℕ) : ℝ) ^ s.re := by
        rw [← Real.rpow_natCast]
        exact Real.rpow_le_rpow_of_exponent_le hx (by exact_mod_cast hs)
      refine (div_le_div₀ (by positivity) (norm_tau_le (n := i + (Nt + 1)) (by omega))
        (by positivity) hp).trans_eq ?_
      have : ((i + (Nt + 1) : ℕ) : ℝ) ≠ 0 := hx0.ne'
      field_simp
    have h2 := tail_step (m := (i : ℝ) + Nt) (by positivity)
    have e1 : (i : ℝ) + Nt + 1 = ((i + (Nt + 1) : ℕ) : ℝ) := by push_cast; ring
    have e2 : ((i + 1 : ℕ) : ℝ) + Nt = ((i + (Nt + 1) : ℕ) : ℝ) := by push_cast; ring
    rw [e1] at h2
    refine h1.trans ?_
    simp only [hg]
    rw [e2, ← mul_sub]
    exact mul_le_mul_of_nonneg_left h2 (by norm_num)
  refine (sum_le_sum h).trans ?_
  rw [sum_range_sub']
  have h0 : (0 : ℝ) ≤ g M := by simp only [hg]; positivity
  have h00 : g 0 = 6 / (25 * (Nt : ℝ) ^ 5) := by
    simp only [hg, Nat.cast_zero, zero_add]
    ring
  linarith

theorem sum_term_tau_gen {Nt : ℕ} (hNt : Nt ≤ 100) (s : ℂ) :
    ∑ n ∈ range (Nt + 1), term tau s n
      = ∑ n ∈ Finset.Ico 1 (Nt + 1), (tauZ' n : ℂ) * (n : ℂ) ^ (-s) := by
  rw [range_eq_Ico, sum_eq_sum_Ico_succ_bot (by omega : 0 < Nt + 1), term_zero, zero_add]
  refine sum_congr rfl fun n hn => ?_
  rw [Finset.mem_Ico] at hn
  rw [term_of_ne_zero (by omega), tau_eq' hn.1 (by omega), Complex.cpow_neg, div_eq_mul_inv]

/-! ### 3. Euler–Maclaurin of order 10 with any cut N -/

/-- The corrections of `emMain w N 10` divided by `N^(-w)`. -/
noncomputable def corrN (w : ℂ) (N : ℕ) : ℂ :=
  poch w 1 / (N : ℂ) ^ 1 / 12 - poch w 3 / (N : ℂ) ^ 3 / 720 + poch w 5 / (N : ℂ) ^ 5 / 30240
    - poch w 7 / (N : ℂ) ^ 7 / 1209600 + poch w 9 / (N : ℂ) ^ 9 / 47900160

theorem emTerm_eqN {N : ℕ} (hN : 0 < N) (w : ℂ) (j : ℕ) :
    emTerm w N j = (N : ℂ) ^ (-w) *
      (poch w j * (bernoulli (j + 1) : ℂ) / (j + 1).factorial / (N : ℂ) ^ j) := by
  unfold emTerm
  have hN0 : (N : ℂ) ≠ 0 := by exact_mod_cast hN.ne'
  rw [Complex.cpow_sub _ _ hN0, Complex.cpow_natCast]
  ring

theorem emMain_eqN {N : ℕ} (hN : 0 < N) (w : ℂ) :
    emMain w N 10 = (∑ n ∈ Finset.Ico (1 : ℕ) N, (n : ℂ) ^ (-w))
      + (N : ℂ) * (N : ℂ) ^ (-w) / (w - 1) + (N : ℂ) ^ (-w) / 2 + (N : ℂ) ^ (-w) * corrN w N := by
  obtain ⟨b2, b3, b4, b5, b6, b7, b8, b9, b10⟩ := bernoulli_small
  have hN0 : (N : ℂ) ≠ 0 := by exact_mod_cast hN.ne'
  have h1 : (N : ℂ) ^ (1 - w) = (N : ℂ) * (N : ℂ) ^ (-w) := by
    rw [sub_eq_add_neg, Complex.cpow_add _ _ hN0, Complex.cpow_one]
  have h2 : ∑ j ∈ Finset.Ico 1 10, emTerm w N j = (N : ℂ) ^ (-w) * corrN w N := by
    simp only [emTerm_eqN hN]
    rw [← mul_sum]
    congr 1
    rw [Finset.sum_Ico_eq_sum_range]
    simp only [show 10 - 1 = 9 by norm_num, sum_range_succ, sum_range_zero, Nat.reduceAdd,
      b2, b3, b4, b5, b6, b7, b8, b9, b10, corrN, Nat.factorial]
    push_cast
    ring
  unfold emMain
  rw [h1, h2]

/-- Rational form of the remainder bound, order 10, cut N, using `1 + e ≤ Re w`. -/
def emNumG (M : ℕ) : ℕ := (∏ i ∈ range 10, (M + i)) * 5
def emDenG (N e : ℕ) : ℕ := 66 * Nat.factorial 10 * N ^ (10 + e) * (10 + e)

theorem norm_zeta_sub_emMainG {w : ℂ} {N e : ℕ} (hN : 1 ≤ N) (hw : 1 + (e : ℝ) ≤ w.re)
    (hw1 : w ≠ 1) {M : ℕ} (hM : ‖w‖ ≤ M) :
    ‖riemannZeta w - emMain w N 10‖ ≤ (emNumG M : ℝ) / emDenG N e := by
  have h := norm_riemannZeta_sub_emMain_le (N := N) (m := 5) hN (by norm_num)
    (w := w) (by push_cast; have : (0 : ℝ) ≤ e := Nat.cast_nonneg e; linarith) hw1
  rw [show (2 * 5 : ℕ) = 10 by norm_num] at h
  refine h.trans ?_
  have hNR : (1 : ℝ) ≤ N := by exact_mod_cast hN
  have hB : |(bernoulli 10 : ℝ)| = 5 / 66 := by
    rw [bernoulli_small.2.2.2.2.2.2.2.2]
    norm_num
  have h1 : (N : ℝ) ^ (1 - w.re - 2 * ((5 : ℕ) : ℝ)) ≤ (1 : ℝ) / (N : ℝ) ^ (10 + e) := by
    refine (Real.rpow_le_rpow_of_exponent_le (y := 1 - w.re - 2 * ((5 : ℕ) : ℝ))
      (z := -((10 + e : ℕ) : ℝ)) hNR (by push_cast; linarith)).trans_eq ?_
    rw [Real.rpow_neg (by positivity), Real.rpow_natCast, one_div]
  have h2 : (N : ℝ) ^ (1 - w.re - 2 * ((5 : ℕ) : ℝ)) / (w.re + 2 * ((5 : ℕ) : ℝ) - 1)
      ≤ (1 : ℝ) / (N : ℝ) ^ (10 + e) / (10 + e) :=
    div_le_div₀ (by positivity) h1 (by positivity) (by push_cast; linarith)
  have h3 := norm_poch_le hM 10
  rw [hB]
  have h4 : 0 ≤ (N : ℝ) ^ (1 - w.re - 2 * ((5 : ℕ) : ℝ)) / (w.re + 2 * ((5 : ℕ) : ℝ) - 1) :=
    div_nonneg (Real.rpow_nonneg (by positivity) _) (by push_cast; linarith)
  refine (mul_le_mul (div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_right h3 (by norm_num)) (by positivity)) h2 h4
    (by positivity)).trans_eq ?_
  unfold emNumG emDenG
  have hN0 : (N : ℝ) ≠ 0 := by positivity
  have he0 : (10 + (e : ℝ)) ≠ 0 := by positivity
  push_cast
  field_simp

/-! ### 4. Balls -/

/-- Ball for poch w (j+1) / N^(j+1) from a ball for poch w j / N^j. -/
def qStep (p N : ℕ) (W Q : Ball) (j : ℕ) : Ball := divNat (mul p Q (add W (ofInt p j))) N

theorem mem_qStep {p N : ℕ} (hN : 0 < N) {W Q : Ball} {w : ℂ} (hW : Mem p W w) {j : ℕ}
    (hQ : Mem p Q (poch w j / (N : ℂ) ^ j)) :
    Mem p (qStep p N W Q j) (poch w (j + 1) / (N : ℂ) ^ (j + 1)) := by
  have h := (hQ.mul (hW.add (mem_ofInt p (j : ℤ)))).divNat hN
  have hN0 : (N : ℂ) ≠ 0 := by exact_mod_cast hN.ne'
  rw [Int.cast_natCast] at h
  have e : poch w (j + 1) / (N : ℂ) ^ (j + 1) = poch w j / (N : ℂ) ^ j * (w + (j : ℂ)) / (N : ℂ) := by
    rw [poch_succ, pow_succ]
    field_simp
  rw [e]
  exact h

def corrBallN (p N : ℕ) (W : Ball) : Ball :=
  force (divNat W N) fun q1 =>
  force (qStep p N W q1 1) fun q2 =>
  force (qStep p N W q2 2) fun q3 =>
  force (qStep p N W q3 3) fun q4 =>
  force (qStep p N W q4 4) fun q5 =>
  force (qStep p N W q5 5) fun q6 =>
  force (qStep p N W q6 6) fun q7 =>
  force (qStep p N W q7 7) fun q8 =>
  force (qStep p N W q8 8) fun q9 =>
    add (add (add (add (divNat q1 12) (neg p (divNat q3 720))) (divNat q5 30240))
      (neg p (divNat q7 1209600))) (divNat q9 47900160)

theorem mem_corrBallN {p N : ℕ} (hN : 0 < N) {W : Ball} {w : ℂ} (h : Mem p W w) :
    Mem p (corrBallN p N W) (corrN w N) := by
  have h1 : Mem p (divNat W N) (poch w 1 / (N : ℂ) ^ 1) := by
    simpa [poch] using h.divNat hN
  have h2 := mem_qStep hN h h1
  have h3 := mem_qStep hN h h2
  have h4 := mem_qStep hN h h3
  have h5 := mem_qStep hN h h4
  have h6 := mem_qStep hN h h5
  have h7 := mem_qStep hN h h6
  have h8 := mem_qStep hN h h7
  have h9 := mem_qStep hN h h8
  unfold corrBallN corrN
  simp only [force_eq]
  have d1 := h1.divNat (m := 12) (by norm_num)
  have d3 := mem_neg (h3.divNat (m := 720) (by norm_num))
  have d5 := h5.divNat (m := 30240) (by norm_num)
  have d7 := mem_neg (h7.divNat (m := 1209600) (by norm_num))
  have d9 := h9.divNat (m := 47900160) (by norm_num)
  have := (((d1.add d3).add d5).add d7).add d9
  simp only [Nat.cast_ofNat, ← sub_eq_add_neg] at this
  exact this

/-- Ball for `emMain w N 10`, `g n` enclosing n^(-w), w = (a + b i)/d. -/
def emBallN (p N : ℕ) (a b : ℤ) (d : ℕ) (g : ℕ → Ball) : Ball :=
  add (add (add (sumB g (N - 1)) (mul p (mul p (ofInt p N) (g N)) (invBall p a b d)))
    (divNat (g N) 2)) (mul p (g N) (corrBallN p N (ofFrac p a b d)))

theorem mem_emBallN {p N : ℕ} (hN : 0 < N) (a b : ℤ) {d : ℕ} (hd : 0 < d)
    (hq : 0 < (a - (d : ℤ)) * (a - d) + b * b) {w : ℂ}
    (hw : w = ((a : ℂ) + (b : ℂ) * I) / (d : ℂ)) {g : ℕ → Ball}
    (hg : ∀ n, 1 ≤ n → n ≤ N → Mem p (g n) ((n : ℂ) ^ (-w))) :
    Mem p (emBallN p N a b d g) (emMain w N 10) := by
  rw [emMain_eqN hN]
  have hNN := hg N hN le_rfl
  have hS := mem_sumB (p := p) (g := g) (z := fun n => (n : ℂ) ^ (-w)) (N - 1)
    (fun n h1 h2 => hg n h1 (by omega))
  rw [Nat.sub_add_cancel hN] at hS
  have hI := mem_invBall p a b hd hq
  rw [← hw] at hI
  have hF := mem_ofFrac p a b hd
  rw [← hw] at hF
  have h2 := hNN.divNat (m := 2) (by norm_num)
  have h3 := mem_ofInt p (N : ℤ)
  have := ((hS.add ((h3.mul hNN).mul hI)).add h2).add (hNN.mul (mem_corrBallN hN hF))
  simp only [Int.cast_natCast, Nat.cast_ofNat, ← div_eq_mul_inv] at this
  exact this

/-- Ball for the Leech series at s = w + 11, w = (a + b i)/d, `g n` enclosing n^(-w). -/
def zBallN (p N Nt Ms Mw : ℕ) (a b : ℤ) (d : ℕ) (g : ℕ → Ball) : Ball :=
  let gs : ℕ → Ball := fun n => divNat (g n) (n ^ 11)
  force (widen p (emBallN p N (a + 11 * d) b d gs) (emNumG Ms) (emDenG N 11)) fun A =>
  force (widen p (emBallN p N a b d g) (emNumG Mw) (emDenG N 0)) fun B =>
  force (widen p (sumB (fun n => mul p (ofInt p (tauZ' n)) (gs n)) Nt) 6 (25 * Nt ^ 5)) fun T =>
    mul p (ofFrac p 65520 0 691) (add (mul p A B) (neg p T))

theorem norm_le_of_parts {z : ℂ} {u v : ℤ} {d M : ℕ} (hd : 0 < d)
    (hz : z = ((u : ℂ) + (v : ℂ) * I) / (d : ℂ)) (hM : u.natAbs + v.natAbs ≤ M * d) :
    ‖z‖ ≤ M := by
  have hdR : (0 : ℝ) < d := by exact_mod_cast hd
  have hdC : (d : ℂ) ≠ 0 := by exact_mod_cast hd.ne'
  have h1 : ‖(u : ℂ) + (v : ℂ) * I‖ ≤ (u.natAbs : ℝ) + v.natAbs := by
    refine (norm_add_le _ _).trans ?_
    rw [norm_mul, Complex.norm_I, mul_one, Complex.norm_intCast, Complex.norm_intCast,
      Nat.cast_natAbs, Nat.cast_natAbs, Int.cast_abs, Int.cast_abs]
  have h2 : ((u.natAbs : ℝ) + v.natAbs) ≤ (M : ℝ) * d := by exact_mod_cast hM
  rw [hz, norm_div, Complex.norm_natCast, div_le_iff₀ hdR]
  linarith

theorem mem_zBallN {p N Nt Ms Mw : ℕ} (hN : 0 < N) (hNt : 1 ≤ Nt) (hNt100 : Nt ≤ 100)
    (hNtN : Nt ≤ N) (a b : ℤ) {d : ℕ} (hd : 0 < d) {w : ℂ}
    (hw : w = ((a : ℂ) + (b : ℂ) * I) / (d : ℂ)) (hre : 1 < w.re)
    (hq : 0 < (a - (d : ℤ)) * (a - d) + b * b)
    (hq' : 0 < (a + 11 * d - (d : ℤ)) * (a + 11 * d - d) + b * b)
    (hMw : a.natAbs + b.natAbs ≤ Mw * d) (hMs : (a + 11 * d).natAbs + b.natAbs ≤ Ms * d)
    {g : ℕ → Ball} (hg : ∀ n, 1 ≤ n → n ≤ N → Mem p (g n) ((n : ℂ) ^ (-w))) :
    Mem p (zBallN p N Nt Ms Mw a b d g) (LSeries leechCoeff (w + 11)) := by
  set s : ℂ := w + 11 with hs
  have hsre : s.re = w.re + 11 := by simp [hs]
  have hdC : (d : ℂ) ≠ 0 := by exact_mod_cast hd.ne'
  have hs' : s = (((a + 11 * d : ℤ) : ℂ) + (b : ℂ) * I) / (d : ℂ) := by
    rw [hs, hw, div_add' _ _ _ hdC]
    push_cast
    ring
  have hgs : ∀ n, 1 ≤ n → n ≤ N → Mem p (divNat (g n) (n ^ 11)) ((n : ℂ) ^ (-s)) := by
    intro n h1 h2
    have h := (hg n h1 h2).divNat (m := n ^ 11) (pow_pos (by omega) _)
    have hn0 : (n : ℂ) ≠ 0 := by exact_mod_cast (by omega : n ≠ 0)
    have e : (n : ℂ) ^ (-s) = (n : ℂ) ^ (-w) / ((n ^ 11 : ℕ) : ℂ) := by
      rw [hs, neg_add, ← sub_eq_add_neg, Complex.cpow_sub _ _ hn0,
        show (11 : ℂ) = ((11 : ℕ) : ℂ) by norm_num, Complex.cpow_natCast, Nat.cast_pow]
    rw [e]
    exact h
  have hA := mem_emBallN (p := p) hN (a + 11 * d) b hd hq' hs' hgs
  have hB := mem_emBallN (p := p) hN a b hd hq hw hg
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
  have hT := mem_sumB (p := p) (g := fun n => mul p (ofInt p (tauZ' n)) (divNat (g n) (n ^ 11)))
    (z := fun n => (tauZ' n : ℂ) * (n : ℂ) ^ (-s)) Nt
    (fun n h1 h2 => (mem_ofInt p (tauZ' n)).mul (hgs n h1 (by omega)))
  have eT := norm_tau_tail_gen hNt (s := s) (by rw [hsre]; linarith)
  rw [sum_term_tau_gen hNt100] at eT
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
  unfold zBallN
  simp only [force_eq]
  rw [e]
  exact hfin

/-! ### 5. The recipe for n^(-w), n ≤ 750 -/

/-- n = 1, …, 750: `.prime L` with L a candidate for 2^100 log n (checked by `logOK` inside
`powsGo`), `.comp i j` for n = (i+1)(j+1). -/
def stepsAll : List Step :=
  [.one, .prime 878668439483319573618263538048, .prime 1392656527148238076282643469648,
   .comp 1 1, .prime 2040204935727155851823815479648, .comp 1 2,
   .prime 2466734168440171253090038148338, .comp 1 3, .comp 2 2, .comp 1 4,
   .prime 3039693381847288302164995184975, .comp 1 5, .prime 3251459592541128377103044964679,
   .comp 1 6, .comp 2 4, .comp 1 7, .prime 3591524596167491333684393963896, .comp 1 8,
   .prime 3732519839275733294953440093925, .comp 1 9, .comp 2 6, .comp 1 10,
   .prime 3974711124834728131338879231157, .comp 1 11, .comp 4 4, .comp 1 12, .comp 2 8,
   .comp 1 13, .prime 4268554580028367704383448539316, .comp 1 14,
   .prime 4353095940941655174166834606298, .comp 1 15, .comp 2 10, .comp 1 16, .comp 4 6,
   .comp 1 17, .prime 4577382259338316337494399270848, .comp 1 18, .comp 2 12, .comp 1 19,
   .prime 4707511859348502140355184273011, .comp 1 20, .prime 4767887584237430273566875500739,
   .comp 1 21, .comp 2 14, .comp 1 22, .prime 4880641918275033676430984110992, .comp 1 23,
   .comp 6 6, .comp 1 24, .comp 2 16, .comp 1 25, .prime 5032942927295632721523538058997,
   .comp 1 26, .comp 4 10, .comp 1 27, .comp 2 18, .comp 1 28,
   .prime 5168892788220165535408105994992, .comp 1 29, .prime 5211151721381838790115162059511,
   .comp 1 30, .comp 2 20, .comp 1 31, .comp 4 12, .comp 1 32,
   .prime 5330081122746164240121608038515, .comp 1 33, .comp 2 22, .comp 1 34,
   .prime 5403588704712218595746715665093, .comp 1 35, .prime 5438803485826631694227466264857,
   .comp 1 36, .comp 2 24, .comp 1 37, .comp 6 10, .comp 1 38,
   .prime 5538933192845767745540834361339, .comp 1 39, .comp 2 26, .comp 1 40,
   .prime 5601545948786231382879182216989, .comp 1 41, .comp 4 16, .comp 1 42, .comp 2 28,
   .comp 1 43, .prime 5690022588297207697527782739180, .comp 1 44, .comp 6 12, .comp 1 45,
   .comp 2 30, .comp 1 46, .comp 4 18, .comp 1 47, .prime 5799135117770483885130179978442,
   .comp 1 48, .comp 2 32, .comp 1 49, .prime 5850360293299438841062860674043, .comp 1 50,
   .prime 5875216983824472145679351752752, .comp 1 51, .comp 2 34, .comp 1 52,
   .prime 5923514276769412965918803206540, .comp 1 53, .prime 5946989958787206868643508969150,
   .comp 1 54, .comp 2 36, .comp 1 55, .prime 5992676005902318641675002899046, .comp 1 56,
   .comp 4 22, .comp 1 57, .comp 2 38, .comp 1 58, .comp 6 16, .comp 1 59, .comp 10 10,
   .comp 1 60, .comp 2 40, .comp 1 61, .comp 4 24, .comp 1 62,
   .prime 6140736667767071021913854919202, .comp 1 63, .comp 2 42, .comp 1 64,
   .prime 6180046812986997042884472194119, .comp 1 65, .comp 6 18, .comp 1 66, .comp 2 44,
   .comp 1 67, .prime 6236816773737462347851198629470, .comp 1 68,
   .prime 6255188843143673316874918369572, .comp 1 69, .comp 2 46, .comp 1 70, .comp 10 12,
   .comp 1 71, .comp 4 28, .comp 1 72, .comp 2 48, .comp 1 73,
   .prime 6343255538241592517882107346503, .comp 1 74, .prime 6360157796651431688650893127419,
   .comp 1 75, .comp 2 50, .comp 1 76, .comp 4 30, .comp 1 77,
   .prime 6409553030051249871953792901588, .comp 1 78, .comp 2 52, .comp 1 79, .comp 6 22,
   .comp 1 80, .prime 6457095499465356316538651089250, .comp 1 81, .comp 2 54, .comp 1 82,
   .prime 6487827928274463726442593740206, .comp 1 83, .comp 12 12, .comp 1 84, .comp 2 56,
   .comp 1 85, .prime 6532573182916198837097839365620, .comp 1 86, .comp 4 34, .comp 1 87,
   .comp 2 58, .comp 1 88, .prime 6575792730389430533157320463847, .comp 1 89,
   .prime 6589877881968792633604204608514, .comp 1 90, .comp 2 60, .comp 1 91, .comp 4 36,
   .comp 1 92, .comp 10 16, .comp 1 93, .comp 2 62, .comp 1 94,
   .prime 6658047563626090407276282750050, .comp 1 95, .prime 6671252376780492144816568423982,
   .comp 1 96, .comp 2 64, .comp 1 97, .prime 6697256377862730798407535981757, .comp 1 98,
   .prime 6710061038252985411823559864616, .comp 1 99, .comp 2 66, .comp 1 100, .comp 6 28,
   .comp 1 101, .comp 4 40, .comp 1 102, .comp 2 68, .comp 1 103, .comp 10 18, .comp 1 104,
   .prime 6784286175237267157665694098851, .comp 1 105, .comp 2 70, .comp 1 106, .comp 4 42,
   .comp 1 107, .comp 6 30, .comp 1 108, .comp 2 72, .comp 1 109, .comp 12 16, .comp 1 110,
   .prime 6854404541628557997646525301343, .comp 1 111, .comp 2 74, .comp 1 112,
   .prime 6876941145868443685461628287747, .comp 1 113, .prime 6888060959278869143660972500328,
   .comp 1 114, .comp 2 76, .comp 1 115, .prime 6910012167529719704818518970387, .comp 1 116,
   .comp 4 46, .comp 1 117, .comp 2 78, .comp 1 118, .prime 6942242308734000654658092581079,
   .comp 1 119, .prime 6952806124869380820857518834424, .comp 1 120, .comp 2 80, .comp 1 121,
   .comp 4 48, .comp 1 122, .comp 12 18, .comp 1 123, .comp 2 82, .comp 1 124,
   .prime 7004343734823240139731567991814, .comp 1 125, .comp 10 22, .comp 1 126, .comp 2 84,
   .comp 1 127, .prime 7034289629729538628227836114767, .comp 1 128, .comp 6 36, .comp 1 129,
   .comp 2 86, .comp 1 130, .prime 7063544403454291919654177778020, .comp 1 131, .comp 4 52,
   .comp 1 132, .comp 2 88, .comp 1 133, .prime 7092139238455976733816509814339, .comp 1 134,
   .prime 7101529285838013599431128211137, .comp 1 135, .comp 2 90, .comp 1 136, .comp 4 54,
   .comp 1 137, .prime 7129289167412449511206659307316, .comp 1 138, .comp 2 92, .comp 1 139,
   .prime 7147463680880562730993071838641, .comp 1 140, .prime 7156454148354045727455596398840,
   .comp 1 141, .comp 2 94, .comp 1 142, .comp 6 40, .comp 1 143, .comp 16 16, .comp 1 144,
   .comp 2 96, .comp 1 145, .prime 7200474217220433175568954485057, .comp 1 146, .comp 4 58,
   .comp 1 147, .comp 2 98, .comp 1 148, .comp 12 22, .comp 1 149, .comp 6 42, .comp 1 150,
   .comp 2 100, .comp 1 151, .comp 4 60, .comp 1 152, .prime 7259641984644594057971952067054,
   .comp 1 153, .comp 2 102, .comp 1 154, .prime 7276051930309742958815720044878, .comp 1 155,
   .prime 7284177923521592064270192430112, .comp 1 156, .comp 2 104, .comp 1 157,
   .prime 7300275290310949802089011206386, .comp 1 158, .comp 10 28, .comp 1 159, .comp 2 106,
   .comp 1 160, .comp 16 18, .comp 1 161, .comp 4 64, .comp 1 162, .comp 2 108, .comp 1 163,
   .comp 6 46, .comp 1 164, .prime 7355058841141973016642691017465, .comp 1 165, .comp 2 110,
   .comp 1 166, .comp 4 66, .comp 1 167, .prime 7377831620039243595341126873299, .comp 1 168,
   .comp 2 112, .comp 1 169, .comp 10 30, .comp 1 170, .comp 6 48, .comp 1 171, .comp 2 114,
   .comp 1 172, .prime 7414900068229491916989760719314, .comp 1 173,
   .prime 7422185436559359675410532215352, .comp 1 174, .comp 2 116, .comp 1 175,
   .prime 7436631753591228300700658750278, .comp 1 176, .comp 4 70, .comp 1 177, .comp 2 118,
   .comp 1 178, .prime 7457997157103346953923573046631, .comp 1 179, .comp 18 18, .comp 1 180,
   .comp 2 120, .comp 1 181, .comp 4 72, .comp 1 182, .prime 7485935491251262037763495616571,
   .comp 1 183, .comp 2 122, .comp 1 184, .comp 6 52, .comp 1 185,
   .prime 7506492437960012855894670409873, .comp 1 186, .comp 2 124, .comp 1 187, .comp 12 28,
   .comp 1 188, .prime 7526721334249581143717297231699, .comp 1 189, .comp 2 126, .comp 1 190,
   .prime 7540030124213355863264437939757, .comp 1 191, .comp 4 76, .comp 1 192, .comp 2 128,
   .comp 1 193, .prime 7559734934446593758569469293792, .comp 1 194, .comp 16 22, .comp 1 195,
   .comp 2 130, .comp 1 196, .comp 4 78, .comp 1 197, .prime 7585540417940595535395106130846,
   .comp 1 198, .comp 2 132, .comp 1 199, .prime 7598248801070027041533628037980, .comp 1 200,
   .comp 12 30, .comp 1 201, .comp 2 134, .comp 1 202, .comp 10 36, .comp 1 203,
   .prime 7623289627159257869470095623525, .comp 1 204, .comp 2 136, .comp 1 205, .comp 6 58,
   .comp 1 206, .comp 4 82, .comp 1 207, .comp 2 138, .comp 1 208,
   .prime 7653910695739869514394715606149, .comp 1 209, .prime 7659947138576277488530844312747,
   .comp 1 210, .comp 2 140, .comp 1 211, .comp 4 84, .comp 1 212, .comp 6 60, .comp 1 213,
   .comp 2 142, .comp 1 214, .prime 7689705561469334164205690193602, .comp 1 215,
   .prime 7695574324730513893994340845088, .comp 1 216, .comp 2 144, .comp 1 217, .comp 18 22,
   .comp 1 218, .prime 7713019333073050466374893638959, .comp 1 219, .comp 2 146, .comp 1 220,
   .prime 7724517376530310000296914638619, .comp 1 221, .comp 4 88, .comp 1 222, .comp 2 148,
   .comp 1 223, .prime 7741571229254003478791485633638, .comp 1 224, .comp 10 40, .comp 1 225,
   .comp 2 150, .comp 1 226, .comp 4 90, .comp 1 227, .prime 7763958576674905948115575576236,
   .comp 1 228, .comp 2 152, .comp 1 229, .prime 7775005710643349056798471919048, .comp 1 230,
   .prime 7780493384149456847851987233791, .comp 1 231, .comp 2 154, .comp 1 232,
   .prime 7791397972684305326178245789204, .comp 1 233, .comp 6 66, .comp 1 234, .comp 2 156,
   .comp 1 235, .comp 10 42, .comp 1 236, .comp 4 94, .comp 1 237, .comp 2 158, .comp 1 238,
   .prime 7823559966736868677908736527307, .comp 1 239, .comp 12 36, .comp 1 240, .comp 2 160,
   .comp 1 241, .comp 4 96, .comp 1 242, .prime 7844556729996462614887306270296, .comp 1 243,
   .comp 2 162, .comp 1 244, .prime 7854926117879411423039048148995, .comp 1 245, .comp 16 28,
   .comp 1 246, .comp 2 164, .comp 1 247, .comp 6 70, .comp 1 248,
   .prime 7875413846260969457927984063437, .comp 1 249, .comp 2 166, .comp 1 250,
   .prime 7885534862900758036338405045648, .comp 1 251, .comp 4 100, .comp 1 252, .comp 2 168,
   .comp 1 253, .prime 7900566469071507965944901667046, .comp 1 254, .comp 6 72, .comp 1 255,
   .comp 2 170, .comp 1 256, .comp 4 102, .comp 1 257, .comp 10 46, .comp 1 258, .comp 2 172,
   .comp 1 259, .prime 7930105295306426713677886514923, .comp 1 260,
   .prime 7934962200099398485329113040576, .comp 1 261, .comp 2 174, .comp 1 262, .comp 16 30,
   .comp 1 263, .comp 22 22, .comp 1 264, .comp 2 176, .comp 1 265, .comp 12 40, .comp 1 266,
   .comp 4 106, .comp 1 267, .comp 2 178, .comp 1 268, .comp 6 76, .comp 1 269,
   .prime 7977856726317652924086304711107, .comp 1 270, .comp 2 180, .comp 1 271, .comp 4 108,
   .comp 1 272, .prime 7991838308498366505452432935494, .comp 1 273, .comp 2 182, .comp 1 274,
   .comp 18 28, .comp 1 275, .comp 6 78, .comp 1 276, .comp 2 184, .comp 1 277,
   .prime 8014803621375960827378897240095, .comp 1 278, .comp 12 42, .comp 1 279, .comp 2 186,
   .comp 1 280, .prime 8028385722024496015599174781172, .comp 1 281, .comp 4 112, .comp 1 282,
   .comp 2 188, .comp 1 283, .prime 8041823840096363902428917373502, .comp 1 284,
   .prime 8046271741502627985230294880281, .comp 1 285, .comp 2 190, .comp 1 286, .comp 4 114,
   .comp 1 287, .prime 8059522565295398849261104131820, .comp 1 288, .comp 2 192, .comp 1 289,
   .comp 6 82, .comp 1 290, .comp 10 52, .comp 1 291, .comp 2 194, .comp 1 292,
   .prime 8081304039324946458701739543650, .comp 1 293, .comp 18 30, .comp 1 294, .comp 2 196,
   .comp 1 295, .prime 8094195512463395164679346451338, .comp 1 296, .comp 4 118, .comp 1 297,
   .comp 2 198, .comp 1 298, .prime 8106957203467594963241596936349, .comp 1 299,
   .prime 8111182709380864101318875321127, .comp 1 300, .comp 2 200, .comp 1 301, .comp 4 120,
   .comp 1 302, .prime 8123775368566462298171269829481, .comp 1 303, .comp 2 202, .comp 1 304,
   .comp 12 46, .comp 1 305, .prime 8136244163523359530142764024942, .comp 1 306, .comp 2 204,
   .comp 1 307, .prime 8144489074541423217667344516689, .comp 1 308,
   .prime 8148591507248874478889637922919, .comp 1 309, .comp 2 206, .comp 1 310, .comp 6 88,
   .comp 1 311, .comp 4 124, .comp 1 312, .comp 2 208, .comp 1 313, .comp 16 36, .comp 1 314,
   .prime 8172931146505351141826253540281, .comp 1 315, .comp 2 210, .comp 1 316, .comp 4 126,
   .comp 1 317, .comp 6 90, .comp 1 318, .comp 2 212, .comp 1 319,
   .prime 8192863170358214873205408973343, .comp 1 320, .prime 8196812240842417099241379487639,
   .comp 1 321, .comp 2 214, .comp 1 322, .prime 8204673665109023022398682564883, .comp 1 323,
   .comp 10 58, .comp 1 324, .comp 2 216, .comp 1 325, .prime 8216375138352831869828243833742,
   .comp 1 326, .comp 4 130, .comp 1 327, .comp 2 218, .comp 1 328,
   .prime 8227969584427597925488195449749, .comp 1 329, .prime 8231810952822359583593990298283,
   .comp 1 330, .comp 2 220, .comp 1 331, .comp 4 132, .comp 1 332, .comp 22 28, .comp 1 333,
   .comp 2 222, .comp 1 334, .comp 10 60, .comp 1 335, .prime 8254617875657508727594908032316,
   .comp 1 336, .comp 2 224, .comp 1 337, .prime 8262129901197533356315583336321, .comp 1 338,
   .comp 6 96, .comp 1 339, .comp 2 226, .comp 1 340, .prime 8273315126121365781992453132477,
   .comp 1 341, .comp 4 136, .comp 1 342, .comp 2 228, .comp 1 343, .comp 12 52, .comp 1 344,
   .prime 8288076871975176743917018353196, .comp 1 345, .comp 2 230, .comp 1 346, .comp 4 138,
   .comp 1 347, .comp 16 40, .comp 1 348, .comp 2 232, .comp 1 349,
   .prime 8306290555999605302337152813305, .comp 1 350, .comp 18 36, .comp 1 351, .comp 2 234,
   .comp 1 352, .comp 6 100, .comp 1 353, .prime 8320675398019832161924516694213, .comp 1 354,
   .comp 2 236, .comp 1 355, .comp 22 30, .comp 1 356, .comp 4 142, .comp 1 357, .comp 2 238,
   .comp 1 358, .prime 8338429898333160828139579203956, .comp 1 359, .comp 6 102, .comp 1 360,
   .comp 2 240, .comp 1 361, .comp 4 144, .comp 1 362, .prime 8352456604105039090783796537107,
   .comp 1 363, .comp 2 242, .comp 1 364, .comp 16 42, .comp 1 365,
   .prime 8362875708789697511294020165940, .comp 1 366, .comp 2 244, .comp 1 367, .comp 10 66,
   .comp 1 368, .prime 8373209874176263739212872071046, .comp 1 369, .comp 2 246, .comp 1 370,
   .prime 8380052809012849437751084390669, .comp 1 371, .comp 4 148, .comp 1 372, .comp 2 248,
   .comp 1 373, .comp 6 106, .comp 1 374]

/-! ### 6. The certificate -/

/-- Data of one zero certificate. Centre c = (A + B i)/D, step h = q/D = 1/Hd, radius r = 1/Rd,
distance δ = 1/Dd (sup bound on Re ≥ 12 + δ), value bound ε = 1/Ed, slope ball radius ηn/ηd,
slope modulus ≥ αn/αd, Euler–Maclaurin cut N, τ cut Nt, bounds ‖s‖ ≤ Ms, ‖s − 11‖ ≤ Mw. -/
structure ZeroCert where
  A : ℤ
  B : ℤ
  D : ℕ
  q : ℕ
  Hd : ℕ
  Rd : ℕ
  Dd : ℕ
  Ed : ℕ
  ηn : ℕ
  ηd : ℕ
  αn : ℕ
  αd : ℕ
  N : ℕ
  Nt : ℕ
  Ms : ℕ
  Mw : ℕ

/-- The bound on ‖Z″‖: 259 (1 + Dd) Dd². -/
def ZeroCert.M (C : ZeroCert) : ℕ := 259 * (1 + C.Dd) * C.Dd * C.Dd

/-- The rational side conditions. -/
def ZeroCert.shape (C : ZeroCert) : Bool :=
  decide (0 < C.D ∧ 0 < C.q ∧ C.q * C.Hd = C.D ∧ 0 < C.Rd ∧ 0 < C.Dd ∧ 0 < C.Ed ∧ 0 < C.ηd ∧
    0 < C.αd ∧ 1 ≤ C.Nt ∧ C.Nt ≤ 100 ∧ C.Nt ≤ C.N ∧ C.N ≤ stepsAll.length ∧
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

def valOKG (Ed : ℕ) (B : Ball) : Bool := decide (Ed * (B.x.natAbs + B.y.natAbs + B.r) ≤ 2 ^ 100)

def slopeBallG (Hd : ℕ) (B0 B1 : Ball) : Ball := mul 100 (add B1 (neg 100 B0)) (ofInt 100 Hd)

def slopeOKG (C : ZeroCert) (S : Ball) : Bool :=
  decide (C.ηd * S.r ≤ C.ηn * 2 ^ 100 ∧
    (C.αn * 2 ^ 100) ^ 2 ≤ (S.x.natAbs ^ 2 + S.y.natAbs ^ 2) * C.αd ^ 2)

/-- The certificate: side conditions, the two power tables, the two values of Z, and the
value and slope tests. -/
def certOK (C : ZeroCert) : Bool :=
  C.shape &&
  powsGo 100 30 (C.A - 11 * C.D) C.B C.D (stepsAll.take C.N) [] fun l0 =>
  powsGo 100 30 (C.A - 11 * C.D + C.q) C.B C.D (stepsAll.take C.N) [] fun l1 =>
  force (zBallN 100 C.N C.Nt C.Ms C.Mw (C.A - 11 * C.D) C.B C.D
    fun n => l0.getD (n - 1) ⟨0, 0, 0⟩) fun B0 =>
  force (zBallN 100 C.N C.Nt C.Ms C.Mw (C.A - 11 * C.D + C.q) C.B C.D
    fun n => l1.getD (n - 1) ⟨0, 0, 0⟩) fun B1 =>
  valOKG C.Ed B0 && slopeOKG C (slopeBallG C.Hd B0 B1)

theorem norm_value_leG {Ed : ℕ} (hEd : 0 < Ed) {B : Ball} {z : ℂ} (h : Mem 100 B z)
    (hv : valOKG Ed B = true) : ‖z‖ ≤ 1 / (Ed : ℝ) := by
  have h1 := h.norm_scaled_le
  have h2 := of_decide_eq_true hv
  have h3 : (Ed : ℝ) * ((B.x.natAbs + B.y.natAbs + B.r : ℕ) : ℝ) ≤ 2 ^ 100 := by
    exact_mod_cast h2
  have hE : (0 : ℝ) < Ed := by exact_mod_cast hEd
  rw [le_div_iff₀ hE]
  have h4 : ‖z‖ * Ed * 2 ^ 100 ≤ 1 * 2 ^ 100 := by nlinarith
  nlinarith

theorem slope_dataG (C : ZeroCert) (hηd : 0 < C.ηd) (hαd : 0 < C.αd) {S : Ball} {z : ℂ}
    (h : Mem 100 S z) (hv : slopeOKG C S = true) :
    ∃ a : ℂ, ‖z - a‖ ≤ (C.ηn : ℝ) / C.ηd ∧ (C.αn : ℝ) / C.αd ≤ ‖a‖ := by
  obtain ⟨hr, hm⟩ := of_decide_eq_true hv
  set v : ℂ := (S.x : ℂ) + (S.y : ℂ) * I with hv'
  have hS : (0 : ℝ) < 2 ^ 100 := by positivity
  have hSC : (2 ^ 100 : ℂ) ≠ 0 := pow_ne_zero _ two_ne_zero
  have hnS : ‖(2 ^ 100 : ℂ)‖ = 2 ^ 100 := by rw [norm_pow, Complex.norm_ofNat]
  have hηR : (0 : ℝ) < C.ηd := by exact_mod_cast hηd
  have hαR : (0 : ℝ) < C.αd := by exact_mod_cast hαd
  refine ⟨v / 2 ^ 100, ?_, ?_⟩
  · have h1 : ‖(z - v / 2 ^ 100) * 2 ^ 100‖ ≤ (S.r : ℝ) := by
      rw [sub_mul, div_mul_cancel₀ _ hSC]
      exact h
    rw [norm_mul, hnS] at h1
    have h2 : (C.ηd : ℝ) * S.r ≤ C.ηn * 2 ^ 100 := by exact_mod_cast hr
    rw [le_div_iff₀ hηR]
    have h3 : ‖z - v / 2 ^ 100‖ * C.ηd * 2 ^ 100 ≤ C.ηn * 2 ^ 100 := by nlinarith
    nlinarith
  · rw [norm_div, hnS, div_le_iff₀ hαR, div_mul_eq_mul_div, le_div_iff₀ hS]
    refine le_of_sq_le_sq ?_ (by positivity)
    have e : ‖v‖ ^ 2 = ((S.x.natAbs ^ 2 + S.y.natAbs ^ 2 : ℕ) : ℝ) := by
      rw [Complex.sq_norm, Complex.normSq_apply, Nat.cast_add, Nat.cast_pow, Nat.cast_pow,
        Nat.cast_natAbs, Nat.cast_natAbs, Int.cast_abs, Int.cast_abs, sq_abs, sq_abs, hv']
      simp [sq]
    have hm' : ((C.αn * 2 ^ 100 : ℕ) : ℝ) ^ 2
        ≤ ((S.x.natAbs ^ 2 + S.y.natAbs ^ 2 : ℕ) : ℝ) * (C.αd : ℝ) ^ 2 := by exact_mod_cast hm
    rw [mul_pow ‖v‖, e]
    have e3 : ((C.αn * 2 ^ 100 : ℕ) : ℝ) ^ 2 = (C.αn : ℝ) ^ 2 * (2 ^ 100) ^ 2 := by
      push_cast; ring
    linarith

theorem re_of_parts (u v : ℤ) (d : ℕ) : (((u : ℂ) + (v : ℂ) * I) / (d : ℂ)).re = (u : ℝ) / d := by
  have e : ((u : ℂ) + (v : ℂ) * I) / (d : ℂ) = (((u : ℝ) / d : ℝ) : ℂ) + (((v : ℝ) / d : ℝ) : ℂ) * I := by
    push_cast; ring
  rw [e, Complex.add_re, Complex.ofReal_re, Complex.re_ofReal_mul, Complex.I_re, mul_zero, add_zero]

theorem im_of_parts (u v : ℤ) (d : ℕ) : (((u : ℂ) + (v : ℂ) * I) / (d : ℂ)).im = (v : ℝ) / d := by
  have e : ((u : ℂ) + (v : ℂ) * I) / (d : ℂ) = (((u : ℝ) / d : ℝ) : ℂ) + (((v : ℝ) / d : ℝ) : ℂ) * I := by
    push_cast; ring
  rw [e, Complex.add_im, Complex.ofReal_im, Complex.im_ofReal_mul, Complex.I_im, mul_one, zero_add]

/-- **Generic zero certificate.** If `certOK C` holds, `LSeries leechCoeff` has exactly one zero in
the closed disk of centre (A + B i)/D and radius 1/Rd; it lies in the open disk and the series
converges there. -/
theorem zero_of_cert (C : ZeroCert) (hC : certOK C = true) :
    ∃ z : ℂ, ‖z - ((C.A : ℂ) + (C.B : ℂ) * I) / (C.D : ℂ)‖ < 1 / (C.Rd : ℝ) ∧
      LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z ∧
      ∀ y ∈ closedBall (((C.A : ℂ) + (C.B : ℂ) * I) / (C.D : ℂ)) (1 / (C.Rd : ℝ)),
        LSeries leechCoeff y = 0 → y = z := by
  unfold certOK at hC
  simp only [Bool.and_eq_true] at hC
  obtain ⟨hsh, hrest⟩ := hC
  unfold ZeroCert.shape at hsh
  obtain ⟨hD, hq, hqH, hRd, hDd, hEd, hηd, hαd, hNt1, hNt100, hNtN, hNsteps, hdisk, hstep,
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
  have hg0 : ∀ t : ℂ, Good 100 t [] := fun t i hi => by simp at hi
  obtain ⟨l0, g0, len0, k0⟩ := powsGo_spec (p := 100) (Ne := 30) (by norm_num) a0 C.B
    hD (t := w0) hw0 _ [] _ (hg0 w0) hrest
  obtain ⟨l1, g1, len1, k1⟩ := powsGo_spec (p := 100) (Ne := 30) (by norm_num) a1 C.B
    hD (t := w1) hw1 _ [] _ (hg0 w1) k0
  simp only [force_eq, Bool.and_eq_true] at k1
  have hlen : (stepsAll.take C.N).length = C.N := by
    rw [List.length_take]; omega
  rw [List.length_nil, Nat.zero_add, hlen] at len0 len1
  have get : ∀ (l : List Ball) (t : ℂ), Good 100 t l → l.length = C.N →
      ∀ n, 1 ≤ n → n ≤ C.N → Mem 100 (l.getD (n - 1) ⟨0, 0, 0⟩) ((n : ℂ) ^ (-t)) := by
    intro l t hg hl n h1 h2
    have := hg (n - 1) (by omega)
    rwa [Nat.sub_add_cancel h1] at this
  have hN : 0 < C.N := by omega
  have z0 := mem_zBallN (p := 100) hN hNt1 hNt100 hNtN a0 C.B hD hw0 hw0re hq0 hq0' hMw0 hMs0
    (get l0 w0 g0 len0)
  have z1 := mem_zBallN (p := 100) hN hNt1 hNt100 hNtN a1 C.B hD hw1 hw1re hq1 hq1' hMw1 hMs1
    (get l1 w1 g1 len1)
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
  have hval := norm_value_leG hEd z0 k1.1
  have hDsl : Mem 100 (slopeBallG C.Hd (zBallN 100 C.N C.Nt C.Ms C.Mw a0 C.B C.D
        fun n => l0.getD (n - 1) ⟨0, 0, 0⟩) (zBallN 100 C.N C.Nt C.Ms C.Mw a1 C.B C.D
        fun n => l1.getD (n - 1) ⟨0, 0, 0⟩))
      ((LSeries leechCoeff (c + h) + -LSeries leechCoeff c) * ((C.Hd : ℤ) : ℂ)) :=
    (z1.add (mem_neg z0)).mul (mem_ofInt 100 C.Hd)
  obtain ⟨a, ha, hα⟩ := slope_dataG C hηd hαd hDsl k1.2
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
