# F18 RESULT: E1-E4 (2026-12-17/18, producer report)

Producer: Claude. **Not independently verified** (producer ≠ verifier, per AGENTS.md rule). No tier claimed or
promoted here — tiers are for the verifier and Xav (PREREG §9: reachable after verification is B for E1-E4
outputs, since E1-E3 are exact rational arithmetic, not C or L; E4 found nothing to certify). ADDENDUM.md records every
point where the run differs from or fills a choice left open by PREREG.md (frozen, tag `prereg/F18`, unedited).
Full outputs: `E*/e*_output.txt`; command lines and hashes: `LOG.md`.

## M1 — disagreements (success: 0)

| Experiment | Disagreements reported |
|---|---|
| E1 (1D exact SW membership, direct vs fast path) | 0 |
| E2 (1D independent brute force) | 0 |
| E3 (2D, criterion (ii) vs Π2 vs brute force vs Π2′) | 0 |

**M1 = 0. Success condition met**, subject to verification of the scripts themselves (not done here).

## M2 — preregistered predictions confirmed (success: all)

- **H3** (three difference-set configurations, q = 7/13/21): all 3/3 confirmed exactly against the hand-derived
  predictions in PREREG §3 (`H3 confirmed: 3 / 3`, each D matching `pred` exactly as a `Fraction`).
- **H4(b)** (two-point-basis lists, ℤ[i] and ℤ[ω]): both confirmed exactly.
  - ℤ[i]: Π2′ holds for N(μ) ∈ {2, 4, 5, 8, 10} — matches the predicted list exactly, no mixed-ideal cases.
  - ℤ[ω]: Π2′ holds for N(μ) ∈ {3, 4, 7, 9, 12} — matches the predicted list exactly, no mixed-ideal cases.

**M2: all confirmed. Success condition met.**

## M3 — certified zeros of the q = 5 function with Re s > 1 (success: ≥ 1)

E4 scanned σ ∈ {1.01, 1.05, 1.15, 1.3}, t from 0, reaching t = 3439.4 before the 1380 s compute budget was spent
(137 580 evaluations). **0 certified zeros found.** Per PREREG §3 H5, this is a **negative outcome within budget**,
not a refutation: existence of such zeros is already a theorem (Saias–Weingartner Th. 4, since q = 5 is not Euler
type by L3); the search may simply not have reached a zero's height or a box small enough, or η may be small. The
box is not enlarged without a dated addendum (PREREG §3), so this result stands as reported: **no zero was detected**
by the 53-bit scan of the four σ-lines σ ∈ {1.01, 1.05, 1.15, 1.3}, 0 ≤ t ≤ 3439.4, plus Newton from line minima.
This is **not** a claim that the box 1 < σ ≤ 1.3 contains no zero: zeros between the lines need not be detected, and
the Arb certification step never ran because there was no candidate (corrected after VERIFY.md N3). The verifier
also gives (VERIFY.md N4, its own result, Tier C until re-checked) an Euler-product argument that there is no zero with
Re s ≥ 1.1733 at any height, so the σ = 1.3 line could not find one; the SW zeros lie in 1 < σ < 1.1733.

**M3 = 0. PREREG's own success criterion (M3 ≥ 1) is NOT met.** This does not fail H0-H4 or M1/M2, and does not
contradict Saias–Weingartner; it is simply an unconfirmed illustration, exactly as PREREG §3 anticipated as a
possible outcome ("That does not contradict SW... reported as 'not found'").

## Coverage

- E1: H1 (two-point) complete to q = 200; H2 (k-point criterion) complete to q = 16 (both as scoped by PREREG §5).
- E3: H4(a)/(b) complete to N(μ) ≤ 25 in both ℤ[i] and ℤ[ω] (as scoped by PREREG §5; |R| up to 4 only for
  N(μ) ≤ 13, per PREREG §3 H4).
