# Zeros of Dirichlet series inside the half-plane of absolute convergence (LL-20 §4 prior search)

Status codes: V = read in text, S = abstract/snippet only, U = unverified recollection.
Only a WebSearch snippet pass and two failed alphaXiv lookups were possible in this session. Nothing is V.
No novelty claim is made.

| # | Source | Content (as recalled / snippet) | Status |
|---|---|---|---|
| 1 | H. Bohr, "Zur Theorie der allgemeinen Dirichletschen Reihen", Math. Ann. 79 (1919); Acta Math. 45 (1925) "Über fastperiodische Funktionen I" | Dirichlet series sum a_n n^-s is almost periodic in t, uniformly on Re s >= sigma_a + delta | U |
| 2 | Besicovitch, *Almost Periodic Functions* (Cambridge 1932) | General a.p. theory; Dirichlet series as examples | U |
| 3 | Titchmarsh, *Theory of the Riemann zeta-function*, ch. XI (Bohr-Landau, zeros of zeta-like series) | Zero density and a.p. arguments for Dirichlet series | U |
| 4 | Apostol, *Modular functions and Dirichlet series in number theory*, Dirichlet-series chapters | Absolute convergence and uniform convergence in half-planes (basic). I did not confirm a Bohr chapter. | U |
| 5 | Levitan-Zhikov, *Almost periodic functions and differential equations* | Bohr a.p. of analytic functions in strips | U |
| 6 | Jessen-Tornehave, Acta Math. 77 (1945) | Distribution of imaginary parts of zeros in sigma > 1. Cited in the MSP ANT 11(9) paper (msp.org/ant/2017/11-9/ant-v11-n9-p05-s.pdf) as having solved that question | S |
| 7 | arXiv 1601.05212, "On Bohr's equivalence theorem" | Bohr equivalence = Kronecker + Rouché + absolute convergence; the machinery needed here | S |
| 8 | arXiv 2601.18687 | States as known that t -> D(sigma+it) is Bohr a.p. for sigma > 1 | S |
| 9 | Davenport-Heilbronn (1936), Saias-Weingartner arXiv:0807.0783, Righetti arXiv:1412.6331, Lee arXiv:1204.6297 | Zeros of Hurwitz/Epstein-type or Dirichlet series with periodic coefficients, mostly in 1 < sigma < 1+delta. Contents not checked; alphaXiv lookup failed | U |
| 10 | Borwein-Glasser-McPhedran-Wan-Zucker, *Lattice Sums Then and Now* | Not checked for any statement on zeros of Madelung-type sums | U |
| 11 | Betermin-Samaj-Travenec arXiv:2307.06002, 2110.09368 | Not checked (alphaXiv lookup failed) | U |

## Conclusion
- The statement is standard: it is a textbook-style combination of Bohr a.p. (sigma > sigma_a) with Rouché or Hurwitz. Item 6 and item 7
  (snippets only) point the same way. I found no source in text that states it verbatim, and none for lattice sums or
  Madelung-Epstein zetas (items 10, 11 unchecked). Do not cite it as from a named source until a V check is done.
- Exact hypotheses, from a direct proof (my derivation, not from a source):
  1. sum |a_n| n^-sigma < infinity for sigma > sigma_a. Then by the Weierstrass M-test the series converges uniformly on
     Re s >= sigma_a + delta for each delta > 0, and each term is a.p. in t, so F is uniformly a.p. there.
  2. F(s0) = 0 with Re s0 > sigma_a, F not identically 0. Then s0 is isolated (analytic). Take a closed disc
     B(s0, r), with r < Re s0 - sigma_a, containing no other zero, and m = min over its boundary of |F| > 0.
  3. The set of tau with sup_{s in B} |F(s+i tau) - F(s)| < m is relatively dense (uniform a.p. on the closed
     half-plane gives it). Rouché then gives a zero of F in B(s0 + i tau, r), so |Re rho - Re s0| < r.
  4. Infinitely many distinct zeros follow from relative density. Uniform convergence is needed only on a closed
     neighbourhood of the disc's horizontal line, not on the whole strip. The condition Re s0 > sigma_a is essential.
- For a_n bounded by C r_3(n) (|a_n| <= C r_3(n)): sum_{n<=x} r_3(n) ~ (4 pi/3) x^{3/2}, so sum r_3(n) n^-sigma
  converges for sigma > 3/2 and sigma_a <= 3/2. Hence the argument applies to every zero with Re s0 > 3/2 (real coefficients
  are not required; complex ones work). This is a standard lattice-point count, but I did not check it in a source here.
- Not verified: items 1-5 and 9-11 as above; whether any paper states it for Madelung-Epstein sums.
