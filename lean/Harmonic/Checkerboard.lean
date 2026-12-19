/-
Harmonic.Checkerboard — exact 2D factorisation of the checkerboard lattice sum.  SocrateAI Lab, 19 Dec 2026.
Producer: Claude.  Not independently verified; no tier set.

c(n) = Σ_{x²+y²=n} (-1)^(x+y).  Then, for Re s > 1,
    Σ c(n) n^(-s) = -4 (1 - 2^(1-s)) ζ(s) L(s, χ₄).
HYPOTHESIS (explicit, not hidden): Jacobi's two-square theorem  r₂(n) = 4 Σ_{d|n} χ₄(d)  (n ≥ 1).  It is a classical published theorem
but is NOT in Mathlib (checked by grep), so it is an explicit hypothesis `jacobi` of the final theorem.  Everything else is proved here:
parity step c(n) = (-1)^n r₂(n) from the definitions, g(2m) = g(m), the 2-adic even/odd splitting, the Dirichlet convolution, the final identity.
-/
import Mathlib

open Complex LSeries

namespace Harmonic.Checkerboard

noncomputable section

/-- `r2 n` = number of `(x,y) ∈ ℤ²` with `x²+y² = n` (searched in the box `[-n,n]²`, which contains all solutions). -/
def sols (n : ℕ) : Finset (ℤ × ℤ) :=
  (Finset.Icc (-(n:ℤ)) n ×ˢ Finset.Icc (-(n:ℤ)) n).filter (fun p => p.1 ^ 2 + p.2 ^ 2 = (n:ℤ))

def r2 (n : ℕ) : ℕ := (sols n).card

/-- checkerboard coefficient `c n = Σ_{x²+y²=n} (-1)^(x+y)`. -/
def c (n : ℕ) : ℂ := ∑ p ∈ sols n, (-1 : ℂ) ^ (p.1 + p.2).natAbs

/-- the character χ₄ as a function `ℕ → ℂ`. -/
def chi4 (n : ℕ) : ℂ := ((ZMod.χ₄ (n : ZMod 4) : ℤ) : ℂ)

/-- parity step, from the definitions: `c n = (-1)^n r₂(n)`. -/
theorem c_eq (n : ℕ) : c n = (-1 : ℂ) ^ n * (r2 n : ℂ) := by
  unfold c r2
  rw [Finset.sum_congr rfl (g := fun _ => (-1 : ℂ) ^ n)]
  · simp [mul_comm]
  · intro p hp
    have h : p.1 ^ 2 + p.2 ^ 2 = (n : ℤ) := (Finset.mem_filter.mp hp).2
    have hpar : Even (p.1 + p.2).natAbs ↔ Even n := by
      rw [Int.natAbs_even, ← Int.even_coe_nat, ← h]
      simp [Int.even_add, Int.even_pow, parity_simps]
    by_cases he : Even n
    · rw [he.neg_one_pow, (hpar.mpr he).neg_one_pow]
    · rw [Nat.not_even_iff_odd] at he
      have : Odd (p.1 + p.2).natAbs := by
        rw [← Nat.not_even_iff_odd]; intro h2; exact (Nat.not_even_iff_odd.mpr he) (hpar.mp h2)
      rw [he.neg_one_pow, this.neg_one_pow]

/-- `g n = Σ_{d | n} χ₄(d)`. -/
def g (n : ℕ) : ℂ := ∑ d ∈ n.divisors, chi4 d

lemma chi4_even (d : ℕ) (hd : ¬ Odd d) : chi4 d = 0 := by
  unfold chi4
  have h := ZMod.χ₄_nat_eq_if_mod_four d
  rw [Nat.not_odd_iff_even] at hd
  have : d % 2 = 0 := Nat.even_iff.mp hd
  simp [h, this]

lemma g_eq_odd (n : ℕ) : g n = ∑ d ∈ n.divisors.filter Odd, chi4 d := by
  unfold g
  rw [Finset.sum_filter]
  refine Finset.sum_congr rfl (fun d _ => ?_)
  by_cases h : Odd d
  · simp [h]
  · simp [h, chi4_even d h]

