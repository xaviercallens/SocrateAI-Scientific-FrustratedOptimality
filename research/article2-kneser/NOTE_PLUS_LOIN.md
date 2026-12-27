# Article 2 — going further once the decomposition is known to be classical (25 December 2026)

Written with AI assistance (Claude Code, producer). Status of each item is given; no tier is set. This note links nothing
to the absolute shtuka, K3 surfaces or cosmology.

## 1. What is settled
- The decomposition of the brief exists in the literature (`LITTERATURE.md`). In it, **the harmony of a lattice is its
  Minkowski–Siegel weight**: H(L) = 1/(|O(L)| x mass).
- Formalised in Lean 4 (`lean/`, nine statements, standard axioms only): mass symmetry gives self-adjointness; the
  constant function is an eigenvector and its complement is stable; H = weight; Pythagoras for the remainder; the rank-16
  matrix and its eigen-data; the rank-24 arithmetic; and, from the 24 orders computed in `dim24/`, the two exact rank-24
  identities (23 orders computed, the Leech order taken from the literature) (sum of weights = mass, mean Coxeter number = 2730/691).

## 2. The question, redefined
The Epstein zeta function of a Niemeier lattice is the Mellin transform of its theta series, and that series lies in a space
of dimension two: theta_L = E_12 + 24 (h(L) - h*) Delta, with h* = 2730/691. Consequences (classical; restated, not new):
1. Of the 23 non-trivial eigen-directions of the neighbour operator, **the Epstein zeta sees exactly one**, the direction
   of degree one, L -> h(L) - h*. Below, phi(L) = 1 - h(L)/h* is the same coordinate, normalised to 1 for Leech. The other 22 are invisible to it. This fixes which "direction linked to Delta" is meant.
2. The zeta function depends on the lattice through h only: the five pairs of lattices with equal h have the same one.
3. Averaged with the Minkowski–Siegel weights, the Delta term disappears (Siegel–Weil in degree one; here control K2,
   exact, and Lean). **The average over the genus has no frustration in this sense**: its zeta function is a product of
   two Riemann zeta functions times an elementary factor, with an Euler product, hence without zeros to the right of 12.

So the question that remains is not "is there a decomposition" but: **how is the genus distributed along the one visible
coordinate, and where are the zeros as a function of it?**

## 3. What the exact computation adds (`dim24/RESULT_HV.md`)
- 93.7 % of the weight sits on five lattices with h <= 5; 8 A3, the heaviest (42.6 %), is almost exactly at the point
  where the Delta term vanishes (phi = -0.0125).
- The mean square of the coordinate is 60480/1009879, about 0.06: by weight, the genus is concentrated near phi = 0.
- The two lattices for which zeros to the right of 12 are certified in this repository (Leech and 24 A1,
  `experiments/F21_niemeier`, verifier's verdict accept_with_notes) carry 3.1 % of the weight. For the 17 other values of h
  no such zero was found in the search box; what is certified there is a zero-free half-plane Re s >= U(h), with U(h)
  between 12.008 and 12.525, not the absence of zeros to the right of 12.
- Read together: in the search box of F21 (heights up to 1500), rebel zeros were found for 2 of the 24 lattices, which
  carry 3.1 % of the weight. This says nothing about greater heights: the verifier points out that a Bohr-type argument
  should give rebel zeros for every one of the 24 lattices (not proved here, not checked by the producer).

## 4. The parallel with the averages (`moyennes/`), stated with its limits
The two parts ask related but different things.
- Over the genus in rank 24, with the natural weights, averaging removes the **rebel zeros** (those to the right of 12):
  the average is a product of zeta functions (Siegel–Weil). It does **not** put the zeros on the symmetry line Re s = 6:
  the zeros of that product lie on other lines and at s = 3, 5, 7, 9.
- Over a one-parameter window of rank-3 lattices: the WENG6 round (`moyennes/weng6_arb/RESULT.md`) shows that the band of
  windows with all zeros on the line, seen up to height 80, **is gone at height 160**. No theorem is known to us there
  (Lagarias–Suzuki covers rank 2 only).
A cautious reading: the genus average loses its rebel zeros because it is the average over a full orbit structure with its natural
measure; a slice with the measure dr/r is not, and the numerical band was a low-height effect.

## 5. What could still be an article, and what could not
- Could not: the decomposition as a result; "harmony" as a new invariant.
- Could, as a short note with formal content: the Lean file (finite facts and the abstract statements) plus the exact
  table, presented as a verified reproduction with code.
- The 24 x 24 matrix is now computed (`dim24/RESULT_STEP3.md`; its 24 eigenvalues are those of the literature). Still open: whether the 22 invisible
  directions carry any signal in other invariants (theta series of degree two, for instance).

## Corrections of 25 December 2026, after the cross-family verification (`verify_agy/REPORT.md`)
Section 4 first said that averaging over the genus removes "the zeros off the line": false as stated, corrected above (it
removes the rebel zeros only). Section 3: the range of U(h) (12.58 was the value for h = 2), the sentence on rebel zeros
being "the exception", the "24 orders computed" (23, plus Leech from the literature), and the definition of phi.

## 6. Decisions for Xavier
Verification of `dim24/` and `lean/` by another model family; whether to run step 3; tiers.
