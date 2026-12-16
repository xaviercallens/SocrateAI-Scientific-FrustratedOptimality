/-
  LeechEncl.lean — Leech track, row R1 of `lean/ROADMAP_LEECH.md` (section 3).

  Kernel-checkable rational enclosures of exp, log n (n ≥ 1), cos, sin and n^{-s} (s with rational
  real and imaginary parts).

  Representation: fixed point with p binary places. A `Ball` (x, y, r) encloses z when
  ‖z·2^p − (x + y·i)‖ ≤ r (x, y : ℤ, r : ℕ). All operations are computable integer operations, so a
  numerical claim is closed by `decide +kernel` (GMP arithmetic in the kernel; no `native_decide`).

  exp z: halve z k times until ‖z/2^k‖ ≤ 1, Taylor sum of length N with the remainder of
  `Complex.exp_bound`, then square k times. No reduction modulo 2π is used, hence no bound on π:
  large imaginary parts are handled by the squarings (working precision p absorbs the loss).
  log n: a candidate L (any integer, e.g. from the untrusted Newton iteration `logGuess`) is
  certified by evaluating exp(L/2^p) and comparing with n.

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import Mathlib.Analysis.Complex.Exponential
import Mathlib.Analysis.Complex.Trigonometric
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Complex

open Complex Finset

namespace FrustratedOptimality.Encl

/-! ### Balls -/

/-- A fixed-point complex ball: centre (x + y·i)/2^p, radius r/2^p. -/
structure Ball where
  x : ℤ
  y : ℤ
  r : ℕ
  deriving Repr

/-- `B` encloses `z` at precision `p`. -/
def Mem (p : ℕ) (B : Ball) (z : ℂ) : Prop :=
  ‖z * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I)‖ ≤ (B.r : ℝ)

def ofInt (p : ℕ) (n : ℤ) : Ball := ⟨n * 2 ^ p, 0, 0⟩

/-- Ball for (a + b·i)/d. -/
def ofFrac (p : ℕ) (a b : ℤ) (d : ℕ) : Ball := ⟨a * 2 ^ p / (d : ℤ), b * 2 ^ p / (d : ℤ), 2⟩

def add (B C : Ball) : Ball := ⟨B.x + C.x, B.y + C.y, B.r + C.r⟩

def mul (p : ℕ) (B C : Ball) : Ball :=
  ⟨(B.x * C.x - B.y * C.y) / 2 ^ p, (B.x * C.y + B.y * C.x) / 2 ^ p,
    ((B.x.natAbs + B.y.natAbs) * C.r + (C.x.natAbs + C.y.natAbs) * B.r + B.r * C.r) / 2 ^ p + 3⟩

def divNat (B : Ball) (m : ℕ) : Ball := ⟨B.x / (m : ℤ), B.y / (m : ℤ), B.r / m + 3⟩

/-! ### Forcing: avoid call-by-name duplication in kernel reduction -/

def forceNat {α : Type} (n : ℕ) (k : ℕ → α) : α :=
  match n with
  | 0 => k 0
  | m + 1 => k (m + 1)

def forceInt {α : Type} (a : ℤ) (k : ℤ → α) : α :=
  match a with
  | .ofNat n => forceNat n fun n => k (.ofNat n)
  | .negSucc n => forceNat n fun n => k (.negSucc n)

def force {α : Type} (B : Ball) (k : Ball → α) : α :=
  forceInt B.x fun x => forceInt B.y fun y => forceNat B.r fun r => k ⟨x, y, r⟩

@[simp] theorem forceNat_eq {α : Type} (n : ℕ) (k : ℕ → α) : forceNat n k = k n := by
  cases n <;> rfl

@[simp] theorem forceInt_eq {α : Type} (a : ℤ) (k : ℤ → α) : forceInt a k = k a := by
  cases a <;> simp [forceInt]

@[simp] theorem force_eq {α : Type} (B : Ball) (k : Ball → α) : force B k = k B := by
  simp [force]

/-! ### Soundness of the ring operations -/

theorem abs_div_sub_ediv_le (a : ℤ) {m : ℕ} (hm : 0 < m) :
    |(a : ℝ) / (m : ℝ) - ((a / (m : ℤ) : ℤ) : ℝ)| ≤ 1 := by
  have hm' : (0 : ℤ) < m := by exact_mod_cast hm
  have hmR : (0 : ℝ) < m := by exact_mod_cast hm
  have h0 := Int.emod_nonneg a hm'.ne'
  have h1 := Int.emod_lt_of_pos a hm'
  have h2 := Int.mul_ediv_add_emod a (m : ℤ)
  have h2R : (m : ℝ) * ((a / (m : ℤ) : ℤ) : ℝ) + ((a % (m : ℤ) : ℤ) : ℝ) = (a : ℝ) := by
    exact_mod_cast h2
  have h0R : (0 : ℝ) ≤ ((a % (m : ℤ) : ℤ) : ℝ) := by exact_mod_cast h0
  have h1R : ((a % (m : ℤ) : ℤ) : ℝ) ≤ (m : ℝ) := by exact_mod_cast h1.le
  have he : (a : ℝ) / (m : ℝ) - ((a / (m : ℤ) : ℤ) : ℝ) = ((a % (m : ℤ) : ℤ) : ℝ) / m := by
    rw [eq_div_iff hmR.ne', sub_mul, div_mul_cancel₀ _ hmR.ne']
    linarith
  rw [he, abs_of_nonneg (div_nonneg h0R hmR.le), div_le_one hmR]
  exact h1R

theorem norm_round_le (X Y : ℤ) {m : ℕ} (hm : 0 < m) :
    ‖((X : ℂ) + (Y : ℂ) * I) / (m : ℂ)
      - (((X / (m : ℤ) : ℤ) : ℂ) + ((Y / (m : ℤ) : ℤ) : ℂ) * I)‖ ≤ 2 := by
  have he : ((X : ℂ) + (Y : ℂ) * I) / (m : ℂ)
      - (((X / (m : ℤ) : ℤ) : ℂ) + ((Y / (m : ℤ) : ℤ) : ℂ) * I)
      = (((X : ℝ) / (m : ℝ) - ((X / (m : ℤ) : ℤ) : ℝ) : ℝ) : ℂ)
        + (((Y : ℝ) / (m : ℝ) - ((Y / (m : ℤ) : ℤ) : ℝ) : ℝ) : ℂ) * I := by
    push_cast; ring
  rw [he]
  refine (norm_add_le _ _).trans ?_
  rw [norm_mul, Complex.norm_I, mul_one, Complex.norm_real, Complex.norm_real,
    Real.norm_eq_abs, Real.norm_eq_abs]
  have h1 := abs_div_sub_ediv_le X hm
  have h2 := abs_div_sub_ediv_le Y hm
  linarith

