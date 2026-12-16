# F15 track L log (Lean: Poisson for the real minorant f_alpha)

Worktree /mnt/data/xdev-cache/tri-d8, branch `poisson-falpha` created from origin/main (c7b1c72) after `git fetch`.
Build: `lc.sh` in this directory (raw `lean` 4.34.1 with the LEAN_PATH of openai-math-src/build.sh, i.e. the
pinned Mathlib of qfenv and openai/math fd4aeeb2 = adc7f124 for the triangular files, plus the prebuilt Triangular
oleans in /mnt/data/xdev-cache/tri-olean-out, whose sources are identical to origin/main: `git diff 9f50365
origin/main -- lean` is empty). `tools/lean_pinned.py` needs `lake env` in the upstream dir, which this machine's
upstream build (serial raw-lean build) does not have; lc.sh uses the same lean binary and flags
(`-DautoImplicit=false --root=lean`).

| it | what | result |
|---|---|---|
| 0 | Read PREREG L, TODO_POISSON, PeriodicUpstream, PeriodicDeficit, Poisson2Inst/Coset/Def, upstream GaussianPair, Normalization, PairPoisson, LatticePoisson, FourierPair. | Route found: upstream `inputComplex a x = tail_a(atom_h x) + finite_a(atom_H x)` with CLMs on C(Spectrum,C), `atom_k x t = exp(-pi b(k - i t)|x|^2)`, `dualAtom_q = z^-1 exp(-pi|x|^2/z)`; these are exactly `atomX/dualX` of Poisson2Inst. Upstream `pairComplex_eq` says pairComplex is real-valued, so no conjugation step is needed. f_alpha is a real linear combination of such pieces (large case) or of a Gaussian and such pieces (reciprocal case). No obstruction. |
| 1a | First compile of draft PoissonFAlpha.lean with `ulimit -v 4000000`. | ERROR: "failed to create thread" (lean cannot start under 4 GB address space). Same with `-j1`. |
| 1b | `ulimit -v 8000000` (PREREG value). | ERROR: "failed to read file ...Rayleigh.olean.private": lean mmaps the Mathlib oleans (6.1 GB on disk). Deviation, logged: `ulimit -v 16000000` in lc.sh. This bounds address space, not RAM; peak RSS seen 6.7 GB (mostly shared file-backed pages); single thread (`-j1`), cores 2,3, nice 10. |
| 1c | LEAN_PATH order: my empty scratch/olean/Triangular shadowed tri-olean-out. | ERROR "object file ... Poisson2Inst.olean does not exist". Fix: symlinks of the prebuilt oleans into scratch/olean/Triangular (no file of tri-olean-out modified). |
| 1d | Compile draft (sections 1-3). | Sections 1-2 (complex Poisson pairs, upstream atoms, `shiftedPoisson_pairSchwartz`) compile; 2 errors (`pairSchwartz` not opened in section 3); `shiftedPoisson_fAlpha` uses sorryAx through the errors. 213 s. |
| 2 | Section 3 rewritten with typed `hP` and `rfl` unfoldings of `reciprocalGaussianPair`; section 4 added (basis, `Tpaper ≥ 0`, `deficitIdentity_fAlpha`, uniqueness theorem without the hypothesis, check at A). | rc=0, 0 errors, all 7 `#print axioms` = [propext, Classical.choice, Quot.sound]. One info message "Try this: ring_nf". 130 s. |
| 3 | Locate the `ring` fallback (copy with `ring1`). | Line 86 (`spc_smul`): sides equal up to how the summand is written; replaced by `ring_nf`. |
| 4 | Final compile with olean output (`-o scratch/olean/Triangular/PoissonFAlpha.olean`). | rc=0, 198 s, warnings only (deprecated `SchwartzMap.smul_apply`, `dif_pos`, `dif_neg`), axioms as in it 2. |
| 5 | Planted controls (scratch/Ctl.lean, importing the new olean): a `sorry` theorem and a custom axiom. | Flagged: `[sorryAx]`, `[ctl_cheat_F15]`. `#check` of the two main statements recorded in scratch/ctl.out. |
| 6 | Local commit f274a49 on branch `poisson-falpha` (PoissonFAlpha.lean + status note in docs/TODO_POISSON.md). Not pushed. | Metric = 3 hypotheses removed (target 1). |
