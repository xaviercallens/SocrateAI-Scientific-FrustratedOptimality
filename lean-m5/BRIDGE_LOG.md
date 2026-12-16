# BRIDGE_LOG — M5 bridge (producer: Claude Code, 16 Dec 2026)

Status of everything below: **proposed tier A (awaiting review)**.

## Setup
- TauCeti `d91980bd`, Lean 4.36.0, Mathlib `fc4f59e5`. Its Leech closure was already built from source by
  `/mnt/data/xdev-cache/lean-m5/build.py`; Mathlib oleans come from the Mathlib cache (downloaded before this session).
- Working copy `/mnt/data/xdev-cache/lean-m5/bridge/`. `run.py` calls `lean` on single files with `LEAN_PATH` set to
  the built oleans, inside bwrap (no network, no home directories), nice 19, cores 2,3, one process tree at a time.
  No `lake update`, no `cache get`, nothing fetched.

## Compiling the existing Leech files on the newer Mathlib
Unchanged: `LeechCoeff` (first try), `LeechEncl`, `LeechZeta`. Repaired copies (definitions and statements identical):

| File | Failure on Mathlib fc4f59e5 | Repair |
|---|---|---|
| LeechTau | `whnf` heartbeat timeout (still at 1,000,000) on `congrArg DFunLike.coe hc` | `rw [← hc, FunLike.coe_smul]` |
| LeechEM | `LE.le.eventuallyLE` no longer applies to a set inclusion; `Finset.prod_le_prod` changed | `ae_of_all`; `prod_le_prod₀` |
| LeechHecke | `congr 1` heartbeat timeout; `prod_le_prod` | `congrArg`; `prod_le_prod₀` |
| LeechZeroExist | `whnf` heartbeat timeout in `le_on_closure` | type ascriptions, `Set.mapsTo_fst_prod` / `_snd_` |
| LeechZero1 | `prod_le_prod`; "maximum recursion depth" in `slope_data` | `prod_le_prod₀`; `set_option maxRecDepth 20000 in` |

The LeechTau repair was kept minimal; the trial with a larger `maxHeartbeats` was dropped. Full diff: `compat.patch`.
The M3 certificate compiles: `LeechZero1` in 75 s (kernel `decide`, no `native_decide`).

## Bridge
- `LeechM5/Bridge.lean` and `LeechM5/BridgeZero.lean` compiled. One first failure: the lattice constant is
  `TauCeti.leechLattice`, not `TauCeti.IntegralLattice.leechLattice` as written in the task
  (`representationNumber` itself is `TauCeti.IntegralLattice.representationNumber`).
- The proof of M5 is `leechCoeff_eq_sigma_sub_tau` + TauCeti's `representationNumber_leechLattice_two_mul`
  + Mathlib's `CuspForm.coe_discriminant`.
- `lake build` of the whole package in a scratch mirror with a path dependency on the built TauCeti:
  `Build completed successfully (8701 jobs)`.

## Audit
- `LeechM5/Audit.lean` -> `AXIOMS.txt`: `theorem constants: 345; listed: 176; outside the allowed set: 0`
  (the 345 include compiler-generated ones; no `axiom` or `opaque` declared in these modules).
- Text search for `sorry`, `native_decide`, `axiom`, `opaque`, `implemented_by`, `unsafe`, `extern` in the compiled
  sources of this repository: two hits, both in comments saying "no `native_decide`".
- Sanity value checked in `Audit.lean`: `r 4 = 196560` through the bridge. TauCeti's independent count of minimal
  vectors (`ncard_vectorsOfNorm_four_leechLattice`) is in a module that is **not** built here, so the two were not
  compared inside Lean.

## `#print axioms`, verbatim
```
'FrustratedOptimality.Leech.leechCoeff_eq_representationNumber' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.LSeries_leechCoeff_eq_representationNumber' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.leechLattice_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechLattice_LSeries_ne_zero_of_fourteen_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]

'FrustratedOptimality.Leech.leechLattice_LSeries_has_zero_beyond_abscissa' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
```

## Open
1. Independent verification (other agent or Xav): fresh rebuild, mutation checks, reading of the statements.
2. Human reading of TauCeti's definitions (`leechLattice`, Construction B, Golay code, `representationNumber`, norm).
3. The fetch-based build of `lakefile.toml` (git requirements) was never run.
4. No external kernel replay (`leanchecker` or other) of the `.olean` files.
5. `LeechZeros.lean` is untouched (human gate).