theorem natCast_div_add_one (a : ℕ) {m : ℕ} (hm : 0 < m) :
    (a : ℝ) / m ≤ ((a / m : ℕ) : ℝ) + 1 := by
  have hmR : (0 : ℝ) < m := by exact_mod_cast hm
  rw [div_le_iff₀ hmR]
  have := Nat.lt_div_mul_add (a := a) hm
  have h : a ≤ (a / m + 1) * m := by rw [add_mul, one_mul]; omega
  exact_mod_cast h

theorem norm_center_le (B : Ball) :
    ‖(B.x : ℂ) + (B.y : ℂ) * I‖ ≤ ((B.x.natAbs + B.y.natAbs : ℕ) : ℝ) := by
  refine (norm_add_le _ _).trans (le_of_eq ?_)
  rw [norm_mul, Complex.norm_I, mul_one, Complex.norm_intCast, Complex.norm_intCast,
    Nat.cast_add, Nat.cast_natAbs, Nat.cast_natAbs, Int.cast_abs, Int.cast_abs]

theorem Mem.norm_scaled_le {p : ℕ} {B : Ball} {z : ℂ} (h : Mem p B z) :
    ‖z‖ * 2 ^ p ≤ ((B.x.natAbs + B.y.natAbs + B.r : ℕ) : ℝ) := by
  have h1 : ‖z * (2 ^ p : ℂ)‖ = ‖z‖ * 2 ^ p := by
    rw [norm_mul, norm_pow, Complex.norm_ofNat]
  have h2 := norm_le_norm_add_norm_sub' (z * (2 ^ p : ℂ)) ((B.x : ℂ) + (B.y : ℂ) * I)
  have h3 := norm_center_le B
  unfold Mem at h
  rw [h1] at h2
  rw [Nat.cast_add]
  linarith

theorem mem_ofInt (p : ℕ) (n : ℤ) : Mem p (ofInt p n) (n : ℂ) := by
  simp [Mem, ofInt]

theorem mem_zero (p : ℕ) : Mem p ⟨0, 0, 0⟩ 0 := by
  simp [Mem]

theorem mem_ofFrac (p : ℕ) (a b : ℤ) {d : ℕ} (hd : 0 < d) :
    Mem p (ofFrac p a b d) (((a : ℂ) + (b : ℂ) * I) / (d : ℂ)) := by
  have h := norm_round_le (a * 2 ^ p) (b * 2 ^ p) hd
  have he : ((a : ℂ) + (b : ℂ) * I) / (d : ℂ) * (2 ^ p : ℂ)
      = (((a * 2 ^ p : ℤ) : ℂ) + ((b * 2 ^ p : ℤ) : ℂ) * I) / (d : ℂ) := by
    push_cast; ring
  unfold Mem ofFrac
  rw [he]
  exact_mod_cast h

theorem Mem.add {p : ℕ} {B C : Ball} {z w : ℂ} (hz : Mem p B z) (hw : Mem p C w) :
    Mem p (add B C) (z + w) := by
  unfold Mem at *
  have he : (z + w) * (2 ^ p : ℂ)
        - (((Encl.add B C).x : ℂ) + ((Encl.add B C).y : ℂ) * I)
      = (z * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I))
        + (w * (2 ^ p : ℂ) - ((C.x : ℂ) + (C.y : ℂ) * I)) := by
    simp only [Encl.add]; push_cast; ring
  rw [he]
  refine (norm_add_le _ _).trans ?_
  simp only [Encl.add, Nat.cast_add]
  linarith

