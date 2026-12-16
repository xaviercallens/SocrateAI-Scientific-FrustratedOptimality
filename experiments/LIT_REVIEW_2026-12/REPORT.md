# Novelty and prior-art review, items I1-I7 (2026-12-15)

Written incrementally. Raw search logs: `raw/<item>_zb.log` (zbMATH Open API), `raw/<item>_ax.log` (arXiv API),
`raw/alphaxiv.log` (alphaXiv semantic search and full-text reads), raw responses in `raw/json/`. Search tool:
`tools/search.py` (generic User-Agent "lit-review-script"; queries contain only mathematical terms and published
author names).

Sources NOT available: MathSciNet (paywalled; not searched). Google Scholar citation graphs: not used. Journal
full texts behind paywalls: not read. "Read" below means the text was returned by the alphaXiv full-text reader
or the arXiv abstract page; page/section is given. "Abstract only" means only the listing/abstract was seen.

Starting point: the earlier sweeps experiments/F9_frontier/LIT_optimality.md, LIT_numbertheory.md,
LIT_analogies.md (2026-12-14). They used alphaXiv and web search only, not zbMATH or the arXiv API, and did not
follow reference lists. This review adds zbMATH, the arXiv API, and backward citation chains.

## I1. Two-scale Gaussian f_a, m.c.c./BCT beats FCC and BCC for a > a_c ~ 10.7445

Searches: raw/I1_zb.log (11 zbMATH queries: "Gaussian core", BCC/FCC + theta, au:Bétermin, "mean-centered
cuboidal", isodual lattices, Bain path, BCT ground state ...), raw/I1_ax.log (12 arXiv API queries: Gaussian
core + lattice ground, double/two-Gaussian, GEM cluster crystal, BCT ground state, completely monotone + lattice
+ three dimensions, theta FCC BCC, Bain path, mcc, isodual energy, counterintuitive soft-core), raw/I1I2_zb.log
(Torquato duality, Stillinger, Likos, Sarnak-Strömbergsson, Faulhuber, Petrache-Serfaty, Montgomery), one
alphaXiv semantic search, seven full-text reads (raw/alphaxiv.log).

**Verdict: NOT FOUND** (the statement itself). No source seen gives a completely monotone (CM) potential in R^3
whose lattice minimiser is neither FCC nor BCC, nor any energy-minimising role for m.c.c./BCT with c/a = 2^{1/4}.
Two findings change how the result must be framed:

(a) It bears directly on a published conjecture. Torquato-Stillinger [TS08, p. 8-9, read] conjecture that for
every admissible potential that is CM in distance or squared distance, in 2 <= d <= 8 and d = 24, the ground
states are the densest-packing Bravais lattice at low density and its reciprocal at high density, with phase
coexistence in between; for d = 3 this means FCC / BCC only. f_a is bounded, integrable and CM in r^2, hence
admissible. Cohn-Kumar [CK08, read] disproved the conjecture in d = 5 and 7 (non-Bravais lattices beat the Bravais
ones at low density) and explicitly leave d <= 4 as conforming. Our H2 is, as far as we found, the first d = 3
violation, but ONLY at the level of lattices: the conjecture allows FCC/BCC phase coexistence around the
transition density, and the Maxwell construction can lower the energy below both lattice branches. To call it a
counterexample to [TS08] one must also show E_a(mcc) < the double-tangent (coexistence) energy of the FCC and
BCC branches at density 1. We found no such computation in our files; this check is cheap and should be done
before any claim. [CKS09, read p. 3] gives the GCM coexistence window 0.99899854 <= rho <= 1.00100312 (width
2e-3), which suggests the coexistence gain is tiny, but for f_a it must be computed.

(b) It answers a question left open by name. Luo-Wei [LW3, read p. 47, Sec. 9.3] prove FCC (BCC) minimality for
positive Gaussian mixtures supported in [1, inf) (resp. (0, 1]) and write: "These arguments give no conclusion
when the support crosses the transition ... they do not assert FCC optimality for all completely monotone radial
potentials, whose Gaussian representations may involve scales on both sides of 1." f_a is exactly a mixture with
atoms at a and 1/a. H2 shows that the answer is negative for lattices: no "FCC or BCC" theorem holds for all CM
potentials in d = 3.

Precursors (PARTIAL in the sense of mechanism, not statement): for a single Gaussian, BCC stops being a local
minimum of theta(alpha, .) for alpha > alpha_1 ~ 2.38 (two descending directions) and FCC for alpha < 0.42
([BP17, Thm 1.7(3) and Thm 1.8, read]; [Bet19, Thm 1.3, read]); FCC, BCC and SC are critical for every f
([Bet19, Prop. 3.2]). These are the single-Gaussian counterparts of our E_g-block sign change at a_s and should be
cited next to it. The m.c.c. lattice lies on the Bain/cuboidal path, is "the densest isodual lattice ... not
observed in nature ... expected to play a role in the dynamics of the cuboidal fcc to bcc transition" [RN25,
read Sec. II] and is the "geometric mean of the fcc and bcc lattices" [LW3, p. 4]; Conway-Sloane [CS07] give its
packing/covering/quantising optimality among isodual lattices. None attaches a ground-state role to it.

