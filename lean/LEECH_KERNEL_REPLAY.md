# Leech track: kernel replay of the built oleans with `leanchecker`

Date: 16 Dec 2026, 22:00 to 22:17 CET (night profile). Repo HEAD `d4341e5` (its Lean sources are identical to
`8c703fa`; `d4341e5` only adds `lean/LEECH_M4_SCOUT.md`). This file certifies nothing new mathematically: it re-checks
already committed proofs. Every theorem keeps its current status, **proposed tier A (awaiting review)**; no tier is
promoted here.

## 1. What was run

- **Main pin** (`lean/lean-toolchain` = `leanprover/lean4:v4.34.0-rc2`): `leanchecker` of that same toolchain,
  `Lean (version 4.34.0-rc2, x86_64-unknown-linux-gnu, commit 6a10ac8c22beadecabdbb0919c2b50214762f91d, Release)`.
  No other Lean version touched these oleans.
- **Rebuild first.** `LeechZero1.olean` was older than its source (comment-only commit `6bf8429`), so all ten modules
  were rebuilt from HEAD with `lean/lc_leech.sh` in import order (oleans in `/mnt/data/xdev-cache/leech-olean/`),
  then hashed, then replayed. All ten builds rc=0 (seconds: Coeff 18, Tau 45, M2b 53, Zeta 7, Hecke 18, ZeroExist 15,
  EM 28, Encl 33, Zero1 115, M2d 22).
- **Replay**: one module per call, `leanchecker -v FrustratedOptimality.<M>`, `nice -n 19`, `ionice -c3`,
  `taskset -c 1-6`, `ulimit -v 20000000`, one Lean process at a time, MemAvailable checked before each step
  (19-20 GB throughout). `leanchecker` replays every declaration of the module into the environment of its imports
  through the kernel; imports (including Mathlib) are trusted, not replayed. Its own docstring says it is "not an
  external verifier": it uses the same kernel as `lean`, and it detects environment hacking, not kernel bugs.
- **Second pin** (`lean-m5/`, `leanprover/lean4:v4.36.0`): `leanchecker` of 4.36.0
  (`commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`) on the producer's oleans `lean-m5/bridge/out/LeechM5/{Bridge,BridgeZero}.olean`,
  inside the same bwrap sandbox as `lean-m5/build.py` (no network, `--clearenv`, no home directory, the whole lean-m5
  tree bound read-only). The sources there are byte-identical to `lean-m5/LeechM5/Bridge.lean`, `BridgeZero.lean` of
  the repo (sha256 `9966a80a…`, `28144f54…`). The TauCeti closure replay (254 + 1 with `--fresh`) was done by the
  verifier (`lean-m5/BRIDGE_VERIFY.md` §3) and is not repeated.
- `--fresh` was never needed: no module crashed.
- Driver, logs and the audit file: `/mnt/data/xdev-cache/leech-olean/replay/` (`run.sh`, `driver.log`, `lc_*.log`,
  `m5_*.log`, `m5_replay.py`, `AuditReplay.lean`, `audit.log`).

Pitfall met on the way: `leanchecker` finds its sysroot by calling `lean --print-prefix` on `PATH`. With elan's
default `lean` first on `PATH` it loads the 4.33.1 `Lean.olean` and stops with `incompatible header`. The driver
therefore runs it with `PATH=<4.34.0-rc2 toolchain>/bin:/usr/bin:/bin`.

## 2. Results