theorem Mem.mul {p : ℕ} {B C : Ball} {z w : ℂ} (hz : Mem p B z) (hw : Mem p C w) :
    Mem p (mul p B C) (z * w) := by
  have hS : (0 : ℕ) < 2 ^ p := Nat.pos_of_ne_zero (by positivity)
  have hSR : (0 : ℝ) < 2 ^ p := by positivity
  have hSC : (2 ^ p : ℂ) ≠ 0 := pow_ne_zero _ two_ne_zero
  set c : ℂ := (B.x : ℂ) + (B.y : ℂ) * I with hc
  set d : ℂ := (C.x : ℂ) + (C.y : ℂ) * I with hd
  set u : ℂ := z * (2 ^ p : ℂ) with hu
  set v : ℂ := w * (2 ^ p : ℂ) with hv
  have h1 : ‖u - c‖ ≤ (B.r : ℝ) := hz
  have h2 : ‖v - d‖ ≤ (C.r : ℝ) := hw
  have h3 : ‖c‖ ≤ ((B.x.natAbs + B.y.natAbs : ℕ) : ℝ) := norm_center_le B
  have h4 : ‖d‖ ≤ ((C.x.natAbs + C.y.natAbs : ℕ) : ℝ) := norm_center_le C
  set E : ℕ := (B.x.natAbs + B.y.natAbs) * C.r + (C.x.natAbs + C.y.natAbs) * B.r + B.r * C.r
    with hE
  have h5 : ‖u * v - c * d‖ ≤ (E : ℝ) := by
    have he : u * v - c * d = c * (v - d) + d * (u - c) + (u - c) * (v - d) := by ring
    rw [he]
    refine (norm_add₃_le).trans ?_
    rw [norm_mul, norm_mul, norm_mul]
    have e1 : ‖c‖ * ‖v - d‖ ≤ ((B.x.natAbs + B.y.natAbs : ℕ) : ℝ) * C.r :=
      mul_le_mul h3 h2 (norm_nonneg _) (Nat.cast_nonneg _)
    have e2 : ‖d‖ * ‖u - c‖ ≤ ((C.x.natAbs + C.y.natAbs : ℕ) : ℝ) * B.r :=
      mul_le_mul h4 h1 (norm_nonneg _) (Nat.cast_nonneg _)
    have e3 : ‖u - c‖ * ‖v - d‖ ≤ (B.r : ℝ) * C.r :=
      mul_le_mul h1 h2 (norm_nonneg _) (Nat.cast_nonneg _)
    rw [hE]
    simp only [Nat.cast_add, Nat.cast_mul] at e1 e2 ⊢
    linarith
  have h6 := norm_round_le (B.x * C.x - B.y * C.y) (B.x * C.y + B.y * C.x) hS
  have hcd : (((B.x * C.x - B.y * C.y : ℤ) : ℂ) + ((B.x * C.y + B.y * C.x : ℤ) : ℂ) * I) = c * d := by
    rw [hc, hd]
    push_cast
    linear_combination (-(B.y : ℂ) * (C.y : ℂ)) * I_sq
  rw [hcd] at h6
  have hcast : (((2 ^ p : ℕ) : ℤ)) = (2 ^ p : ℤ) := by push_cast; rfl
  have hcastC : (((2 ^ p : ℕ)) : ℂ) = (2 ^ p : ℂ) := by push_cast; rfl
  rw [hcast, hcastC] at h6
  have h7 : ‖(u * v - c * d) / (2 ^ p : ℂ)‖ ≤ ((E / 2 ^ p : ℕ) : ℝ) + 1 := by
    rw [norm_div, norm_pow, Complex.norm_ofNat]
    refine le_trans (by gcongr) ((?_ : (E : ℝ) / 2 ^ p ≤ _))
    have := natCast_div_add_one E hS
    simpa using this
  unfold Mem
  simp only [Encl.mul]
  have he : z * w * (2 ^ p : ℂ)
        - (((((B.x * C.x - B.y * C.y) / 2 ^ p : ℤ)) : ℂ)
          + ((((B.x * C.y + B.y * C.x) / 2 ^ p : ℤ)) : ℂ) * I)
      = (u * v - c * d) / (2 ^ p : ℂ)
        + (c * d / (2 ^ p : ℂ) - (((((B.x * C.x - B.y * C.y) / 2 ^ p : ℤ)) : ℂ)
          + ((((B.x * C.y + B.y * C.x) / 2 ^ p : ℤ)) : ℂ) * I)) := by
    rw [hu, hv]
    field_simp
    ring
  rw [he]
  refine (norm_add_le _ _).trans ((add_le_add h7 h6).trans (le_of_eq ?_))
  rw [← hE]
  push_cast
  ring

theorem Mem.divNat {p : ℕ} {B : Ball} {z : ℂ} (hz : Mem p B z) {m : ℕ} (hm : 0 < m) :
    Mem p (divNat B m) (z / (m : ℂ)) := by
  have hmR : (0 : ℝ) < m := by exact_mod_cast hm
  have h1 : ‖(z * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I)) / (m : ℂ)‖
      ≤ ((B.r / m : ℕ) : ℝ) + 1 := by
    rw [norm_div, Complex.norm_natCast]
    refine le_trans ?_ (natCast_div_add_one B.r hm)
    exact div_le_div_of_nonneg_right hz hmR.le
  have h2 := norm_round_le B.x B.y hm
  unfold Mem
  simp only [Encl.divNat]
  have he : z / (m : ℂ) * (2 ^ p : ℂ)
        - (((B.x / (m : ℤ) : ℤ) : ℂ) + ((B.y / (m : ℤ) : ℤ) : ℂ) * I)
      = (z * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I)) / (m : ℂ)
        + (((B.x : ℂ) + (B.y : ℂ) * I) / (m : ℂ)
          - (((B.x / (m : ℤ) : ℤ) : ℂ) + ((B.y / (m : ℤ) : ℤ) : ℂ) * I)) := by
    ring
  rw [he]
  refine (norm_add_le _ _).trans ((add_le_add h1 h2).trans (le_of_eq ?_))
  push_cast
  ring

/-! ### Exponential -/

/-- `taylor p X f m term sum`: `f` further Taylor terms, `term` ∋ z^m/m!, `sum` ∋ Σ_{i<m}. -/
def taylor (p : ℕ) (X : Ball) : ℕ → ℕ → Ball → Ball → Ball
  | 0, _, _, sum => sum
  | f + 1, m, term, sum =>
      force (add sum term) fun s =>
        force (divNat (mul p term X) (m + 1)) fun t => taylor p X f (m + 1) t s

theorem mem_taylor {p : ℕ} {X : Ball} {z : ℂ} (hX : Mem p X z) :
    ∀ (f m : ℕ) (term sum : Ball), Mem p term (z ^ m / (m.factorial : ℂ)) →
      Mem p sum (∑ i ∈ range m, z ^ i / (i.factorial : ℂ)) →
      Mem p (taylor p X f m term sum) (∑ i ∈ range (m + f), z ^ i / (i.factorial : ℂ)) := by
  intro f
  induction f with
  | zero => intro m term sum _ hs; simpa [taylor] using hs
  | succ f ih =>
    intro m term sum ht hs
    simp only [taylor, force_eq]
    have e : m + (f + 1) = (m + 1) + f := by omega
    rw [e]
    apply ih
    · have h := (ht.mul hX).divNat (Nat.succ_pos m)
      have he : z ^ m / (m.factorial : ℂ) * z / ((m.succ : ℕ) : ℂ)
          = z ^ (m + 1) / ((m + 1).factorial : ℂ) := by
        rw [Nat.factorial_succ, pow_succ, Nat.cast_mul, div_mul_eq_mul_div, div_div,
          mul_comm ((m + 1 : ℕ) : ℂ)]
      rw [he] at h
      exact h
    · rw [sum_range_succ]
      exact hs.add ht

/-- Taylor sum of length N plus the remainder, for ‖z‖ ≤ 1. -/
def expSmall (p N : ℕ) (X : Ball) : Ball :=
  force (taylor p X N 0 (ofInt p 1) ⟨0, 0, 0⟩) fun T =>
    ⟨T.x, T.y, T.r + 2 * 2 ^ p / N.factorial + 1⟩

