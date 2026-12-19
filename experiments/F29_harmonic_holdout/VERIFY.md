# F29 / Harmonic.TwoLayer / F28 — VERIFY (first filter, same model family; 2026-12-19)
Verifier: Claude (Sonnet 5.5), independent session. SAME FAMILY as the producer: this is a first filter, not the cross-family check that is owed. No tier set, nothing committed. Scratch outputs in `verify/`.

## Verdicts
| Item | Verdict |
|---|---|
| (1) lean/Harmonic/TwoLayer.lean | **accept_with_notes** |
| (2) F29 hold-out | **accept_with_notes** |
| (3) F28 handoff, replay, phases | **accept_with_notes** |

## (1) Lean
- Recompiled (`VMEM_KB=40000000 flock … lc_leech.sh`): rc 0, 21 s (`verify/lean_recompile.txt`); 12 `#print axioms` lines, all `[propext, Classical.choice, Quot.sound]`. grep: no `sorry`, `admit`, `native_decide`, no user `axiom`.
- Statements read, not just compiled. `two_layer_zero_iff` (a1·a2<0, 0<n1<n2: zeros are exactly σ0+2πik/log(n2/n1), σ0=log(−a2/a1)/log(n2/n1)) and `_same` (a1·a2>0, offset k+½, log(a2/a1)) have the correct hypotheses; `beat_spacing`, `local_factor_zero_iff` (1−p^(1−s)=0 ⇔ s=1+2πik/log p) say what the README says. `nacl_toy_zeros`: with a(1)=−6, a(2)=12, σ0=log 2/log 2=1, correct; header, docstring and README all say "toy only", and state σ_real≈1.6–1.8 ≠ 1.
- `naclCoef` box: a vector of norm n has |x|≤√n≤n for n≥1, so Icc(−n,n)³ is complete (n=1: |x|≤1). Parity uses Int `%` (non-negative result), so negative sums are handled. Values −6, 12, −8 agree with my brute force (`verify/coefs_out.txt`).
- Notes: (a) docstring of `local_factor_zero_iff` says the factor "divides the checkerboard and triangular sums"; the factorisation is not in Lean (README says so, the docstring does not). (b) The file is a toy; the NaCl instance is the only crystal content, and it only uses 2 of the shells. No overclaim found otherwise. (c) The README "rc 0, 21 s" reproduces.

