# lean-m5: the Leech series counts Leech lattice vectors (milestone M5)

Second Lake package, separate from `../lean` (Lean v4.34.0-rc2): it uses Lean v4.36.0 because
TauCeti needs it. The pin of `../lean` does not move.

**Status: tier A since 17 Dec 2026, with TauCeti as a named trust base (`../LL.md`, LL-14).** Producer: an AI (Claude Code). Checked by a second, independent agent (accept with notes, `BRIDGE_VERIFY.md`); kernel replay in `../lean/LEECH_KERNEL_REPLAY.md`. Xav read and accepted the lattice definitions at the top of `verify/Ground.lean`.

## Main statements (`LeechM5/Bridge.lean`, `LeechM5/BridgeZero.lean`)

`r(n) := TauCeti.leechLattice.representationNumber n` is the number of lattice vectors x with norm
B(x,x) = n, where B is half the coordinate dot product. `leechCoeff m` is the sigma formula of `../lean`.

- `leechCoeff_eq_representationNumber`: for m >= 1, `leechCoeff m = r (2 * m)`.
- `LSeries_leechCoeff_eq_representationNumber`: `LSeries leechCoeff s = LSeries (fun n => r (2 * n)) s` for every s
  (equal coefficients at every n >= 1; for Re s > 12 the series converges, `leechLattice_LSeriesSummable`).
- `leechLattice_LSeries_ne_zero_of_fourteen_le_re`: no zero in Re s >= 14.
- `leechLattice_LSeries_has_zero_beyond_abscissa`: a zero with 12.384 < Re s < 12.385 and 23.3299 < Im s < 23.3300.

The series is sum r(2n) n^(-s). The Epstein zeta function sum over x != 0 of |x|^(-2s), with |x|^2 = B(x,x), is
2^(-s) times it, so it has the same zeros. That last sentence is not formalised here.

## What must be trusted

- The Lean kernel, `propext`, `Classical.choice`, `Quot.sound`.
- That TauCeti's **definition** `leechLattice` (Golay code, Construction B, one glue vector) is the Leech lattice.
  The kernel checks TauCeti's proofs, not that its definitions are the intended ones. A human should read
  `TauCeti/LinearAlgebra/IntegralLattice/Rank24/Leech/Basic.lean` and what it imports for the definitions.

## Attribution and licence

- The lattice, the Golay code and `representationNumber_leechLattice_two_mul` are the work of
  [TauCeti](https://github.com/TauCetiProject/TauCeti) ("The Tau Ceti contributors", Apache-2.0),
  commit `d91980bdc255e6e50506be147ad9bcb88eb9fcc0` (tag v4.36.0), an **AI-written** library by a third party.
  It is used as a dependency; none of its source is copied here.
- Mathlib, commit `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (Apache-2.0).
- The files of this directory are **AI-written** (Claude Code) and under the licence of this repository (`../LICENSE`).
- That the Leech zeta function has zeros in Re s > 12 is a known theorem (Nakamura and others, see
  `../lean/FrustratedOptimality/LeechZero1.lean`); only the certificate is ours.

## Sources

- Compiled unchanged from `../lean`: `LeechCoeff`, `LeechEncl`, `LeechZeta`.
- `compat/`: copies of `LeechTau`, `LeechEM`, `LeechHecke`, `LeechZeroExist`, `LeechZero1` with proof-only repairs for
  the newer Mathlib. No definition and no statement changes. Every difference is in `compat.patch`.
  The copies can drift from the originals: re-run the `diff` when `../lean` changes.
- `LeechM5/Audit.lean`, output in `AXIOMS.txt`: axioms of the theorems of all these modules.

## Build

The normal route (needs the network; **not tested**, this package was never built from a fresh fetch):

    cd lean-m5 && lake update && lake exe cache get && lake build
    lake build LeechM5.Audit

`lake update` here writes the manifest of this package. TauCeti and its dependencies build from source.

The route that was actually used (no fetch). TauCeti at the commit above, already built with its Mathlib, in a
directory `<T>`. In a scratch copy of `lean/` and `lean-m5/` side by side (never in the repository):

1. in `lakefile.toml`, replace the two `[[require]]` blocks by a path dependency
   (`name = "TauCeti"`, `path = "<relative path to T>"`) and set `packagesDir` to `<T>/.lake/packages`;
2. write a `lake-manifest.json` = the manifest of TauCeti, plus a `"type": "path"` entry for TauCeti, all other
   packages marked `"inherited": true`, `"name": "leech_m5"`;
3. `lake build`, inside a sandbox without network and without access to home directories
   (TauCeti is third-party code and building it runs code).

On the machine used, the scratch tree is `/mnt/data/xdev-cache/lean-m5/bridge/tree/` and the sandbox wrapper is
`/mnt/data/xdev-cache/lean-m5/bridge/lake.py`. Result: `Build completed successfully (8701 jobs)`.