References:
- [TS08] S. Torquato, F. H. Stillinger, "New duality relations for classical ground states", Phys. Rev. Lett. 100
  (2008) 020602, arXiv:0710.5315, zbl 1228.82007. READ (pp. 1-11; conjecture p. 8-9).
- [CK08] H. Cohn, A. Kumar, "Counterintuitive ground states in soft-core models", Phys. Rev. E 78 (2008) 061113,
  arXiv:0811.1236. READ (pp. 1-7).
- [CKS09] H. Cohn, A. Kumar, A. Schürmann, "Ground states and formal duality relations in the Gaussian core
  model", Phys. Rev. E 80 (2009) 061116, arXiv:0911.2169. READ (pp. 1-7; d = 3 coexistence p. 3).
- [LW3] S. Luo, J. Wei, "On Sarnak-Strömbergsson conjecture", arXiv:2609.17356v1 (2026, preprint). READ (pp. 1-5,
  13-15, 19-20, 27, 47).
- [BP17] L. Bétermin, M. Petrache, "Dimension reduction techniques for the minimization of theta functions on
  lattices", J. Math. Phys. 58 (2017) 071902, arXiv:1607.08716, zbl 1370.82047. READ (pp. 1-9, 31-42).
- [Bet19] L. Bétermin, "Local optimality of cubic lattices for interaction energies", Anal. Math. Phys. 9 (2019)
  403-426, arXiv:1611.07798, zbl 1419.82005. READ (pp. 1-18).
- [RN25] A. Robles-Navarro, S. Cooper, A. A. Buchheit, J. Busse, A. Burrows, O. Smits, P. Schwerdtfeger, "Exact
  lattice summations for Lennard-Jones potentials coupled to a three-body Axilrod-Teller-Muto term applied to
  cuboidal phase transitions", arXiv:2504.07338 (2025). READ (by text search: Sec. II, App. F, conclusion).
- [CS07] J. H. Conway, N. J. A. Sloane, "The optimal isodual lattice quantizer in three dimensions", Adv. Math.
  Commun. 1 (2007) 257-260, arXiv:math/0701080, zbl 1210.52009. Abstract only here (read in full by the F9 sweep).
Also seen, abstract only: Luo-Wei-Zou arXiv:2110.08728 (2D, sums of two CM functions, read pp. 1-8: 2D only);
Bétermin-Šamaj-Travěnec, Stud. Appl. Math. 150 (2023) 69-91, arXiv:2107.14020 (3D Riesz/LJ); Bétermin-Šamaj-
Travěnec, Anal. Math. Phys. 14 (2024) 27, arXiv:2312.01395; Burrows-Cooper-Schwerdtfeger arXiv:2105.08922;
Luo-Wei 3D Lennard-Jones arXiv:2611.19696 (FCC-tetragonal-simple hexagonal, non-CM); Luo-Wei Yukawa
arXiv:2610.31456 (CM, FCC/BCC only).

Also checked and excluded: the double-Gaussian model of Prestipino et al. (J. Chem. Phys. 140 (2014) 084906,
arXiv:1403.0725, READ pp. 1-16) has an attractive second Gaussian (not CM); its T = 0 solids are bcc/fcc/hcp only.
Deng-Luo arXiv:2610.35437 (READ pp. 1-3, 7) treat theta(alpha) - b theta(2 alpha) in 2D (not CM) and pose the 3D
analogue as Open Problem 1.1.

Wording change: say "for lattices, this is the first completely monotone potential in R^3 we know of whose
minimiser is neither FCC nor BCC; it answers negatively, for lattices, the question left open in [LW3, Sec. 9.3],
and it contradicts the lattice reading of the Torquato-Stillinger conjecture [TS08]; whether it contradicts the
conjecture itself depends on a phase-coexistence comparison not yet done". Cite [BP17], [Bet19] for the
single-Gaussian saddle behaviour.

## I2. Scale frustration index Phi_3 (minimax over scales), certified Phi_3 > 3e-4

Searches: raw/I2_ax.log (10 arXiv queries: "universally optimal"/"universal optimality" + three dimensions,
minimax + theta + lattice, "Gaussian core" + minimax, "approximately universally optimal", "no universally
optimal", theta + "all scales", Sarnak-Strömbergsson conjecture, Epstein + FCC + BCC, bootstrapping lattices),
raw/I2_zb.log (4 zbMATH queries: ti:"universal optimality", ab:"universally optimal" & lattice, theta & lattice
& minim*, FCC & Epstein), raw/I1I2_zb.log, plus reads under I1.

**Verdict: PARTIAL.** The qualitative statement (no lattice in R^3 minimises theta at every scale, i.e. Phi_3 > 0)
is KNOWN and old; the quantitative object (the minimax log-loss Phi_3, its value near 6.845e-4 at m.c.c., and the
certified bound Phi_3 > 3e-4) was NOT FOUND.
- Known, qualitative: [Bet19, p. 11, read] "In dimension d = 3, it turns out that this 'universality' is not
  true, as explained by Sarnak and Strömbergsson in [22]"; [BP17, p. 2, read] "in some regimes the FCC is known to
  be the minimizing unit density lattice, while in others the BCC ... and none of them is the optimum for all
  alpha > 0" (citing Stillinger and Blanc-Lewin); [TS08, p. 8-9] the FCC/BCC transition in the GCM; [CKS09,
  p. 3] numerical coexistence interval. The sharp form (FCC for alpha > 1, BCC for alpha < 1, both at alpha = 1)
  is [LW3, Thm 1.1, read p. 2-3] (preprint, computer-assisted). With [LW3], m_alpha is explicit, so Phi_3 > 0 is
  immediate (FCC is not BCC); the content of our A2 result is the NUMBER, not positivity.