## (2) F29
Commands/numbers:
- Tag: `prereg/F29` on origin → e6c4942 (08:01:31); contains PREREG, harm.py, analyse29.py, pilot_*.json, SHA256SUMS; `start.txt` 08:01:41 and hold_*.json 08:04–08:14 follow. harm.py and analyse29.py at HEAD are byte-identical to the tag (cmp).
- Fresh rerun of pent2 from the tag (`python3 -I harm.py pent2 150 400`, ~3 min): 59 zeros, identical to `hold_pent2.json` (max |Δ| = 0.0) (`verify/rerun_diff.txt`). `analyse29.py .` reproduces `analyse_output.txt` exactly.
- Own brute-force a(n), n≤8 (`verify/v_coefs.py`): nacl (1,−6)(2,12); col (1,−2)(2,−4)(3,8); pent2 (1,−0.382)(2,−1.618)(5,4); tri3 (1,−3)(2,3); pent (1,−2.618)(2,0.618). Rule A/B parameters in PREREG/RESULT/analyse_output confirmed (col A T=9.065 o=½, B T=5.719; pent2 A 9.065 o=½, B 3.904).
- Own KS (`verify/v_ks.py`, asymptotic without Stephens correction, plus Monte Carlo): same conclusions; p-values within a factor ≈3 of the shipped ones (nacl 8e-12 vs 1.4e-12; col A 2.6e-7 vs 1.2e-7; col B 2.9e-6 vs 1.5e-6; pent2 A 6.6e-9 vs 3.3e-9; pent2 B 2.8e-2/MC 2.4e-2 vs 2.4e-2). Code in analyse29.py is correct (Stephens-corrected asymptotic).
- Verdict table: P0 holds (0.021<0.10); P1 fails (A 0.126<0.15 but A−B = −0.002 vs required ≥0.03; reverse also not met → honest "not discriminated", margin 0.03 applied as written; T3 gives 0.124 too); P2 holds (0.131<0.15); P3 holds (0, 0). Scored honestly. RESULT's numbers match the output.
- Scanner bias test (pent2, t∈[300,320], σ grid 0.05 from 1.50 to 2.30, t step 0.01, thresholds 0.35 and 1.0×median; `verify/scan_out.txt`): fine scan finds the same 4 zeros as the 4 in `hold_pent2.json`; threshold 1.0 finds none more (81 candidates all converge to the same 4). No miss detected in this ONE window; not a proof of completeness elsewhere, and σ>2.26 is not scanned.
Defects, ranked:
1. **Window deviation (minor, not result-changing).** PREREG says σ∈[1.55,2.25]; the zeros analysed include Newton limits σ∈[1.5,2.6]: nacl 8/18, col 4/33, pent2 11/59 lie outside [1.55,2.25] (`verify/sigma_window.txt`). Restricting to the window: nacl 0.016 (n=10), col A 0.121 / B 0.108 (B better by 0.013, still < 0.03 margin), pent2 A 0.137 (n=48): all verdicts unchanged. Should be stated in RESULT.
2. **harm.py docstring/`T` field contradicts PREREG rule A**: the docstring and printed `n1 n2 T` implement rule B (first opposite-sign shell) and called it "frozen"; analyse29.py uses A and B correctly. Printed T for col/pent2 in hold_output.txt is B's, which can mislead a reader.
3. **P3 absence is bounded by the scanner**: grid σ ≤ 2.25 (+Newton), so "no zero with σ ≥ 1.55" is untested above ≈2.3 (pent2 has zeros at σ≈2.33–2.4). P3 prereg wording has no upper bound; RESULT says "with its window" but the window is [1.55,2.25].
4. PREREG says "nacl has ≥ 20 zeros in the window"; found 18. Power statement slightly wrong (no consequence).
5. KS treats zeros as independent and the 0.13 mean for col/pent2 against a null of 0.25 is a weak concentration compared with nacl (0.02): "supported out of sample" for pent2 is fair, but the offset ½ rests on a single material (as RESULT says). A is the first-two-shell rule on pent2 whose dominant shell is n=5 (a=4.0): the rule is arbitrary there; the pattern (T=9.065=T₂ with offset ½) is also what any structure with 2π/log 2 and ½ offset gives; no other candidate (e.g. T=2π/log(5/1)=3.904, p 0.02) was close.
Overclaim check: RESULT's "Reading" paragraphs are suitably hedged (float, tier X, cross-family owed). Nothing promoted.

## (3) F28
- `cmp` of all handoff files vs `/mnt/data/xdev-cache/dl-1219/h2/handoff/harmonie` (7 files) and `h1/handoff/harmonie2` (13 files): all identical.
- `replay_harmonie1.py` run (`verify/replay_out.txt`): the shipped `analyse.py` does `stats.kstest((t/P)%1,'uniform')`: nacl+cscl T2 p = 2.1e-2 (n=13), whereas KS of 2·distance gives 1.3e-7 and the exact binomial (12/13 within 0.1, P(d<0.1)=0.2) gives 4.3e-8 (I verified C(13,12)·0.2¹²·0.8+0.2¹³ = 4.3e-8). So the statement "the shipped analyse.py computes a weaker test" is correct (it tests uniformity of the phase and is hurt by the wrap at 0/1); the added lines are right. Note RESULT_HARMONIE claims "p = 1.7e-8" for H1, which matches neither my 1.3e-7 (KS) nor 4.3e-8 (binom) exactly: order-of-magnitude agreement only; not reproduced. Also the pooling "nacl+cscl at T₂" is not CsCl's own rule period (21.84); post hoc.
- `certified_zero_phases.py` run (`verify/phases_out.txt`): distances 0.039, 0.079, 0.075, 0.052, 0.032; max 0.079; (0.16)⁵ = 1.05e-4 ✓. Defect: the 0.08 threshold is taken from the data (max observed) and the five zeros are those used to build the rule; the 1e-4 is explicitly "post hoc" but is a lower bound on a chance probability, not a p-value. Shell data (ZnS (3,−4)(8,12), CsCl (3,−8)(4,6), diamond (3,4)(8,12)) NOT independently recomputed by me; the centres t were not re-certified.

## Not done
No cross-family check; no Arb certification; the finer scan covered one window of one material; ZnS/CsCl/diamond shells and Harmonie 2–3 results not recomputed; time used ≈ 10 min compute.
