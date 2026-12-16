## R3 — zero existence (`lean/FrustratedOptimality/LeechZeroExist.lean`), 16 Dec 2026

Producer agent (Claude Code). Nothing here is accepted: every theorem is **proposed tier A (awaiting review)**.

The row closed. General statements (namespace `FrustratedOptimality.ZeroExist`, `f` with `DiffContOnCl ℂ f (ball c r)`,
`0 < r`):

| Theorem | Hypotheses a certificate checks | Conclusion |
|---|---|---|
| `exists_zero_of_norm_lt_on_sphere` | ‖f c‖ < ‖f z‖ on the circle | zero in the open disk |
| `exists_zero_of_approx_on_sphere` | ‖f − g‖ ≤ δ at c and on the circle; ‖g c‖ + 2δ < ‖g z‖ | zero in the open disk |
| `exists_zero_of_linear_approx` | ‖f z − (b + a(z−c))‖ ≤ δ on the closed disk; 2(‖b‖+δ) < ‖a‖r | zero in the open disk |
| `exists_unique_zero_of_deriv_approx` | ‖f c‖ ≤ ε; ‖f′−a‖ ≤ K < ‖a‖ on the disk; ε ≤ (‖a‖−K)r | exactly one zero in the closed disk, ‖z−c‖ ≤ ε/(‖a‖−K) |
| `exists_zero_of_deriv_approx` | same with ε < (‖a‖−K)r | zero in the open disk |
| `exists_zero_of_second_deriv_bound` | ‖f c‖ ≤ ε; ‖f′c−a‖ ≤ η; ‖f″‖ ≤ M; ε < (‖a‖−(Mr+η))r | zero in the open disk |
| `norm_sub_sub_mul_le` | (helper) ‖f′−a‖ ≤ K | ‖f z − f w − a(z−w)‖ ≤ K‖z−w‖ on the closed disk |

Bridges to the Leech series (namespace `FrustratedOptimality.Leech`, disk with 12 < Re c − r):
`leech_LSeries_diffContOnCl`, `leech_exists_zero_of_norm_lt_on_sphere`, `leech_exists_unique_zero_of_deriv_approx`.
Both zero statements also return `LSeriesSummable leechCoeff z` (no junk-value zero).

Routes: minimum of ‖f‖ on the compact disk + `eventually_eq_or_eq_zero_of_isLocalMin_norm` (minimum modulus);
`ContractingWith.exists_fixedPoint'` on z ↦ z − f z / a (simplified Newton). The second one gives "exactly one",
so openai/math Rouché and the qfenv pin are not needed for a single zero.

Non-vacuity: `nonvacuity_sq_sub_two` (z²−2, centre 3/2, radius 1/4) and `nonvacuity_sq_add_two`
(z²+2, centre 3i/2, radius 1/4).

Build: `rc=0 seconds=17`, no warnings. Grep for `sorry|native_decide|axiom|opaque|implemented_by|set_option|admit`:
no match. Producer's mutants (`/mnt/data/xdev-cache/leech-olean/mutants/R3_mut{1,2}.lean`): `<` weakened to `≤` in
the circle criterion, and (‖a‖−K) replaced by (‖a‖+K) in the Newton criterion; both fail (rc=1). This only shows the
statements are tied to the proofs.

```bash
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality   # or a fresh clone with ROOT=<clone>/lean
for m in LeechCoeff LeechZeroExist; do lean/lc_leech.sh lean/FrustratedOptimality/$m.lean FrustratedOptimality.$m; done
lean/lc_leech.sh /mnt/data/xdev-cache/leech-olean/AuditZeroExist.lean   # `#print axioms` of the 12 theorems
```

`#print axioms` (log `/mnt/data/xdev-cache/leech-olean/logs/zeroexist_axioms.log`, verbatim):

```
'FrustratedOptimality.ZeroExist.exists_zero_of_norm_lt_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_approx_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_linear_approx' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.norm_sub_sub_mul_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.exists_unique_zero_of_deriv_approx' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_deriv_approx' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_second_deriv_bound' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.nonvacuity_sq_sub_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.nonvacuity_sq_add_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_diffContOnCl' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_exists_zero_of_norm_lt_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.leech_exists_unique_zero_of_deriv_approx' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
```

### Left open (after R3)

- **No Leech zero is proved here.** M3 (F1.1) still needs a numeric certificate at
  c ≈ 12.38401494645 + 23.32995957480 i: R1 (rational enclosures), R2 (Euler–Maclaurin for ζ), the tail of
  L(Δ,s) (M2e gives |τ(n)| ≤ (6/5)n⁶), and a bound on ‖f c‖ plus a derivative bound K (or an affine approximation
  with error δ). With r = 0.01 the closed disk lies inside the rectangle of the frozen statement F1.1.
- Counting zeros in a square (Rouché / argument principle) is not formalised; not needed for M3.
- `LeechZeros.lean` not touched. `LeechZeroExist` not added to the root `FrustratedOptimality.lean`.
- Independent verification (fresh clone, axioms, mutants) is requested.

