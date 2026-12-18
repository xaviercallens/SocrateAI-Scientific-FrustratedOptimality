# F21 RESULT (2026-12-18, producer report, not independently verified)

Producer: Claude (Fable 5.2). No tier promoted; reachable after verification: B for the Arb statements, C for the
hand proofs of the three criteria (PREREG §3). Protocol: `PREREG.md` (tag `prereg/F21`) and addendum §7 (tag
`prereg/F21-b`). Run 1 is void for verdicts (control C1 failed because of the producer's certification ladder, see
`LOG.md` and §7); everything below is run 2 (`E1/e1b_output.txt`, `E1/e1b_results.json`, 346 s). Part B is identical
in both runs.

**Object.** Z_h(s) = K ζ(s)ζ(s−11) + (24h − K) L(Δ, s), the Epstein zeta of a Niemeier lattice with Coxeter number h
(K = 65520/691); zeros with Re s > 12 ("rebel zeros") are the solutions of ζ(s)ζ(s−11)/L(Δ, s) = w_h = 1 − 24h/K.

## Controls: pass (run 2)
C1 Leech zero 12.3840149465 + 23.3299595748 i re-certified (winding 1); C2 coefficients (integers ≥ 0, a_h(1) = 24h,
a_30(2) = 179280); C3 shifted square has winding 0.

## Part A — zeros
- **HA1 holds.** The three h = 2 centres of the Drive document each lie in a square of half-side 1e-3 containing
  exactly one zero (Arb, argument principle): 12.366224 + 14.008193 i, 12.048773 + 49.441283 i, 12.192355 + 95.014245 i.
  The other session's claim is reproduced with independent code (its script is not in the repo and was not used).
- **HA2 not met (negative within the box).** No candidate for h = 3 in the search box (4 lines, t ≤ 1500).
- Search results (floating search, non-exhaustive; the three right-most candidates certified):

| h | candidates with Re s > 12.003, t ≤ 1500 | right-most certified zero | Lo(h) (certified left edge) |
|---|---|---|---|
| 0 (Leech) | 75 | 12.726345 + 1401.9757 i | 12.7253 |
| 2 (A1^24) | 82 | 12.436035 + 1083.4179 i | 12.4350 |
| 3, 4, 5, …, 46 (17 values) | 0 | none | none |

  By-product for Leech: the zero near 12.7263 + 1401.98 i is to the right of every zero certified so far in the repo
  (for the previous right-most zero, near 12.6963 + 875.01 i: Arb left edge 12.68635, Lean disc bound 12.6961; t ≤ 1000), so sup Re ρ ≥ 12.7253 once verified. The second one,
  12.696351 + 875.0112 i, is the repo's known right-most zero.

## Part B — zero-free half-planes (no zero of Z_h with Re s ≥ U(h))

| h | w_h | U(h) | criterion | Lo(h) | Drive estimate σ* (Bohr, Tier X) |
|---|---|---|---|---|---|
| 0 | +1.0000 | 13.412 | i0 | 12.7253 | 12.912 |
| 2 | +0.4938 | 12.582 | ii | 12.4350 | 12.539 |
| 3 | +0.2407 | 12.199 | ii | none | 12.270 — **above U** |
| 4 | −0.0125 | 12.008 | ii | none | 12.116 — **above U** |
| 5 | −0.2656 | 12.226 | ii | none | 12.167 |
| 6 | −0.5187 | 12.525 | i | none | 12.174 |
| 7 | −0.7718 | 12.462 | i | none | 12.176 |
| 8 | −1.0249 | 12.413 | i | none | 12.177 |
| 9 | −1.2780 | 12.374 | i | none | — |
| 10 | −1.5311 | 12.341 | i | none | — |
| 12 | −2.0374 | 12.291 | i | none | 12.176 |
| 13 | −2.2905 | 12.271 | i | none | — |
| 14 | −2.5436 | 12.253 | i | none | — |
| 16 | −3.0498 | 12.224 | i | none | — |
| 18 | −3.5560 | 12.201 | i | none | — |
| 22 | −4.5685 | 12.167 | i | none | — |
| 25 | −5.3278 | 12.148 | i | none | — |
| 30 | −6.5934 | 12.125 | i | none | — |
| 46 | −10.6432 | 12.083 | i | none | 12.159 — **above U** |

- **HB1 holds (3/3):** U(4) = 12.008 ≤ 12.02, U(3) = 12.199 ≤ 12.25, U(46) = 12.083 ≤ 12.12. The producer's hand
  predictions (12.008, ≈12.2, ≈12.08, U(2) ≈ 12.6, U(8) ≈ 12.4, U(0) = 13.412) were close; U(5) = 12.226 (predicted ≈12.2).
