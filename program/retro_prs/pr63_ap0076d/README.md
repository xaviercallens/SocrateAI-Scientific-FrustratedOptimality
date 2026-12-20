# AP-007.6d — kernel-checked elementary steps of §2 and §3

**Support contribution (independent check of a paper proof).** This folder formalises in Lean 4 the elementary arithmetic and linear-algebra steps of [Composition of quadratic forms at finite precision](../../foundations-rebuild/composition-of-quadratic-forms-at-finite-precision.md) (AP-007.6d, integrated in commit `60de95b`; the note is unchanged at base `2317af3`). Nothing from the note is assumed: each statement is proved from Mathlib alone. The asymptotic theorem itself is **not** formalised (see "Not covered").

## What is proved (file `AP0076d.lean`)

| Lean name | Statement | Step of the note |
| --- | --- | --- |
| `bitflip_step` | if `u² ≡ −7 (mod 2^(i+3))` then `u` or `u + 2^(i+2)` solves it mod `2^(i+4)` | §2, the bit-flip lift |
| `neg_seven_sq` | `−7` is a square modulo `2^j` for every `j ≥ 3` | §2 |
| `neg_one_four_squares` | `−1` is a sum of four squares in `ZMod (2^j)` for every `j` (smaller moduli by reduction) | §2, `2²+1²+1²+u² = −1` |
| `doubled_product` | in any commutative ring where `−1 = Σ cₖ²` (four squares): `2fg = (f+g)² + Σ(cₖf)² + Σ(cₖg)²` | §2, "at most nine squares" |
| `doubled_product_nine_squares` | over any commutative `ZMod (2^j)`-algebra (e.g. polynomials in `x, y` over `ℤ/M`), `2fg` is a sum of nine squares | §2 as used in §3 and §4 |
| `trace_sq_le_rank_mul_frobenius` | for a real square matrix, `(tr A)² ≤ rk A · ‖A‖_F²` | §3, "trace norm inequality" |
| `det_dvd` | if `M ≠ 0`, `b ≤ l`, `P` is `l × b`, `Q` is `b × l` and `Z` is `l × l` (all integral), then `M^(l−b) ∣ det(PQ + M Z)` | §3, "by multilinearity the minor is divisible by `M^max(l−b,0)`" |

`det_dvd` is the square form of the minor statement. A minor of `4G + MZ` with `G = Σ_{α≤b} a_α a_αᵀ` is again of this form: take the corresponding rows of `4·[a_α]` as `P` and columns of `[a_α]ᵀ` as `Q`. The proof does not use multilinearity. It uses the block identity `M^b · det(PQ + MZ) = M^l · det [[Z, P], [−Q, M·1]]`, which gives the explicit cofactor `det [[Z, P], [−Q, M·1]]`. The hypothesis `M ≠ 0` is used to cancel; in the note `M = N^d ≥ 2`.

**Controls** (also kernel-checked, in the same file):
- `neg_one_not_three_squares_mod_8`: three squares do not suffice modulo 8, so the four squares of §2 are needed.
- `trace_rank_sharp_control`: the rank cannot be replaced by rank − 1 (identity of size 2).
- `det_dvd_sharp`: the exponent `l − b` cannot be raised (`l = b = 1`, `P = Q = 1`, `Z = 0`, `M = 2`).

## Verification

- Pin: Lean `v4.34.0-rc2`, Mathlib `85e3a25e006c35636f0e53b0e9296caca2685bc0`. Inside any Lake project with that pin: `lake env lean AP0076d.lean`. It runs in about 30 s and gives exit 0 with no warnings and no errors (`compile_output.txt`).
- `#print axioms` for all nine theorems: `[propext, Classical.choice, Quot.sound]` only.
- The source contains no `sorry`, `admit`, `axiom`, `native_decide`, `implemented_by` or `extern`.
- It has not been tried on a newer Mathlib. Lemma names such as `WithLp.ofLp_sum` and `det_fromBlocks_zero₂₁` may need renaming there.

## Not covered (open for this check)

- The polarization identity (2) and the coefficient extraction (already replayed numerically in the integration: 11,178 extractions).
- The bound `|minor| ≤ (8T)^l` (Hadamard), the column-norm estimate and the passage from (2) to the rank-one slice.
- The probabilistic constructions of §3 ("small real coefficients") and §4, §5 and §6, and the asymptotic exponents `min(1,2a) ≤ σ ≤ min(√2, 2a)`.
These formal checks therefore do not establish the theorem of §1. They certify that three steps it relies on are correct as stated, with the hypotheses named above.

## Provenance

Written for this repository under CC BY 4.0 by Xavier Callens, with AI assistance (Claude, Anthropic). The Lean kernel is the verifier. No independent human or cross-model review was made before submission. The proofs use only Mathlib (Apache 2.0) as a dependency, and no third-party proof text is copied.
