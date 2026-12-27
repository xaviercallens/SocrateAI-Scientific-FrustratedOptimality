# F49 — the alternating sum of Z⁶: a witness whose threshold is given by a formula (PREREG, 27 Dec 2026)

Producer: Claude (Fable 5.2), at the owner's request to bring a result of another public repository of the lab here.
**No tier is set by the producer.** Frozen by tag `prereg/F49` before the runs of "Predictions" below. Changes only
by dated addenda. Statement and proof: `PROPOSITION.md` (tier C: read by no human and by no other model family).

## Question
Open problem 6 of `paper/article_charged_lattice_zeros.tex` says that no theory known to the authors predicts the
supremum σ_X of the real parts of the zeros of a charged lattice sum, and that for NaCl, CsCl and ZnS the gap between
the largest zero found (float scans) and the certified half-plane is open. For the alternating sum of Z⁶,

    F(s) = Σ_{n≥1} (−1)ⁿ r₆(n) n^{−s} = −16(1 − 2^{3−s}) L(s,χ₋₄) ζ(s−2) + 4(1 − 2^{1−s}) ζ(s) L(s−2,χ₋₄),

the proposition of `PROPOSITION.md` gives the supremum as the root σ* of an explicit equation M(σ) = 4. F49 uses it
as a **witness** in the sense of F44: (i) recompute σ* and the two known zeros with this repository's tools;
(ii) look for zeros closer to σ* where the proof says to look; (iii) run the Bohr-torus pipeline of the article on F
and measure its **loss** σ_c − σ* on a case where the true threshold is known and is *not* attained by a zero
(W2 of F44 has its zeros on the threshold line; W1 and W3 have none to the right of the abscissa).

## Existing material (searched before writing)
- This repository: open problem 6 (above); `experiments/F9_frontier/HYPOTHESES.md` H6(b) (uncharged Z⁶ is a
  difference of two Euler products, zeros with Re s > 3 exist; tier C + B); `experiments/F44_temoins` (witnesses W1–W3,
  loss 0.50, 0.05, 0.45 at M = 13); `experiments/N3_rightmost_zero`; `experiments/F3_generic_prediction`
  (Strömbergsson–Södergren). None computes a supremum from a formula for a charged sum.
- Source of the statement: public repository `SocrateAI-Scientific-Agora-RamanujanNeuroSymbolic`, round 9, H101
  (M(3.48) < 4 < M(3.46) by rational interval arithmetic, another code) and H102 (one zero certified in a disc of
  radius 1/100 at 3.387733 + 208.479977 i by a Rouché count on a Taylor model). So P1 and P2 below are
  **counter-verifications**, not new results.
- Literature (two web searches on 27 Dec 2026; **no article was read**, only descriptions by citing papers):
  E. Bombieri, J. Mueller, *On the zeros of certain Epstein zeta functions*, Forum Math. 20 (2008) 359–385, is
  described (Strömbergsson–Södergren, arXiv:1305.1333) as showing how to calculate σ_L explicitly for certain
  rational two-dimensional lattices with σ_L > 1, with the real parts of the zeros dense in [1, σ*]; M. Righetti,
  arXiv:1506.05716 (Algebra & Number Theory 11 (2017)), treats linear combinations of orthogonal Euler products.
  The proposition used here is of that type (a quotient of two Euler products, maximised on the Bohr torus), and is
  expected to follow from that method. **It is not claimed to be new.** Reading the two articles is owed before any
  wording about novelty, and before the article's open problem 6 is touched.

## Does the method apply? (assumptions checked)
- Torus pipeline: absolute convergence (σ > 3: r₆(n) ≤ (5π²/2) n², proved in the comment of the tail), integer
  frequencies log n, exact integer coefficients. ✔. Tail and C2 lower bound are **producer code** in both binaries.
- Rouché lemma of the article in Arb on a closed form (as `F44_temoins/E12/rouche_closed.py`): F is entire-analytic
  near the discs used (the poles of ζ(s−2) and of the factors are at Re s ≤ 3). ✔

## Dry runs already seen (tier X or counter-verification; not predictions)
Made on 27 Dec 2026 before this file was frozen; outputs not archived.
- `E1/majorant.py`: all lines ok; M(3.46) = 4.1248323872…, M(3.48) = 3.9112087934…,
  σ* ∈ [3.4714099284605, 3.4714099284611], dominance threshold (Σ_{n≥2} r₆(n) n^{−σ} = 12) σ_dom = 3.88375276….
- `E2/zeros.py known`: the two zeros of H83 and H102 certified (radius 10⁻⁸), the control not certified.
- `E2/zeros.py search 2001 2300 2` (**a range disjoint from P3**): two zeros certified, real parts 3.4009 (k = 2230)
  and 3.4176. An earlier version of the search (Newton stopped on |F| at 64 bits) found none: design fault, fixed
  before freezing (the stopping rule is now on the Newton step).
- f64 torus search, M = 13, N = 20000, cap 2·10⁶ nodes, pad 0: certified at 3.90 (1 167 nodes) and 3.80 (59 467
  nodes); UNDECIDED at 3.70 with a centre value 2.884 below the slack 3.620, so **3.70 cannot be certified at M = 13
  whatever the node budget**. With cap 3·10⁵: M = 19 undecided at 3.75 (centre 2.719, slack 2.228), 3.65 (3.711,
  3.472), 3.55 (3.821 < slack 5.561); M = 31 undecided at 3.75 (2.993, 1.556), 3.65 (3.780, 2.547), 3.55 (4.294, 4.287).
- Checker unit tests: 13/13 pass with the new material. Strip term E (Σ |a| n^{−s₁} ln n · 0.0025, n ≤ 20000):
  0.046 to 0.077 on the ladder, hence pad 0.20.