- Not found: any minimax-over-scales functional, regret / worst-case relative loss of a fixed lattice against
  the pointwise optimum, or a compromise lattice. Closest structural analogue: Bétermin-Faulhuber-Steinerberger
  [BFS] prove a max-min property of the hexagonal lattice for translated Gaussian sums (2D, at each fixed scale;
  quoted as "Theorem B" in Deng-Luo arXiv:2610.35437, read p. 2), which is a min-max over translations, not over
  scales.
- Certified-computation context (method, not statement): [LW3], Qiu-Cheng-Hao-Liu arXiv:2612.01679, Muratov-
  Novaga arXiv:2610.29732 use interval box covers of the 5-dimensional shape space (read by the F9 sweep). A
  certified Phi_3 bound is a new application of an existing technique.

References:
- [SS06] P. Sarnak, A. Strömbergsson, "Minima of Epstein's zeta function and heights of flat tori", Invent. Math.
  165 (2006) 115-151, DOI 10.1007/s00222-005-0488-2, zbl 1145.11033. Abstract only (not open; statements as
  reported by [Bet19], [BP17], [LW3]).
- [LW3] arXiv:2609.17356 (see I1). READ.
- [BP17] arXiv:1607.08716 (see I1). READ.
- [Bet19] arXiv:1611.07798 (see I1). READ.
- [TS08] arXiv:0710.5315 (see I1). READ.
- [BFS] L. Bétermin, M. Faulhuber, S. Steinerberger, "A variational principle for Gaussian lattice sums", Forum
  Math. Pi 14 (2026) e22, DOI 10.1017/fmp.2026.10040, arXiv:2110.06008. Abstract only (zbMATH listing; statement
  via Deng-Luo).
- [BL15] X. Blanc, M. Lewin, "The crystallization conjecture: a review", EMS Surv. Math. Sci. 2 (2015) 255-306.
  Known only through citations in [BP17] and Deng-Luo (not read).

Wording change: drop any suggestion that Phi_3 > 0 is new; write "the non-existence of a universally optimal
lattice in d = 3 is classical (Sarnak-Strömbergsson; sharp form [LW3]); what we add is a quantitative minimax
index and a certified lower bound Phi_3 > 3e-4", and cite [BFS] as the nearest min-max formulation.

## I3. Even unimodular lattices of rank >= 24: zeros with Re s > d/2, criterion "theta_L not a Hecke eigenform"

Searches: raw/I3I5_zb.log (14 zbMATH queries: Epstein zeros (27 hits, all listed), Bombieri-Mueller, Fujii,
Steuding, Saias-Weingartner, Righetti, Niemeier & zeta (0), Leech & Epstein, half-plane of absolute convergence,
Arias de Reyna-van de Lune, Conrey-Ghosh), raw/I3_ax.log and raw/I3I5_ax.log (Booker-Thorne, Righetti, "Epstein
zeta" + "Hecke eigenform" (0), "theta series" + "absolute convergence" + zeros (0), Leech + zeta + zeros (0),
Niemeier + Epstein (0)), raw/I3I5_zb_reviews.log (zbMATH reviews), raw/I3I5_citations.log (forward citations of
Steuding 2005, Steuding 2007, Bombieri-Mueller 2008, Booker-Thorne 2014, Arias de Reyna-van de Lune 2012 via the
Semantic Scholar API), alphaXiv discover (raw/alphaxiv.log).

**Correction (F4, 2026-12-16; `literature/F4_revue.md`, verified in `literature/F4_VERIFY.md`, LL-13).** For rank 24
this item is KNOWN: Nakamura-Pankowski, J. Math. Anal. Appl. 433 (2016) 566-577, Cor. 1.6, prove that zeta(s; L24)
has infinitely many zeros in sigma > 12, and their Cor. 1.6 applies to every Niemeier lattice (inference, not
published for Niemeier lattices other than Leech); Pankowski-Righetti 2023 Th. 2 also applies. Proskurin,
Zap. Nauchn. Semin. POMI 404 (2012) 214-221, computed 3.2e6 zeros (Im s <= 1 845 107, real parts in [11.13, 12.85]),
not certified, no table. Both were missed below. The rank >= 32 part remains NOT FOUND. For I4, the method behind
sup Re rho is Bombieri-Ghosh 2011 Th. 7; the certified values remain NOT FOUND.