- E4: scan reached t = 3439.4 of the preregistered 0 ≤ t ≤ 5000 box before the 1380 s compute budget was spent
  (budget-limited, not t-limited; see PREREG §5, which fixes both the box and the budget before any run).

## H0 control

E1's embedded controls (q = 3, 4, 5, 6 1D formulas) all matched the PREREG §3 H0 formulas exactly, including the
corrected q = 5 formula for n = 1..5 (`corrected_formula_holds_n_1_to_5: True`); E2 checks it further for n ≤ 2000
(`H0 q=5 corrected formula holds for n <= 2000: True`). (Attribution corrected after VERIFY.md N5.) The review's uncorrected q = 5
formula was checked separately and correctly reported as failing (`review_formula_holds: False`), as expected.

## Operational note (not a scientific result)

The run was interrupted between E1 and E2 when the background driver process (started in a prior session,
without `setsid`/`nohup`) was killed by that session ending; it was restarted and completed cleanly. Full detail
in `LOG.md`. No incorrect output was produced or reported at any point; this is recorded for traceability only.

## What this does and does not establish

- This is an exact/finite-check result (E1-E3 use exact rational arithmetic; E4 is a 53-bit floating-point
  search whose Arb certification step would only run on a candidate, and none was found) over the scope fixed in PREREG §0-§1. It
  does **not** establish anything for 3D, irrational offsets, quasicrystals, or beyond the stated q/N(μ) coverage
  (PREREG §0, §7).
- No novelty or priority claim is made (PREREG §8 is not done).
- **Next step per AGENTS.md: an independent verifier should re-run E1-E4 and write `VERIFY.md`.** Only Xav decides
  any tier promotion.

## Round F18b (2026-12-18, producer report, not independently verified): zero-free half-plane for q = 5
Protocol: PREREG "Round F18b", tag `prereg/F18-b`; `E5/e5_output.txt`, `E5/e5_results.json` (4.9 s, single run, no
addendum; the controls were dry-run before the freeze). Controls pass: L(1, χ) to 3e-26; P_in(3) formula against the
direct sum (2e-12); factorisation at 3 + 2i (1.5e-12); A(1.05) = 4.196 > π.

