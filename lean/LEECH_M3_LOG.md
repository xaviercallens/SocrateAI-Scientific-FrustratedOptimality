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