**Verdict (original, superseded for rank 24): PARTIAL.** The exact statement (for an even unimodular lattice of rank 2k >= 24, Z_L has zeros with
Re s > k if and only if theta_L is not a Hecke eigenform, i.e. has a nonzero cusp component) was NOT FOUND. Its
mechanism and its analogues are classical:
- d = 2 analogue, KNOWN: Davenport-Heilbronn (1936) proved that the Epstein zeta of a binary form of class number
  > 1 has infinitely many zeros in Re s > 1 (as reported in [Steu07, p. 224, read], [Lam19, p. 2, read],
  [SS13, p. 2, read]); class number 1 gives an Euler product. This is the same dichotomy (Euler product /
  linear combination) as ours.
- Method, KNOWN: Saias-Weingartner [SW09]; Booker-Thorne [BT14, Thm 1.1, p. 1, read]: "if f in S_k(Gamma_1(N))
  ... does not vanish for Re(s) > (k+1)/2 then f is a Hecke eigenform" (cusp forms only, all components unitary
  with the SAME abscissa); Righetti [Rig16, Thm 3, p. 4, read] (class E, same abscissa). Our case
  c(zeta(s)zeta(s-k+1) - L(Delta_k, s)) mixes an Eisenstein (non-unitary, isobaric) part with a cusp part of
  smaller abscissa, so neither theorem applies verbatim; the H3 proof uses the Arias de Reyna-van de Lune
  torus point (see I5), not Booker-Thorne.
- Closest lattice statement found: Nakamura-Pankowski [NP13] (zbMATH summary only): c-values in Re s > (n-1)/2 for
  even n > 4 under "certain conditions", and zeros of zeta(s, I_{2k}) in k - 1/2 < Re s < k for k != 1, 2, 4.
  This is the SAME exceptional set (Z^2, Z^4, Z^8 have Euler products) but in the strip BELOW d/2, not in the
  half-plane of absolute convergence.
- Status for Leech as of 2007: [Steu07, p. 222-223, read] writes zeta(s; L24) = (65520/691){zeta(s)zeta(s-11)
  - L(s; Delta)} and states "Nothing definite is known about the distribution of zeros of the function (5)."
  None of the 13 forward citations of Steuding 2005 or the 14 of Steuding 2007 (titles listed in
  raw/I3I5_citations.log) is about Leech/Niemeier zeros (titles only, not read).

References:
- [DH36] H. Davenport, H. Heilbronn, "On the zeros of certain Dirichlet series", J. London Math. Soc. 11 (1936)
  181-185, 307-312. Not read (cited through [Steu07], [Lam19], [BT14]).
- [SW09] E. Saias, A. Weingartner, "Zeros of Dirichlet series with periodic coefficients", Acta Arith. 140 (2009)
  335-344, DOI 10.4064/aa140-4-4, arXiv:0807.0783, zbl 1205.11101. zbMATH review only.
- [BT14] A. R. Booker, F. Thorne, "Zeros of L-functions outside the critical strip", Algebra Number Theory 8 (2014)
  2027-2042, DOI 10.2140/ant.2014.8.2027, arXiv:1306.6362, zbl 1320.11044. READ (pp. 1-12).
- [Rig16] M. Righetti, "Zeros of combinations of Euler products for sigma > 1", Monatsh. Math. 180 (2016) 337-356,
  DOI 10.1007/s00605-015-0773-0, arXiv:1412.6331, zbl 1405.11118. READ (pp. 1-16).
- [NP13] T. Nakamura, L. Pankowski, "On zeros and c-values of Epstein zeta-functions", Siauliai Math. Semin. 8(16)
  (2013) 181-195, zbl 1334.11026. zbMATH summary only (no arXiv version found).
- [Steu07] J. Steuding, "On the value-distribution of Epstein zeta-functions", Publ. Mat. 51 (2007), extra vol.,
  221-244, DOI 10.5565/PUBLMAT_PJTN05_12, zbl 1183.11057. READ pp. 221-224 (open PDF, ddd.uab.cat).
- [Steu05] J. Steuding, "On the zero-distribution of Epstein zeta-functions", Math. Ann. 333 (2005) 689-697,
  DOI 10.1007/s00208-005-0695-6, zbl 1155.11322. Not read (paywalled; zbMATH reference list only, 20 refs, none
  on lattices of rank >= 24 other than SPLAG and Koecher-Krieg).
- [CG94] J. B. Conrey, A. Ghosh, "Turan inequalities and zeros of Dirichlet series associated with certain cusp
  forms", Trans. AMS 342 (1994) 407-419, zbl 0796.11021 (L-function of Delta^2, a combination of two weight-24
  eigenforms, has zeros in the region of absolute convergence, as reported in [Rig16, p. 2]). Review only.