- **HE1 holds.** A(1.1733) = 2.87537602061 ± 8e-14 < π. The verifier's note N4 is confirmed, now in Arb.
- **HE2 holds.** A(1.150) = 3.03284345577 < π (N4's heuristic estimate was about 3.045).
- **U_arg = 1.136** on the 0.001 grid: A(1.136) = 3.139015633578 < π (margin 0.0026), and A(1.135) = 3.14699 > π is
  certified too, so this criterion gives nothing below 1.135.
- **Consequence (if the proof of b.1 is accepted; it is a hand proof, Tier C).** The q = 5 function
  ½(1 + 3·5^{−s})ζ(s) + ½L(s, (·/5)) has no zero with Re s ≥ 1.136, at any height. The zeros to the right of the line
  Re s = 1 whose existence follows from the literature (SW Th. 4) lie in 1 < Re s < 1.136. In the preregistered search
  box of E4 (1 < σ ≤ 1.5), the part σ ≥ 1.136 is empty; the scan lines σ = 1.15 and 1.3 of E4 could not find anything.
- **Not shown.** No zero is exhibited (H5 of round 1 stays "no zero detected"). The bound is not claimed sharp: the
  true supremum of Re ρ is somewhere in (1, 1.136].

**Verification request.** Check b.1 (the factorisation, the three argument bounds, "≡ π mod 2π"), b.2 (the Möbius
formula for P_χ with χ^k, both truncations, the sign and size of the remainder), re-run `E5/f18_e5.py` at
`prereg/F18-b`, and recompute A(1.135), A(1.136), A(1.1733) independently.

## F18b after verification (2026-12-18, `VERIFY_b.md`: accept_with_notes — same model family, first filter only)
Fresh-clone re-run byte-identical; proof of b.1 and enclosures of b.2 reviewed without finding a gap; A at five
values of σ recomputed with mpmath by a different formula (direct correction over 332,442 inert primes ≤ 10^7): all
inside the producer's balls; 80,000 sampled points up to t = 2000 and a targeted search up to t = 2·10^5 on
Re s = 1.136: max |arg| = 2.557 < π, min |F| = 0.226, no sign of a zero. Notes:
- **What is certified and what is not.** A(1.136) < π and A(1.135) > π are Arb statements. "No zero with
  Re s ≥ 1.136" is that plus the hand proof b.1 (Tier C). The words "certified zero-free half-plane" in the PREREG
  heading and the script docstring overstate; read them with this condition.
- **Weak controls (N2).** Three unsound mutants pass C1-C4: dropping arcsin(3·5^{−σ}), dropping arcsin(5^{−σ}),
  replacing arcsin x by x. The controls test the pieces, not the assembly of A; only the verifier's recomputation
  catches them. Rule for the next round: compare A at a dry-run point with a direct sum.
- **N1.** The dry run left no archived trace. **N4.** "L(1, χ) to 3e-26" above is the printed radius; the control
  tests to 1e-30. **N5.** "(1, 1.136]" should read: if zeros with Re s > 1 exist (SW Th. 4, not re-read in this
  round), their real parts are < 1.136.
- **N6 (verifier's own, float, Tier C, not part of this round).** The joint bound
  |arg((1 − w)/(1 + 3w))| ≤ arcsin(4r/(1 + 3r²)), r = 5^{−σ}, would lower the threshold to about 1.1325.
- The root of A(σ) = π is about 1.135676 (float).
Still owed: a verification by another model family (the Antigravity quota was exhausted on 18 Dec 2026), or a Lean
statement of b.1.

## Round F18c (2026-12-18, producer report, not independently verified): joint bound for the 5-part
Protocol: PREREG "Round F18c", tag `prereg/F18-c`; `E6/e6_output.txt`, `E6/e6_results.json` (1.6 s, single run, no
addendum); dry run archived in `E6/dry_output.txt`. Controls pass, including the two new ones: C5, A′(3) against the
direct sum (difference 4e-12); C6, sampled maximum 0.64534248594 against the bound 0.64534248595.

- **HF1 holds.** A′(1.133) = 3.137529879785 ± 4e-13 < π (margin 0.0041).
- **HF2 holds.** U_arg = 1.133; A′(1.132) = 3.14555 > π is certified, so this criterion stops at 1.132.
- **Consequence (if the hand proofs b.1 and c.1 are accepted, Tier C).** The q = 5 function has no zero with
  Re s ≥ 1.133. Chain of bounds so far: 1.1733 (verifier of F18, float) → 1.136 (F18b, Arb) → 1.133 (this round, Arb).
- **Why this line of attack ends here.** A′(σ) is the exact supremum of the argument over the Bohr torus, so no
  sharper argument bound exists; the remaining gap between 1.133 and the true supremum of Re ρ can only be closed by
  using the modulus as well (producer's remark, Tier C, not part of the preregistered claim).

**Verification request.** Check c.1 (image circle, arcsin(4r/(1 + 3r²)), monotonicity of A′), the two new controls,
re-run `E6/f18_e6.py` at `prereg/F18-c`, recompute A′(1.132) and A′(1.133) independently, and test whether the
controls now catch the three unsound mutants of `VERIFY_b.md`.

## F18c after verification (2026-12-18, `VERIFY_c.md`: accept_with_notes — same model family, first filter only)
Fresh-clone re-run byte-identical; proof of c.1 reviewed (circle identities exact on 2000 rational points); A′
recomputed with mpmath by two formulas, inside the producer's balls; root of A′(σ) = π at σ = 1.13249256958
(bracketed to 1e-10, float); 80,001 sampled points on Re s = 1.133, t ≤ 2000: max |arg| = 2.462, min |F| = 0.254.
The three unsound mutants of round b are now caught by C5/C6. Notes:
- **Not a blind test.** The values A′(1.135), A′(1.136) and the root 1.1325 were already in `verify_b/` before the
  freeze: this round confirms in Arb a number that was known in float.
- **Controls still incomplete.** A mutant that drops the 5-part in both A′ and the C5 comparison passes (two lines by
  the same hand); so do a shifted grid with unchanged labels and π replaced by 3.15. The frozen script has none of
  these faults. With a failed control the script still prints verdicts and exits 0, against "any control failure: no
  verdict" (to fix in the next round, cf. LL-19 §3).
- **Wording of "why this line of attack ends here".** Precisely: no bound depending on σ alone can beat A′ (it is a
  supremum over the Bohr torus, not shown attained on the line), and the limit of this criterion is 1.132493, not
  the grid point 1.133. "True supremum of Re ρ" assumes zeros with Re s > 1 exist (SW Th. 4, not re-read).
- **Verifier's own remark (float, heuristic, Tier C).** Maximising the argument on the torus under the constraint
  modulus = 1 gives a threshold of about 1.13224. If the usual Bohr argument applies, sup Re ρ ≈ 1.1322, and 1.133 is
  within 0.001 of it.
- The usage line of `E6/f18_e6.py` still names `f18_e5.py` (cosmetic, file frozen).
Still owed: a verification by another model family, or a Lean statement of b.1 and c.1.

## Round F18d (2026-12-18, producer report, not independently verified): support-function criterion — hypotheses refuted
Protocol: PREREG "Round F18d" (tag `prereg/F18-d`), addendum d.5 (tag `prereg/F18-d2`). Run 1 (`E7/e7_output.txt`):
rc 2, NO VERDICT, control C7 failed (control too weak, and not run in the dry run). Run 2 (`E7/e7b_output.txt`,
`E7/e7b_results.json`, 52 min, rc 0): every control passes, including C5 against the second-hand values.

- **HG1 is falsified.** σ = 1.1323 is not certified: D = −0.00154570686920 ± 9e-16 for the best φ of the grid.
- **HG2 is falsified.** U_support = 1.1325 (D = +5.96e-5), the same as the argument criterion: on every grid point
  the best direction was φ = π/2 and D equals D(π/2).
- **Why: a design error in the preregistration.** The grid φ = π/2 − j/100 tilts towards Re > 0, the side where the
  extreme point of the set of values of Λ lies (its real part is +0.12 according to `VERIFY_c.md`). The useful side
  is φ > π/2. The round therefore tested only directions that could not help, and its negative outcome says nothing
  about the criterion itself.
- **Exploration after the run (float, not a certificate, `E7/phi_side.py`, `E7/delta.py`).** With only p ≤ 2000 and
  the 5-part (the leading term of the tail does not depend on φ), D(φ) − D(π/2) is maximal at φ ≈ π/2 + 0.035,
  with a gain of 0.00201 at σ = 1.1321, 1.1322 and 1.1323. Added to the Arb values of D(π/2), this predicts that
  σ = 1.1323 can be certified (−0.00155 + 0.00201 > 0) and σ = 1.1322 cannot (−0.00235 + 0.00201 < 0). This
  prediction is tested in round F18e.
- **Lessons (see LL-20).** The dry run must execute every control, including those outside the metric range. The
  direction or sign of a search grid must be justified in the preregistration by a stated property of the object.

## Round F18e (2026-12-18, producer report, not independently verified): support function, φ > π/2
Protocol: PREREG "Round F18e", tag `prereg/F18-e`; `E8/e8_output.txt`, `E8/e8_results.json` (637 s, rc 0, single run,
no addendum); dry run with every control, including C7, archived in `E8/dry_output.txt`. All controls pass,
including C5 (second-hand values) and C7 (non-vacuity at σ = 1.10 over φ = π/2 ± 0.4).

| σ | best φ | D(best φ) (Arb) | D(π/2) (Arb, = argument criterion) |
|---|---|---|---|
| 1.1320 | π/2 + 0.035 | −0.00194055915194 | −0.00395800020227 |
| 1.1321 | π/2 + 0.035 | −0.00113736973327 | −0.00315332246687 |
| 1.1322 | π/2 + 0.035 | −0.000334759923363 | −0.00234922497204 |
| **1.1323** | π/2 + 0.035 | **+0.000467271152860** | −0.00154570686920 |
| 1.1324 | π/2 + 0.035 | +0.00126872433797 | −0.000742767287398 |
| 1.1325 | π/2 + 0.035 | +0.00206960052546 | +0.0000595946353514 |
| 1.1326 | π/2 + 0.035 | +0.00286990054111 | +0.000861379764966 |

- **HH1 holds.** σ = 1.1323 is certified (margin 4.7e-4). **HH2 holds.** σ = 1.1322 is not certified with this grid.
- **U_support = 1.1323.** Consequence, if the hand proof d.1 is accepted (Tier C): the q = 5 function has no zero
  with Re s ≥ 1.1323.
  Chain: 1.1733 (float) → 1.136 (F18b) → 1.133 (F18c) → 1.1323 (this round).
- **Distance to the truth (Tier C/X).** The verifier of round c estimated in float that the value set of Λ stops
  containing iπ near σ ≈ 1.13224. If zeros accumulate there, as a Bohr-type argument would suggest, this bound is
  within about 1e-4 of sup Re ρ. That is not shown here: no zero has been found, and the lower side is open.
- The prediction was made from a float exploration done after round d (not a blind test). It was falsifiable in both
  directions and held in both.

**Verification request.** Proof d.1, including the monotonicity in σ by the maximum principle; the branch and bound
(the bound B on f″ for both kinds of factor); the lower bound of the tail used in C7; a re-run at `prereg/F18-e`; and
an independent recomputation of D(1.1323, π/2 + 0.035) and D(1.1322, φ) for φ near π/2 + 0.035 (to check that a
finer φ grid would not certify 1.1322).

## F18d and F18e after verification (2026-12-18, `VERIFY_de.md`: accept_with_notes — same model family, first filter only)
- **Checks.**
  - Fresh-clone re-run at `prereg/F18-e`: byte-identical JSON.
  - Proof d.1 reviewed step by step; branch and bound found rigorous, leaves pruned at depth 60 included.
  - Independent mpmath recomputation: D(1.1323, π/2 + 0.035) = +0.000467275509 and D(1.1322, π/2 + 0.035) = −0.000334755553. The producer's Arb values lie 4.4e-9 below these, as lower bounds should.
- **No direction certifies 1.1322.** Golden-section search over φ gives a best D = −0.000330 at φ = π/2 + 0.0334. The criterion's own threshold is σ ≈ 1.1322412 (float), so it is used up at a 1e-4 grid.
- **Controls blind on one point.** Replacing π sin φ by π in the target term passes every control and would "certify" 1.1322. The frozen script does not contain this fault. A next round needs a second-hand point at φ > π/2 and a check of the target term.
- **Mutants caught only by the proof review.** Four mutants (bound B halved or ×0.01, cubic tail term dropped, lower instead of upper bound of R) change the result by less than the 1e-8 control tolerance.
- **Wording.** "Within about 1e-4 of sup Re ρ" rests on two unproven steps: that iπ lies in the value set for σ below the threshold, and the Bohr/Rouché passage from torus points to zeros. C7 covers only 2 of its 11 directions inside the φ range of the metric.
- **Not checkable from the repository.** That the exploration came after run 2 (the files share an mtime), and that the second-hand values were computed without reading the script.
Still owed: a verification by another model family, and a human verdict on d.1. The Lean core
`lean/ArgCriterion.lean` (compiled, standard axioms only) has not been reviewed.

## Tier decision (2026-12-18, LL-21)
Decided by Xav by explicit delegation to Claude; see `LL.md`, LL-21, for the exact list (B for the exact or Arb
statements replayed by a second agent, C for the hand proofs, nothing in A). A defect found by the cross-family
verification still owed would demote the item concerned to C.
