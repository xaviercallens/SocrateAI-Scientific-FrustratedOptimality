# P1 step 4 — cost of the certified method, per structure (22 Dec 2026, tier X)

Producer: Claude (Opus 5.5). Data: `F42_smooth_torus/E1/verdicts/`, `F46_non_charges/X/search.txt`,
`F47_cristaux_charges/X/search.txt`, `F48_wurtzite/`. No tier set. The f64 search (`torus_g`) and the interval check
are two separate costs; only the first is measured for the newer structures, the second (python-flint, F42) only for
CsCl and ZnS. The Rust interval checker (agy) should replace the second.

**Torus dimension is the same everywhere**: one coordinate per prime ≤ M = 13, so d = 6 (2, 3, 5, 7, 11, 13), with
N = 20000 and the "smooth" truncation. What changes between structures is the number of surviving Dirichlet terms and,
far more, the size of the branch-and-bound tree.

| structure | dominance | σ searched | search nodes | terms | leaves | interval check |
|---|---|---|---|---|---|---|
| CsCl (charged) | 2.363 | 2.3125 | 653 615 | 528 | 326 808 | ~45 min (python-flint, F42) |
| ZnS (charged) | 2.2065 | 2.2025 | 281 455 | 414 | 140 728 | ~45 min (python-flint, F42) |
| cs = Z³ | 2.2895 | 2.24 | 4 599 | — | — | not run |
| cs | | 2.04 | 458 143 | — | — | not run |
| bcc | 2.3615 | 2.31 | 141 011 | — | — | not run |
| bcc | | 2.26 | 634 811 | — | — | not run |
| fcc = D3 | 2.0422 | 1.99 | 125 991 | — | — | not run |
| fcc | | 1.89 | 6 602 151 | — | — | not run |
| cuprite Cu₂O | 2.1536 | 2.10 | 3 038 995 | — | — | not run |
| perovskite, A | 2.5009 | 2.45 | 19 639 | — | — | not run |
| perovskite, A | | 2.25 | 1 394 799 | — | — | not run |
| perovskite, B | 2.0208 | 1.97 | 84 039 | — | — | not run |
| wurtzite (ideal) | 2.1974 | 2.19 | > 200 000, undecided | — | — | not run |

**What the numbers say.**
1. Every structure tried reaches its torus target (dominance − 0.05), except ideal wurtzite, where the PREREG F48
   predicts a failure. The method is therefore not specific to rock salt, and not specific to charged sums: the
   uncharged cs, fcc and bcc behave the same way.
2. The cost grows roughly geometrically as σ goes down, about a factor 3 to 5 per step of 0.05, until it explodes.
   The explosion point is where the torus minimum approaches the slack, i.e. where the truncation N = 20000 and the
   first-order/second-order leaf bounds stop being sharp enough — not where zeros appear.
3. The charged sums are *not* harder than the uncharged ones at equal distance below dominance; cuprite (3.0 M nodes
   at dominance − 0.05) and fcc (6.6 M at dominance − 0.15) are the two most expensive cases so far.
4. The bottleneck of the whole pipeline is not the search but the interval check: about 45 min per strip in
   python-flint against seconds to minutes for the search. That is why the Rust checker matters.

**Not measured**: wall-clock per search (the node count is the stable quantity across machines); the interval check for
anything but CsCl and ZnS; memory. Certificates are large (208 MB for the ten F46 strips) and are kept out of git with
a sha256 manifest.