## R2 — Euler–Maclaurin for ζ (`lean/FrustratedOptimality/LeechEM.lean`), 16 Dec 2026

Producer agent (Claude Code). Nothing here is accepted: every theorem is **proposed tier A (awaiting review)**.

The row closed. Namespace `FrustratedOptimality.EM`. Definitions: `poch w k = w(w+1)…(w+k−1)`,
`emMain w N K = Σ_{1≤n<N} n^(−w) + N^(1−w)/(w−1) + N^(−w)/2 + Σ_{1≤j<K} poch w j · B_{j+1}/(j+1)! · N^(−w−j)`.

Main theorem `norm_riemannZeta_sub_emMain_le`: for N ≥ 1, m ≥ 1, Re w > 1 − 2m, w ≠ 1,

    ‖ζ w − emMain w N (2m)‖ ≤ ‖poch w (2m)‖ · |B_{2m}| / (2m)! · N^(1 − Re w − 2m) / (Re w + 2m − 1).

The domain covers every Re w > 0 (more than the Re w > 1 that M3 needs). Error order N^{−Re w − 2m + 1}.

| Theorem | Statement |
|---|---|
| `abs_bernoulliFun_two_mul_le` | \|B_{2m}(t)\| ≤ \|B_{2m}\| on [0,1] (cosine series) |
| `integral_bernoulli_parts`, `integral_cpow_eq_trapezoid`, `emPiece_step` | integration by parts on [n, n+1] |
| `riemannZeta_eq_emMain_sub_of_one_lt_re` | exact formula ζ w = emMain w N K − Σ_i emPiece w K (N+i), Re w > 1, K ≥ 1 |
| `riemannZeta_eq_emMain_sub` | the same for Re w > 1 − K, w ≠ 1 (identity theorem on `riemannZeta₁`) |
| `norm_riemannZeta_sub_emMain_le_of_bound` | remainder bound for any order K, given \|B_K(t)\| ≤ C on [0,1] |
| **`norm_riemannZeta_sub_emMain_le`** | the bound above, even order 2m |
| `norm_riemannZeta_sub_two_le` | order 2 written out: error ≤ \|w(w+1)\|/12 · N^{−Re w − 1}/(Re w + 1), Re w > −1 |
| `sanity_zeta_zero`, `sanity_zeta_two` | non-vacuity: ζ(0) = −1/2 from the formula; ‖ζ(2) − 5/3‖ ≤ 1/6 |

Size of the bound at w = 1.384 + 23.33i (floating point in Python, indicative only, not part of any proof):
m = 3, N = 20: 4.6e-6; m = 5, N = 20: 4.3e-9; m = 6, N = 30: 1.0e-12.

Build: `rc=0 seconds=35`, no warnings; one informational `Try this: ring_nf` message without a location
(log `/mnt/data/xdev-cache/leech-olean/logs/em_build.log`). Grep for
`sorry|native_decide|axiom|opaque|implemented_by|set_option|admit`: no match. Producer's mutants
(`/mnt/data/xdev-cache/leech-olean/mutants/EM_mut{1,2}.lean`): constant 1/12 replaced by 1/13 in the order-2 bound,
and correction term w N^{−w−1}/12 replaced by /11; both fail (rc=1). This only shows the statements are tied to the
proofs.

```bash
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality   # or a fresh clone with ROOT=<clone>/lean
lean/lc_leech.sh lean/FrustratedOptimality/LeechEM.lean FrustratedOptimality.LeechEM
lean/lc_leech.sh /mnt/data/xdev-cache/leech-olean/AuditEM.lean   # `#print axioms` of the 17 theorems
```

`#print axioms` (log `/mnt/data/xdev-cache/leech-olean/logs/em_axioms.log`, verbatim):

```
'FrustratedOptimality.EM.abs_bernoulliFun_two_mul_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.integral_bernoulli_parts' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.integral_cpow_eq_trapezoid' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.emPiece_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.summable_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_tsum_emPiece_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.tsum_emPiece_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.tsum_natAdd_cpow_eq_of_one_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.riemannZeta_eq_emMain_sub_of_one_lt_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.EM.differentiable_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.differentiableOn_tsum_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.riemannZeta_eq_emMain_sub' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_emMain_le_of_bound' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_emMain_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_two_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.sanity_zeta_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.sanity_zeta_two' depends on axioms: [propext, Classical.choice, Quot.sound]
```

### Left open (after R2)

- R2 is analytic only: M3 still needs R1 (rational enclosures of n^{−w}, N^{1−w}, hence of exp, log, cos, sin) to
  evaluate `emMain`, then the tail of L(Δ,s) (from M2e) and the certificate (bound on ‖f c‖ and derivative) for R3.
- ζ(s) and ζ(s−11) are both covered; no bound on ζ′ is given here (R3 can use Cauchy estimates or the circle
  criterion).
- `LeechZeros.lean` not touched. `LeechEM` not added to the root `FrustratedOptimality.lean`.
- Independent verification (fresh clone, axioms, mutants) is requested.
