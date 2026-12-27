/-
Article 2 (Kneser neighbours): statements only. Imports Mathlib and nothing else. Written with AI assistance (Claude Code).

Every proposition below is written with Mathlib notions only (finite sums, real, rational and integer arithmetic).
The words "lattice", "neighbour", "mass", "harmony" appear in comments only: that these formulas describe the Kneser
neighbour operator on a genus of lattices is the content of the literature (LITTERATURE.md), not of this file.

Reading guide. `X` is the finite set of classes of a genus; `w x` stands for 1/|O(x)|; `N x y` for the number of
p-neighbours of `x` in the class `y`; a function `f : X → ℝ` is a vector; the inner product is `∑ x, w x * f x * g x`.
-/
import Mathlib

namespace Article2Kneser.Statements

open Finset

/-- Mass symmetry makes the neighbour operator self-adjoint for the mass-weighted inner product. -/
def SelfAdjoint : Prop :=
  ∀ (X : Type) [Fintype X] (w : X → ℝ) (N : X → X → ℝ),
    (∀ x y, w x * N x y = w y * N y x) →
    ∀ f g : X → ℝ, ∑ x, w x * (∑ y, N x y * f y) * g x = ∑ x, w x * f x * (∑ y, N x y * g y)

/-- With constant row sums `c`, the constant function is an eigenvector for `c`. -/
def ConstantEigen : Prop :=
  ∀ (X : Type) [Fintype X] (N : X → X → ℝ) (c : ℝ),
    (∀ x, ∑ y, N x y = c) → ∀ x, ∑ y, N x y * (1 : ℝ) = c * 1

/-- The orthogonal complement of the constant function (the "frustration" subspace) is stable. -/
def ComplementStable : Prop :=
  ∀ (X : Type) [Fintype X] (w : X → ℝ) (N : X → X → ℝ) (c : ℝ),
    (∀ x y, w x * N x y = w y * N y x) → (∀ x, ∑ y, N x y = c) →
    ∀ f : X → ℝ, ∑ x, w x * f x = 0 → ∑ x, w x * (∑ y, N x y * f y) = 0

/-- "Harmony equals mass share": the squared cosine between the indicator of the class `x` and the constant function,
for the mass-weighted inner product, is `w x / ∑ w`. Written without division on the left:
`⟨e_x, 1⟩² = (w x / ∑ w) * (⟨e_x, e_x⟩ * ⟨1, 1⟩)`, together with the fact that the two norms are positive. -/
def HarmonyEqMassShare : Prop :=
  ∀ (X : Type) [Fintype X] [DecidableEq X] (w : X → ℝ), (∀ x, 0 < w x) → ∀ x : X,
    (∑ y, w y * (if y = x then (1 : ℝ) else 0) * 1) ^ 2
        = (w x / ∑ y, w y) * ((∑ y, w y * (if y = x then (1 : ℝ) else 0) ^ 2) * (∑ y, w y * (1 : ℝ) ^ 2))
      ∧ 0 < ∑ y, w y * (if y = x then (1 : ℝ) else 0) ^ 2
      ∧ 0 < ∑ y, w y * (1 : ℝ) ^ 2

/-- The remainder `e_x - μ·1` (μ the mass share) is orthogonal to the constant function and its squared norm is
`w x * (1 - μ)`: the "frustration" is `1 - μ` in units of `⟨e_x, e_x⟩ = w x`. -/
def FrustrationPythagoras : Prop :=
  ∀ (X : Type) [Fintype X] [DecidableEq X] (w : X → ℝ), (∀ x, 0 < w x) → ∀ x : X,
    ∑ y, w y * ((if y = x then (1 : ℝ) else 0) - w x / ∑ z, w z) = 0
      ∧ ∑ y, w y * ((if y = x then (1 : ℝ) else 0) - w x / ∑ z, w z) ^ 2 = w x * (1 - w x / ∑ z, w z)

/-- The mass shares are positive and add up to one. -/
def MassSharesSumToOne : Prop :=
  ∀ (X : Type) [Fintype X] [Nonempty X] (w : X → ℝ), (∀ x, 0 < w x) →
    (∑ x, w x / ∑ y, w y) = 1 ∧ ∀ x, 0 < w x / ∑ y, w y