- **Three values of the Drive table are refuted as sup Re ρ:** for h = 3, 4, 46 the heuristic estimate lies in a
  certified zero-free half-plane. The other listed values are inside [Lo, U] or below U and are not tested.
- **HB-min ("frustration minimal at h = 4"):** certified against h = 0 and h = 2 (U(4) = 12.008 < 12.4350 < 12.7253);
  **undecided for the 16 other values of h** (no certified zero). What IS certified: A3^8 has the smallest U in this table (U depends on the three criteria and the 0.001 grid), and its rebel zeros, if any are ever exhibited, satisfy 12 < Re s < 12.008.

## Reading (producer's, Tier C, for the verifier to attack)
- The qualitative picture of the Drive note survives for what could be tested (h = 4 is extreme; h = 0 is certified more frustrated than h = 2,
  because Lo(0) = 12.7253 > U(2) = 12.582), but its numbers for h = 3, 4, 46 do not.
- Why nothing is found for h ≥ 3 at accessible heights: for w_h < 0 a zero needs arg G(s) = π, and
  |arg ζ(1+ε+it)| ≤ Σ_p arcsin(p^{-1-ε}), which grows like log log of the primes involved; for h = 3 a zero needs
  |G| = 0.24, i.e. |ζ(1+ε+it)| ≈ 0.24, below what occurs for t ≤ 1500. So "the sign of w matters" has a concrete
  form: positive w not too small (h = 0, 2) is reached at low height; h ≥ 4 needs astronomical height (verifier: arg G stays in
  [−1.54, 1.34] for t ≤ 1500). For h = 3 nothing of the kind is shown: only that min |G| = 0.294 > 0.241 for t ≤ 1500; the
  verifier's rough guess is t ~ 1e5-1e7. Existence of
  rebel zeros for those h is not addressed here (it would follow from Bohr-type arguments, as in the Lean proof M4 for
  Leech, not from a search).

## What this does not say
No value of sup Re ρ; no exhaustivity of the zero lists; criteria (ii)/(iii) are not sharp; nothing on novelty.
The monotonicity proofs of PREREG §3 are the producer's and unchecked.

**Verification request.** Re-run `E1/f21_e1b.py` from a fresh clone at `prereg/F21-b`; recompute with independent
code (mpmath) the six certified zeros, the Part B table (at least h = 0, 2, 3, 4, 8, 46, with the three criteria),
and check the proofs of criteria (i)-(iii); check that run 1 is reported honestly; attack the "reading" section.
Write `VERIFY.md`.

## After verification (2026-12-18, `VERIFY.md`: accept_with_notes)
Run 2 reproduced byte for byte from a fresh clone; formula, zeros, U(h) and the proofs of (i)-(iii) confirmed with
independent code; wording corrected above (notes N2-N5). Two things to keep in mind:
- **N1 (verifier's finding, uncertified, Tier C).** For w_h < 0 the bound |arg G(s)| ≤ A(σ) (a decreasing sum of
  arcsines over primes) is itself a criterion, and A(12.035) ≈ 3.1346 < π. If certified, U(h) ≤ 12.035 for every
  h ≥ 5, far below the values 12.083-12.525 of the table, which are an artefact of criteria (i)-(iii). Preregistered
  as round F21c.
- **N6 (erratum).** The times written "~12:25" (PREREG §7) and "~12:20"/"~11:55" (LOG) were the producer's guesses and
  are wrong by about 25 minutes; git and the `E1/start*.txt` files give the true order: tag `prereg/F21` 11:53:5x →
  run 1 → tag `prereg/F21-b` 12:00:51 → run 2 12:00:5x. The order of events is as stated.

## Round F21c (2026-12-18, producer report, not independently verified): the argument criterion
Protocol: PREREG §8, tag `prereg/F21-c`; `E2/e2_output.txt`, `E2/e2_results.json` (10 s, first run, no addendum).
Controls pass: prime zeta P(2) to 2.5e-31; S(3) formula against the direct sum (4e-12); A(12.010) = 4.358 > π
(the criterion is not vacuous).

- **HD1 holds.** A(12.035) = 3.13456954525 ± 1.5e-12 < π (margin 0.0070). The verifier's float value 3.1346 is confirmed.
- **HD2 holds, with equality.** U_arg = 12.035 on the 0.001 grid: A(12.034) = 3.1624 > π is certified too, so this
  criterion gives nothing below 12.034.
- **Consequence (if the proof in §8.1 is accepted).** For every h ≥ 4, Z_h has no zero with Re s ≥ 12.035. The
  table of Part B becomes U(h) ≤ min(old U(h), 12.035): unchanged for h = 4 (12.008), lowered for all h ≥ 5
  (they were 12.083 to 12.525).
