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

## R1 — kernel-checkable enclosures (`lean/FrustratedOptimality/LeechEncl.lean`), 16 Dec 2026

Producer agent (Claude Code). Nothing here is accepted: every theorem is **proposed tier A (awaiting review)**.

The row closed. Namespace `FrustratedOptimality.Encl`. Fixed point with p binary places: `Ball` (x, y, r) encloses z
when ‖z·2^p − (x + y i)‖ ≤ r (`Mem`). Integer operations only, evaluated by `decide +kernel`.

| Theorem | Statement |
|---|---|
| `Mem.add`, `Mem.mul`, `Mem.divNat`, `mem_ofFrac` | soundness of the ball operations |
| `mem_expBall` | N ≥ 1: `expBall p N B` encloses exp z for every z in B |
| `abs_rexp_sub_le`, `abs_cos_sub_le`, `abs_sin_sub_le` | real exp, cos, sin at a/d with the computed radius |
| `mem_logBall`, `abs_log_sub_le` | if `logOK` (a decidable test) accepts the candidate L, the ball encloses log n |
| `mem_cpowOfLog`, `Mem.cpow_mul` | n^{−s}, s = (a+bi)/d; (ab)^{−s} from a^{−s} and b^{−s} |
| `norm_cpow_sub_le_of_check`(`Auto`) | boolean check true → ‖n^{−s} − (u+vi)/D‖ ≤ 1/E |
| `cos_sin_sub_le_of_check`, `rexp_sub_le_of_check` | the same for cos, sin, exp |
| `demo_cpow_fifty` | 50^{−s}, s = 12.38401494645 + 23.32995957480 i, error ≤ 10^{−55} |
| `demo_cpow_fifty_shift` | 50^{−(s−11)}, error ≤ 10^{−38} |
| `demo_cos_sin_two_hundred` | cos 200, sin 200, error ≤ 10^{−45} |

Deviation from the row's wording: **no reduction modulo 2π and no bound on π**. exp z is computed by halving z
until ‖z/2^k‖ ≤ 1, a Taylor sum (`Complex.exp_bound`), then k squarings (k = 8 for |z| ≈ 100–200). So the precision
is not limited by the 20 digits of `Real.pi_gt_d20`.

`logGuess` (9 Newton steps in the kernel) is untrusted; only `logOK` is used in the proofs. A candidate
L = round(2^p log n) computed outside (Python) is accepted the same way and is cheaper.

### Elaboration time (decides M3)

Measured with `profiler`, one core, p = 200, Taylor length N = 45, n = 50, Im s ≈ 23.33 (scratch files, import time
excluded): `cpowCheckAuto` (L found by Newton in the kernel) **1.45 s**; `cpowCheck` with L supplied **0.38 s**.
49 values n = 2..50 in one file (`set_option Elab.async false` in the scratch file): 67 s wall with Newton,
17 s wall with L supplied, including the import (about 5–8 s). Without that option the file aborts
("failed to create thread": one task per theorem against the `ulimit -v` of `lc_leech.sh`), so M3 certificate files
should use few declarations (one `List.all` check) or pass `-DElab.async=false`.
Whole `LeechEncl.lean` with the three demos: `rc=0 seconds=35`, no warnings.

Conclusion (estimate, not measured on the full sum): M3 is feasible. n^{−(s−11)} = n^{11}·n^{−s}, so one ball per n
serves both ζ(s−11) and L(Δ,s), and only primes need `expBall`. With N = 50–100 terms the cost is of the order of
a minute.

Build and checks: grep for `sorry|native_decide|axiom|opaque|implemented_by|admit` finds no declaration or tactic (one
docstring line says "no `native_decide`"); no `set_option` in the file. Producer's mutants
(`/mnt/data/xdev-cache/leech-olean/mutants/R1_mut{1,2}.lean`): rounding term of `mul` `+3` → `+2`, and Taylor
remainder dropped from `expSmall`; both fail (rc=1). Negative control: a claimed centre shifted by 10^{−54} is
rejected by the kernel. These only show that the statements are tied to the proofs.

```bash
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality   # or a fresh clone with ROOT=<clone>/lean
lean/lc_leech.sh lean/FrustratedOptimality/LeechEncl.lean FrustratedOptimality.LeechEncl
lean/lc_leech.sh /mnt/data/xdev-cache/leech-olean/AuditEncl.lean   # `#print axioms` of the 36 theorems
```

`#print axioms` (log `/mnt/data/xdev-cache/leech-olean/logs/encl_axioms.log`, verbatim):

```
'FrustratedOptimality.Encl.forceNat_eq' does not depend on any axioms
'FrustratedOptimality.Encl.forceInt_eq' depends on axioms: [propext]
'FrustratedOptimality.Encl.force_eq' depends on axioms: [propext, Quot.sound]
'FrustratedOptimality.Encl.abs_div_sub_ediv_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_round_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.natCast_div_add_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_center_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.norm_scaled_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_ofInt' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_ofFrac' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.mul' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.divNat' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_taylor' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_expSmall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_sqIter' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_expBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.abs_re_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.abs_im_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_rexp_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.cisBall_mem' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_cos_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_sin_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_logBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_log_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_cpowOfLog' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.cpow_mul' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_sub_le_of_closeTo' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_cpow_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_cpow_sub_le_of_checkAuto' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.cos_sin_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.rexp_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cpow_fifty' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cpow_fifty_shift' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cos_sin_two_hundred' depends on axioms: [propext, Classical.choice, Quot.sound]
```

### Left open (after R1)

- **No Leech zero is proved here.** M3 still needs the assembly: balls for τ(n) n^{−s} (n ≤ N), `emMain` of R2 in
  ball arithmetic (Bernoulli coefficients, N^{1−w}, division by w − 1: no ball inverse is provided yet; use the
  rational complex inverse with `mem_ofFrac`), the tail from M2e, and the R3 criterion.
- Ball operations for negation/subtraction and multiplication by an integer are not provided (use `mul` with
  `ofInt`).
- `LeechZeros.lean` not touched. `LeechEncl` not added to the root `FrustratedOptimality.lean`.
- Independent verification (fresh clone, axioms, mutants) is requested.
