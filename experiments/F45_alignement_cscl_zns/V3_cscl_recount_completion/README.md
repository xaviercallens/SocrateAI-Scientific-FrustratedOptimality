# F45, CsCl: the 184 units of boundary that the V3 independent recount had left (23 Dec 2026)

agy's independent certifier (`../V3_agy/v3_independent_f45_cert.py`, Chebyshev–Lobatto pieces, no code from `B/`) had recounted
[200, 260], [260, 296] and [480, 500]. The two remaining sub-rectangles were run here **with agy's code, unchanged except for its two
path constants, but launched by the producer (Claude) on the producer's machine**. This is a mechanical run of the verifier's program,
not a new independent verification.

| sub-rectangle (σ in [1.55, 2.31]) | winding | zeros found by stage X in it | time (one core) |
|---|---|---|---|
| t in [296, 390] | 3 ± 2.1·10⁻¹³ | 307.49, 326.59, 371.43 | 48 min |
| t in [390, 480] | 3 ± 8.3·10⁻¹⁴ | 390.33, 416.82, 461.21 | 77 min |

With agy's three sub-rectangles (0, 2 and 1) the five windings add up to 9, the count certified by `B/f45b_fine.py` on the whole
window, and each sub-rectangle holds the zeros that stage X lists. The whole CsCl boundary is now covered by the second certifier.
Limit: the cut at t = 390 is 0.33 below a zero; the piece crossing it certified without difficulty. No tier is promoted.
