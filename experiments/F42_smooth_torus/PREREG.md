# F42 — Bohr-torus certificates for CsCl and zinc blende with smooth truncation and a second-order bound (prepared 2026-12-20; frozen under tag `prereg/F42` before any run of the claimed strips)
Producer: Claude (Opus 5.5). Tier B proposed for a strip only after a verifier other than the producer; nothing set here.

**Prior search, disclosed (LL-20 §4, LL-31).** F34 failed: truncation slack equal to the torus minimum. The exploration `EXPLORATION.md` (f64, before this file) introduced the `smooth` and `o2` options, found positive margins in smooth mode, and closed the f64 search for cscl at the single point σ = 2.315 with M = 13. The claimed strips below include 2.315 and were chosen from those margin estimates (Adam descent: cscl M = 13, min |Z_S| ≈ 0.105 at 2.31, 0.121 at 2.36, slack 0.085 and 0.068; zns M = 13, ≈ 0.100 at 2.15 against slack 0.096, hence zns 2.15 is **not** claimed, ≈ 0.115 at 2.21 against 0.068). The dry run of the checker used a point outside all claimed strips, σ = 2.40 (already zero-free by dominance): `E1/dry/dry_run_output.txt`. No claimed strip was searched or checked before the tag.

## Claim (per strip)
For σ ∈ [s1, s2] and Z(s) = Σ a(n) n^(−s) (cscl or zns coefficients, exact integers, as in F34 `E1/check_cert.py`), Z has no zero on the strip if a complete binary box tree over the torus [0, 2π]^d (d = π(M)) has every leaf satisfy, with S = {n ≤ N : a(n) ≠ 0, n M-smooth}, w_n = a(n) n^(−sm), sm = (s1+s2)/2:
  max(B1, B2) − slack > 0,