/-- 2-adic step: `g(2m) = g(m)` for `m ≥ 1`. -/
theorem g_two_mul (m : ℕ) (hm : m ≠ 0) : g (2 * m) = g m := by
  rw [g_eq_odd, g_eq_odd]
  congr 1
  ext d
  simp only [Finset.mem_filter, Nat.mem_divisors]
  constructor
  · rintro ⟨⟨hd, _⟩, ho⟩
    have hc : Nat.Coprime d 2 := by
      rw [Nat.coprime_two_right]; exact ho
    exact ⟨⟨hc.dvd_of_dvd_mul_left hd, hm⟩, ho⟩
  · rintro ⟨⟨hd, _⟩, ho⟩
    exact ⟨⟨Dvd.dvd.mul_left hd 2, by omega⟩, ho⟩

lemma term_two_mul (s : ℂ) (k : ℕ) :
    term g s (2 * k) = term g s k / (2 : ℂ) ^ s := by
  rcases Nat.eq_zero_or_pos k with rfl | hk
  · simp [term]
  · rw [term_def, term_def, if_neg (by omega), if_neg hk.ne', g_two_mul k hk.ne']
    have h3 := Complex.natCast_mul_natCast_cpow 2 k s
    push_cast at h3 ⊢
    rw [h3]
    have : (2:ℂ) ^ s ≠ 0 := by simp
    field_simp

/-- convolution identity `g = 1 ⍟ χ₄` on `n ≠ 0`. -/
lemma g_eq_conv (n : ℕ) (hn : n ≠ 0) : g n = (LSeries.convolution (1 : ℕ → ℂ) chi4) n := by
  rw [LSeries.convolution_def]
  simp only [Pi.one_apply, one_mul]
  rw [Nat.sum_divisorsAntidiagonal (fun _ b => chi4 b)]
  unfold g
  exact (Nat.sum_div_divisors n (fun d => chi4 d)).symm

lemma L_g {s : ℂ} (hs : 1 < s.re) :
    LSeries g s = riemannZeta s * LSeries chi4 s := by
  have h1 : LSeriesSummable (1 : ℕ → ℂ) s := LSeriesSummable_one_iff.mpr hs
  have h2 : LSeriesSummable chi4 s := ZMod.LSeriesSummable_of_one_lt_re (fun a : ZMod 4 => ((ZMod.χ₄ a : ℤ) : ℂ)) hs
  rw [← LSeries_one_eq_riemannZeta hs, ← LSeries_convolution' h1 h2]
  exact LSeries_congr (fun {n} hn => g_eq_conv n hn) s

lemma summable_g {s : ℂ} (hs : 1 < s.re) : LSeriesSummable g s := by
  have h1 : LSeriesSummable (1 : ℕ → ℂ) s := LSeriesSummable_one_iff.mpr hs
  have h2 : LSeriesSummable chi4 s := ZMod.LSeriesSummable_of_one_lt_re (fun a : ZMod 4 => ((ZMod.χ₄ a : ℤ) : ℂ)) hs
  have := h1.convolution h2
  exact (LSeriesSummable_congr s (fun {n} hn => g_eq_conv n hn)).mpr this

lemma neg_one_pow_even (k : ℕ) : (-1 : ℂ) ^ (2 * k) = 1 := by rw [pow_mul]; simp

lemma neg_one_pow_odd (k : ℕ) : (-1 : ℂ) ^ (2 * k + 1) = -1 := by rw [pow_succ, pow_mul]; simp

lemma summable_odd (a : ℕ → ℂ) (hS : Summable a) : Summable (fun k => a (2 * k + 1)) := by
  have hinj : Function.Injective (fun k : ℕ => 2 * k + 1) := by
    intro x y h
    have h' : 2 * x + 1 = 2 * y + 1 := h
    omega
  exact hS.comp_injective hinj

lemma summable_alt (a : ℕ → ℂ) (hS : Summable a) : Summable (fun n => (-1 : ℂ) ^ n * a n) := by
  refine Summable.of_norm ?_
  refine hS.norm.congr (fun n => ?_)
  rw [norm_mul, norm_pow, norm_neg, norm_one, one_pow, one_mul]

lemma tsum_even_part (a : ℕ → ℂ) (w : ℂ) (hE : ∀ k, a (2 * k) = a k / w) :
    ∑' k, a (2 * k) = (∑' n, a n) / w := by
  rw [tsum_congr hE, tsum_div_const]

