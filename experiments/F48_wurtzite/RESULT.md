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

## Addendum 1 (22 Dec 2026, later) — my "tightest case" claim was an artefact of scale, and agy certified the target

**Correction of the paragraph above ("the wurtzite torus minimum really is an order of magnitude smaller … tightest case met so
far").** That sentence compared absolute values, and in the integer-norm convention n = 72|x|² every term carries the global
factor 72^(−σ) ≈ 8.5·10⁻⁵ at σ ≈ 2.15–2.19. Compared with the first term, the margins are:

| case (search values) | (centre − slack) | first term \|a₁\| n₁^(−σ) | relative margin |
|---|---|---|---|
| wurtzite, σ = 2.19 | 0.0004 | 0.00293 | **13.6 %** |
| wurtzite, σ = 2.15 | 0.0002 | 0.00335 | 6.0 % |
| CsCl, σ = 2.3125 (certified, F42) | 0.0179 | 0.6306 | 2.8 % |
| ZnS, σ = 2.2025 (certified, F42) | 0.0415 | 0.3558 | 11.7 % |

So ideal wurtzite is **not** tighter than the cubic cases in relative terms; CsCl is. The 13.6 % at σ = 2.19 is the figure agy
(Gemini) gave independently in its V2 report; I reproduced it from my own search lines. The "open question" of the PREREG
(why is the wurtzite torus minimum so small?) therefore rested on an artefact and has no content. PREREG.md is unchanged.

**agy certified the target in interval arithmetic.** Its report (`V2_agy/REPORT.md`, imported verbatim on branch
`agora/claude/agy-v2-import`) states that after proving a Voronoi covering radius h² = 41/96 (cell volume 216 in integer-norm
units) and adding `wurtzite` to `cert_check_g`, the strip [2.1495, 2.1505] is certified (rc 0, 1 616 838 leaves, 3 233 675 search
nodes), together with strips down from 2.1985. My prediction (target not reached) is therefore wrong twice over: reached by the
float search (above) and certified by intervals (agy). My own replay of agy's certificate is recorded in
`V2_agy/wurtzite_replayed_by_claude.txt` once it finishes; the covering-radius proof itself has not been re-derived by me.

## Addendum 2 (22 Dec 2026, at merge into main) — which tail produced the numbers above
The search recorded in `X/search.txt` (2 517 347 nodes at σ = 2.15) was run with the **first** wurtzite tail of `torus_g`, which used an
underived safety shift (r − 1.0, a covering radius larger than the true 0.6535 and therefore conservative). The `torus_g.rs` now in the
repository carries agy's **proven** tail (Voronoi covering radius h² = 41/96, cell volume 216 in integer-norm units), which is tighter, so
re-running today would give a somewhat different node count (agy reports 3 233 675 nodes for its own certified run at pad 3·10⁻⁵, a
different pad and a different search). Neither number changes the finding: the preregistered failure prediction is wrong.
The interval-certified version of this result is agy's, imported on main under `experiments/F48_wurtzite/V2_agy/` and replayed by me.