theorem mem_expSmall {p N : ℕ} (hN : 0 < N) {X : Ball} {z : ℂ} (hX : Mem p X z) (hz : ‖z‖ ≤ 1) :
    Mem p (expSmall p N X) (Complex.exp z) := by
  have hT := mem_taylor hX N 0 (ofInt p 1) ⟨0, 0, 0⟩
    (by simpa using mem_ofInt p 1) (by simpa using mem_zero p)
  rw [Nat.zero_add] at hT
  set T := taylor p X N 0 (ofInt p 1) ⟨0, 0, 0⟩ with hTdef
  have hrem : ‖Complex.exp z - ∑ i ∈ range N, z ^ i / (i.factorial : ℂ)‖
      ≤ 2 / (N.factorial : ℝ) := by
    refine (Complex.exp_bound hz hN).trans ?_
    have hF : (0 : ℝ) < N.factorial := by exact_mod_cast N.factorial_pos
    have hNR : (1 : ℝ) ≤ N := by exact_mod_cast hN
    have h1 : ‖z‖ ^ N ≤ 1 := pow_le_one₀ (norm_nonneg _) hz
    have h2 : ((N.succ : ℕ) : ℝ) * ((N.factorial : ℝ) * N)⁻¹ ≤ 2 / (N.factorial : ℝ) := by
      rw [← div_eq_mul_inv, div_le_div_iff₀ (by positivity) hF, Nat.cast_succ]
      nlinarith
    calc ‖z‖ ^ N * (((N.succ : ℕ) : ℝ) * ((N.factorial : ℝ) * N)⁻¹)
        ≤ 1 * (((N.succ : ℕ) : ℝ) * ((N.factorial : ℝ) * N)⁻¹) := by gcongr
      _ ≤ 2 / (N.factorial : ℝ) := by rw [one_mul]; exact h2
  have h3 : ‖(Complex.exp z - ∑ i ∈ range N, z ^ i / (i.factorial : ℂ)) * (2 ^ p : ℂ)‖
      ≤ ((2 * 2 ^ p / N.factorial : ℕ) : ℝ) + 1 := by
    rw [norm_mul, norm_pow, Complex.norm_ofNat]
    refine le_trans (mul_le_mul_of_nonneg_right hrem (by positivity)) ?_
    have := natCast_div_add_one (2 * 2 ^ p) N.factorial_pos
    refine le_trans (le_of_eq ?_) this
    push_cast
    ring
  unfold expSmall
  simp only [force_eq, ← hTdef]
  unfold Mem at hT ⊢
  dsimp only
  have he : Complex.exp z * (2 ^ p : ℂ) - ((T.x : ℂ) + (T.y : ℂ) * I)
      = ((∑ i ∈ range N, z ^ i / (i.factorial : ℂ)) * (2 ^ p : ℂ) - ((T.x : ℂ) + (T.y : ℂ) * I))
        + (Complex.exp z - ∑ i ∈ range N, z ^ i / (i.factorial : ℂ)) * (2 ^ p : ℂ) := by
    ring
  rw [he]
  refine (norm_add_le _ _).trans ((add_le_add hT h3).trans (le_of_eq ?_))
  simp only [Nat.cast_add, Nat.cast_one]
  ring

def sqIter (p : ℕ) : ℕ → Ball → Ball
  | 0, B => B
  | k + 1, B => force (mul p B B) fun C => sqIter p k C

theorem mem_sqIter {p : ℕ} : ∀ (k : ℕ) (B : Ball) (w : ℂ), Mem p B w →
    Mem p (sqIter p k B) (w ^ (2 ^ k)) := by
  intro k
  induction k with
  | zero => intro B w h; simpa [sqIter] using h
  | succ k ih =>
    intro B w h
    simp only [sqIter, force_eq]
    have he : w ^ (2 ^ (k + 1)) = (w * w) ^ (2 ^ k) := by
      rw [← sq, ← pow_mul, pow_succ']
    rw [he]
    exact ih _ _ (h.mul h)

/-- Number of halvings. -/
def expK (p : ℕ) (B : Ball) : ℕ := Nat.log2 ((B.x.natAbs + B.y.natAbs + B.r) / 2 ^ p) + 1

/-- Enclosure of exp: halve, Taylor (length N), square. -/
def expBall (p N : ℕ) (B : Ball) : Ball :=
  forceNat (expK p B) fun k =>
    force (divNat B (2 ^ k)) fun X =>
      force (expSmall p N X) fun E => sqIter p k E

theorem mem_expBall {p N : ℕ} (hN : 0 < N) {B : Ball} {z : ℂ} (h : Mem p B z) :
    Mem p (expBall p N B) (Complex.exp z) := by
  unfold expBall
  simp only [force_eq, forceNat_eq]
  set k := expK p B with hk
  have h2k : 0 < 2 ^ k := Nat.pos_of_ne_zero (by positivity)
  have hS : 0 < 2 ^ p := Nat.pos_of_ne_zero (by positivity)
  have hM : B.x.natAbs + B.y.natAbs + B.r < 2 ^ k * 2 ^ p := by
    rw [← Nat.div_lt_iff_lt_mul hS, hk]
    exact Nat.lt_log2_self
  have hz : ‖z / ((2 ^ k : ℕ) : ℂ)‖ ≤ 1 := by
    rw [norm_div, Complex.norm_natCast, div_le_one (by exact_mod_cast h2k)]
    have h1 := h.norm_scaled_le
    have h2 : ((B.x.natAbs + B.y.natAbs + B.r : ℕ) : ℝ) ≤ ((2 ^ k : ℕ) : ℝ) * 2 ^ p := by
      exact_mod_cast hM.le
    exact le_of_mul_le_mul_right (h1.trans h2) (by positivity)
  have hE := mem_expSmall hN (h.divNat h2k) hz
  have hsq := mem_sqIter k _ _ hE
  have he : Complex.exp (z / ((2 ^ k : ℕ) : ℂ)) ^ (2 ^ k) = Complex.exp z := by
    rw [← Complex.exp_nat_mul, mul_div_cancel₀]
    exact_mod_cast h2k.ne'
  rwa [he] at hsq

/-! ### Real consequences: exp, cos, sin -/

theorem Mem.abs_re_le {p : ℕ} {B : Ball} {z : ℂ} (h : Mem p B z) :
    |z.re - (B.x : ℝ) / 2 ^ p| ≤ (B.r : ℝ) / 2 ^ p := by
  have hS : (0 : ℝ) < 2 ^ p := by positivity
  have h1 := (Complex.abs_re_le_norm _).trans h
  have h2 : (z * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I)).re = z.re * 2 ^ p - B.x := by
    have : (2 ^ p : ℂ) = ((2 ^ p : ℝ) : ℂ) := by push_cast; rfl
    rw [this]
    simp [Complex.mul_re, -Complex.ofReal_pow]
  rw [h2] at h1
  have e : z.re - (B.x : ℝ) / 2 ^ p = (z.re * 2 ^ p - B.x) / 2 ^ p := by
    field_simp
  rw [e, abs_div, abs_of_pos hS]
  gcongr

