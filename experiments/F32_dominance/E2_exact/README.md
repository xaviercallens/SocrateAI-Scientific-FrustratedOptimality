# F32 / E2_exact — dominance thresholds with exact inputs (21 Dec 2026)

Recomputation prompted by the referee report on the article draft (finding 5): the first computation (`../E1`)
added 1e-8 to every |a(n)| (including the leading one) and evaluated at binary grid points. Here: integer a(n) for
n <= 20000 from the charge functions of `coef.py` (same definitions as the article), sigma = k/2000 exactly in Arb
(200 bits), tail by the cube-comparison bound tau(sigma, N) of the article (Lemma "tail").

Run: `taskset -c 4 /mnt/data/xdev-cache/venv-arb/bin/python3 domx.py` (about 15 min). Output in `output.txt`.
Result: thresholds 2.29 (NaCl), 2.363 (CsCl), 2.2065 (ZnS) unchanged; margins positive at the threshold, negative
one grid step lower. Producer: Claude; not independently replayed (the referee's own mpmath recomputation,
`v2_gemini_2026-12-21/article_review/`, reports the same margins).