/-- abstract 2-adic splitting: if `a(2k) = a(k)/w` then `Σ (-1)^n a n = (2/w - 1) Σ a n`. -/
lemma alt_abstract (a : ℕ → ℂ) (w : ℂ) (hS : Summable a) (hE : ∀ k, a (2 * k) = a k / w) :
    ∑' n, (-1 : ℂ) ^ n * a n = (2 / w - 1) * ∑' n, a n := by
  have hEs : Summable (fun k => a (2 * k)) :=
    (hS.div_const w).congr (fun k => (hE k).symm)
  have hOs := summable_odd a hS
  have htot := tsum_even_add_odd hEs hOs
  have hEsum := tsum_even_part a w hE
  have hb := summable_alt a hS
  have hbt := tsum_even_add_odd (f := fun n => (-1 : ℂ) ^ n * a n)
    (hEs.congr (fun k => by rw [neg_one_pow_even, one_mul]))
    (hOs.neg.congr (fun k => by rw [neg_one_pow_odd]; ring))
  have hc1 : ∑' k, (-1 : ℂ) ^ (2 * k) * a (2 * k) = ∑' k, a (2 * k) :=
    tsum_congr (fun k => by rw [neg_one_pow_even, one_mul])
  have hc2 : ∑' k, (-1 : ℂ) ^ (2 * k + 1) * a (2 * k + 1) = -∑' k, a (2 * k + 1) := by
    rw [← tsum_neg]; exact tsum_congr (fun k => by rw [neg_one_pow_odd]; ring)
  rw [← hbt, hc1, hc2]
  have hO : ∑' k, a (2 * k + 1) = ∑' n, a n - (∑' n, a n) / w := by
    linear_combination htot - hEsum
  rw [hO, hEsum]
  ring

/-- alternating twist: `Σ (-1)^n g(n) n^-s = (2^(1-s) - 1) Σ g(n) n^-s`. -/
theorem alt_g {s : ℂ} (hs : 1 < s.re) :
    LSeries (fun n => (-1 : ℂ) ^ n * g n) s = ((2 : ℂ) ^ (1 - s) - 1) * LSeries g s := by
  have hterm : ∀ n, term (fun n => (-1 : ℂ) ^ n * g n) s n = (-1 : ℂ) ^ n * term g s n := by
    intro n; rcases Nat.eq_zero_or_pos n with rfl | hn
    · simp [term]
    · simp [hn.ne', mul_div_assoc]
  have hL : LSeries (fun n => (-1 : ℂ) ^ n * g n) s = ∑' n, (-1 : ℂ) ^ n * term g s n :=
    tsum_congr hterm
  have h2 : (2 : ℂ) ^ (1 - s) = 2 / (2:ℂ) ^ s := by
    rw [Complex.cpow_sub _ _ (by norm_num), Complex.cpow_one]
  rw [hL, h2]
  exact alt_abstract (fun n => term g s n) ((2:ℂ) ^ s) (summable_g hs) (fun k => term_two_mul s k)

/-- **Checkerboard factorisation** (Re s > 1), conditional on Jacobi's two-square theorem `jacobi`
(classical, NOT in Mathlib, hence an explicit hypothesis):
`Σ c(n) n^-s = -4 (1 - 2^(1-s)) ζ(s) L(s, χ₄)`. -/
theorem checkerboard_factorisation
    (jacobi : ∀ n : ℕ, 0 < n → (r2 n : ℂ) = 4 * ∑ d ∈ n.divisors, chi4 d)
    {s : ℂ} (hs : 1 < s.re) :
    LSeries c s = -4 * (1 - (2 : ℂ) ^ (1 - s)) * riemannZeta s * LSeries chi4 s := by
  have hc : LSeries c s = LSeries ((4 : ℂ) • (fun n => (-1 : ℂ) ^ n * g n)) s :=
    LSeries_congr (fun {n} hn => by
      rw [c_eq, jacobi n (Nat.pos_of_ne_zero hn), Pi.smul_apply, smul_eq_mul]; unfold g; ring) s
  rw [hc, LSeries_smul, alt_g hs, L_g hs]
  ring

end

#print axioms c_eq
#print axioms g_two_mul
#print axioms L_g
#print axioms alt_g
#print axioms checkerboard_factorisation

end Harmonic.Checkerboard
