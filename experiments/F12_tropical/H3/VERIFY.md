# F12-H3 independent verification (2026-12-15)

Verifier != producer. Verdict: **ACCEPT WITH NOTES**. No error found in any certified statement; no counterexample
found. The notes concern the literature step and a few wordings, not the mathematics.

Nothing in the producer's files was modified (modification times unchanged; this file is the only addition).
Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/f12_H3/ (indep.py, t1b.py, t2.py, t3.py and their .out files; rerun/).
CPU on cores 2,3: about 5 min of useful runs plus about 10 min lost in a first, too slow version of my direct-sum
script, which I stopped (my own background task). Total about 15 of the 30 min allowed.

## 1. What I did

1. Read HYPOTHESES.md (H3), LOG.md, RESULT.md, arbtheta.py, h3lib.py and it01..it07 line by line.
2. Re-derived every [C] step by hand (section 2).
3. Re-read arXiv:0710.5315v3 and arXiv:0811.1236v2 in full text and compared with the quotations (section 3).
4. Re-ran it01, it02, it03, it04, it05, it07 from a scratch working directory: outputs identical to the stored ones
   (apart from timings).
5. Wrote independent code (mpmath, 70 to 90 digits, generic Gram matrices from explicit basis vectors, plain 3D sums;
   no product formula, no arbtheta, no Arb) and looked for a counterexample (section 4).

## 2. Proofs checked by hand

| item | check | result |
|---|---|---|
| Lemma 0 | Poisson with s = v^(2/3)/a: a^(-3/2) theta_L(s) = theta_L*(a v^(-2/3))/v | correct |
| duality | E_L + kappa = theta_L(a v^(2/3)) + theta_L*(a v^(-2/3))/v, hence H(1/v) = -v H(v) | correct |
| Lemma 1 | 1/v - 1/v0 + t/v0^2 = t^2/(v v0^2); affine minorant bounds every finite convex combination; far region by monotonicity of t^2/v | correct, covers all v > 0 and FCC/FCC, BCC/BCC chords too |
| Lemma 2 | second derivatives of e^(-c v^(2/3)) and v^(-1) e^(-c v^(-2/3)); factorisation (4/9)(y-1)(y-9/2); y >= 16 pi 1.19 2^(-2/3) = 37.7 | correct; only [1-1e-6, 1+1e-6] is used |
| Theorem 1 | near region: quadratic minimum -b^2(1+delta)/4; both far bounds; c = min over the two lattices; margin = c - m_mcc(1) | correct, directions of all inequalities right |
| m_L'(1) formula | derivative of P + Q at v = 1 | correct; equals my finite difference to 22 digits |
| chord (upper bound) | (1/(1-s) + 1/(1+s))/2 = 1 + s^2/(1-s^2) | correct |
| Theorem 2 | monotone bounds c_L (lower, on [x0-delta, x1+delta]) and u (upper, on [x0, x1]); far criterion with x1; the sorted list of cell ends covers [lo, hi] | correct |
| Theorem 3(a) | H = G(a w) - G(a/w)/v; both branches of G are the same function (Poisson), so the branch choice on a ball is harmless; hull of two doubles is rigorous; grids contiguous at v = 8 | correct |
| Theorem 3(b) | case split rho_1 >= 1/2, rho_2 <= 2, else density one is in the coexistence interval; 1/v = 2 - v + (v-1)^2/v; (v-1)^2/v >= 1/2 outside (1/2, 2) | correct |
| arbtheta.py | lattice Z^3 u (Z+1/2)^3 with form A(i^2+j^2)+C k^2; covolumes of the three (A, C) equal one; dual (2/A, 4/C); geometric tail bound with ratio < 1/2 asserted, smallest x of the ball used, tail added as +-tb; dtheta formula | correct and rigorous as written |
| rounding of stated numbers | all quoted bounds are truncations in the safe direction of the Arb output; the rho interval [0.9952781223, 1.0047442795] lies inside [1/hi, 1/lo] = [0.99527812229962, 1.00474427959895] | correct |

The root bracket near 64: lo = 64 - 227/2^108 (H > 0 certified), H(64) = G(256) < 0, so the statement "sign change in
(64 - 2e-30, 64)" holds.

