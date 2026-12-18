# Quick independent probe of the claimed zero of the F6 Fibonacci approximant (2026-12-18)
Not a round: not preregistered, not a certificate, no tier. The other session's code (`fibz.c`, `approx_hurwitz.py`,
`certify_approx.py`) and its PREREG are **not in this repo**; only the Drive note "Fibonacci 1" was read.
Reconstruction from the note alone: a period of 8 tiles, word LSLLSLSL with L = τ and S = 1 (the word and the
Hurwitz form are my guess; the note gives only "8 tiles"). Z(s) = (2/8) P^−s Σ_{i,j} ζ(s, a_ij), a_ij = fractional
position of point j after point i in the period (a_ii = 1), P = period length; Arb, 256 bits.
Result at the claimed centre 1.0116433785146361466 + 2892.3989983764043229 i: |Z| = 9.2e-18 ± 2e-23 for (L, S) = (τ, 1).
Other tile lengths (8/5, 5/3, 13/8, 2, 3/2) give |Z| between 0.48 and 1.5. So the zero is reproduced by an
implementation written from the description, to the 19 digits of the centre. This is a point value, not a Rouché
certificate and not a check of the other claims (minimum moduli of F8, F10, the chain). The first run of this probe
printed nan for three lengths because of an indexing error of mine (a_ij for j < i); fixed before the result above.
Verification of the note's claims still needs its code in the repo and a preregistered check.
