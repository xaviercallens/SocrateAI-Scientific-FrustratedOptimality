# Verification of the four "article 2" leads of 25 December 2026 (evening)

Written with AI assistance (Claude Code). The leads were sent by the owner with "vérifier selon les instructions"; they are
at the level of conjecture. Each is checked against the repository; what was computed is said, what was only read is said.
No tier is set. Nothing here was checked by a second model family.

## 0. Two facts asked about
- README of `main`: v3.16.3 with DOI 10.5281/zenodo.25485659. The DOI resolves to the Zenodo record (HTTP 200).
- The alphaXiv link of the README (`.../abs/2612.charged-lattice-sums-zero-free`) answers 200; a made-up address of the same
  form answers 404. So the link opens. I did not look at what the page displays.

## 1. The one-parameter family — correct, classical, and already used in this repository
- theta = E_12 + c Delta with c = 24h - 65520/691: correct (Lean statement `Rank24GenusOne`, and `NOTE_PLUS_LOIN.md` §2).
- **Already exploited**: `experiments/F21_niemeier/RESULT.md` writes the zeros to the right of 12 as the solutions of
  zeta(s) zeta(s-11) / L(Delta, s) = w, with w = 1 - 24h/K = -c/K (K = 65520/691). The article 1 (section F9, item H1)
  already certifies sup Re of the zeros for all 19 values of h. So "the curve certified at the 19 values of h" exists.
  What does not exist: the curve for real w between those values (a float tracing would be tier X).
- "D3 adds nothing to D2": half right. The depth is a function of h alone, so D3 could only ever test a function of h
  against the graph distance. But the two are not equivalent: D2 held and D3 was refuted (`dim24/RESULT_STEP3.md`).
  Replacing D3 is not possible (a frozen prediction stays, with its verdict); the curve can be added as a new item.

## 2. The mirror of Leech — the identity is exact; a blind prediction is no longer possible
- Exact (rationals): Leech has c = -K; the threshold a(1) = 2K = 189.638... of lead FD-M6 is c = +K, that is w = -1,
  against w = +1 for Leech. It is one line of algebra, not a coincidence of decimals.
- **Not blind**: the depths on both sides are already in the repository (article 1, H1; quoted in
  `experiments/F21_niemeier/RESULT.md`, note of 18 December): Leech about 12.93 (w = 1); h = 7 and h = 8 (w = -0.77 and
  -1.02) both below 12.035. So there is no mirror symmetry of the depth. What the known order shows for w < 0 is a mild
  maximum around h = 9, 10, 8 (w between -1.5 and -1.0), then 12, 7. Since I have seen these numbers, I cannot freeze a
  prediction about them. A prediction that is still blind would concern the continuous curve (where exactly the maximum
  for w < 0 sits) or the signed Mertens sums of FD-M6, which are a different object and were not run.
- FD-M6 itself (the sign-change count of the Mertens sums across h = 7 / 8) rests on rounds F21b, F22, F24, which the
  frontier document marks "awaiting verification". Not rerun here.

## 3. Deep holes as edges — plausible, not in the repository, to be read first
- FD-L3 is a lead of `program/FRONTIER_DIRECTIONS_2026-12.md`, never run. The fact it rests on (23 orbits of deep holes
  of the Leech lattice, one per Niemeier lattice with roots; Conway–Parker–Sloane) is quoted there from the literature and
  **was not read by us** (chapters 23–24 of Conway–Sloane: not accessed).
- A link with what is computed here: in the 2-neighbour graph Leech touches 24 A1 only (`dim24/RESULT_STEP3.md`), so the
  "23 edges" of the lead are not edges of this graph. By Theorem B of Chenevier–Lannes a Niemeier lattice with Coxeter
  number h is a p-neighbour of Leech exactly for p >= h. Whether the deep-hole construction is that neighbour relation
  is something to read, not to guess.
- Nothing computed. Before any computation: the reading, then a preregistration.

## 4. Positive witness — passes, exactly, and it was already in the Lean file
- Sum over the 24 lattices of c/|Aut| = 0, exact rationals: recomputed tonight from `dim24/out/RESULT_HV.json`: **0**.
  Mutant (order of the Leech group doubled): the sum is no longer 0.
- Same fact: control K2 of `dim24/RESULT_HV.md`, and third conjunct of the Lean theorem `rank24Masses`.
- Wording: this shows that the weighted average has no Delta term. "No rebel zero" then follows from the Euler product of
  the Eisenstein part (to the right of 12); it does not put zeros on a line (see the correction in `NOTE_PLUS_LOIN.md`).

## Reading for the article
The family "holds" in the sense asked: both quick tests are exact. But both were already in the repository, and the mirror
cannot be turned into a blind test. The draft `paper/kneser_niemeier_reproduction.tex` states the one-direction remark
as classical and does not use the mirror.