theorem Mem.abs_im_le {p : ℕ} {B : Ball} {z : ℂ} (h : Mem p B z) :
    |z.im - (B.y : ℝ) / 2 ^ p| ≤ (B.r : ℝ) / 2 ^ p := by
  have hS : (0 : ℝ) < 2 ^ p := by positivity
  have h1 := (Complex.abs_im_le_norm _).trans h
  have h2 : (z * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I)).im = z.im * 2 ^ p - B.y := by
    have : (2 ^ p : ℂ) = ((2 ^ p : ℝ) : ℂ) := by push_cast; rfl
    rw [this]
    simp [Complex.mul_im, -Complex.ofReal_pow]
  rw [h2] at h1
  have e : z.im - (B.y : ℝ) / 2 ^ p = (z.im * 2 ^ p - B.y) / 2 ^ p := by
    field_simp
  rw [e, abs_div, abs_of_pos hS]
  gcongr

/-- Ball for exp(a/d). -/
def rexpBall (p N : ℕ) (a : ℤ) (d : ℕ) : Ball := expBall p N (ofFrac p a 0 d)

/-- Ball for exp(i a/d): x encloses cos, y encloses sin. -/
def cisBall (p N : ℕ) (a : ℤ) (d : ℕ) : Ball := expBall p N (ofFrac p 0 a d)

theorem abs_rexp_sub_le {p N : ℕ} (hN : 0 < N) (a : ℤ) {d : ℕ} (hd : 0 < d) :
    |Real.exp ((a : ℝ) / d) - ((rexpBall p N a d).x : ℝ) / 2 ^ p|
      ≤ ((rexpBall p N a d).r : ℝ) / 2 ^ p := by
  have h := (mem_expBall hN (mem_ofFrac p a 0 hd)).abs_re_le
  have e : (((a : ℂ) + ((0 : ℤ) : ℂ) * I) / (d : ℂ)) = (((a : ℝ) / d : ℝ) : ℂ) := by
    push_cast; ring
  rw [e, Complex.exp_ofReal_re] at h
  exact h

theorem cisBall_mem {p N : ℕ} (hN : 0 < N) (a : ℤ) {d : ℕ} (hd : 0 < d) :
    Mem p (cisBall p N a d) (Complex.exp ((((a : ℝ) / d : ℝ) : ℂ) * I)) := by
  have h := mem_expBall hN (mem_ofFrac p 0 a hd)
  have e : ((((0 : ℤ) : ℂ) + (a : ℂ) * I) / (d : ℂ)) = (((a : ℝ) / d : ℝ) : ℂ) * I := by
    push_cast; ring
  rw [e] at h
  exact h

theorem abs_cos_sub_le {p N : ℕ} (hN : 0 < N) (a : ℤ) {d : ℕ} (hd : 0 < d) :
    |Real.cos ((a : ℝ) / d) - ((cisBall p N a d).x : ℝ) / 2 ^ p|
      ≤ ((cisBall p N a d).r : ℝ) / 2 ^ p := by
  have h := (cisBall_mem (p := p) hN a hd).abs_re_le
  rwa [Complex.exp_ofReal_mul_I_re] at h

theorem abs_sin_sub_le {p N : ℕ} (hN : 0 < N) (a : ℤ) {d : ℕ} (hd : 0 < d) :
    |Real.sin ((a : ℝ) / d) - ((cisBall p N a d).y : ℝ) / 2 ^ p|
      ≤ ((cisBall p N a d).r : ℝ) / 2 ^ p := by
  have h := (cisBall_mem (p := p) hN a hd).abs_im_le
  rwa [Complex.exp_ofReal_mul_I_im] at h

/-! ### Logarithm of a positive natural number -/

/-- Deviation of exp(L/2^p) from n, in units 2^-p. -/
def logDev (p n : ℕ) (_L : ℤ) (E : Ball) : ℕ := (E.x - n * 2 ^ p).natAbs + E.y.natAbs + E.r

/-- Validity of the candidate `L` for log n. -/
def logOK (p n : ℕ) (L : ℤ) (E : Ball) : Bool :=
  decide (0 < n ∧ 2 * logDev p n L E ≤ n * 2 ^ p)

def logBallOf (p n : ℕ) (L : ℤ) (E : Ball) : Ball := ⟨L, 0, 2 * logDev p n L E / n + 1⟩