/-- Rank 16, p = 2. Rows: E8+E8, E16 (= D16+); entry = number of 2-neighbours of the row lattice in the column class.
Weights 286 and 405 (proportional to 1/|O|). All in integers. -/
def Rank16 : Prop :=
  -- mass symmetry
  (286 : ℤ) * 18225 = 405 * 12870
  -- constant row sums, equal to 2^15 + 2^7 - 1
  ∧ (14670 : ℤ) + 18225 = 32895 ∧ (12870 : ℤ) + 20025 = 32895 ∧ (32895 : ℤ) = 2 ^ 15 + 2 ^ 7 - 1
  -- the second eigenvector (405, -286), eigenvalue 1800, and its orthogonality to the constant function
  ∧ (14670 : ℤ) * 405 + 18225 * (-286) = 1800 * 405 ∧ (12870 : ℤ) * 405 + 20025 * (-286) = 1800 * (-286)
  ∧ (286 : ℤ) * 405 + 405 * (-286) = 0
  -- characteristic polynomial
  ∧ (∀ t : ℤ, (14670 - t) * (20025 - t) - 18225 * 12870 = (t - 32895) * (t - 1800))
  -- the second eigenvalue through Ramanujan's tau(2) = -24
  ∧ (1800 : ℤ) = (-24) * (1 + 2 + 4 + 8) + 2 ^ 4 + 2 ^ 5 + 2 ^ 6 + 2 * 2 ^ 7 + 2 ^ 8 + 2 ^ 9 + 2 ^ 10
  -- the mass shares are 286/691 and 405/691
  ∧ (286 : ℚ) / (286 + 405) = 286 / 691 ∧ (405 : ℚ) / (286 + 405) = 405 / 691

/-- Rank 24, genus-one arithmetic. If a theta series is `E + c·Δ` with `E = 1 + (65520/691) ∑ σ₁₁(n) qⁿ`,
`Δ = q - 24 q² + …` and `24 h` vectors of norm 2 (so `c = 24 h - 65520/691`), then it has `196560 - 576 h` vectors of
norm 4; `c` never vanishes for an integer `h`; and among the Coxeter numbers of the Niemeier root systems (0 for none),
`h = 4` is the one for which `|c|` is smallest. Only the arithmetic is stated here. -/
def Rank24GenusOne : Prop :=
  (∀ h : ℚ, (65520 : ℚ) / 691 * (1 + 2 ^ 11) + (24 * h - 65520 / 691) * (-24) = 196560 - 576 * h)
  ∧ (∀ h : ℤ, (24 * (h : ℚ) - 65520 / 691) ≠ 0)
  ∧ (∀ h ∈ ([46, 30, 25, 22, 18, 16, 14, 13, 12, 10, 9, 8, 7, 6, 5, 4, 3, 2, 0] : List ℚ),
      |24 * (4 : ℚ) - 65520 / 691| ≤ |24 * h - 65520 / 691|)

/-- Rank 24: the 24 pairs (order of the automorphism group, Coxeter number) of the Niemeier lattices, in the order
Leech, A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1+A1, A2+A2+A2+A2+A2+A2+A2+A2+A2+A2+A2+A2, A3+A3+A3+A3+A3+A3+A3+A3, A4+A4+A4+A4+A4+A4, A5+A5+A5+A5+D4, D4+D4+D4+D4+D4+D4, A6+A6+A6+A6, A7+A7+D5+D5, A8+A8+A8, A9+A9+D6, D6+D6+D6+D6, A11+D7+E6, E6+E6+E6+E6, A12+A12, D8+D8+D8, A15+D9, D10+E7+E7, A17+E7, D12+D12, A24, D16+E8, E8+E8+E8, D24.
The sum of the inverse orders is the Minkowski-Siegel mass, and the mass-weighted mean of the Coxeter number is 2730/691
(equivalently: the mass-weighted mean of the cusp coefficient 24 h - 65520/691 is zero). Arithmetic on 24 pairs of integers only:
that these integers are the orders and Coxeter numbers of the Niemeier lattices is the computation of `../dim24/`. -/
def Rank24Masses : Prop :=
  ∀ l : List (ℚ × ℚ), l = [(8315553613086720000, 0), (4107449023856640, 2), (413762786426880, 3), (295882444505088, 4), (716636160000000, 5), (2476694568960000, 6), (108208436847575040, 6), (15485790781440000, 7), (47943914618880000, 8), (573416710078464000, 9), (1213580338790400000, 10), (6763027302973440000, 10), (16019260472033280000, 12), (346657985428193280000, 12), (155103152174530560000, 13), (824788751971516416000, 14), (3887340541213409280000, 16), (31316197926418513920000, 18), (37172693925353226240000, 18), (1924703466207817236480000, 22), (31022420086661971968000000, 25), (477676405704303732326400000, 30), (2029289625631919702016000000, 30), (5204698426366666226930810880000, 46)] →
    (l.map (fun p => 1 / p.1)).sum = 1027637932586061520960267 / 129477933340026851560636148613120000000
    ∧ (l.map (fun p => p.2 / p.1)).sum = 2730 / 691 * (1027637932586061520960267 / 129477933340026851560636148613120000000)
    ∧ (l.map (fun p => (24 * p.2 - 65520 / 691) / p.1)).sum = 0

end Article2Kneser.Statements
