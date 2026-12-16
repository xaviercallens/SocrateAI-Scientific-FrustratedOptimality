# F15 track L: independent verification

Verifier: adversarial check of the producer's RESULT.md and LOG.md (commit f274a49, branch `poisson-falpha`,
repository triangular-universal-optimality-lean). I did not edit the producer's files. All my files are in
`scratch/verify/` (git-ignored).

## Verdict

**Accept, with notes.** The [A] claims hold. I rebuilt them from a fresh clone, with no prebuilt Triangular olean.
I found no overclaim in RESULT.md. The notes below are limits that RESULT.md mostly states already.

Headline I can endorse: for every alpha > 0, on every rank-2 lattice, Lean proves shifted Poisson summation for
upstream's f_alpha and its transform. From this it proves DeficitIdentity with T = Tpaper >= 0 and summable deficit
terms. So `periodic_unique_single_gaussian_fAlpha_poisson` drops three hypotheses (DeficitIdentity, 0 <= T and
summability) and the free parameter T. It still assumes h_pack and FirstShellStrict (both [L]) and the energy equality.
Axioms are [propext, Classical.choice, Quot.sound]. The commit is local only. It is not pushed or merged.

## What I did (verifier log)

| step | what | result |
|---|---|---|
| V0 | Read PREREG L, RESULT.md, LOG.md, lc.sh, the new file (369 lines), and the frozen upstream statements (`periodic_unique_single_gaussian_fAlpha`, `ShiftedPoisson`, `deficit_identity_of_poisson`, `Tpaper`, `DeficitIdentity`, `atomX`/`dualX`, `lattice_poisson_clm`). | The proof route is sound on paper. The new theorem calls the frozen original theorem, so its conclusion cannot drift. The source has no `sorry`, `axiom`, `admit`, `native_decide`, `implemented_by` or `extern`. The commit touches only the new file and a status note in docs/TODO_POISSON.md. |
| V1 | Pin claims. | Confirmed. `git diff adc7f124 fd4aeeb2 -- lean/OAI/Analysis/Triangular` is empty in openai/math. qfenv's manifest has Mathlib rev d13f23b7. The binary is Lean 4.34.1. |
| V2 | Deviation claim: Lean cannot start under `ulimit -v 4000000`. | Confirmed. I got "failed to create thread". I used 16000000 too, on one thread (-j1), cores 2,3, nice 10. |
| V3 | Fresh `git clone` of tri-d8 at f274a49 into scratch/verify/clone. I wrote my own script (`scratch/verify/vbuild.sh`, not lc.sh). It rebuilds the whole Triangular import closure of PoissonFAlpha **from source** (18 modules) into a private olean dir. tri-olean-out is not on LEAN_PATH. Run detached. | All 18 modules compiled, rc=0, about 55 min (logs/progress.log). The new module took 123 s and had only deprecation warnings. Its 7 `#print axioms` all give [propext, Classical.choice, Quot.sound]. So the producer's olean worry ("raw lean does not check an olean against its source") is settled for the Triangular chain. |
| V4 | My audit file (scratch/verify/Audit.lean). (a) `verifier_endpoint`: I restated the endpoint with every type written out. I proved it without the producer's wrappers `deficitIdentity_fAlpha` and `..._poisson`. It uses only `shiftedPoisson_fAlpha`, the A4 bridge `deficit_identity_of_poisson`, `EA_eq_sharp_value`, upstream `positive`, and the frozen original theorem. (b) `@periodic_unique_single_gaussian_fAlpha_poisson = @verifier_endpoint := rfl`, so the types are identical. (c) `fAlpha α hα = ⇑(gaussianPair α hα).first := rfl`. (d) `#print axioms` for 16 constants, including the upstream lemmas the bridge uses (`pairComplex_eq`, `dualAtom_gaussian`, `input/outputComplex_spectral_atoms`). (e) My own planted `sorry` and axiom. | rc=0. Every real constant gives [propext, Classical.choice, Quot.sound]. My planted controls are flagged as `[sorryAx]` and `[vctl_ax]`. `#print` of upstream `atomFunction` and `spectralParameter` matches the producer's description: z_k(t) = b(k - i t). |
| V5 | Four planted mutants of PoissonFAlpha.lean (scratch/verify/mut), compiled against the rebuilt chain. M1: transform `pairSchwartz a1 a2` instead of `a2 a1`. M2: `+α⁻¹` instead of `-α⁻¹` in the reciprocal case. M4: f_alpha claimed to be its own transform. M3: tail atom with damping 1 instead of 0. | 4/4 rejected (rc=1, with real errors). In each mutant the affected theorems show `sorryAx`. The proof is not vacuous: wrong pairs do not go through. |
| V6 | Independent [X] check in different code (scratch/verify/num_atoms.py, mpmath, 30 digits). It tests the two Gaussian-atom Poisson pairs the bridge uses, (e^{-π z|x|²}, z⁻¹e^{-π|ξ|²/z}) and the reverse pair. It uses complex z with Re z > 0, a skew lattice and a random shift. | Worst difference 2.8e-31 over 8 cases. The planted fault (conj z in the transform) fails by 0.75 to 1.6 when Im z ≠ 0. This is [X] support only. The proof is the Lean one. |