Wording change: present I3 as "the Davenport-Heilbronn dichotomy (Euler product vs. linear combination), known for
binary forms [DH36] and for cusp forms of one weight [BT14, Rig16], extended here to the mixed Eisenstein+cusp
Dirichlet series of even unimodular lattices"; credit the method to [SW09, BT14] and Arias de Reyna-van de Lune;
cite [Steu07, p. 223] as the statement that nothing was known for Leech, and [NP13] as the strip analogue with the
same exceptional set {Z^2, Z^4, Z^8}.

## I4. Certified sup Re rho for Leech (12.92634170047337...) and all 24 Niemeier lattices, ordered by Coxeter number

Searches: same logs as I3, plus zbMATH ab:"Leech lattice" & ab:"Epstein" (2 hits: Chua 2000 "The height of the
Leech lattice", Koecher-Krieg book), arXiv "Leech lattice" AND zeta AND zeros (0), Niemeier AND Epstein (0),
"supremum of the real parts" (0 relevant), alphaXiv discover (no hit).

**Verdict: NOT FOUND.** No paper found that computes sigma_L = sup Re rho for any lattice of rank >= 3, certified or
not, nor any ordering of Niemeier lattices by it. [SS13, p. 2-3, read] defines exactly this sigma_L, notes that for
rational L its computation "is in general not an easy task", and points to Bombieri-Mueller [BM08] who computed it
for some binary forms of class number 2. The theta-series identity theta_L = E_12 + (24h - 65520/691)Delta used by
H1 is classical (it is the standard Niemeier theta series; [Steu07, eq. (5)] is the h = 0 case) and must be cited,
not claimed. Nearest methodological precedents: [BM08] (d = 2), Arias de Reyna-van de Lune (zeta(s) = a), and
Mantovanelli [Man26] (exact right edge of the zero set of the Fibonacci zeta function in its half-plane of absolute
convergence, 2026, abstract only).

References:
- [SS13] A. Strömbergsson, A. Södergren, "On the location of the zero-free half-plane of a random Epstein zeta
  function", Math. Ann. (2018), DOI 10.1007/s00208-017-1589-0, arXiv:1305.1333. READ pp. 1-3, 7-9.
- [BM08] E. Bombieri, J. Mueller, "On the zeros of certain Epstein zeta functions", Forum Math. 20 (2008) 359-385,
  DOI 10.1515/FORUM.2008.018, zbl 1217.11040. zbMATH summary only.
- [BG11] E. Bombieri, A. Ghosh, "Around the Davenport-Heilbronn function", Russian Math. Surveys 66 (2011) 221-270,
  DOI 10.1070/RM2011v066n02ABEH004740. Not read (cited in [SS13] for sup of real parts of zeros of other series;
  [Rig16, p. 4] quotes their density conjecture).
- [Steu07] (see I3). READ pp. 221-224.
- [Chua00] K. S. Chua, "The height of the Leech lattice", Bull. Austral. Math. Soc. 62 (2000) 243-251, DOI
  10.1017/S0004972700018724, zbl 0970.11023. Title only (Epstein derivative at 0, not zeros).
- [Man26] M. Mantovanelli, "The right edge of the zero set of the Fibonacci zeta function", arXiv:2609.04993 (2026).
  Abstract only.

Wording change: none needed for the claim itself if worded as "first computation (certified) of sigma_L for a
lattice of rank > 2 that we found"; cite [SS13] for the notion, [BM08] for the d = 2 precedent, and the standard
Niemeier theta formula as known.

## I5. Rootless ranks 32 and 40: sup Re = 15 + u_16, 19 + u_20; u_inf (Arias de Reyna-van de Lune)

Searches: zbMATH au:Arias de Reyna & au:van de Lune (10 hits), arXiv same (12 hits), forward citations of
arXiv:1107.5134 via Semantic Scholar (3 citing items: Finch "Errata and addenda to Mathematical Constants"
arXiv:2001.00578; Terras, "Harmonic Analysis on Symmetric Spaces" 2013 book; Arias de Reyna-van de Lune
arXiv:1305.3844); raw/I3I5_citations.log. (Semantic Scholar citation lists are incomplete; Google Scholar and
MathSciNet "cited by" were not available.)

**Verdict: u_inf KNOWN (as already stated in H3); u_16, u_20 and the rank 32/40 statements NOT FOUND.**
- Verified by reading: [AdRvdL12, Thm 4.1, p. 5]: "The supremum sigma(1) of all real sigma such that
  zeta(sigma+it) = 1 ... is equal to the unique solution sigma > 1 of the equation zeta(sigma) = (2^sigma + 1)/
  (2^sigma - 1). Numerically sigma(1) = 1.94010 16837 43625 28601 74693 90525 54887 ...". H3's bracket
  [1.940101683743625286017459..., ...017469...] contains this value. The extremal torus point used by H3
  (z_2 = -1, z_p = +1 for p >= 3) is exactly their Lemma 2.1 (p. 2). They credit the question to van de Lune,
  Problem 857, Nieuw Archief voor Wiskunde (1991, solution 1994) [not read]. Section 7 (p. 10-11) treats
  L(s, chi) = 1 for chi mod 4, 7: a general "westward/eastward factor" trick that H3 extends to Hecke L-functions.
- None of the 3 citing items found concerns lattices or Epstein zeta functions (titles; not read).
- No paper found on zeros of zeta(s)zeta(s-k+1) - L(Delta_k, s) for k = 16, 20 or extremal lattices in ranks
  32, 40.

References:
- [AdRvdL12] J. Arias de Reyna, J. van de Lune, "Some bounds and limits in the theory of Riemann's zeta function",
  J. Math. Anal. Appl. 396 (2012) 199-214, DOI 10.1016/j.jmaa.2012.06.017, arXiv:1107.5134, zbl 1275.11115.
  READ pp. 1-6, 10-11.
- [AdRBvdL] J. Arias de Reyna, R. P. Brent, J. van de Lune, "On the sign of the real part of the Riemann zeta
  function", in Number Theory and Related Fields (Borwein et al., eds), Springer 2013, arXiv:1205.4423, zbl
  1330.11054. Title only (related constant A = 1.19234..., quoted in [AdRvdL12, Thm 9.2]).
- [Finch20] S. Finch, "Errata and addenda to Mathematical Constants", arXiv:2001.00578. Title only (cites
  [AdRvdL12]; may list the constant).
- [SS13], [Steu07], [BM08] as above.

Wording change: keep H3's "no novelty for u_inf"; add that the whole extremal-torus method (choice z_2 = -1,
z_p = 1 and Hurwitz/Kronecker) is [AdRvdL12, Lemma 2.1 and Sec. 7], so the new content is its transfer to
Dirichlet series with a cusp-form component and the certified values u_16, u_20 (and u_12 for Leech).