## 3. Literature quotations

- arXiv:0710.5315v3: the definition of "admissible" (p. 2), the definition of completely monotonic (p. 8) and the
  Conjecture (pp. 8-9) are quoted word for word. Theorem 2 and note [16] say what RESULT.md says. f_a is bounded,
  integrable, with a positive Fourier transform (a positive sum of two Gaussians), completely monotone in r^2, d = 3
  is listed: IN SCOPE, I agree.
- arXiv:0811.1236v2: disproof in d = 5 and 7, correct. Two imprecisions in the producer's summary (minor):
  (a) "consistent with the conjecture" is said there only of the low-density limit among the Barlow packings in R^3;
  (b) "they treat the single Gaussian only" is not quite right: the paper says the phenomenon "is not limited to the
  Gaussian core model" (inverse power laws are named). It does not treat Gaussian mixtures, which is what matters.
- Prior art the producer did not see (one search of mine, alphaXiv): **arXiv:2609.17356 (Luo, Wei, "On
  Sarnak-Stroembergsson conjecture", 15 Sep 2026)** claims: among 3D lattices of covolume one, theta(alpha, .) is
  minimal at FCC for alpha > 1 and at BCC for alpha < 1. Its section 9.3 treats positive Gaussian mixtures supported
  on one side of the self-dual scale and says: "These arguments give no conclusion when the support crosses the
  transition" and "they do not assert FCC optimality for all completely monotone radial potentials, whose Gaussian
  representations may involve scales on both sides of 1". Consequences for H3:
  - f_16 at 1/64 < rho < 64 is exactly a mixture whose two scales lie on both sides of 1: H3 sits in the case that
    paper leaves open, and gives an explicit instance where neither cubic lattice wins. This is context, not a
    contradiction. I did not find the mcc result itself there (the paper only mentions mcc in passing).
  - For rho < 1/64 and rho > 64 both scales are on the same side, so that paper (if correct; it is a preprint) gives
    FCC resp. BCC as the lattice minimiser. This agrees with the outer signs of Theorem 3(a).
  So "prior art: not found" should be reworded: the re-entrance mechanism is implicit in a 2026 preprint; the
  producer's own caveat ("may well be known") was right. Still no novelty claim to make.

## 4. Independent computations (mpmath, my code)

Lattices built from basis vectors: FCC = 2^(-1/3){(0,1,1),(1,0,1),(1,1,0)}, BCC = 4^(-1/3){(-1,1,1),(1,-1,1),(1,1,-1)},
mcc = body-centred tetragonal a = 2^(1/4), c = 2^(1/2); dual Gram = inverse Gram. Minimal norms 2^(1/3), (3/4)2^(2/3),
(1+sqrt2)/2; kissing numbers 12, 8, 8; theta_FCC* = theta_BCC and theta_mcc* = theta_mcc at s = 1, 2.5, 16.

| quantity | producer | mine |
|---|---|---|
| m_FCC(1) = m_BCC(1) | 8.566971364880833907544968e-26 | 8.566971364880833907544968e-26 |
| m_mcc(1) | 7.127862971225914612907561e-26 | 7.127862971225914612907560966e-26 |
| D = E_FCC(1) - E_mcc(1) | 1.439108393654919294637407e-26 | same (Poisson form); 1.43910839365491929e-26 by direct real-space sum of both Gaussians, no Poisson |
| m_FCC'(1), m_BCC'(1) | 3.0272678929356503062e-24, -3.1129376065844586453e-24 | 3.027267892935650306246e-24, -3.112937606584458645321e-24 (finite difference) |
| H(2), H(1/2) | 1.41355277576e-16, -2.82710555153e-16 | 1.4135527757631e-16, -2.8271055515262e-16; direct sums: 1.413552779e-16, -2.827105536e-16 (truncated at 1e-24) |
| G(256) | -1.167072372e-415 | leading term -8 e^(-256 pi N_BCC) = -1.167072372e-415 |

Counterexample search for Theorem 1 (t2.py): chords between L1 at v0 - t1 and L2 at v0 + t2, all four pairs of
lattices, t on a grid 10^(-k/2), k = 1..63, plus t2 up to 1000, then local refinement. At v0 = 1 the best chord is
FCC at 1 - 1.5350514e-24 with BCC at 1 + 1.5350514e-24; Maxwell gain 2.356382724e-48 (inside the producer's
bracket); chord excess minus the producer's c = +2.36e-54 >= 0 as it must be; my upper value of the metric is
0.16798333184050945078537470526278, inside the producer's [..470523, ..470527]. No chord goes below the certified
line, none comes near E_mcc(1).

Theorem 2 (same search at other volumes): at both ends of the certified interval the best competitor is a single
phase and the margin is +3.05e-33 and +3.01e-33 (relative 4.2e-8, the producer reports 3.95e-8 as a lower bound);
at v0 = 0.996, 0.998, 1.002, 1.004 the margins are 2.20e-27, 8.29e-27, 8.28e-27, 2.24e-27 (the last one also
obtained by direct real-space sums: 2.238991335e-27). Just outside (v_- - 1e-9, v_+ + 1e-9) the sign flips
(-3.05e-33, -3.01e-33), so the window is sharp as stated.

Theorem 3(a) (t3.py): H > 0 at 118 points of (1, 64) including 1 + 1e-10 and 64 - 1e-8; H < 0 at 113 points of
(64, 9687]; duality residual H(1/3) + 3 H(3) = 8e-62.

Lemma 2: second differences of m_FCC, m_BCC positive at v = 0.05, 0.2, 0.5, 0.9, 1, 1.1, 1.5, 2 (and at 3 and 6).

Observation 4 (Tier X, 41-point grid in c/a with generic Gram matrices): argmin c/a = sqrt2 at v = 0.990, 1.300 at
0.993, 1.186 at 1, 1.124 at 1.005, 1 at 1.010. Agrees with the producer's scan at grid resolution.

## 5. Findings

No error. Notes, by decreasing weight:

1. (gap, literature) arXiv:2609.17356 is missing from the prior-art step; see section 3. It changes no statement but
   the sentence "prior art: not found" should name it, and Theorem 3 should be presented as an elementary consequence
   of the single-Gaussian FCC/BCC order (now claimed as a theorem there) rather than as a finding.
2. (wording) "The literal conjecture fails" rests on reading the conjecture's middle interval as the Maxwell
   coexistence of FCC at rho_1 with BCC at rho_2. That is what the text says ("density limits of phase coexistence of
   the low- and high-density phases"), and Theorem 3(b) is correct under it. The reading-independent statement is
   Theorem 1: at density one, for f_16, none of FCC, BCC or any FCC/BCC mixture is a ground state, because the mcc
   lattice is lower. That alone contradicts the conjecture for this potential in d = 3.
3. (wording) The headline figure 0.168 is relative to the lattice-dependent part T_a(FCC) - 2, a normalisation
   chosen after the preregistration (before the first run, and disclosed). Relative to the energy the margin is
   1.46e-26. Both are stated in RESULT.md; any summary should carry both.
4. (minor) Two imprecise sentences about arXiv:0811.1236 (section 3).
5. (minor) Not certified, as the producer says: v in (1, 1 + 1e-12) (it would follow from H(1) = 0 and
   H'(1) = m_FCC'(1) - m_BCC'(1) > 0 plus a second-derivative bound, not done), the 2e-9 windows at 64 and 1/64,
   uniqueness of v_- and v_+. The end points written "1 + 1e-12", "64 - 1e-9" are the nearest doubles.
6. (minor) it05_window.py and LOG.md call the supporting-line lemma "Lemma 3"; RESULT.md calls it Lemma 1.
7. (dependence lifted) RESULT.md says its own control of arbtheta.py is float only. I read arbtheta.py in full
   (tail bounds rigorous) and reproduced its values with unrelated code to 25+ digits, and the lattice-only gap with
   no Poisson summation at all.

Scope reminders that remain true: lattice competitors only on the mcc side (mcc is not shown to be the ground
state); a = 16 only; thermodynamic-limit Maxwell construction without interface energy.