## Findings

1. **Confirmed [A].** `shiftedPoisson_pairSchwartz`, `shiftedPoisson_fAlpha`, `exists_basis_fin2`,
   `Tpaper_fAlpha_nonneg`, `deficitIdentity_fAlpha`, `periodic_unique_single_gaussian_fAlpha_poisson` and
   `ctl_Tpaper_A_zero` all compile from a fresh clone, with the Triangular chain rebuilt from source. They have the
   standard axioms only.
2. **Metric counted correctly.** The original theorem has the hypotheses `hdef`, `hT` and `hsum`, and the free
   parameter `T`. All four are gone. `h_pack`, `hstrict` and `hE` remain. "3 hypotheses removed (target 1)" is accurate.
3. **Not rebuilt by me (note).** I did not recompile the 226 upstream openai/math modules (the OAI oleans) or Mathlib.
   The OAI oleans were built from source at fd4aeeb2 on this machine by `openai-math-src/build.sh`, and its
   progress.log ends with DONE. But raw `lean` does not check them against source. `#print axioms` would still expose a
   `sorryAx` or a new axiom carried in them.
4. **Toolchain path (note).** Neither of us used `tools/lean_pinned.py` / `lake`, and no CI ran. Both builds call the
   same pinned binary directly. This matches RESULT.md.
5. **Compute deviation (note).** `ulimit -v 16000000` instead of 4000000 / 8000000. It is needed and real (V2).
   RESULT.md logs it.
6. **Scope (no overclaim found).** Shifted Poisson is proved only for f_alpha, f_alpha^ and things built from
   upstream's spectral Gaussian atoms. It is not proved for general Schwartz functions. RESULT.md says this. The
   uniqueness theorem still depends on [L] `h_pack` (Thue / Fejes Tóth) and [L] `FirstShellStrict` (Lemma 4.2). The
   Lean user's remaining "Poisson hypothesis" is closed for this f_alpha only.
7. **Governance (note).** docs/TODO_POISSON.md records an owner decision (14 Dec 2026): Poisson stays future work and
   remains a [Tier L] hypothesis. The producer's branch adds a "done" status note above it. The branch is local and
   unmerged, so merging, and so revising that decision, is the owner's call.
8. **Unrelated upstream control.** HighAlphaSeparation.lean holds a deliberate `ctl_sorry` (a planted control). It is
   not in the dependency cone of any theorem above, as the axiom lists show.

No novelty claim.

## Reproduce

```bash
V=/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/L/scratch/verify
# fresh clone (already present): git clone /mnt/data/xdev-cache/tri-d8 $V/clone && git -C $V/clone checkout f274a49
cd $V && setsid nohup ./vbuild.sh > logs/vbuild.out 2>&1 < /dev/null &   # ~55 min; logs/progress.log, logs/*.out
(ulimit -v 4000000; taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I $V/num_atoms.py)
```