## I6. Narain Lambda(A2) (c = 2) and Lambda(A3) (c = 3) are (strict) local minima of theta on Narain moduli space, for every beta

Searches: raw/I6_ax.log (Narain + "spectral gap" + c=2; Narain + "local minimum" (0); Narain + partition function +
minimum + moduli (0); Narain + isoduality (0); enhanced symmetry + spectral gap (0); Afkhami-Jeddi + Narain;
"Narain moduli space" + theta + extrem* (0); Siegel-Weil + Narain + minimum (0); Narain + partition function +
minimiz* (0); Narain + theta + "universally optimal" (0)), raw/I6_zb.log (Narain & spectral gap: 8 hits; Narain &
lattice & minim*: Luo-Wei 2605.07580; Coulangeon designs/energy: 7 hits).

**Verdict: PARTIAL.** The beta -> infinity limit (local and global MAXIMALITY of the spectral gap, i.e. of the
Narain packing problem) is KNOWN; the statement for theta at every fixed beta (local minimality of the partition
function of the lattice sum) was NOT FOUND.
- [CJ26, Thm 1 and Thm 2, p. 2, read]: Delta_1 <= 2/3 at c = 2 and <= 3/4 at c = 3, "with equality if and only if
  Lambda is equivalent under O(c) x O(c) to Lambda(A_c)". [CJ26, Thm 6, p. 9]: at c = 2 every local maximum of
  Delta_1 is global; [Thm 11, p. 13]: at c = 3 local maxima are the 2-extreme lattices, with a non-global one
  from A4. For c = 2 they recover Benjamin-Collier-Fitzpatrick-Maloney-Perlmutter [BCFMP21], whose harmonic
  analysis of the c = 2 partition function gives the exact scalar gap (as reported p. 3; not read).
- [Meh26, Prop 6.1, p. 18, read]: "For every integer c >= 1 ... the diagonal gluing Lambda_c = L(A_c) is a strict
  Narain local maximum, modulo O(c) x O(c), with spectral gap c/(c+1)." Proof uses the shortest shell
  {(w_i, w_j)} and a relative perfection/eutaxy criterion (Voronoi-type).
- Euclidean analogue for all scales (not Narain): Coulangeon [Cou06] and Coulangeon-Schürmann [CS12, CS21]: lattices
  all of whose shells are spherical 4-designs are critical points / local minima of Epstein zeta and of energies
  for completely monotone potentials (zbMATH titles; known to us through the F9 sweep, not re-read here). The H4
  argument (Hessian = lambda_R(beta) Id via isoduality and shell symmetry) is the Narain counterpart of this
  design method, and should be presented as such.
- Not found: any theta/partition-function minimality statement on Narain moduli space at finite beta, or the
  scalar-Hessian (lambda_R(beta) Id) identity.

References:
- [CJ26] H. Chu, Y. Jung, "Maximizing the spectral gap for free bosonic CFTs", arXiv:2610.22633 (2026). READ pp. 1-20.
- [Meh26] A. Mehra, "Extremal Geometry of Narain Lattices", arXiv:2612.03720 (2026). READ pp. 1-6, 17-18, 25, 45-46.
- [ACHT21] N. Afkhami-Jeddi, H. Cohn, T. Hartman, A. Tajdini, "Free partition functions and an averaged holographic
  duality", JHEP 2021(1) 130, arXiv:2006.04839, zbl 1459.83030. Abstract only.
