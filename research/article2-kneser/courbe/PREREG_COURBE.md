# PREREG_COURBE — the family theta = E_12 + c Delta near the Leech lattice (frozen 25 December 2026, night)

Written with AI assistance (Claude Code). New lead, opened after the owner's "continue sur des nouvelles pistes"; it comes
from his lead "the one-parameter family". Frozen before any computation of the curve. Never edited; addenda only.

## Object
For a real c, Z_c(s) = K zeta(s) zeta(s-11) (1 + c G(s)), G = L(Delta, s) / (zeta(s) zeta(s-11)); c = (24h - K)/K for a
Niemeier lattice (notation of `experiments/F9_frontier/H1/RESULT.md`; there c = -1 for Leech, -674/1365 for h = 2).
sigma*(c) = supremum of the real parts of the zeros of Z_c to the right of 12.
Theorem B of that file (tier C there, verified with notes): for -1 < c < 0 the supremum is the root of
F(sigma) = log(1/|c|), where exp F(s) = zeta(s) zeta(s-11) L(Delta x lambda, s) / (zeta(2s) zeta(2s-22)), provided a lemma
(PM) holds at the root; the lemma is analytic for all primes as soon as sigma >= 12.569 (the case h = 2).
So for -1 < c <= -674/1365 the curve is given by a closed form. Only this range is claimed.

## Known before writing
The 19 certified values of H1 (Leech 12.9263417; h = 2: 12.5690747590; h = 3: 12.1941267860). Nothing was computed for
non-lattice values of c.

## Predictions
- C1 (control): the root at c = -674/1365 is 12.569074758974 to 1e-9, and at c = -219/910 it is 12.194126786028 to 1e-9.
  A failure stops the round.
- C2 (negative control): with the sign of tau(2) flipped the root at c = -674/1365 differs by more than 1e-6.
- **P1 (mine): sigma*(c) tends to infinity as c tends to -1 from above**, although sigma*(-1) = 12.9263 for Leech itself.
  Quantified: with eps = 1 + c, sigma*(-1 + eps) - log2(1/eps) tends to log2(2073) = 11.0175 (2073 = 1 + 2^11 + 24 is the
  first-order size of the factor at 2). Held if the difference is within 0.02 of 11.0175 for eps = 1e-3, 1e-4, 1e-5, 1e-6
  and is monotone towards it. Refuted otherwise.
- P2 (mine): on -1 < c <= -674/1365 the curve is decreasing in c. Held if it is on 200 equally spaced values.
- Reading if P1 holds: in this family the Leech lattice is a point of discontinuity; the value 12.926 is not the limit of
  its neighbours. Whether this is written somewhere is not known to me (no literature search done for this round: said).

## Method
mpmath, 40 digits; tau(n) for n <= 6000 from the product formula (exact integers); L(Delta x lambda) summed to 6000 (tail
below 6000^(6.5 - sigma)); root by bisection. Floating point: tier X for the numbers; the statement rests on Theorem B.

## What a positive result would not show
Anything for c > -674/1365 other than the lattice values already certified; anything about lattices (only 24 values of c
are lattices); novelty.