## Predictions (frozen)
- **P1 (counter-verification of H101, Arb).** `E1/majorant.py` exits 0: M(3.48) < 4 < M(3.46); σ* enclosed to
  10⁻¹²; the three altered statements K1–K3 fail; product form of M = closed form at σ = 5 and 3.48 within the
  stated tail factor; coefficient formulas of f₂ and g_p exact; F against the direct sum at s = 9.
- **P2 (counter-verification of H83/H102).** `E2/zeros.py known` exits 0: each of the two zeros is certified simple in
  a disc of radius 10⁻⁸ by the Rouché inequality of the article; the control point is not certified.
- **P3 (zeros near the threshold; new).** `E2/zeros.py search 1 2000 12`: the 12 heights kT₂ (T₂ = 2π/ln 2,
  1 ≤ k ≤ 2000) of largest score Σ_p w_p(1 − cos(2πk log₂p)), p ∈ {3, 7, 11, 19, 23, 31, 43, 47}, w_p = 2p^{−1.45}.
  (a) at least 8 of the 12 give a certified zero; (b) the largest certified real part lies in **[3.40, 3.4714]**,
  hence above the 3.387733 of H102; (c) **no certified zero has real part ≥ 3.47141**.
- **P4 (loss of the torus pipeline).** Settings of F42/F44: M = 13, N = 20000, cap 2·10⁷ nodes, smooth + o2, strips of
  width 0.005, pad 0.20; ladder 3.90, 3.85, 3.80, 3.75, 3.70. σ_c = smallest rung whose strip is certified by search +
  `cert_check_g`. Prediction: **σ_c ∈ {3.75, 3.80}**, i.e. loss σ_c − σ* ∈ [0.278, 0.329]; 3.70 UNDECIDED.
  Secondary, exploratory, no criterion: M = 19 at 3.75 (then 3.70 only if 3.75 is certified), same cap.
- **P5 (soundness).** (a) the f64 search at σ = 3.4714 ends UNDECIDED. (b) `cert_check_g` refuses every certificate of
  the ladder for the strips [3.4690, 3.4740] (contains σ*), [3.3852, 3.3902] and [3.3124, 3.3174] (contain the real
  parts of the two certified zeros). **Stated in advance: this test is weak here.** With a loss near 0.3 the pipeline
  stops far above σ* because of its slack, not because it meets a zero; passing P5 does not show that it would
  refuse a strip just above a zero-bearing line. W2 of F44 remains the soundness test that matters.

## Controls and non-vacuity
- **C1 coefficients.** Search binary: r₆ by convolution of r₂, compared at start with Jacobi's divisor formula for
  n ≤ 3000 (assert). Checker: Jacobi's formula, compared with the direct count of the points of Z⁶ for n ≤ 40 and
  with the sign rule (unit test `z6alt_coefficients_and_tail`). The two binaries use different routes on purpose.
- **C2 tail.** Upper bound (5π²/2)N^{3−σ}/(σ−3) against the exact sum on N < n ≤ 2N plus 8(2N+1)^{3−σ}/(σ−3) (run-time
  control of the checker), and against the direct sum over 2001..400000 at σ = 3.6 (unit test), with three mutants
  that must be seen (constant halved, constant quartered, exponent off by one). **Known blind spot, measured:** the
  bound exceeds the true tail by a factor ≈ 1.59 (mean of r₆(n)/n² is π³/2), so a constant between π³/2 and 5π²/2,
  e.g. 2π² (second divisor sum forgotten), is seen by no direct sum. Such a constant is unproven term by term but
  would not make the tail wrong.
- **C3 checker mutants.** `--plant` and `drop_leaf` on every certified z6alt certificate: both must be refused.
- **C4 regression.** The e8 strip [4.5975, 4.6025] with pad 0.25 must reproduce `F44_temoins/E123/w123_output.txt`
  (search nodes 106543; checker terms 733, leaves 53272, slack 1.819757, worst lower bound 0.0023981738): the
  addition of a material must not change an existing one.
- **Negative controls in E1/E2:** K1 (M(3.44) < 4), K2 (M(3.50) > 4), K3 (M with (1 − 2^{2−σ}) to the first power)
  must fail; a point 1/2 above the zero of H102 must not be certified.
Any control failure: no verdict for the part it guards.

## What would count as failure
- P3(c) failing (a certified zero with Re s ≥ 3.47141) **refutes step 2 of the proof**: everything in this folder is
  then suspended and the source repository is told.
- P1 or P2 failing: disagreement between two codes on a statement already recorded as tier B elsewhere; reported
  there, nothing concluded here.
- P3(a), P3(b), P4 outside their intervals: prediction misses, reported as such.
- P5(b), C2, C3 or C4 failing: the z6alt addition to the binaries is withdrawn.

## What this round cannot show
- That σ* is the supremum (step 4 of the proof, Kronecker + Rouché): P3 only exhibits zeros below σ*.
- Anything about NaCl, CsCl, ZnS: their sums are not quotients of two Euler products, so no formula of this kind
  is available. A loss measured on Z⁶ is **not** an estimate of their gap (other dimension, other growth of the
  coefficients); at most an order of magnitude for the same settings, tier X.
- Tier B for the pipeline numbers: the z6alt code in `torus_g` and `cert_check_g` is producer code, V2 by another
  family is owed, as are the reading of the proof and of the two articles above.

## Budget
One core group at a time (`taskset`), nice 19. E1 < 1 min, E2 about 15 min, P4/P5 about 30 min at M = 13, the M = 19
rungs capped at 2·10⁷ nodes each. Hot loops are the Rust binaries; Python (python-flint 0.9.0) only for pointwise Arb.
