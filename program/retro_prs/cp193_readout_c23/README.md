# CP-193, conductor 23: compact prime-power order readout (candidate 12 of the retro-PR queue — NOT sent upstream)

Written with AI assistance (Claude, Anthropic). CC BY 4.0. No tier set: status proposed only.
Producer: Claude Code. Review so far: **same-family first filter only** (`review_first_filter/REPORT.md`, verdict
"accept with corrections", corrections applied below). **A cross-family review is owed before anything is sent.**

## What it is
The second half of upstream CP-193 for the S3 channel of conductor 23 (our upstream PR #92 brought the guard only; it
was integrated in `ec9bd90a`). It follows the upstream Q(i) note `beta-radius12-guard-and-compact-readout.md` and
`general-artin-twisted-compact-certificates.md`: same normalised Alpoge band, same transform J, same pre-twisted
observable and rational kernel identity, same three-part leakage budget. Channel: L(s, rho), rho the 2-dimensional
representation of the S3 field of x^3 - x - 1 (the form eta(z) eta(23z)).

**Statement (under the guard).** Under the guard, which already shows every zero with |Im s| <= 18 simple and on the
line, the compact prime-power statistic reproduces order 1 at the first zero 1/2 + i 5.1156833288... It is a finite
consistency check of the Euler data against the guard, as in the upstream Q(i) note, not a new determination of the order.

## Inputs and outputs (numbers copied from the run files)
- Guard: `s3_23_guard.py` (the script of PR #92) run at T = 18, K = 450: `guard_T18.txt`, rc 0, all controls pass,
  18 zeros in the box, all simple and on the line; brackets extracted to `brackets_T18.json`. The zero at 17.1013 is at
  distance 11.985 < 12 from the target, so it is counted with the guarded zeros.
- Readout `readout_c23.py` (`run_main.txt`): 45 240 prime powers up to 1 161 818, 324 translates
  (u = log T, T = 64 (81/64)^a (289/256)^b (14/3)^c (7/3)^d, binomial weights; the last two factors are new "null"
  factors placed on the two nearest guarded zeros).
  Re C = -0.370946334979930651900743173009; target multiplier Re B = 0.37048226108; total analytic error E < 0.0133
  (guarded zeros 1.200e-3, zeros beyond the guard 7.583e-3, left contour 4.509e-3, trivial zero of L at s = 0 1.06e-5).
  Orders consistent with |Re C + n Re B| <= E: only n = 1.
- Control of the implementation (`run_chi4_reproduce.txt`): the same code with the upstream Q(i) data reproduces the
  upstream certified interval: Re C = -0.378705508382091768..., inside (-0.378705508382093, -0.378705508382090);
  10 262 prime powers, as upstream.
- Design variant (`run_variant_no_nulls.txt`): the upstream averaging alone (no null factors) also decides n = 1,
  with a thin margin: Re C = -0.20864, E < 0.18566 (Re B / 2 = 0.18524).
- Mutants, each must NOT reach the order-1 decision, and none does: `wrong_trace` (Frobenius of the wrong field),
  Re C = 0.00938, reads order 0; `no_powers` (prime squares and higher dropped), Re C = -0.31066, no order consistent;
  `tune_off` (listening point moved by 3/2), undecided.

## What the first filter checked (same family)
Independent mpmath route (`review_first_filter/`): the 9 zeros up to 18 fall in the certified brackets; the explicit
formula predicts C = -0.3709463422 - 0.0008047128 i against the arithmetic -0.3709463350 - 0.0008047143 i (about 7e-9);
every bound of the budget re-derived. Corrections asked and applied after the review (so the reviewed file differs
from this one in comments, docstring and exit logic only): a stale comment on the digamma bound, `no_nulls` relabelled
as a design variant, the claim reworded as above.

## Not claimed
No new zero, no new GRH range, no tier. The analytic constants are generous (the remote-zero bound is about 1e-13 in
reality against 7.6e-3 allowed). The Frobenius law is checked against the q-expansion up to 3000 only; beyond, it rests
on theory (agreement with the explicit formula to 1e-8 is supporting evidence).

## Reproduce
`python3 -I readout_c23.py` (about 12 s; python-flint 0.9.0); modes `chi4_reproduce`, `no_nulls`, `wrong_trace`,
`no_powers`, `tune_off`. Guard: `python3 -I s3_23_guard.py 18 1/16 "" 450` (some minutes).
