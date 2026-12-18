# F27 — first-filter verification of the F6 zero (2026-12-18, Claude Sonnet 5.5; same model family as the producer)
No tier is promoted. The producer's files (`PREREG_FIBO.md`, `RESULT_FIBO.md`, `fibz.c`, `approx_hurwitz.py`,
`certify_approx.py`, `certified_approx_F6.json`) are the handoff files, unchanged. The note "Fibonacci 1" says
"Not verified"; this file records what was and was not rechecked.

## Checked
- **Hashes.** `sha256` of `PREREG_FIBO.md` (57cbfd3e…), `fibz.c` (56bc607d…), `approx_hurwitz.py` (80409cf3…),
  `certify_approx.py` (25a6fbeb…) equal the values printed in the note. This proves the files are those of the note,
  not that the PREREG was frozen before the computation: its freeze time is not in any git history here (the work
  was done outside the repo).
- **Re-run of `certify_approx.py`** (Arb 256 bits, `venv-arb`, 0.9 s): `certified_approx_F6.json` is identical
  (lhs 3.098e-14 < rhs 6.097e-11; negative control, centre shifted by 2e-3: not certified, lhs 1.2e-3).
- **Rouché step read.** Remainder of the linear model ≤ M (r/R)²/(1 − r/R) by Cauchy, M from a positive Dirichlet
  series at real abscissa Re c − R = 1.0036 > 1 (valid: |(n + a)^−s| ≤ (n + a)^−σ); central difference error
  ≤ (M/R)(δ/R)²/(1 − (δ/R)²). Both are standard, and the condition |F(c)| + remainder < |F′(c)| r − derr·r is the
  right one. I found no gap. A reader should still check that M is evaluated with `acb(sig)` real (it is).
- **The function is the periodic chain's zeta.** I built Z from the definition only (distances between points of the
  8-tile word LSLLSLSL, L = τ, S = 1; Z = (2/8) P^−s Σ_{i,j} ζ(s, a_ij)), in `verify/probe_direct_period_word.py`,
  then compared with the package's `2·F(s, 6)` (`verify/cmp_direct_vs_package.py`) at s = 2, 1.5 + 3i, the claimed
  centre and 1.3 + 7i: ratio 1 to 3e-20 in Arb. The triangle weights (1 − |d′|/τ)₊ of the note are therefore, for
  the period 8, the same function as the plain periodic chain. Not checked: the general weight formula for the
  quasi-periodic chain, and n = 8, 10.
- **`fibz.c` control** (gcc -O3): `zero` mode gives ζ(2) = 1.644934066848 (exact 1.6449340668482) and
  ζ(1.3 + 7i) = 1.026007271691 + 0.257655667714i (Arb: 1.02600727003 + 0.257655670472i, within the printed error
  1.25e-7); `F:6` at the claimed centre gives |Z/2| ≈ 6.7e-8 inside the printed tail error 2.6e-3.

## Not checked (still owed)
- The bound |E| ≤ 3 on the counting remainder of the chain; the claims P1, P2, the minima 1e-3, 0.053, 0.100 of F6, F8, F10,
  and "no zero of the chain below t = 3000" (float, tier X).
- A preregistration freeze: add a `prereg/F27` tag only by Xav's decision on the status of the file as received.
- A verification by a different model family (agy quota exhausted on 18 Dec).