| Module | Pin | leanchecker rc | seconds | olean sha256 |
|---|---|---|---|---|
| FrustratedOptimality.LeechCoeff | 4.34.0-rc2 | 0 | 11 | `a52f0a7113d139b87d9aa72e0bd5c49986ef8605724cd271c337f3da790d162f` |
| FrustratedOptimality.LeechTau | 4.34.0-rc2 | 0 | 42 | `011b45b6fe244c9b97f05683a5183c71452ae791ccd5e638264794e436c0205b` |
| FrustratedOptimality.LeechM2b | 4.34.0-rc2 | 0 | 21 | `d3e0a149fb485c90432756e4b370be236ea9eaa095c1c9deb2102e14fa902178` |
| FrustratedOptimality.LeechZeta | 4.34.0-rc2 | 0 | 9 | `688e7d2380ae1f138915ee076ef0165f9e339800e176aa7100c98c91e1f8906d` |
| FrustratedOptimality.LeechHecke | 4.34.0-rc2 | 0 | 9 | `1fd2009cae5f362b3edbdf3b4f5d80754c7f2d1dc97813cf6c363b334a1d5d5c` |
| FrustratedOptimality.LeechZeroExist | 4.34.0-rc2 | 0 | 9 | `c93ceb2099088dd536ef1a1a543ee89f70edb57bb56470e00b8190b65494388a` |
| FrustratedOptimality.LeechEM | 4.34.0-rc2 | 0 | 11 | `f64071dbcc3234ab9e698931c7dcd1eec81d37744526a76e0c79287557804caf` |
| FrustratedOptimality.LeechEncl | 4.34.0-rc2 | 0 | 12 | `e101587432d9dcc81234347c1f1d09a301f4238af402b500c0e024f996936069` |
| FrustratedOptimality.LeechZero1 | 4.34.0-rc2 | 0 | 32 | `e45201afcdb82500798a2d4275024a4c22c256e782f1a658016009b7520a7e02` |
| FrustratedOptimality.LeechM2d | 4.34.0-rc2 | 0 | 10 | `997ac0381c22277b34de75730ed88f386fae9aa656edc56696d92083af62608f` |
| LeechM5.Bridge | 4.36.0 (bwrap) | 0 | 14 | `465643ea3573a222c2771eeda368afc2ec3abd9c8d43dc8a03f671b40c688ed9` |
| LeechM5.BridgeZero | 4.36.0 (bwrap) | 0 | 13 | `bea43696fdb2607b5d3de33b2ce52112663e3dccea5378d41e8a38f08de498f0` |
| FrustratedOptimality.LeechZeros | — | not replayed | — | no olean exists anywhere on this machine (the file imports all of Mathlib and keeps its frozen `sorry`; it was not built and is not touched) |

12/12 built modules: rc=0.

## 3. Axioms

`AuditReplay.lean` (built against the replayed oleans with `lc_leech.sh`, rc=0) walks every constant recorded in
each module's olean, takes the union of `collectAxioms`, and flags any axiom, opaque, non-safe definition or
`implemented_by`:

| Module | constants | axioms used (union) | flagged |
|---|---|---|---|
| LeechCoeff | 46 | Classical.choice, Quot.sound, propext | none |
| LeechTau | 36 | same | none |
| LeechM2b | 214 | same | none |
| LeechZeta | 8 | same | none |
| LeechHecke | 15 | same | none |
| LeechZeroExist | 12 | same | none |
| LeechEM | 60 | same | none |
| LeechEncl | 146 | same | `Encl.logIter._unsafe_rec`, `Encl.sqIter._unsafe_rec`, `Encl.taylor._unsafe_rec` |
| LeechZero1 | 152 | same | `Zero1.powsGo._unsafe_rec`, `Zero1.sumB._unsafe_rec` |
| LeechM2d | 39 | same | none |

The five `_unsafe_rec` constants are the compiler's auxiliary copies of five ordinary structurally recursive
`def`s (`taylor`, `sqIter`, `logIter`, `sumB`, `powsGo`); the source has no `unsafe`, `partial`, `implemented_by`,
`opaque`, `axiom` or `native_decide`. The kernel-side definitions that the proofs (`decide +kernel`) unfold are the
safe ones; the union of axioms already includes every constant, `_unsafe_rec` included, and stays at the standard three.

`#print axioms` of the headline theorems, verbatim from `audit.log`:

```
'FrustratedOptimality.Leech.leech_LSeries_ne_zero_of_twentyseven_halves_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_eq_zeta_sub_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_exists_unique_zero_of_deriv_approx' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_second_deriv_bound' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.EM.riemannZeta_eq_emMain_sub' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_cpow_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_zero_near' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_exists_zero_re_gt_twelve' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_3353_div_250_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_13_412_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
```

M5 (second pin), from `lean-m5/AXIOMS.txt` (producer, not re-run here):

```
'FrustratedOptimality.Leech.LSeries_leechCoeff_eq_representationNumber' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_representationNumber' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## 4. Limits

- Imports are trusted by `leanchecker` without `--fresh`: Mathlib (main pin) and TauCeti (second pin) oleans are not
  replayed here. For TauCeti see `lean-m5/BRIDGE_VERIFY.md` §3.
- Same kernel as `lean`: this rules out environment tampering by tactics or elaborator extensions, not a kernel bug.
  An independent kernel (lean4lean, nanoda) was not run.
- `LeechZeros.lean` is outside this replay (not built; frozen `sorry`).
- Request: independent check of this replay (rerun `run.sh` phases 2-3 and compare hashes and rc) by another agent or Xav.
