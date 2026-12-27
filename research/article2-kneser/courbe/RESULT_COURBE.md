# RESULT_COURBE — the family E_12 + c Delta near the Leech lattice (25 December 2026, night)

Written with AI assistance (Claude Code, producer). Protocol `PREREG_COURBE.md`, unchanged. Floating point / ball
arithmetic without a completeness proof: **proposed tier X** for the numbers. No tier is set. Not read by a second model
family.

## Deviation from the protocol, declared
The frozen script (`courbe.py`, mpmath) needs about five hours (one evaluation of F costs 0.6 s): a hot loop written in
Python, against the rule of this folder. It was left running; its output will be added below when it ends. Meanwhile a
second evaluator was written (`courbe_arb.py`, python-flint Arb, 60 digits, tau(n) by another route: the eighth power of
Jacobi's series for eta^3). It changes no criterion. The numbers below come from it (`courbe_arb_output.txt`, 96 s).
Controls C1 and C2 also passed in the frozen script (`courbe_output.txt`, first three lines).

## Controls
- C1 **pass** (both evaluators): h = 2 gives 12.569074758974051639, h = 3 gives 12.194126786027631873 (H1 certified
  brackets: 12.56907475897405163909..., 12.19412678602763187294...).
- C2 **pass** (frozen script): tau(2) flipped moves the root to 12.5611 (gap 0.008).

## P1 — verdict: **refuted as quantified**; the qualitative statement is supported
| eps = 1 + c | sigma*(-1 + eps) | sigma* - log2(1/eps) | gap to log2(2073) = 11.017504 |
|---|---|---|---|
| 1e-1 | 14.5776 | 11.2557 | 0.238 |
| 1e-2 | 17.7406 | 11.0968 | 0.0793 |
| 1e-3 | 21.0064 | 11.0407 | **0.0232** |
| 1e-4 | 24.3115 | 11.0238 | 0.0063 |
| 1e-5 | 27.6288 | 11.0192 | 0.0017 |
| 1e-6 | 30.9495 | 11.0179 | 0.00044 |
| 1e-7 | 34.2711 | 11.0176 | 0.00011 |
| 1e-8 | 37.5930 | 11.0175 | 0.00003 |
The frozen criterion asked for a gap of at most 0.02 at eps = 1e-3, 1e-4, 1e-5, 1e-6. At 1e-3 the gap is 0.0232:
**the prediction fails by its own threshold** and is recorded as failed. I had set the threshold without estimating the
speed of convergence (the gap shrinks by a factor of about 3.8 per decade, i.e. like eps^0.58; log2(3) - 1 = 0.585 is what the prime 3
would give: noted after the fact, not derived).
What the table does show: the root grows like log2(1/eps) without bound, and the difference approaches log2(2073)
monotonically, to 3e-5 at eps = 1e-8.

## P2
**Held** on the Arb evaluator (`courbe_arb_p2_output.txt`): decreasing on the 200 values, from 19.682 at c = -0.99747
to 12.569075 at c = -674/1365 (samples: -0.975: 16.447; -0.899: 14.561; -0.798: 13.654; -0.696: 13.148; -0.595: 12.811).
The curve is above the Leech value 12.9263 for c below about -0.63. The frozen mpmath run is still pending. Note made after the freeze: once F is
decreasing in sigma, P2 is automatic (log(1/|c|) increases with c on this range), so it tests little.

## Reading (no verdict)
In the family Z_c = K zeta(s) zeta(s-11) (1 + c G(s)), for c slightly above -1 there are zeros with real part near
11.0175 + log2(1/(1+c)), arbitrarily far to the right, while at c = -1 exactly (the Leech lattice) the supremum is
12.9263. The family is discontinuous at the Leech point. Elementary reason: for c = -1 + eps the factor 1 + cG tends to
eps instead of 1 far to the right, and G = 1 - 2073 * 2^(-s) + ... reaches 1/(1 - eps) again where 2073 * 2^(-sigma) is
about eps (at heights where the other primes cooperate; this is what Theorem B of H1 makes exact).
For lattices this says nothing new: only 24 values of c are lattices and c = -1 is one of them. For the first article it
qualifies one sentence: "Leech is the unique maximiser" is true among the 24 lattices, not in the modular family around it.

## Limits
- The statement rests on Theorem B of `experiments/F9_frontier/H1/RESULT.md` (proposed tier C there) and on its lemma PM,
  analytic for every prime when sigma >= 12.569: all roots here are above. Not re-derived tonight.
- The series L(Delta x lambda) is cut at 6000 terms; at sigma >= 12.569 the tail is below 6000^(-6).
- No literature search for this round. The effect is elementary and may well be folklore.
- Not in the draft article: nothing enters it before a verifier has accepted it.

## Verification requested
A second model family: recompute three rows of the table with its own code, check the first-order expansion at the prime
2 (1 + 2^11 + 24 = 2073), and re-read the use of Theorem B for non-lattice c.

## Addendum, 25–26 December 2026 — the frozen mpmath run has ended
`courbe_output.txt` (183 minutes): same numbers as the Arb evaluator to every digit printed. Verdicts by the frozen
script itself: **P1 refuted** (gaps 0.0232, 0.0063, 0.00166, 0.000435 at eps = 1e-3 to 1e-6), **P2 held**. The curve is
above the Leech value for c < -0.633. Nothing above changes.
