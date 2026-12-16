# LEECH_M1b_LOG — milestone M1b of `lean/ROADMAP_LEECH.md` §3

Session of 16 Dec 2026, producer agent (Claude Code). Nothing here is accepted: every theorem is
**proposed tier A (awaiting review)**. A second agent or Xav must rerun the build and the axiom audit.

## Step 0 — `lc_leech.sh` ROOT override (M1 verifier note 2)

`ROOT=${ROOT:-<repo>/lean}`; default unchanged. Tested: default rebuilds `LeechCoeff.lean` (rc=0, 17 s);
`ROOT=<scratch dir>` compiles a file outside the repo that imports `FrustratedOptimality.LeechCoeff` (rc=0, 4 s).
Separate commit.

## M1b — `lean/FrustratedOptimality/LeechTau.lean` (namespace `FrustratedOptimality.Leech`)

Imports: `FrustratedOptimality.LeechCoeff`, `Mathlib.NumberTheory.ModularForms.LevelOne.GradedRing`.
Compile time 49–50 s (`rc=0`, no warnings). No `sorry`, `native_decide`, `axiom`, `set_option` (`grep`).

**Name deviation.** The roadmap writes `ModularForm.qExpansion`; at this pin `qExpansion` is
`UpperHalfPlane.qExpansion` (`ModularForms/QExpansion.lean:167`). Elaborated definition:

```
def FrustratedOptimality.Leech.tau : ℕ → ℂ :=
fun n => (PowerSeries.coeff n) (UpperHalfPlane.qExpansion 1 ⇑CuspForm.discriminant)
```

| Theorem | Statement |
|---|---|
| `E₁₂` (abbrev) | `EisensteinSeries.E (3 ≤ 12) : ModularForm 𝒮ℒ 12` |
| `conv5` (def) | `∑ k ∈ Ioo 0 n, sigma 5 k * sigma 5 (n - k)` (ℕ; the same sum as in `a3`, so `a3` unfolds to it) |
| `bernoulli_twelve` | `bernoulli 12 = -691 / 2730` (`decide +kernel`) |
| `E₁₂_qExpansion_coeff` | `m ≠ 0 → coeff m (qExp E₁₂) = 65520/691 * σ₁₁ m` |
| `E₆_qExpansion_coeff` | `coeff m (qExp E₆) = if m = 0 then 1 else -504 * σ₅ m` |
| `E₆_sq_qExpansion_coeff` | `0 < n → coeff n (qExp E₆ * qExp E₆) = -1008 σ₅ n + 254016 conv5 n` |
| `E₁₂SubE₆SqForm` (def) | `E₁₂ - mcast (E₆.pow 2)` |
| `E₁₂SubE₆SqForm_isCuspForm` | constant term 1 − 1·1 = 0 |
| `E₁₂SubE₆SqForm_qExpansion_eq_smul` | `qExp (E₁₂ − E₆²) = (762048/691) • qExp Δ` (dim S₁₂ = 1, coefficient of q) |
| `tau_formula` | `0 < n → 762048/691 * tau n = 65520/691 σ₁₁ n + 1008 σ₅ n − 254016 conv5 n` |
| **`leechCoeff_eq_sigma_sub_tau`** | `0 < n → (691 : ℂ) * leechCoeff n = 65520 * (σ₁₁ n − tau n)` |
| `tau_one`, `tau_two`, `tau_three` | `tau 1 = 1`, `tau 2 = -24`, `tau 3 = 252` |

Proof follows `ModularForm.discriminant_eq_E₄_cube_sub_E₆_sq` (`LevelOne/GradedRing.lean`) with E₁₂, E₆²
in place of E₄³, E₆². The antidiagonal sum of E₆² is split by `Finset.Nat.sum_antidiagonal_eq_sum_range_succ`,
`sum_range_succ`, `sum_range_succ'`; `Ioo 0 (m+1)` is reindexed by `Ico_add_one_left_eq_Ioo`,
`sum_Ico_eq_sum_range`. The final identity is `linear_combination (65520·691/762048) * tau_formula`
after casting `a3` (`Nat.cast_sub` with `sigma_five_le_sigma_eleven`).

## Exact commands a verifier must rerun

```bash
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality   # or a fresh clone with ROOT=<clone>/lean
lean/lc_leech.sh lean/FrustratedOptimality/LeechCoeff.lean FrustratedOptimality.LeechCoeff
lean/lc_leech.sh lean/FrustratedOptimality/LeechTau.lean FrustratedOptimality.LeechTau
A=/mnt/data/xdev-cache/leech-olean/AuditTau.lean
{ echo "import FrustratedOptimality.LeechTau"; echo "open FrustratedOptimality.Leech"
  for t in bernoulli_twelve E₁₂_qExpansion_coeff E₆_qExpansion_coeff E₆_sq_qExpansion_coeff \
    E₁₂SubE₆SqForm_qExpansion_eq E₁₂SubE₆SqForm_qExpansion_coeff E₁₂SubE₆SqForm_isCuspForm \
    E₁₂SubE₆SqForm_qExpansion_eq_smul tau_formula leechCoeff_eq_sigma_sub_tau tau_one tau_two tau_three; do
    echo "#print axioms $t"; done; echo "#print tau"; echo "#check @leechCoeff_eq_sigma_sub_tau"; } > $A
lean/lc_leech.sh $A
```

## `#print axioms` output (M1b; log `/mnt/data/xdev-cache/leech-olean/logs/m1b_axioms.log`)

```
'FrustratedOptimality.Leech.bernoulli_twelve' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₆_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₆_sq_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_isCuspForm' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_eq_smul' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.tau_formula' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_sigma_sub_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_three' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## Caveats for the reviewer

- Raw `lean` does not check an imported olean against its source: rebuild `LeechCoeff` first (commands above), or
  from a fresh clone with `ROOT=<clone>/lean`.
- The result rests on Mathlib's `E_qExpansion_coeff`, `CuspForm.exists_smul_discriminant_of_weight_eq_twelve`
  (dim S₁₂ = 1) and `discriminant_qExpansion_coeff_one`; these are Mathlib theorems at the pin, axiom-clean above.
- `tau` is defined through Mathlib's Δ = η²⁴; the identity with q∏(1−qⁿ)²⁴ is Mathlib's `discriminant_eq_q_prod`
  (not re-proved here). M5 (lattice meaning of a(n)) stays open. `LeechZeros.lean` untouched (human gate).
- `LeechTau` is not added to the root `FrustratedOptimality.lean` (same as `LeechCoeff`).