- B1 = |Z_S(c)| − Σ_S |w_n| (K_n·h) (first order, as F33),
- B2 = Re(e^{−iφ} Z_S(c)) − Σ_j |Re(e^{−iφ} ∂_j Z_S(c))| h_j − ½ Σ_S |w_n| (K_n·h)² for an exact rational φ (any φ is valid, |Z| ≥ Re(e^{−iφ}Z), Taylor's theorem with remainder),
- slack = Σ_{n ≤ N, a(n) ≠ 0, n ∉ S} |a(n)| n^(−s1) + T(s1, N) + E, E = Σ_S |a(n)| n^(−s1) ln n · (s2 − s1)/2 (mean value theorem in σ), T the Z³ tail (F32 formula).
The Rust search `rust/frustopt/src/bin/torus.rs` (f64, untrusted) only proposes the tree: `torus <mat> 13 20000 sm sm 0.1 20000000 <pad> <dir> smooth o2`. The checker `E1/check_cert42.py` (python-flint, exact dyadic leaf geometry, exact integer coefficients, 96-bit balls after a 200-bit π check) recomputes everything.

## Plan (frozen)
- **cscl**: M = 13, N = 20000, pad 0.006, cap 20,000,000; eleven strips of width 0.005: [2.310, 2.315], [2.315, 2.320], …, [2.360, 2.365]. Target: Re s ≥ 2.31 (dominance F32: 2.363; F34 left [2.36, 2.363] uncovered, closed here by the last strip).
- **zns**: M = 13, N = 20000, pad 0.004, cap 20,000,000; eight strips [2.170, 2.175], …, [2.205, 2.210]. Target: Re s ≥ 2.17 (dominance 2.2065).
- Order: per material from the top strip downwards; run sequentially under the shared lock after F40, one core pair (2,3), resumable (a strip with an archived verdict is skipped).
- Success per material: every strip from the top down to s certified ⇒ zero-free half-plane Re s ≥ s (dominance beyond). The half-plane is the lowest s reached **without a gap**; strips certified below a failed strip are reported but do not extend the half-plane.
- A failed or undecided strip is reported as failed; no change of M, N, pad, cap or strip width without a dated addendum written before any re-run.

## Controls (failure ⇒ "NO VERDICT", exit 2)
PI (200 bits). C0 certificate header (M, N, primes, `smooth`, `o2`). C1 complete tree (prefix-free, exact Kraft sum 1) for every certificate. C2 tail formula ≥ exact Σ r₃(n) n^(−2.2) over N < n ≤ 2N. C3 planted zero: with the first nonzero shell of a(n) set to 0 the top cscl strip [2.360, 2.365] must **not** certify with its tree. C4 dropped leaf ⇒ C1 fails. C5 soundness: on 40 random leaves of the top cscl certificate, the larger bound never exceeds |Z_S| evaluated (ball) at 10 random points of the box. All controls were executed in the dry run at σ = 2.40 before the freeze.

## Honest prior
cscl margins after E are about 0.016 at 2.31 and larger above; zns about 0.015–0.02 at 2.17. Lower strips may exhaust the node cap. A partial result (for example cscl down to 2.33) is a result; a complete failure is a negative result and is reported as such.

C4 is passed when the checker prints `C1_complete_tree_drop_leaf: FAIL` and exits 2 (the control detects the missing leaf), as in F34.

**Archiving.** Certificates (`E1/certs/*.json`, possibly tens of MB) are kept out of git; each verdict file `E1/verdicts/<mat>_<s1>_<s2>.txt` records the certificate's SHA-256, the search line and the checker output. The certificates are kept on disk and can be regenerated deterministically by the search command.

**Dry runs before the freeze (all outside the claimed strips, σ = 2.40).** `E1/dry/dry_run_output.txt` (checker and the four controls on a 30,398-leaf tree, strip [2.3975, 2.4025], 3 min 45 s); `E1/dry/e2e_output.txt` (`run.sh dry`, search + checker + controls end to end, strip [2.400, 2.405], 4 min 11 s). Found and fixed during the dry runs: the 200-bit π check failed at 128 bits (precision now 200 for the check, 96 for the work); balls over σ inflated derivatives and variation (replaced by the mean-value term E); Python fractions dominated the cost (exact dyadic integers now, same leaf counts 25,560 / 4,838 before and after); the Rust certificate file name rounded σ to 3 decimals (now 4, F33/F34 globs unaffected).

Commands: `flock /mnt/data/xdev-cache/leech-olean/lean.lock experiments/F42_smooth_torus/E1/run.sh > experiments/F42_smooth_torus/E1/run_output.txt` (queued behind F40), then `repro/lean_certify.sh` under the same lock.

## Addendum 1 (2026-12-20, before any claimed strip was searched or checked; tag `prereg/F42-a1`)
A cross-family verifier (Gemini Carbon via `agy`, isolated worktree at `prereg/F42`, report pending at the time of writing) showed that **C1 does not prove a cover**: over the alphabet 2·axis+side, prefix-freeness and Kraft sum 1 accept `[[0],[2]]` (two different axes at the root), which leaves a quarter of the torus uncovered, and it built certificates with 256 and 1024 leaves covering a single box that C1 accepted. The defect is inherited from the F33/F34 checker.
Change, and only this: C1 now also requires `repro/torus_partition_check.is_partition` (at every internal node the children are exactly the two halves {2j, 2j+1} of one axis, recursively; no repeated leaf; symbols in range). Self-test of the new check: 4 valid trees accepted, 7 invalid trees rejected; the verifier's two exploit certificates are now rejected (`C1_complete_tree: FAIL … exact_partition: False`). The dry-run certificate at σ = 2.40 is an exact partition. Strips, M, N, pads, caps, bounds and the other controls are unchanged.

## Addendum 2 (2026-12-20, before any claimed strip was searched or checked; tag `prereg/F42-a2`)
The cross-family report is complete: `V2_gemini/REPORT.md` (Gemini Carbon, verdict **reject** for the checker at `prereg/F42`; mathematics of B1, B2, E, the non-smooth remainder and the tail judged valid; coefficients equal to an independent enumeration for n ≤ 20000; |Z_S| above the slack at 8,000 points with numpy and 50-digit mpmath). Copied unchanged except the home directory replaced by `$HOME`. Its findings and what was done:
1. C1 not a cover proof — fixed in addendum 1; symbols must now also be `int` (not `bool`).
2. Unsound mutants survived every control (removing the quadratic remainder; removing E). C5 is rewritten: certain violations only (lower end of a bound above an upper bound of |Z_S|, no square root of a ball crossing 0), points = adversarial gradient corner + 16 random corners + 10 interior points, on 40 certificate leaves and 30 random boxes of half-widths π/8, π/32, π/128. New C6: |Z_S(s1 or s2, θ) − Z_S(sm, θ)| ≤ E at 40 points, E > 0, and the slack equals non-smooth part + tail + E. New gate `E1/mutants.py`, run by `run.sh` before any strip: six unsound mutants (remainder dropped, sign of the linear term flipped, first-order variation dropped, E not added, E zero, non-smooth part dropped) must each be caught on the dry certificate, else nothing runs. Result now: 6/6 caught (`E1/dry/e2e_a2_output.txt`).
3. Input checks: 3/2 < s1 < s2, unknown mode or material rejected (exit 2), C0 checks the material and integer types, `G.require()` before the leaf loop.
4. Printing: the worst lower bound is printed as a ball, not a rounded float.
Not changed: the mathematics, strips, M, N, pads, caps, success rule. The end-to-end dry run with all changes (`run.sh dry`, σ = 2.40 only): mutant gate 6/6, strip certified, C1–C6 as expected, 9 min 25 s. A second cross-family pass on this addendum is owed.

## Addendum 3 (2026-12-20, before any claimed strip was searched or checked; tag `prereg/F42-a3`)
Second cross-family pass on addendum 2: `V2b_gemini/REPORT.md` (Gemini Carbon), verdict **accept_with_notes**: the partition check resisted ten adversarial constructions and 1,931 fuzzed trees; input checks and the six mutants work; the checker code is judged mathematically sound. Its notes, all control gaps, are closed here:
1. A mutant zeroing the non-smooth remainder survived (C6 only checked the bookkeeping). C6 now also requires NS > 0 and |Σ_{non-smooth} a(n) n^(−s1−it)| ≤ NS at five random heights t (points of the full torus).
2. A mutant halving the tail formula survived (C2 compared it with the single octave N < n ≤ 2N). C2 now requires the formula to exceed a rigorous **lower** bound of the true tail (exact sum on N < n ≤ 2N plus ∫_{|x|>√(2N)+h}(|x|+h)^(−2σ)dx), at σ = 2.2 and at s1: 0.0090747 against 0.0086657 at 2.2.
3. A mutant bypassing the partition check would have survived the gate. The gate (`E1/mutants.py`) now also requires the unmodified checker to reject a crafted non-covering certificate (deepest leaf moved to another axis) through C1, and `run.sh` runs the partition self-test first.
4. C0 also requires M ≥ 2 and N ≥ M; leaves must be a list of lists; the standalone partition check rejects d that is not a positive int.
Gate result: baseline OK, **9/9** unsound mutants caught (remainder dropped, linear sign flipped, first-order variation dropped, E not added, E zero, non-smooth part dropped from the slack, non-smooth part zeroed, tail halved, partition bypassed), 12 min 28 s. Not changed: mathematics, strips, M, N, pads, caps, success rule. The large crafted certificates of the verifier (`V2b_gemini/tmp_*.json`, 1.8 MB each) are not committed.
