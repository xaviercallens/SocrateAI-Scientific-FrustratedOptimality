# F46 — RESULT, stage X (22 Dec 2026)

PREREG `PREREG.md`, tag `prereg/F46`, unchanged. Producer: Claude (Opus 5.5). **Tier proposed: X (f64 search only); no tier set.**
Stage B (interval/Arb check of the certificates, and strips instead of single σ) waits for agy's `cert_check_g` (F44 gate G0).
Output: `X/search.txt`, certificates `X/certs/` (M = 13, N = 20000, cap 2·10⁷, smooth o2).

| Lattice | dominance | target | target reached | lowest σ certified (f64) | first UNDECIDED |
|---|---|---|---|---|---|
| cs (Z³) | 2.2895 | 2.24 | yes | 2.04 | 1.99 |
| bcc | 2.3615 | 2.31 | yes | 2.26 | 2.21 |
| fcc (D3) | 2.0422 | 1.99 | yes | 1.89 | 1.84 |

Predictions: cs and bcc reach their targets (yes); fcc unknown (reached). The ladder below the targets is exploration.
Caveats: f64 search at single σ values, not certified strips; UNDECIDED is a budget statement (cap), not a zero.
Comparison: the charged sums with the same |a(n)| reach 2.24 (NaCl vs cs 2.04) and 2.310 (CsCl vs bcc 2.26) — the sign
structure matters for the torus margin (post hoc remark).
