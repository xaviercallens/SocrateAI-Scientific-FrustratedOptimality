# Article 2 (Kneser neighbours) — literature, step 1

Written 25 December 2026 with AI assistance (Claude Code; the reading was done by two reading sub-agents of the same model
family and assembled here; nothing below was checked by a second model family or by a human). Each line says how it was
obtained: READ (in the full text, with page), SECONDARY (through another paper), NOT FOUND, NOT ACCESSED.
Page numbers for arXiv:1409.7616v2 are the printed ones (PDF page = printed + 5).

## A. Chenevier–Lannes, arXiv:1409.7616v2 (French memoir, about 460 pages; only the pages quoted were read)

| Item | What it says | Where | Status |
|---|---|---|---|
| Théorème A (rank 16) | in the basis (E8+E8, E16) the matrix of T_p is c_16(p) Id + (1+p+p^2+p^3) (1+p^11-tau(p))/691 [[-405, 286],[405, -286]] | Introduction, p. 4 | READ |
| | N_p(E8+E8, E16) = (405/691)(1+p^11-tau(p))(p^4-1)/(p-1) | p. 4 | READ |
| | T_2 = [[20025, 18225],[12870, 14670]] in the basis (E16, E8+E8); N_2(E8+E8,E16) = 18225, N_2(E16,E8+E8) = 12870 | §III.3.1-3.2, pp. 63-65 | READ |
| | eigenvalue on [E8+E8]-[E16]: p^4(p^7-1)/(p-1) + p^7 + tau(p)(p^4-1)/(p-1) | Théorème V.2.2, p. 139 | READ |
| | "sans doute connu des spécialistes" (the authors on Théorème A) | p. 4 | READ |
| Convention | coefficient (y, x) of T_d is N_d(x, y): the column is the source lattice | §III.2, p. 61 | READ |
| Number of p-neighbours | c_n(p) = sum_{m=0}^{n-2} p^m + p^(n/2-1); sum over y of N_d(x,y) = c_n(d) | Prop.-Déf. III.2.1, Prop. III.2.2, p. 61 | READ |
| | c_24(2) = (2^12-1)(2^11+1) = 8390655 | p. 141 | READ |
| | c_24(3) = 47071766560 | arithmetic of the reader from the formula | not printed |
| Mass symmetry | N_d(L1,L2)/|O(L1)| = N_d(L2,L1)/|O(L2)| | Scholie III.1.7, p. 53 | READ |
| Self-adjointness | T_d is self-adjoint on Z[X_n] for (x|y) = |O(x)| delta_{x,y} | Prop. III.2.3, p. 61 | READ |
| | on formal combinations of classes the weight is |O(x)|; the weight 1/|O(x)| appears for the eigenvector sum x/|O(x)| and for the mass measure. The dual statement (functions on classes, weight 1/|O|) | — | NOT FOUND in the pages read |
| Rank 24: who computed T_2 | Nebe–Venkov, from Borcherds's table of odd unimodular lattices; "la matrice (24, 24) de [NV01, page 59] est la transposée de notre T_2" | §III.3.3, p. 66 | READ |
| Rank 24: eigenvalues of T_2 (degree) | 8390655 (0), 4192830 (1), 2098332 (2), 1049832 (3), 533160 (4), 519120 (4), 268560 (5), 244800 (5), 145152 (6), 126000 (6), 99792 (6), 91152 (7), 89640 (8), 69552 (7), 51552 (8), 45792 (7), 35640 (8), 21600 (8), 17280 (9), 5040 (9), -7920 (10), -16128 (10), -48528 (11), -98280 (12); integral and simple | Table V.1, p. 141; Table C.5, p. 440; p. 62 | READ |
| Eigenvectors | v_1 proportional to sum_x x/|O(x)| (Prop. III.2.4, p. 62); v_2 proportional to sum_x (h(x) - 2730/691) x/|O(x)|, h = Coxeter number (p. 356); the columns of V are orthogonal for diag(|O(L_i)|) (p. 354); explicit vectors are credited to Nebe–Venkov (pp. 140, 375) | as cited | READ |
| | a printed table of the 24 x 24 matrix V, or of T_2 itself | — | NOT FOUND in the pages retrieved (absence not established) |
| General T_p | N_p(L,L') = P_0 + sum_{r=1}^{10} P_r theta_r(p); lambda_1(p) = c_24(p); lambda_2(p) = sum_{k=1}^{21} p^k + tau(p)^2 - p^11; on v_24: tau(p)(p^12-1)/(p-1) | Théorème X.2.1, pp. 353, 356; p. 141 | READ |
| Arthur parameters | Table I.2 (p. 12), Théorème* IX.2.5 (p. 287), Table C.5 (p. 440); lambda_i = 2^11 trace (psi_i)_2 (p. 288). psi_1 = [23]+[1]; psi_2 = Sym^2 Delta_11 + [21]; psi_24 = Delta_11[12] | as cited | READ (depends on Arthur's results, marked by a star in the memoir) |
| Théorème B | (i) a Niemeier lattice L with roots is a p-neighbour of the Leech lattice iff p >= h(R(L)); (ii) K_24(p) is complete iff p >= 47 | Introduction, p. 5 | READ |
| Diameter | K_24(p) has diameter 5 for p = 2, 4 for p = 3, 3 for p = 5, 2 for 7 <= p <= 43, 1 for p >= 47 | Théorème X.2.4, p. 357 | READ |
| Leech and 24A1 | "Leech est à distance 5 de E_24 et … n'est relié qu'au réseau de système de racines 24A_1", with a short argument | p. 5 | READ |
| Coxeter numbers | D24 46; D16E8 30; 3E8 30; A24 25; 2D12 22; A17E7 18; D10 2E7 18; A15D9 16; 3D8 14; 2A12 13; A11D7E6 12; 4E6 12; 2A9D6 10; 4D6 10; 3A8 9; 2A7 2D5 8; 4A6 7; 4A5D4 6; 6D4 6; 6A4 5; 8A3 4; 12A2 3; 24A1 2 | Table I.1, p. 2 | READ |

Which direction is "attached to Delta" (question of the brief, to be settled by literature and not by computation): tau(p)
enters several eigenvalues. Two are explicit: v_2 (degree 1, eigenvalue 4192830, quadratic in tau, its genus-1 theta series is
the cusp form Delta) and v_24 (degree 12, eigenvalue -98280 = tau(2)(2^12-1), linear in tau, Ikeda lift of Delta). The largest
eigenvalue is the trivial one, with the mass vector; the memoir does not call it "Eisenstein" in the pages read (that name
would be an inference from Siegel–Weil, not a quotation). **The brief's "direction liée à Δ" is therefore ambiguous: v_2 or
v_24. This must be fixed in the pre-registration by the owner, not by me after seeing numbers.**

## B. Nebe–Venkov

- Reference: G. Nebe, B. Venkov, "On Siegel modular forms of weight 12", J. reine angew. Math. 531 (2001), 49-60 — SECONDARY
  (search summaries). The bibliography of arXiv:1409.7616v2, p. 452, prints volume "351"; 531 is the likely one; not checked
  against the journal. **The paper itself was NOT ACCESSED**: its matrix (p. 59) and its eigenvectors were not seen.
- Through Chenevier–Lannes (SECONDARY): 24 distinct integral eigenvalues with explicit eigenvectors; degrees determined for 22
  of 24, conjecture for two (proved in the memoir, Théorème* IX.2.6).

## C. Borcherds's neighbourhood graph

- Thesis "The Leech lattice and other lattices" (Cambridge 1984, corrected copy of 1999): definition of neighbours and the
  caption of Figure 1 READ; the figure itself is missing from the online copy, which refers to Conway–Sloane, chapter 17.
- Conway–Sloane, *Sphere packings, lattices and groups*, chapter 17: NOT ACCESSED.
- Diameter 5 and "Leech adjacent only to 24A1": READ in Chenevier–Lannes (p. 5, p. 357), not in the thesis text.

## Not accessed (part A-C)
Nebe–Venkov full text; the Springer book of Chenevier–Lannes (2019); Conway–Sloane chapter 17; Chenevier's web page of the
graphs K_24(p) (timed out); in the memoir: a printed V or T_2, the full list of the polynomials C_{j,r}, most of Appendix C.

## D. Quebbemann–Rains, arXiv:math/0301308 (all 11 pages READ)

"On the involutions fixing the class of a lattice" (v1, 26 Jan 2003). The group W(l) of exact divisors m of the level acts on
isometry classes by Lambda -> sqrt(m)(Lambda* ∩ m^-1 Lambda) ("a counterpart to the action of Atkin–Lehner involutions",
p. 1); a lattice fixed by all of W(l) is strongly modular. Theorems 2.2 (p. 4) and 3.2 (p. 6) bound the number of primes in the
level of a strongly modular lattice (at most 2[n/2]; at most 2 v_2(n) for squarefree level). The paper proves nothing about
Hecke or neighbour operators; a Kneser 2-neighbour appears once, to build an example (p. 4).

## E. Greenberg–Voight, arXiv:1209.2460v1 (pp. 1, 3-4, 14-20, 22-26, 28 READ; the Springer version not checked)

Section 5, "Neighbors, lattice enumeration, and Hecke operators" (p. 14). The explicit description and the algorithm are for
primes not dividing the discriminant and odd: "Suppose that p ∤ d(Λ)" (p. 15); "The P-neighbors can also be understood very
explicitly when P is odd" (p. 17); Lemma 5.6 (p. 18) assumes p odd; the algorithm takes primes "coprime to 2d(Λ)" (p. 22).
**Nothing there is stated for even lattices over Z at p = 2.** For p = 2 and even unimodular lattices the reference is
Chenevier–Lannes (Introduction p. 3; Prop. III.1.11, p. 57; Théorème III.1.12, p. 57, Kneser: K_n(p) is connected).

## F. Rallis inner product, unramified part

- A statement writing the unramified factor as a sum over lattices L' of [L' : L ∩ L']^(-m/2): **NOT FOUND** in a journal.
- Standard form READ in Gan–Qiu–Takeda, arXiv:1207.4709: Theorem 1.3 = Theorem 11.4 (pp. 6-7, 54); unramified local doubling
  integral = L(s + 1/2, pi_v x chi_V)/d_v(s) (§11.6, p. 54).
- Public repository lsernau/grh-lean, commit 72fead10 (source READ, nothing compiled): `NeighbourLattices.lean` and
  `UnramifiedSeries/RallisSeries.lean` work with hermitian lattices over a CM field containing a primitive 5040th root of
  unity, so that every residue field has at least 4 elements (`four_le_q`); neighbours serve to count cosets and bound a
  series of terms [γL : L ∩ γL]^(-M/2); the series is not written as a function of Hecke operators. As the brief says, this
  does not transpose to Z at p = 2 and nothing is deduced from it here.

## G. W. Banks, arXiv:2612.09198 (about 25 of 39 pages READ, plus a text search of the whole file)

"The Alpöge–Claude proof of the Riemann hypothesis" (v1, 5 Dec 2026), an exposition. **The two points the brief attributes to
it were NOT FOUND there**: no mass-weighted inner product 1/|Aut(L)| making neighbour operators self-adjoint (the words
self-adjoint, neighbour, Kneser, eigenvector do not occur in a relevant sense), and no statement on eigen-directions common to
all primes. Both facts are in Chenevier–Lannes (section A) and in the papers of section H. §10.4 (p. 37): "Nothing in the
present paper is certified by Lean".

## H. The key question: does the harmony/frustration decomposition already exist?

| Ingredient of the brief | Where it already is | Status |
|---|---|---|
| eigen-decomposition of the 24 Niemeier classes under T_2 (all T_p) | Nebe–Venkov 2001 (SECONDARY); Chenevier–Lannes, Table V.1, §X.2 | **already done** |
| mass-weighted inner product making T_p self-adjoint | Chenevier–Lannes Prop. III.2.3 (weight |O| on classes); Dummigan–Fretwell arXiv:2003.08703, §2.4 p. 7 (weight 1/|Aut| on functions); Assaf–Fretwell–Ingalls–Logan–Secord–Voight arXiv:2203.06405, (2.6) p. 5; Chenevier arXiv:2104.06846, (6.1) p. 22 | **already done** |
| "Eisenstein" direction = constant function, cuspidal part = its orthogonal complement | arXiv:2203.06405, p. 5 ("is called Eisenstein"); arXiv:2104.06846, Lemma 6.1 | **already done** |
| projector onto that direction | Chenevier–Lannes §X.2, p. 354: Proj_1(y) = sum_x mu(x) x, mu = Minkowski–Siegel probability | **already done** |
| a squared cosine used as a named measure of a lattice | — | NOT FOUND |
| any link between Kneser neighbours and zeros of Epstein zeta functions | three targeted searches | NOT FOUND |

**A consequence that changes the plan (two lines, mine, not read anywhere).** With the mass-weighted product on functions,
<e_L, e_L> = 1/|O(L)|, <e_L, 1> = 1/|O(L)| and <1, 1> = mass, so

    H(L) = cos^2(e_L, 1) = 1 / (|O(L)| x mass) = mu(L).

The "harmony" of the brief is exactly the Minkowski–Siegel weight of the lattice, a classical number. Chenevier–Lannes give
its extreme values (p. 355): about 2.42e-17 for D24 (minimum) and about 0.426 for the lattice L_21 of the Conway–Sloane list
(maximum), and 0.906 for L_20, L_21, L_22 together. So prediction H1's "the most harmonious" is the lattice of largest mass,
known before any computation, and ordering by H is ordering by 1/|O(L)|.

**Verdict for step 1, as the brief asks:** the decomposition exists already (Nebe–Venkov; Chenevier–Lannes; general genera
in arXiv:2203.06405 and arXiv:2104.06846), and its first component is the mass. What was not found is the use of the other
components as a measure, and any link with zeros of Epstein zeta functions. **Under the brief's rule ("Si la décomposition
harmonie/frustration existe déjà, s'arrêter et rendre compte") steps 3 to 5 are stopped here.**

## I. Lagarias–Suzuki, arXiv:math/0412039v4 (pp. 1-12, 15-20, 22-23 READ) — also in `moyennes/LITTERATURE_LS.md`

Scope: the Eisenstein series of PSL(2,Z) only. Theorem 1 (p. 3): Weng's rank-2 zeta function has all zeros on Re s = 1/2.
Theorem 2 (p. 4): the truncation integral I(T, s) has all zeros on the line for every T >= 1, and "the hypothesis T >= 1
cannot be relaxed". Theorem 3 (p. 5): the constant term a_0(y, s) for y >= 1, with two real zeros off the line when
y > 4 pi e^(-gamma) = 7.0555. Mechanism: Theorem 4 (pp. 7-8), an inequality |F(s+c)/F(s-c)| > 1 to the right of the line
applied to xi(2s - 1/2). Rank 3 and averages of Epstein zeta functions against a positive measure: **outside the paper**; its
§5 (p. 19) lists other integrals as open questions, and p. 5 recalls that Epstein zeta functions generically have zeros off
the line.

## Not accessed (parts D-I)
Nebe–Venkov full text; Rallis LNM 1245, Li, Lapid–Rallis; Schulze-Pillot, Böcherer, Waldspurger, Elkies originals;
Bombieri–Hejhal, Stark, Terras, Sarnak–Strömbergsson; the Springer version of Greenberg–Voight; most of the Chenevier–Lannes
memoir (about 30 pages of 440 read for part H).