- [ACD22] N. Angelinos, D. Chakraborty, A. Dymarsky, "Optimal Narain CFTs from codes", JHEP 2022(11) 118, DOI
  10.1007/JHEP11(2022)118, arXiv:2206.14825, zbl 1536.81107. Title only.
- [BCFMP21] N. Benjamin, S. Collier, A. L. Fitzpatrick, A. Maloney, E. Perlmutter, "Harmonic analysis of 2d CFT
  partition functions", JHEP 2021(9) 174, DOI 10.1007/JHEP09(2021)174. Not read (cited via [CJ26], [Meh26]).
- [Cou06] R. Coulangeon, "Spherical designs and zeta functions of lattices", IMRN 2006, 49620, DOI
  10.1155/IMRN/2006/49620, arXiv:math/0611735, zbl 1159.11020. Title only.
- [CS12] R. Coulangeon, A. Schürmann, "Energy minimization, periodic sets and spherical designs", IMRN 2012(4)
  829-848 (erratum IMRN 2022(4) 3198-3200), DOI 10.1093/imrn/rnr048, zbl 1272.49004. Title only.
- [CS21] R. Coulangeon, A. Schürmann, "Local energy optimality of periodic sets", Commun. Number Theory Phys. 15
  (2021) 489-516, arXiv:1802.02072, zbl 1472.82004. Title only.

Wording change: write "Lambda(A2), Lambda(A3) are known to maximise the Narain spectral gap globally [CJ26] and
L(A_c) is a strict local maximum of the gap for every c [Meh26, Prop 6.1]; we show the finite-temperature
strengthening: strict local minima of the lattice theta (partition-function lattice sum) for every beta, via a
Coulangeon-Schürmann-type design argument". Residual risk: the hep-th literature on Narain partition functions
(averaging, Siegel-Weil, Maloney-Witten) is large and was searched by keyword only.

## I7. Lean 4: rank-2 Poisson summation, hexagonal periodic uniqueness, Faulhuber-Petersen arXiv:2611.06278

Searches: raw/I7_ax.log ("Lean 4" + "Poisson summation"; Lean + "universal optimality"; Lean + "hexagonal
lattice"; formalization + "sphere packing" (15 hits); Mathlib + "theta function"; Faulhuber AND Petersen (3);
formal verification + lattice + energy minimization (0); Lean + Gaussian + lattice sums (0)), raw/I7_zb.log
(Lean & formaliz* & lattice: 19 hits, none relevant except a machine-checked group-theory lattice paper;
au:Faulhuber: 2026 items), one generic web search on Mathlib's Poisson summation (snippets only, listed in
raw/alphaxiv.log).

**Verdict: PARTIAL.** The mathematics formalised is known (by design), and Lean infrastructure for Poisson summation
exists; a Lean formalisation of the hexagonal uniqueness theorem or of Faulhuber-Petersen was NOT FOUND.
- [FP26, read in full] Theorem 1.2: for every periodic C of density 1, E(Lambda_2) <= E(C) for all Gaussians, with
  uniqueness (A) if equality for all alpha, (B) if equality for one alpha; Cor. 1.5 for completely monotone
  potentials. It "build[s] on a recent proof of the universal optimality of the planar hexagonal lattice" by
  OpenAI [OAI26] (preprint on GitHub, 23 Sep 2026) and states that [OAI26] shows only minimality, not uniqueness
  (p. 2). The proof of (A) uses only Lemma 3.1 (Gaussian decay gives separation) and Thue/Fejes Toth. No proof
  assistant is used; AI assistance is disclosed (p. 4). So any Lean version of (A)/(B) is a formalisation of
  [FP26], not a new theorem.
- Lean infrastructure: Mathlib has Poisson summation on R (Real.tsum_eq_tsum_fourierIntegral; Schwartz version
  SchwartzMap.tsum_eq_tsum_fourier) according to the Mathlib documentation page found by web search (snippet,
  not opened); a 2024 Zulip thread reported no lattice version in Mathlib; the dimension-8 sphere-packing project
  [HBL+26] is sorry-free since February 2026 and its blueprint plans Poisson summation over lattices for Schwartz
  functions (snippet). Whether that project's lattice Poisson theorem is stated for general d (which would subsume
  a rank-2 version) was NOT checked. This is the main risk for the "rank-2 Poisson" item.
- Not found: any Lean (or Coq/Isabelle) proof of Montgomery's theorem, of hexagonal universal optimality, or of
  periodic uniqueness.

References:
- [FP26] M. Faulhuber, P. Petersen, "Uniqueness of the hexagonal lattice's universal optimality",
  arXiv:2611.06278 (2026). READ pp. 1-11.
- [OAI26] OpenAI, "Universal optimality of the triangular lattice", preprint, 2026, github.com/openai/math
  (preprints folder, dated 23 Sep 2026). Not read (known only from [FP26, ref. 23]).
- [HBL+26] S. Hariharan, C. Birkbeck, S. Lee, H. K. G. Ma, B. Mehta, A. Poiroux, M. Viazovska, "Progress in
  formalizing sphere packing in dimension 8", arXiv:2604.23468 (2026). READ pp. 1-9.