theorem mem_logBall {p N : ℕ} (hN : 0 < N) {n : ℕ} {L : ℤ}
    (hok : logOK p n L (expBall p N ⟨L, 0, 0⟩) = true) :
    Mem p (logBallOf p n L (expBall p N ⟨L, 0, 0⟩)) (Real.log n : ℂ) := by
  set E := expBall p N ⟨L, 0, 0⟩ with hEdef
  obtain ⟨hn, hdev⟩ := of_decide_eq_true hok
  set D := logDev p n L E with hD
  have hS : (0 : ℝ) < 2 ^ p := by positivity
  have hSC : (2 ^ p : ℂ) ≠ 0 := pow_ne_zero _ two_ne_zero
  have hnR : (0 : ℝ) < n := by exact_mod_cast hn
  set w : ℝ := (L : ℝ) / 2 ^ p with hw
  have hmem : Mem p ⟨L, 0, 0⟩ (w : ℂ) := by
    unfold Mem
    have : (w : ℂ) * (2 ^ p : ℂ) = (L : ℂ) := by
      rw [hw]; push_cast; rw [div_mul_cancel₀ _ hSC]
    simp [this]
  have hE : Mem p E (Complex.exp (w : ℂ)) := mem_expBall hN hmem
  have h1 : ‖Complex.exp (w : ℂ) * (2 ^ p : ℂ) - (n : ℂ) * (2 ^ p : ℂ)‖ ≤ (D : ℝ) := by
    have he : Complex.exp (w : ℂ) * (2 ^ p : ℂ) - (n : ℂ) * (2 ^ p : ℂ)
        = (Complex.exp (w : ℂ) * (2 ^ p : ℂ) - ((E.x : ℂ) + (E.y : ℂ) * I))
          + ((((E.x - n * 2 ^ p : ℤ)) : ℂ) + (E.y : ℂ) * I) := by
      push_cast; ring
    rw [he]
    refine (norm_add_le _ _).trans ?_
    have h2 := norm_center_le ⟨E.x - n * 2 ^ p, E.y, 0⟩
    unfold Mem at hE
    rw [hD]
    unfold logDev
    dsimp only at h2
    rw [Nat.cast_add]
    linarith
  have h3 : |Real.exp w * 2 ^ p - n * 2 ^ p| ≤ (D : ℝ) := by
    have he : Complex.exp (w : ℂ) * (2 ^ p : ℂ) - (n : ℂ) * (2 ^ p : ℂ)
        = ((Real.exp w * 2 ^ p - n * 2 ^ p : ℝ) : ℂ) := by
      push_cast; rfl
    rwa [he, Complex.norm_real, Real.norm_eq_abs] at h1
  set h : ℝ := Real.exp w / n - 1 with hh
  have h4 : |h| ≤ (D : ℝ) / (n * 2 ^ p) := by
    have e : h = (Real.exp w * 2 ^ p - n * 2 ^ p) / (n * 2 ^ p) := by
      rw [hh]; field_simp
    rw [e, abs_div, abs_of_pos (show (0 : ℝ) < n * 2 ^ p by positivity)]
    gcongr
  have h5 : |h| ≤ 1 / 2 := by
    refine h4.trans ?_
    rw [div_le_div_iff₀ (by positivity) two_pos, one_mul]
    have : ((2 * D : ℕ) : ℝ) ≤ ((n * 2 ^ p : ℕ) : ℝ) := by exact_mod_cast hdev
    push_cast at this
    linarith
  have h5' := abs_le.mp h5
  have hpos : (0 : ℝ) < 1 + h := by linarith [h5'.1]
  have h6 : w - Real.log n = Real.log (1 + h) := by
    have e : 1 + h = Real.exp w / n := by rw [hh]; ring
    rw [e, Real.log_div (Real.exp_pos w).ne' hnR.ne', Real.log_exp]
  have h7 : |Real.log (1 + h)| ≤ 2 * |h| := by
    rw [abs_le]
    constructor
    · have a1 := Real.log_le_sub_one_of_pos (inv_pos.mpr hpos)
      rw [Real.log_inv] at a1
      have a2 : (1 + h)⁻¹ - 1 ≤ 2 * |h| := by
        have e : (1 + h)⁻¹ - 1 = -h / (1 + h) := by field_simp; ring
        rw [e, div_le_iff₀ hpos]
        have a3 := neg_le_abs h
        have a4 : (1 : ℝ) / 2 ≤ 1 + h := by linarith [h5'.1]
        nlinarith [abs_nonneg h]
      linarith
    · have a1 := Real.log_le_sub_one_of_pos hpos
      have a2 := le_abs_self h
      linarith [abs_nonneg h]
  have h8 : |Real.log n * 2 ^ p - L| ≤ 2 * (D : ℝ) / n := by
    have e : Real.log n * 2 ^ p - L = -(w - Real.log n) * 2 ^ p := by
      rw [hw]; field_simp; ring
    rw [e, abs_mul, abs_neg, abs_of_pos hS, h6]
    calc |Real.log (1 + h)| * 2 ^ p ≤ (2 * ((D : ℝ) / (n * 2 ^ p))) * 2 ^ p := by
          gcongr
          exact h7.trans (by linarith)
      _ = 2 * (D : ℝ) / n := by field_simp
  unfold Mem logBallOf
  dsimp only
  have e : (Real.log n : ℂ) * (2 ^ p : ℂ) - ((L : ℂ) + ((0 : ℤ) : ℂ) * I)
      = ((Real.log n * 2 ^ p - L : ℝ) : ℂ) := by
    push_cast; ring
  rw [e, Complex.norm_real, Real.norm_eq_abs, ← hD]
  refine h8.trans ?_
  have := natCast_div_add_one (2 * D) hn
  simpa using this

/-- Real form of the log enclosure. -/
theorem abs_log_sub_le {p N : ℕ} (hN : 0 < N) {n : ℕ} {L : ℤ}
    (hok : logOK p n L (expBall p N ⟨L, 0, 0⟩) = true) :
    |Real.log n - (L : ℝ) / 2 ^ p|
      ≤ ((logBallOf p n L (expBall p N ⟨L, 0, 0⟩)).r : ℝ) / 2 ^ p := by
  have h := (mem_logBall hN hok).abs_re_le
  rwa [Complex.ofReal_re] at h

/-- One Newton step for exp(L) = n (untrusted: its output is certified by `logOK`). -/
def logStep (p N n : ℕ) (L : ℤ) : ℤ :=
  force (expBall p N ⟨L, 0, 0⟩) fun E => L + (n * 2 ^ p - E.x) * 2 ^ p / max E.x 1

def logIter (p N n : ℕ) : ℕ → ℤ → ℤ
  | 0, L => L
  | k + 1, L => forceInt (logStep p N n L) fun L' => logIter p N n k L'

/-- Candidate for 2^p log n: 9 Newton steps from log2(n)·0.693147. -/
def logGuess (p N n : ℕ) : ℤ :=
  logIter p N n 9 (Nat.log2 n * (2 ^ p * 693147 / 1000000))

/-! ### The complex power n^(-s) -/

/-- Ball for n^(-(a + b i)/d), from the certified log ball. -/
def cpowOfLog (p N : ℕ) (lg : Ball) (a b : ℤ) (d : ℕ) : Ball :=
  force (mul p lg (ofFrac p (-a) (-b) d)) fun w => expBall p N w

theorem mem_cpowOfLog {p N : ℕ} (hN : 0 < N) {n : ℕ} (hn : 0 < n) {lg : Ball}
    (hlg : Mem p lg (Real.log n : ℂ)) (a b : ℤ) {d : ℕ} (hd : 0 < d) :
    Mem p (cpowOfLog p N lg a b d) ((n : ℂ) ^ (-(((a : ℂ) + (b : ℂ) * I) / (d : ℂ)))) := by
  unfold cpowOfLog
  rw [force_eq]
  have h := mem_expBall hN (hlg.mul (mem_ofFrac p (-a) (-b) hd))
  have hn0 : (n : ℂ) ≠ 0 := by exact_mod_cast hn.ne'
  rw [Complex.cpow_def_of_ne_zero hn0, ← Complex.natCast_log]
  have e : ((((-a : ℤ)) : ℂ) + (((-b : ℤ)) : ℂ) * I) / (d : ℂ)
      = -(((a : ℂ) + (b : ℂ) * I) / (d : ℂ)) := by
    push_cast; ring
  rwa [e] at h

/-- Product step: balls for a^(-s), b^(-s) give a ball for (ab)^(-s), so only primes need `expBall`. -/
theorem Mem.cpow_mul {p : ℕ} {B C : Ball} {a b : ℕ} {s : ℂ} (ha : Mem p B ((a : ℂ) ^ s))
    (hb : Mem p C ((b : ℂ) ^ s)) : Mem p (Encl.mul p B C) (((a * b : ℕ) : ℂ) ^ s) := by
  rw [Nat.cast_mul, Complex.natCast_mul_natCast_cpow]
  exact ha.mul hb

/-- The ball lies within 1/E of (u + v i)/D. -/
def closeTo (p : ℕ) (B : Ball) (u v : ℤ) (D E : ℕ) : Bool :=
  decide (0 < D ∧ 0 < E ∧
    (B.r * D + (B.x * D - u * 2 ^ p).natAbs + (B.y * D - v * 2 ^ p).natAbs) * E ≤ 2 ^ p * D)

theorem norm_sub_le_of_closeTo {p : ℕ} {B : Ball} {z : ℂ} (hz : Mem p B z) {u v : ℤ} {D E : ℕ}
    (h : closeTo p B u v D E = true) :
    ‖z - ((u : ℂ) + (v : ℂ) * I) / (D : ℂ)‖ ≤ 1 / (E : ℝ) := by
  obtain ⟨hD, hE, hle⟩ := of_decide_eq_true h
  have hDR : (0 : ℝ) < D := by exact_mod_cast hD
  have hER : (0 : ℝ) < E := by exact_mod_cast hE
  have hDC : (D : ℂ) ≠ 0 := by exact_mod_cast hD.ne'
  have hS : (0 : ℝ) < 2 ^ p := by positivity
  set K : ℕ := B.r * D + (B.x * D - u * 2 ^ p).natAbs + (B.y * D - v * 2 ^ p).natAbs with hK
  have h1 : ‖(z - ((u : ℂ) + (v : ℂ) * I) / (D : ℂ)) * ((2 ^ p : ℂ) * (D : ℂ))‖ ≤ (K : ℝ) := by
    have he : (z - ((u : ℂ) + (v : ℂ) * I) / (D : ℂ)) * ((2 ^ p : ℂ) * (D : ℂ))
        = (z * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I)) * (D : ℂ)
          + ((((B.x * D - u * 2 ^ p : ℤ)) : ℂ) + (((B.y * D - v * 2 ^ p : ℤ)) : ℂ) * I) := by
      push_cast
      field_simp
      ring
    rw [he]
    refine (norm_add_le _ _).trans ?_
    have h2 := norm_center_le ⟨B.x * D - u * 2 ^ p, B.y * D - v * 2 ^ p, 0⟩
    dsimp only at h2
    rw [norm_mul, Complex.norm_natCast]
    have h3 := mul_le_mul_of_nonneg_right hz hDR.le
    rw [hK]
    simp only [Nat.cast_add, Nat.cast_mul] at h2 ⊢
    linarith
  rw [norm_mul, norm_mul, norm_pow, Complex.norm_ofNat, Complex.norm_natCast] at h1
  rw [le_div_iff₀ hER]
  have h4 : ((K * E : ℕ) : ℝ) ≤ ((2 ^ p * D : ℕ) : ℝ) := by exact_mod_cast hle
  push_cast at h4
  have h5 := mul_le_mul_of_nonneg_right h1 hER.le
  refine le_of_mul_le_mul_right ?_ (mul_pos hS hDR)
  rw [one_mul]
  calc ‖z - ((u : ℂ) + (v : ℂ) * I) / (D : ℂ)‖ * (E : ℝ) * (2 ^ p * D)
      = ‖z - ((u : ℂ) + (v : ℂ) * I) / (D : ℂ)‖ * (2 ^ p * D) * E := by ring
    _ ≤ (K : ℝ) * E := h5
    _ ≤ 2 ^ p * D := h4

/-- Complete checker for one value n^(-(a+bi)/d), with certified log candidate `L`. -/
def cpowCheck (p N n : ℕ) (L a b : ℤ) (d : ℕ) (u v : ℤ) (D E : ℕ) : Bool :=
  force (expBall p N ⟨L, 0, 0⟩) fun X =>
    logOK p n L X &&
      force (cpowOfLog p N (logBallOf p n L X) a b d) fun B => closeTo p B u v D E

theorem norm_cpow_sub_le_of_check {p N n : ℕ} {L a b : ℤ} {d : ℕ} {u v : ℤ} {D E : ℕ}
    (hN : 0 < N) (hd : 0 < d) (h : cpowCheck p N n L a b d u v D E = true) :
    ‖(n : ℂ) ^ (-(((a : ℂ) + (b : ℂ) * I) / (d : ℂ))) - ((u : ℂ) + (v : ℂ) * I) / (D : ℂ)‖
      ≤ 1 / (E : ℝ) := by
  unfold cpowCheck at h
  simp only [force_eq, Bool.and_eq_true] at h
  obtain ⟨hok, hcl⟩ := h
  have hn : 0 < n := (of_decide_eq_true hok).1
  exact norm_sub_le_of_closeTo (mem_cpowOfLog hN hn (mem_logBall hN hok) a b hd) hcl

/-- The same with the log candidate computed inside the kernel. -/
def cpowCheckAuto (p N n : ℕ) (a b : ℤ) (d : ℕ) (u v : ℤ) (D E : ℕ) : Bool :=
  forceInt (logGuess p N n) fun L => cpowCheck p N n L a b d u v D E

theorem norm_cpow_sub_le_of_checkAuto {p N n : ℕ} {a b : ℤ} {d : ℕ} {u v : ℤ} {D E : ℕ}
    (hN : 0 < N) (hd : 0 < d) (h : cpowCheckAuto p N n a b d u v D E = true) :
    ‖(n : ℂ) ^ (-(((a : ℂ) + (b : ℂ) * I) / (d : ℂ))) - ((u : ℂ) + (v : ℂ) * I) / (D : ℂ)‖
      ≤ 1 / (E : ℝ) := by
  unfold cpowCheckAuto at h
  rw [forceInt_eq] at h
  exact norm_cpow_sub_le_of_check hN hd h

/-! ### Checkers for cos, sin, exp at rationals -/

theorem cos_sin_sub_le_of_check {p N : ℕ} (hN : 0 < N) (a : ℤ) {d : ℕ} (hd : 0 < d) {u v : ℤ}
    {D E : ℕ} (h : (force (cisBall p N a d) fun B => closeTo p B u v D E) = true) :
    |Real.cos ((a : ℝ) / d) - (u : ℝ) / D| ≤ 1 / (E : ℝ) ∧
      |Real.sin ((a : ℝ) / d) - (v : ℝ) / D| ≤ 1 / (E : ℝ) := by
  rw [force_eq] at h
  have h1 := norm_sub_le_of_closeTo (cisBall_mem hN a hd) h
  have e : ((u : ℂ) + (v : ℂ) * I) / (D : ℂ)
      = (((u : ℝ) / D : ℝ) : ℂ) + (((v : ℝ) / D : ℝ) : ℂ) * I := by
    push_cast; ring
  rw [e] at h1
  constructor
  · have h2 := (Complex.abs_re_le_norm _).trans h1
    simpa only [Complex.sub_re, Complex.add_re, Complex.ofReal_re, Complex.re_ofReal_mul,
      Complex.I_re, mul_zero, add_zero, Complex.exp_ofReal_mul_I_re] using h2
  · have h2 := (Complex.abs_im_le_norm _).trans h1
    simpa only [Complex.sub_im, Complex.add_im, Complex.ofReal_im, Complex.im_ofReal_mul,
      Complex.I_im, mul_one, zero_add, Complex.exp_ofReal_mul_I_im] using h2

theorem rexp_sub_le_of_check {p N : ℕ} (hN : 0 < N) (a : ℤ) {d : ℕ} (hd : 0 < d) {u : ℤ} {D E : ℕ}
    (h : (force (rexpBall p N a d) fun B => closeTo p B u 0 D E) = true) :
    |Real.exp ((a : ℝ) / d) - (u : ℝ) / D| ≤ 1 / (E : ℝ) := by
  rw [force_eq] at h
  have hm := mem_expBall (p := p) hN (mem_ofFrac p a 0 hd)
  have e : (((a : ℂ) + ((0 : ℤ) : ℂ) * I) / (d : ℂ)) = (((a : ℝ) / d : ℝ) : ℂ) := by
    push_cast; ring
  rw [e] at hm
  have h1 := norm_sub_le_of_closeTo hm h
  have e2 : ((u : ℂ) + ((0 : ℤ) : ℂ) * I) / (D : ℂ) = (((u : ℝ) / D : ℝ) : ℂ) := by
    push_cast; ring
  rw [e2, ← Complex.ofReal_exp, ← Complex.ofReal_sub, Complex.norm_real, Real.norm_eq_abs] at h1
  exact h1

/-! ### Demonstrations (non-vacuity of the checkers) -/

/-- n = 50, s = 12.38401494645 + 23.32995957480 i: 50^(-s) to within 10^(-55). -/
theorem demo_cpow_fifty :
    ‖(50 : ℂ) ^ (-((1238401494645 + 2332995957480 * I) / 10 ^ 11))
        - (-90004912458111048614536547227300597511784003
            + 14631314773989298855613704481102905052351394 * I) / 10 ^ 65‖ ≤ 1 / 10 ^ 55 := by
  have h := norm_cpow_sub_le_of_checkAuto (p := 200) (N := 45) (n := 50)
    (a := 1238401494645) (b := 2332995957480) (d := 10 ^ 11)
    (u := -90004912458111048614536547227300597511784003)
    (v := 14631314773989298855613704481102905052351394) (D := 10 ^ 65) (E := 10 ^ 55)
    (by norm_num) (by norm_num) (by decide +kernel)
  exact_mod_cast h

/-- The shifted power 50^(-(s - 11)) needed for ζ(s - 11), to within 10^(-38). -/
theorem demo_cpow_fifty_shift :
    ‖(50 : ℂ) ^ (-((138401494645 + 2332995957480 * I) / 10 ^ 11))
        - (-4394771116118703545631667345083036987880078
            + 714419666698696233184262914116352785759345 * I) / 10 ^ 45‖ ≤ 1 / 10 ^ 38 := by
  have h := norm_cpow_sub_le_of_checkAuto (p := 200) (N := 45) (n := 50)
    (a := 138401494645) (b := 2332995957480) (d := 10 ^ 11)
    (u := -4394771116118703545631667345083036987880078)
    (v := 714419666698696233184262914116352785759345) (D := 10 ^ 45) (E := 10 ^ 38)
    (by norm_num) (by norm_num) (by decide +kernel)
  exact_mod_cast h

theorem demo_cos_sin_two_hundred :
    |Real.cos 200 - 48718767500700591035474790133452419758145432163564 / 10 ^ 50| ≤ 1 / 10 ^ 45 ∧
      |Real.sin 200 - (-87329729721399458173301842115080956943415572973755) / 10 ^ 50|
        ≤ 1 / 10 ^ 45 := by
  have h := cos_sin_sub_le_of_check (p := 200) (N := 45) (by norm_num) 200 (d := 1) (by norm_num)
    (u := 48718767500700591035474790133452419758145432163564)
    (v := -87329729721399458173301842115080956943415572973755) (D := 10 ^ 50) (E := 10 ^ 45)
    (by decide +kernel)
  norm_num only [Int.cast_neg, Int.cast_ofNat, Nat.cast_ofNat, Nat.cast_pow, Nat.cast_one,
    div_one] at h ⊢
  exact h

end FrustratedOptimality.Encl
