# LEECH_M2e_LOG — normalisation (LeechZeta) and milestone M2e (LeechHecke)

Session of 16 Dec 2026, producer agent (Claude Code). Nothing here is accepted: every theorem is
**proposed tier A (awaiting review)**. A second agent or Xav must rerun the build and the axiom audit.

## Task 1 — `lean/FrustratedOptimality/LeechZeta.lean`

For `12 < s.re`: `LSeries leechCoeff s = 65520/691 * (riemannZeta s * riemannZeta (s - 11) - LSeries tau s)`
(`leech_LSeries_eq_zeta_sub_tau`). Summability used and proved: `tau_LSeriesSummable` (7 < Re s, from Mathlib's
non-explicit `CuspFormClass.qExpansion_isBigO`), `sigma_eleven_LSeriesSummable`, `pow_eleven_LSeriesSummable`
(12 < Re s), and `LSeriesSummable_zeta_iff` for ζ. Also `LSeries_pow_eleven`, `LSeries_sigma_eleven`,
`leechCoeff_eq_smul_sub`. Compiled first try: `rc=0 seconds=14`, no warnings. No `sorry`, `native_decide`,
`axiom`, `opaque`, `implemented_by`, `set_option` (grep).

```bash
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality   # or a fresh clone with ROOT=<clone>/lean
for m in LeechCoeff LeechTau LeechZeta; do lean/lc_leech.sh lean/FrustratedOptimality/$m.lean FrustratedOptimality.$m; done
A=/mnt/data/xdev-cache/leech-olean/AuditZeta.lean
{ echo "import FrustratedOptimality.LeechZeta"; echo "open FrustratedOptimality.Leech"
  for t in tau_LSeriesSummable sigma_eleven_LSeriesSummable pow_eleven_LSeriesSummable LSeries_pow_eleven \
    LSeries_sigma_eleven leechCoeff_eq_smul_sub leech_LSeries_eq_zeta_sub_tau; do echo "#print axioms $t"; done; } > $A
lean/lc_leech.sh $A
```

`#print axioms` (log `/mnt/data/xdev-cache/leech-olean/logs/zeta_axioms.log`):

```
'FrustratedOptimality.Leech.tau_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_eleven_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.pow_eleven_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.LSeries_pow_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.LSeries_sigma_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_smul_sub' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_eq_zeta_sub_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## Task 2 (M2e) — `lean/FrustratedOptimality/LeechHecke.lean` — closed in one session

Main theorem: `norm_tau_le : ∀ {n : ℕ}, 1 ≤ n → ‖tau n‖ ≤ 6 / 5 * (n:ℝ)^6`. So K₆ = 6/5 (roadmap expected ≈ 1.2).
The 3–5 session estimate was not needed: Mathlib's `SlashInvariantFormClass.norm_petersson_smul` gives the
SL(2,ℤ)-invariance of y⁶|Δ|, and `ModularGroup.exists_smul_mem_fd` +
`ModularFormClass.qExpansion_coeff_eq_intervalIntegral` do the rest. No lemma is missing; no WIP file, no `sorry`.

| Theorem | Statement |
|---|---|
| `norm_discriminant_le_exp` | ‖Δ z‖ ≤ e^{−2πy} exp(24 r/(1−r)), r = e^{−2πy} (all z ∈ ℍ) |
| `pow_six_mul_exp_le` | y⁶ e^{−2πy} ≤ (3/π)⁶ e^{−6} (y ≥ 0) |
| `norm_discriminant_mul_im_pow_six_le_of_mem_fd` | z ∈ 𝒟 → ‖Δ z‖ y⁶ ≤ (6/5) e^{−2π} |
| `norm_petersson_discriminant` | ‖petersson 12 Δ Δ z‖ = (‖Δ z‖ y⁶)² |
| `norm_discriminant_mul_im_pow_six_smul` | ‖Δ(g•z)‖ im(g•z)⁶ = ‖Δ z‖ (im z)⁶, g ∈ SL(2,ℤ) |
| `norm_discriminant_mul_im_pow_six_le` | ‖Δ z‖ y⁶ ≤ (6/5) e^{−2π} on all ℍ |
| **`norm_tau_le`** | ‖τ(n)‖ ≤ (6/5) n⁶, n ≥ 1 |

Why 6/5: the estimate is e^{2π}·sup ≤ (3/π)⁶·exp(2π − 6 + 24r/(1−r)) with r ≤ 0.0048 on 𝒟; (3/π)⁶ ≤ 0.759,
exponent ≤ 0.45, e^{0.45} ≤ 1.572, product ≤ 1.1932 ≤ 6/5. The unrounded value of this method is about 1.118.
|τ(1)| = 1, so no constant below 1 is possible. Numeric check (Python integers, q∏(1−qⁿ)²⁴, n < 300):
max |τ(n)|/n⁶ = 1.0, at n = 1.

Compile: `rc=0 seconds=32`, no warnings (two earlier failed builds: missing imports, one `gcongr`, one cast).
Imports: `LeechTau`, `ModularForms.Petersson`, `Analysis.Real.Pi.Bounds`, `Analysis.Complex.ExponentialBounds`.
No `sorry`, `native_decide`, `axiom`, `opaque`, `implemented_by`, `set_option` (grep).

Producer's mutant (`/mnt/data/xdev-cache/leech-olean/mutants/M2e_mut.lean`): final constant 1 instead of 6/5
fails (rc=1, type mismatch at line 239). This only shows the statement is tied to the proof, not that 1 is false.

```bash
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality   # or a fresh clone with ROOT=<clone>/lean
for m in LeechCoeff LeechTau LeechHecke; do lean/lc_leech.sh lean/FrustratedOptimality/$m.lean FrustratedOptimality.$m; done
A=/mnt/data/xdev-cache/leech-olean/AuditHecke.lean
{ echo "import FrustratedOptimality.LeechHecke"; echo "open FrustratedOptimality.Leech"
  for t in norm_discriminant_le_exp pow_six_mul_exp_le norm_discriminant_mul_im_pow_six_le_of_mem_fd \
    norm_petersson_discriminant norm_discriminant_mul_im_pow_six_smul norm_discriminant_mul_im_pow_six_le \
    norm_tau_le; do echo "#print axioms $t"; done; } > $A
lean/lc_leech.sh $A
```

`#print axioms` (log `/mnt/data/xdev-cache/leech-olean/logs/hecke_axioms.log`):

```
'FrustratedOptimality.Leech.norm_discriminant_le_exp' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.pow_six_mul_exp_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_le_of_mem_fd' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_petersson_discriminant' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_smul' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_le' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_tau_le' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## Left open / for the reviewer

- Independent verification of `LeechZeta.lean` and `LeechHecke.lean` (fresh clone, axioms, mutants) is requested.
- M3 (first certified zero) still needs R1 (rational enclosures), R2 (Euler–Maclaurin for ζ), R3 (zero existence).
- M2c/M2d, M5, and the gate on `LeechZeros.a` are unchanged. `LeechZeros.lean` was not touched.
- `LeechZeta`, `LeechHecke` are not added to the root `FrustratedOptimality.lean` (same as the other Leech files).