- [Leb25] T. Leblé, "The hexagonal lattice is universally locally optimal", arXiv:2511.03353 (2025). Not read
  (cited in [FP26, p. 3]).
- [HT25] D. P. Hardin, N. Tenpas, "Universally optimal periodic configurations in the plane", Discrete Anal. 2025,
  arXiv:2307.15822. Abstract only (zbMATH hit under I2).
- [Mon88] H. L. Montgomery, "Minimal theta functions", Glasgow Math. J. 30 (1988) 75-85, DOI
  10.1017/S0017089500007047, zbl 0639.10017. Not read.

Wording change: describe A4/R1-R3 as "a Lean 4 formalisation of [Montgomery 88]/[FP26]-type statements" and
check, before claiming the rank-2 Poisson formula as new Lean content, whether the sphere-packing repository
(or current Mathlib) already contains Poisson summation over Z-lattices in R^d; if so, cite it and claim only the
specialisation.

## Overall assessment

Most likely new (nothing found in zbMATH, arXiv, alphaXiv, or forward citations; MathSciNet not searched):
1. **I4**: certified sigma_L for Leech and the Niemeier lattices, the ordering by Coxeter number, Leech as the unique
   maximiser. [Steu07, p. 223] (2007) says nothing was known about the zeros of zeta(s; Leech), and [SS13] says
   computing sigma_L for rational lattices is "in general not an easy task". Strongest candidate.
2. **I5** (u_16, u_20 and the rank 32/40 statements; u_inf itself is KNOWN [AdRvdL12, Thm 4.1]) and **I3** (the
   d/2 half-plane statement with the Hecke-eigenform criterion). Both are new applications of the Davenport-
   Heilbronn / Saias-Weingartner / Booker-Thorne / Arias de Reyna-van de Lune toolkit, and should be presented
   that way.
3. **I1**: the lattice-level counterexample to the FCC/BCC picture for a CM potential in R^3. It answers the open
   question in [LW3, Sec. 9.3]. It is a counterexample to the Torquato-Stillinger conjecture [TS08] only once the
   coexistence comparison is done.
4. **I6**: finite-temperature local minimality is new as far as we found, but the beta -> infinity version
   (spectral gap) is known [CJ26, Meh26], and the method is the Coulangeon-Schürmann design method.
5. **I2**: only the quantitative index and its certified bound are new. Phi_3 > 0 is classical.
6. **I7**: formalisation of known results. Novelty is limited to the Lean artefacts themselves, and only if the
   lattice Poisson formula is not already in the sphere-packing project or Mathlib.

## Residual risks

- MathSciNet was NOT searched (paywalled). zbMATH Open covers most of it, but zbMATH reviews for several key
  papers were unavailable ("contents unavailable due to conflicting licenses": Steuding 2005, Arias de
  Reyna-van de Lune 2012).
- Google Scholar was not used. Forward citations come from Semantic Scholar only, and its lists are known to be
  incomplete (only 3 citing items for arXiv:1107.5134).
- Not read; abstract, review or citation only: SS06, BL15, DH36, BM08, BG11, NP13 (no open version found),
  Steu05, CG94, Cou06, CS12, CS21, BCFMP21, ACHT21, ACD22, OAI26, Leb25, Mon88, van de Lune's Problem 857
  (Nieuw Archief 1991/1994), and Fujii's rank-4 and rank-8 papers. NP13 is the closest-risk item for I3. BM08
  and BG11 are the closest-risk items for I4.
- The hep-th literature on Narain partition functions (I6) is large. It was searched by keyword only, and
  partition-function extremisation may appear under other names (e.g. "Siegel-Weil", "average over moduli",
  "Laplacian on Narain moduli").
- 2026 preprints appear quickly. arXiv and zbMATH were queried on 2026-12-15, so anything after that is not
  covered.
- Some arXiv API queries with many AND terms return 0 hits because of exact-phrase matching. "0 hits" in the logs
  means only that the query string matched nothing.

## Closest experts and groups (named from the publications found)

- Number theory of zeros in the half-plane of absolute convergence (I3-I5): A. Strömbergsson and A. Södergren
  (sigma_L of Epstein zeta, [SS13]); A. R. Booker / F. Thorne and M. Righetti (zeros of combinations of
  L-functions, [BT14, Rig16]); J. Arias de Reyna and J. van de Lune [AdRvdL12]; J. Steuding [Steu05, Steu07].
- Lattice energy minimisation in R^3 (I1, I2): S. Luo and J. Wei ([LW3], Yukawa and LJ papers); L. Bétermin with
  M. Petrache and M. Faulhuber ([BP17, Bet19, BFS]); H. Cohn with A. Kumar and A. Schürmann ([CK08, CKS09]).
- Narain lattices (I6): H. Cohn's group (Chu-Jung [CJ26], Afkhami-Jeddi-Cohn-Hartman-Tajdini [ACHT21]);
  A. Mehra [Meh26]; R. Coulangeon and A. Schürmann for the design method.
