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
