# A1 autoresearch log (metric: set of ranks covered by a complete proof of T1; empty -> {24} -> all)

Rebuilt after a session crash. Iterations 1-4 were produced by the earlier run; their scripts were
re-run on 14 Dec 2026 (`taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I`) and their outputs are
byte-identical to the stored `*_output.txt`. The proof text (T1_proof.md) was re-read step by step.

| id | single change | metric before | metric after | keep/discard | note |
|---|---|---|---|---|---|
| 1 | H1a: exact Bernoulli check, A_k=-2k/B_k integer only for k in {4,8} (k<=400 exact; k>=20 via 0<A_k<(2pi)^k/(k-1)!<1) | none | eigenform classification for all ranks (d in {8,16} iff eigenform) | keep | recovered, re-verified; controls: 240,480 positive; k=12,16 negative; PASS. Simpler than the numerator argument: A_k<1 for k>=20 |
| 2 | H1c: normalisation Z_L=2^{-s}D_L, abscissa k, N_2 (norm 2) vs kissing number | classification only | normalisation fixed; task's c=196560-65520/691 corrected to -65520/691 for Leech (N_2=0) | keep | recovered, re-verified; 196560 is N_4 |
| 3 | H1b: self-contained Bohr/Brouwer/Kronecker/Rouche Lemma B (zeros of zeta(w)-H(w), absolutely convergent H) and Theorem B' | classification only | zeros in Re s>k for every non-eigenform f=a0 E_k+g; T1 for all ranks | keep | recovered, re-verified (all steps re-checked by hand: orthogonality step, annulus/arccos right inverse, Brouwer self-map, Rouche). Avoids the crude local-factor bound, which fails for dim S_k>=2 |
| 4 | Controls: 24 Niemeier c!=0; E8 c=0 and certified no zero; Leech and k=16 zeros certified by Arb winding number; empty boxes give winding 0 | no controls | all PASS | keep | recovered, re-verified, outputs identical |
| 5 | Literature recheck: Booker-Thorne abstract (arXiv 1306.6362) | cited from earlier run | consistent: cusp forms in Re s>(k+1)/2, no Eisenstein case | keep | only abstract re-read now; Righetti, Saias-Weingartner, Sodergren-Stromberggson statements are from the earlier run, not re-read |

Stop: goal reached at iteration 3 (all ranks); iterations 4-5 were controls. No discarded hypotheses.
Open: independent verifier not yet run; no tier promotion.
