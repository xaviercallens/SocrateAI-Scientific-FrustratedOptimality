# F48 — RESULT, stage X (22 Dec 2026)

PREREG `PREREG.md`, tag `prereg/F48`, unchanged. Producer: Claude (Opus 5.5). **Tier proposed: X (f64 search only).**
No tier set by the producer. Output: `X/search.txt`, `run_output.txt`.

## The preregistered prediction is WRONG

The PREREG predicted: *"the target 2.15 is NOT reached within the budget (first case where we predict a failure), and
the lowest σ certified lies in [2.19, 2.197]"*.

Result: **σ = 2.15 reached CERT_NO_ZERO in 2 517 347 nodes**, well inside the 2·10⁷ cap. The prediction is a miss and is
reported as such; it is not re-fitted. The ladder, which climbs only after a failure, stopped at once, so how far below
2.15 the method could go is not known.

```
wurtzite sigma=2.1500 CERT_NO_ZERO(f64) nodes=2517347 open=0 min|Ztrunc| centre=0.0011 slack=0.0009 certified_volume=1.000000
```

## Why the prediction was wrong, and what is still true

The prediction came from a rough estimate run at a **10⁵-node cap**, where σ = 2.19 was undecided with a margin of about
4·10⁻⁴. I read that thin margin as "the tree will explode". It does grow — 2.5 million nodes against 4 599 for cs at its
own target — but it terminates. **Lesson: a rough estimate at a small cap says how expensive a search is, not whether it
converges; it must not be turned into a prediction about a budget 200 times larger.**

What the rough estimate did show remains true: the wurtzite torus minimum really is an order of magnitude smaller than
in the cubic cases (0.0011 against a slack of 0.0009, a margin of 2·10⁻⁴; CsCl at 2.3125 has 0.1078 against 0.0899).
Ideal wurtzite is the tightest case met so far.

## Status and limits
- f64 search only, at a single σ, with pad 0: **not** certified. Ideal wurtzite is deliberately absent from
  `cert_check_g`, because its tail bound needs a covering-radius argument for a 4-point hexagonal basis that nobody has
  written (see `experiments/F44_temoins/CONSIGNE_AGY_relance.md` §2, left to agy).
- The margin 2·10⁻⁴ is a float quantity from a float search: it is an indication, not a bound.
- The real c/a of ZnS stays out of scope, as the PREREG says.
