# F46 — P1 step 1: uncharged cubic Epstein sums cs, fcc, bcc (PREREG, 21 Dec 2026)

Producer: Claude (Opus 5.5). Frozen by tag `prereg/F46`. No tier set by the producer. Stage X (f64 search) now; stage B (Arb/interval
check of the certificates) waits for agy's `cert_check_g` (F44 gate G0).

## Hypotheses of the method, checked
The dominance lemma and the Bohr-torus lemmas of the article use only |a(n)| ≤ r₃(n) in integer coordinates, the first shell, and
absolute convergence for σ > 3/2; they never use the sign of a(n). cs (Z³), fcc (D3) and bcc (all coordinates of equal parity,
doubled coordinates) are subsets of Z³, so the 3D tail of F32/F42 applies. The pole of ζ_L at s = 3/2 is outside the windows.

## Dominance thresholds (direct computation, EpsteinLib, `dominance_output.txt`, tier X)
cs 2.289517 (first shells (1, 6), (2, 12)); fcc 2.042242 ((2, 12), (4, 6)); bcc 2.361469 ((3, 8), (4, 6)).

## Torus targets (frozen) and rough estimate already seen
Target σ_T = dominance − 0.05 rounded to 0.01: cs 2.24, fcc 1.99, bcc 2.31. Rough estimate (cap 10⁶ nodes): cs certified at 2.24
in 4599 nodes; fcc and bcc unfinished in 50 s. Search: `torus_g` M = 13, N = 20000, cap 2·10⁷, smooth o2, at the target; then an
exploratory ladder below the target by steps of 0.05 until the first UNDECIDED (reported as exploration, no prediction).
Prediction: cs and bcc reach their target; fcc unknown (stated, not guessed).

## Phase prediction (for later, with a tail-corrected evaluator)
First two shells of equal sign in all three lattices ⇒ zeros with σ > 3/2, if any, near (k + ½)·T with T = 2π/ln 2 (cs, fcc) and
2π/ln(4/3) (bcc). Window and criterion to be fixed in an addendum before any zero scan.