- **Ordering now certified at the top.** sup Re ρ(Leech) ≥ 12.7253 > 12.582 ≥ sup Re ρ(A1^24) ≥ 12.4350 > 12.199 ≥
  sup Re ρ(h) for every other h (12.199 is U(3); 12.035 covers h ≥ 5; 12.008 is U(4)). So the Leech lattice and
  A1^24 are, in this order, the two Niemeier lattices whose zeta function has zeros furthest to the right.
  Before this round the comparison of h = 2 with h = 6, 7 was undecided.
- **Still undecided.** Which lattice has the smallest sup Re ρ: no lower bound exists for any h other than 0 and 2
  (no zero with Re s > 12 has been found for them). Nothing here is claimed to be sharp.
- All five Drive estimates for h ≥ 5 quoted by the verifier (h = 5, 6, 7, 8, 12) and the one for h = 46 (12.159) lie
  above 12.035, hence are not sup Re ρ. (The Drive numbers for h = 5-12 were read by the verifier's report, not
  re-read by the producer in this round.)

**Verification request.** Check the proof of §8.1 (principal logarithms, arcsin bound, monotonicity, the step
"G = w < 0 ⇒ |Im log G| ≥ π"), the enclosures of §8.2 (prime zeta truncation, tail of the remainder), re-run
`E2/f21_e2.py` at `prereg/F21-c`, and recompute A(12.034), A(12.035) independently.

## F21c after verification (2026-12-18, `VERIFY_c.md`: accept_with_notes)
Fresh-clone re-run byte-identical; proof of §8.1 and enclosures of §8.2 found correct (w_3 = 219/910 > 0,
w_4 = −17/1365 < 0, so "h ≥ 4" is exact); A(12.010), A(12.034), A(12.035) recomputed to 12 digits by a different
organisation; 1.2 million sampled points, max |Im log G| = 1.298 at σ = 12.035, no violation; 5/7 mutants caught by
the controls. Notes applied:
- **Wording.** "Certified" in the ordering bullet above and in the commit title of this round means: the numbers are
  certified in Arb; the implications rest on hand proofs (criterion (ii) of Part B and §8.1) that are still Tier C.
- **Weak controls.** Two mutants (S(σ − 11/2) counted once; tail interval dropped) pass C1-C3 without changing HD1,
  HD2 or U_arg; only the verifier's recomputation sees them. A future round should add a control on the middle term.
- **Timestamps.** The prereg commit and `E2/start.txt` carry the same second (12:39:55); their order rests on the
  script's mtime (12:39:31) and the output time (12:40:05).
- A = π at σ ≈ 12.03474 (verifier, float): U_arg = 12.035 is the grid rounding of that value.
- The Drive estimates for h ≥ 5 were re-read by this verifier (12.159 to 12.177): all above 12.035.

## Note of 2026-12-18 (evening): F21 and F21c against result H1 of the paper; round F21d abandoned
The paper (section F9, item H1, Tier C+B) already certifies sup Re ρ for every Niemeier class: σ*(h = 2) =
12.569074758974…, σ*(h = 3) = 12.194126786027… (widths 2e-30, 2e-29), and brackets of width about 2e-5 for the 16
classes with h ≥ 4, all below 12.035, in the strict order h = 0 > 2 > 3 > 9 > 10 > 8 > 12 > 7 > 13 > 14 > 16 > 6 > 18 >
22 > 25 > 5 > 30 > 46 > 4. The producer of F21 and F21c did not take this into account. Consequences:
- F21 and F21c are weaker than H1. They are consistent with it, and so they are independent cross-checks:
  - h = 2: Lo = 12.4350 ≤ 12.5691 ≤ U = 12.582;
  - h = 3: 12.1941 ≤ U = 12.199;
  - h ≥ 4: all σ* < 12.035 = U_arg.
  They are not new bounds, and the ordering stated in the F21c result is superseded by H1.
- A support-function round F21d (per-class thresholds, the method of F18e) was explored in float
  (`E3_explore/explore.py`, `explore_out.txt`; actual Satake angles from τ(p), p ≤ 5000). The float thresholds
  (h = 4: 12.004; 46: 12.018; 5 and 30: 12.024; 8–10: about 12.034–12.036) reproduce the order of H1 at the ends.
  But they can only be upper bounds and cannot beat the H1 brackets, so the round was abandoned before any
  preregistration. Its draft script is not in the repo.
- Lesson (to LL-20 §4): before opening a round, search the paper and the earlier rounds for the same quantity.

## Cross-check note (2026-12-18, night)
An independent float computation of the convex-hull (Bohr) threshold gives sigma_conv(2) = 12.5691 and sigma_conv(3) = 12.1941, reproducing result H1 of the paper; files in `crosscheck_h2/`. Not a new result.
