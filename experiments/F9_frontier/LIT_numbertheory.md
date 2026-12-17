# F9 literature sweep A: number theory of zeros right of absolute convergence (2026-12-14)

Scope: zeros of Dirichlet series / Epstein zeta functions to the right of the abscissa of absolute convergence,
exact suprema of real parts (sigma*), value distribution (Bohr-Jessen, Jessen-Tornehave, Borchsenius-Jessen),
random lattices, theta series and Hecke eigenforms.
Tools: alphaXiv full-text reader, web search, one Tier X script. About 21 tool calls.
Reading status is given per source: FULL (I read the arXiv full text returned by the reader), ABSTRACT, SECONDARY
(statement known only through another paper that I read), NOT READ.
Nothing here is Tier C or B. Quoted statements are Tier L only where marked FULL; theorem numbers are those of the
arXiv versions I read (journal numbering not verified).

## 1. Sources and what they state

### 1.1 Righetti, "On the density of zeros of linear combinations of Euler products for sigma > 1", arXiv:1506.05716v2 - FULL (pp. 1-6, 10, 14-16, 20-21, 23)
- Defines sigma*(L) = least upper bound of real parts of zeros of a Dirichlet series L; "well known that sigma* is
  finite" (cites Titchmarsh 9.41).
- Thm 1.1 / 1.2: for general Dirichlet series F_1..F_N absolutely convergent in sigma>1 there are infinitely many
  coefficient vectors c such that sum c_j F_j has a zero-free vertical strip (resp. k strips) strictly inside
  1 < sigma < sigma*. So the Bombieri-Ghosh expectation "real parts dense in [1, sigma*]" is false in general.
- Thm 1.3 (from Jessen-Tornehave Thm 31 + Thm 8): a Dirichlet series has finitely many zero-free strips and finitely
  many isolated zero lines in any alpha_1 <= sigma <= sigma*.
- Thm 1.4 / 1.5: for orthogonal Euler products (N = 2; N >= 3 with Ramanujan-type bound) there are no isolated vertical
  lines of zeros in sigma > 1. Cor 1.1: if sigma* > 1 the real parts are dense in [sigma* - eta, sigma*].
- Explicit value: for f(s, tau) = (1/2)[(1 - i tau)L(s, chi_1) + (1 + i tau)L(s, conj chi_1)], chi_1 mod 5, at the
  Davenport-Heilbronn tau, "the real parts of the zeros are dense up to sigma* = 2.3822861089..." [correction 17 Dec 2026: the value itself is printed in Bombieri-Ghosh 2011, sec. 6, p. 41; the density is the thesis result] (proved in the
  author's PhD thesis, p. 66 - thesis NOT READ). Computations by truncation to 70 000 terms, "eight decimal places"
  (floating point, not certified).
- Thm 1.6: density in the whole [1, sigma*(xi, q)] iff |xi| <= xi_max(q); proof continues Bombieri-Ghosh Thm 7 with
  Kershner's theorems on sums of convex curves.
- States (SECONDARY): "Bombieri and Mueller have shown that the real parts of the zeros of certain Epstein zeta
  functions are dense in the interval [1, sigma*]".

### 1.2 Righetti, "Zeros of combinations of Euler products for sigma > 1", arXiv:1412.6331v2 - FULL (pp. 1, 3-11, 13-16)
- Class E: (E1) absolute convergence sigma>1, (E2) Euler product log, (E3) |a(p)| <= K, (E4), (E5) Selberg-type
  orthogonality. Thm 3: for pairwise orthogonal F_1..F_N in E and P a non-monomial polynomial with p-finite Dirichlet
  series coefficients, P(F_1..F_N) has infinitely many zeros in sigma>1, with >> T zeros in any strip
  1 < sigma_1 < sigma < sigma_2 <= 1 + eta.
- Cor 1: real parts dense in (1, sigma~] for some sigma~.
- Method statement: Davenport-Heilbronn = Bohr's equivalence theorem (Apostol, Ch. 8) + almost periodicity + Rouche.
- Normalisation matters for us: all F_j share the abscissa 1. The pair zeta(s)zeta(s-k+1), L(f,s) (Eisenstein vs cusp,
  abscissae k and (k+1)/2) is NOT inside class E as stated. No Eisenstein or theta-series example appears in the paper.

### 1.3 Booker-Thorne, "Zeros of L-functions outside the critical strip", arXiv:1306.6362v2 - FULL
- Thm 1.1: f in S_k(Gamma_1(N)) cusp form; if Lambda_f(s) does not vanish for Re s > (k+1)/2 then f is an eigenfunction
  of T_p for all p not dividing N.
- Thm 1.2: unitary cuspidal pi_j on GL_{r_j}(A_Q) with Ramanujan, pairwise non-isomorphic; P polynomial with finite
  Dirichlet series coefficients: either P(L(s,pi_1),..) has a zero with Re s > 1 or P is a monomial.
- Remark (2): one zero implies infinitely many (almost periodicity); >> T zeros in strips within (1, 1+eta].
- Footnote added after publication: Lemma 2.1 error term incorrect as stated; corrected (pointed out by Righetti).
- Cusp forms only. Non-cuspidal forms (theta series of even unimodular lattices = Eisenstein + cusp) are not covered.
- History as cited there: Davenport-Heilbronn (Hurwitz zeta rational parameter; degree-2 Epstein), Conrey-Ghosh
  ("the L-function associated to the square of Ramanujan's Delta has infinitely many zeros outside of its critical
  strip" - SECONDARY; Conrey-Ghosh itself ABSTRACT only), Saias-Weingartner (periodic coefficients).

### 1.4 Stroembergsson-Soedergren, "On the location of the zero-free half-plane of a random Epstein zeta function", arXiv:1305.1333v3 (Math. Ann.) - FULL (pp. 1-5, 7-11, 13, 19)
This is the closest prior art to our "arithmetic frustration".
- Object: sigma_L := sup{Re rho : E_n(L, rho) = 0}, with E_n(L,s) = sum' |v|^{-2s} (their s = our s/2 for integral
  normalisations; abscissa n/2). "sigma_L gives the precise location of the zero-free right half-plane." sigma_L is
  finite, sigma_L >= n/4, lower semicontinuous in L, and takes arbitrarily large values for every n >= 2 (Remark 2).
- Lemma 1 (Bohr-type): for f(s) = sum e^{-lambda_j s} whose exponent differences are Q-linearly independent, sup Re
  of zeros = the unique sigma with e^{-lambda_1 sigma} = sum_{j>=2} e^{-lambda_j sigma}.
- Prop 1: for mu_n-almost every L (n >= 2), sigma_L is the unique sigma > n/2 with
  2 m(L)^{-2 sigma} = (1/2) zeta(2 sigma)^{-1} E_n(L, sigma); hence infinitely many zeros with Re s > n/2 for a.e. L.
- Remark 3: the independence condition fails for EVERY rational lattice; "the computation of sigma_L is in general not
  an easy task" for rational L. They cite Bombieri-Mueller for explicit sigma_L in certain rational lattices of X_2.
- Thm 1: n^{-1} sigma_L converges in distribution to sigma_{T_j} = unique sigma > 1/2 with T_1^{-2 sigma} =
  sum_{j>=2} T_j^{-2 sigma}, {T_j} Poisson of intensity 1/2 on R_+.
- Thm 2: joint limit for the zero-density function n^2 nu_L(n .) and n^{-1} sigma_L. Explicit Bessel formula
  (Lemma 5, from Jessen 1934) for the density of zeros in strips in the independent case.
- Thm 3: explicit distribution function of sigma_{T_j} (incomplete gamma integral). Cor 1: density f(c) =
  2 - K_1 (c - 1/2)^2 + O((c-1/2)^3) near 1/2, f(c) = K_2 c^{-3} + O(c^{-4}) at infinity, K_1 = 39.47841...,
  K_2 = 0.822467...
- Our phi(L) is exactly their sigma_L minus the abscissa (up to the factor 2 in the variable). The name "frustration"
  is ours; the quantity is theirs (2013/2018) and Bombieri-Mueller's (2008).

### 1.5 Lee, "On the zeros of Epstein zeta functions", arXiv:1204.6297v1 (Forum Math. 26 (2014)) - FULL
- Setting: binary forms with fundamental discriminant, E(s,Q) = sum_j a_j L(s, chi_j) over class group characters.
- Quotes Bombieri-Mueller (SECONDARY): sigma(Q) = sup{Re rho}, Q_1 = m^2 + 5n^2, Q_2 = 2m^2 + 2mn + 3n^2; "Bombieri and
  Mueller evaluate sigma(Q_1) and sigma(Q_2) numerically and investigate the zeros of E(s,Q_1) near the line
  Re s = sigma(Q_1)"; their Thm (as Lee's Thm 1.2): for 1 < sigma_1 < sigma_2 < sigma(Q_i) the number of zeros in the
  strip up to height T has exact order T.
- Lee Thm 1.3: N(sigma_1, sigma_2; T) = cT + o(T) for 1/2 < sigma_1 < sigma_2; c > 0 if sigma_1 <= 1; for Q_1, Q_2
  c > 0 whenever sigma_1 < sigma(Q_i). Formula (3.10): N = T * integral of G_sigma(-a) d sigma, G the density of the
  Borchsenius-Jessen distribution of L(chi_2)/L(chi_1). Thm 1.4: o(T) zeros on any single vertical line.
- Cor 4.4: only finitely many zero-free vertical strips. Expected but unproved: c > 0 on all of (1, sigma(Q)).

### 1.6 Lamzouri, "Zeros of the Epstein zeta function to the right of the critical line", arXiv:1907.06387v2 - FULL
- Binary forms, h(D) >= 2, strip 1/2 < sigma_1 < sigma_2 < 1 only: N_E = c_E T + O(T / (log T)^{alpha + o(1)}),
  alpha = sigma_1/(4J+2). c_E = (M'(sigma_2) - M'(sigma_1))/(2 pi), M(sigma) = E log|E(sigma, X)| for the random
  Euler-product model. Improves Gonek-Lee (Q. J. Math. 68 (2017), NOT READ). Not about sigma > 1.

### 1.7 Known only by abstract or citation
- Bombieri-Mueller, Forum Math. 20 (2008) 359-385 - NOT READ (no open full text found). Content known through 1.1, 1.4,
  1.5: explicit numerical sigma(Q) for two class-number-2 binary forms; density of real parts in [1, sigma*]; rate of
  approach of zeros to the line Re s = sigma(Q). The numerical values themselves: not verified.
- Bombieri-Ghosh, Russian Math. Surveys 66 (2011) 221-270 - ABSTRACT only ("analytic properties of certain Dirichlet
  series considered by Davenport and Heilbronn and by Titchmarsh"). Thm 7 and the p. 230 conjecture are SECONDARY.
- Conrey-Ghosh, Trans. AMS 342 (1994) 407-419 - ABSTRACT only: a one-parameter family with functional equations; for
  one parameter value the series has zeros inside the region of absolute convergence. That this value is Delta^2
  (weight 24) comes from Booker-Thorne's introduction.
- Cassels (J. London Math. Soc. 36 (1961)), Davenport-Heilbronn (1936, I and II), Saias-Weingartner (Acta Arith. 140
  (2009)), Stark (Mathematika 14 (1967)), Bombieri-Hejhal (Duke 80 (1995)), Voronin (1976), Steuding (Math. Ann. 333
  (2005)), Jessen-Tornehave (Acta Math. 77 (1945)), Borchsenius-Jessen (Acta Math. 80 (1948)), Fujii, Kershner
  (Amer. J. Math. 58 (1936)) - NOT READ; statements above are as quoted by the papers in 1.1-1.6.
- Soedergren, J. Number Theory 131 (2011) (value distribution of E_n right of the critical strip; Poisson limit (1.5)
  in 1.4) - SECONDARY.
- Kirila, arXiv:2005.00941 (non-coincident zeros of two generic combinations in sigma>1) - search snippet only.
- McPhedran et al., "Zeros of lattice sums: 1. Zeros off the critical line", arXiv:1601.01724; Travenec-Samaj,
  arXiv:1909.07112, 2110.09368 (off-critical zeros of hypercubic / rectangular Epstein zeta) - titles and snippets
  only; physics-style numerics in low dimension, not about sup Re rho of rank-24 lattices.

### 1.8 Searches that returned nothing
- Web (extended) and alphaXiv queries for the Leech lattice Epstein zeta zeros, "zeta(s)zeta(s-11) - L(Delta, s)",
  theta series of even unimodular lattices as Hecke eigenforms with a zero-location criterion, Niemeier lattices and
  sup Re rho: no source found that states T1 or computes sigma* for a lattice of rank > 2. Absence in two search
  engines is not a proof of absence: MathSciNet/zbMATH and the unread papers in 1.7 were not checked.

## 2. Threats to our novelty

T-1 (high, on vocabulary and framing). phi(L) = sup Re rho - d/2 is sigma_L of Stroembergsson-Soedergren shifted by
the abscissa. They already have: finiteness, lower semicontinuity, unboundedness on X_n, the generic formula, the large-n
limit law, and the statement that rational lattices are the hard case. Any text that presents "arithmetic frustration" as
a new invariant without citing 1305.1333 and Bombieri-Mueller would be an overclaim. The paper currently cites SS13 in
the bibliography; the identification phi = sigma_L - n/2 should be stated explicitly.

T-2 (high, on method of A3). "Reduce to the Bohr torus, find the extremal point, solve one real equation" is the
Bombieri-Mueller / Bombieri-Ghosh / Righetti method (two Euler products: zero iff F_1/F_2 = -c_2/c_1; sigma* is where
the sup over the torus of the ratio meets the target). Bombieri-Ghosh 2011 (sec. 6, p. 41; not Righetti's thesis, corrected 17 Dec 2026) give sigma* = 2.3822861089... for a
Davenport-Heilbronn function this way. What may remain ours for the Leech lattice: (a) the case with two different
abscissae (Eisenstein 12 vs cusp 6.5) in rank 24, (b) interval-certified enclosure (the cited values are 8-10 digit
floats), (c) the specific value. None of the three was found in the literature; (c) is a number, not a theorem.

T-3 (medium, on T1). The implication "no Euler product => zeros in the half-plane of absolute convergence" is
Davenport-Heilbronn (binary Epstein), Saias-Weingartner (degree 1), Booker-Thorne (cusp forms, Thm 1.1), Righetti
(class E). T1's non-cuspidal case (theta_L = E_k + cusp form, zeros in Re s > k) is not literally contained in any of
the statements I read, because the Eisenstein part dominates and the abscissae differ; but a referee will regard it as
an exercise with these methods unless something sharper comes out (see H-2, H-3). The current wording "application of
known methods, no priority claimed" is the right one.

T-4 (medium). Conrey-Ghosh already exhibited zeros outside the critical strip for a weight-24 form (Delta^2). Rank 48
theta series involve weight-24 cusp forms; cite it.

T-5 (low). Lee / Gonek-Lee / Lamzouri give asymptotic zero counts cT in strips with c from Borchsenius-Jessen
densities. A "density of zeros of the Leech zeta in 12 < Re s < sigma*" result would be an application of Lee section
3.1 (two-Euler-product case), not a new method.

## 3. Gaps in the literature (as far as this sweep saw)

G-1. No explicit or certified sigma_L for any rational lattice of rank > 2. Stroembergsson-Soedergren say it is "in
general not an easy task". Bombieri-Mueller is rank 2, class number 2, floating point.
G-2. No treatment of sup Re rho for theta series that are Eisenstein + cusp (different abscissae). All axiomatic
results (Booker-Thorne, Righetti) normalise every factor to abscissa 1.
G-3. No comparison between arithmetic lattices and the random-lattice law of Thm 1/Thm 3 of 1305.1333 at finite n.
G-4. No statement on how sigma_L varies inside a genus, or across the 24 Niemeier lattices (theta series
E_12 + c(h) Delta with c depending only on the Coxeter number h).
G-5. Density of real parts on the whole (abscissa, sigma*) is open even for binary forms beyond Q_1, Q_2 (Lee, section
4); Righetti shows it can fail for general combinations. For E_k + c Delta type series nothing is known.
G-6. No link, in any paper read, between sigma_L and energy minimisation (Epstein zeta minima, universal optimality).
Sarnak-Stroembergsson (minima of Epstein zeta) and Stroembergsson-Soedergren (zero-free half-plane) are by overlapping
authors but the second does not relate the two quantities.

## 4. One quick number computed here (Tier X, not certified)

Script: /mnt/data/xdev-cache/tmp/claude-1000/s/748275814248/scratchpad/leech_generic_bound.py (mpmath, 30 digits,
tau(n) for n <= 3000; scratch location, copy it if it is to be kept).
- Dominant-term value for the Leech lattice (the Prop 1 equation of 1305.1333 with the multiplicity of the minimal
  vectors kept: a(2) 2^{-s} = sum over the other primitive norms), in the paper's variable:
  sigma~(Leech) = 13.41106968802629... [X].
  For Re s > sigma~ the first term dominates the absolute sum of the rest, so sigma* <= sigma~ holds for any lattice
  (elementary; this is the easy half of Lemma 1 of 1305.1333). F8's certified sigma* = 12.92634170047... is below it
  by 0.4847 [X difference of a B and an X number]. So the arithmetic (Hecke multiplicativity of both pieces) removes
  about half of the generic excess sigma~ - 12 = 1.411. Note that 1.411... is the old upper bound "phi < 1.412" in the
  paper abstract: that bound is the dominant-term bound.
- Position against the random-lattice limit law: sigma*/24 = 0.538598; first-order expansion of the limit CDF from
  Cor 1 of 1305.1333 (2x - K_1 x^3/3 at x = 0.038598) gives about 0.076 [X; uses the n -> infinity law at n = 24 and
  a two-term expansion: an order of magnitude only]. Reading: the Leech lattice would sit near the lowest 8 percent of
  the limiting law, i.e. it is less "arithmetically frustrated" than a typical random lattice but not extremal
  (sigma_L/n can be arbitrarily close to 1/2 in the limit law). The same statistic for sigma~/24 = 0.558795 is not
  computed.

## 5. Suggested hypotheses (each with the transfer it rests on)

H-1 (S2 sharpened: Niemeier frustration spectrum is monotone in the Coxeter number).
Statement: for a Niemeier lattice with Coxeter number h (24h roots; h = 0 for Leech), theta = E_12 +
(24h - 65520/691) Delta, so its Epstein zeta is A[zeta(s)zeta(s-11) + c(h) L(Delta,s)] with
c(h) = (691 * 24h - 65520)/65520 (standard formula, re-derived by hand here, not checked against a source).
Signs [arithmetic only]: c(0) = -1, c(2) = -0.494, c(3) = -0.241 (negative for h <= 3); c(4) = +0.01245 (h = 4 is the
root system A_3^8, 96 roots; Coxeter numbers per lattice to be tabulated from SPLAG, not verified here); c > 0 for h >= 4;
c(30) = 6.59 for E_8^3 / D_16 E_8 type (h = 30), c(46) = 10.6 for D_24.
Zero iff L(Delta,s)/(zeta(s)zeta(s-11)) = -1/c(h).
Conjecture: within each sign class sigma*(h) is the root of one real equation "extremal modulus of the ratio on the
Bohr torus = 1/|c(h)|" and is strictly increasing in |c(h)|. Prediction that can fail: the least frustrated Niemeier
lattice is NOT the Leech lattice but the one with 24h closest to 65520/691 = 94.82, i.e. 96 roots (h = 4), whose
theta series is almost Eisenstein (|c| = 0.0125 against 1 for Leech); the most frustrated is D_24 (h = 46).
All 24 values would be certifiable with the A3 code by changing one constant (and the target sign for c > 0).
Transfer: Bombieri-Mueller / Righetti two-Euler-product reduction (1.1, 1.5), with sign change of the target (-1/c
instead of +1), which changes the extremal torus point (Kershner-type analysis of which phases are reachable).
Metric: number of Niemeier lattices with certified sigma* to 1e-20, and the sign of sigma*(h=4) - sigma*(Leech).
Kill: sigma*(96 roots) >= sigma*(Leech), or the extremal point is not of product form for c > 0 (target phase not
reachable at the modulus extremum), so that sigma* is not given by the modulus equation.
Prior art: none found for rank 24 (G-1, G-4).

H-2 (density theorem for the Leech zeta: no gaps).
Statement: the real parts of the zeros of the Leech Epstein zeta are dense in [12, sigma*], and
N(sigma_1, sigma_2; T) = c T + o(T) with c > 0 for every 12 < sigma_1 < sigma_2 < sigma*.
Transfer: Righetti Thm 1.4 (no isolated lines for two orthogonal Euler products) + Thm 1.6 mechanism (Bombieri-Ghosh
Thm 7 + Kershner: density on the whole interval iff the image of the torus under log ratio is an annulus-free convex
sum) + Lee (3.10). The new point is the shifted pair (abscissae 12 and 6.5): the ratio
L(Delta,s)/(zeta(s)zeta(s-11)) is an Euler product whose local factors are dominated by the zeta(s-11) factor, so
convexity of the local curves p -> log F_p(sigma + i theta) must be checked prime by prime (Righetti section 2).
Metric: certified [B] check that the set of sigma in (12, sigma*) where the target 1 lies in the torus image has no
gap (interval arithmetic on a finite prime set + tail bound). Kill: a certified zero-free strip inside (12, sigma*).
Prior art: method known; the object and the two-abscissa case not found (G-2, G-5). Risk: judged incremental.

H-3 (S5 made quantitative: arithmetic lattices against the Stroembergsson-Soedergren law).
Statement: for extremal even unimodular lattices of rank n = 24, 48, 72 the normalised frustration
(sigma* - n/2)/n is below the median of the limit law of 1305.1333 Thm 3 and decreases with n; more precisely
sigma*(L)/n - 1/2 -> 0 along extremal lattices while for random lattices it has a non-degenerate limit.
Transfer: Thm 1 and Thm 3 of 1305.1333 as the null model; dominant-term bound sigma~ (section 4) as a cheap proxy
computable from the theta series alone (extremal theta series are determined by rank), then the torus reduction for
the true value when the cusp space is spanned by eigenforms with known coefficients (rank 48: weight 24, two
eigenforms conjugate over Q(sqrt 144169), so three Euler products: Righetti N >= 3 case).
Metric: sigma~(n)/n - 1/2 for n = 24, 48, 72 [X then B]; percentile in the limit law. Kill: the proxy increases
with n. Prior art: none found (G-3). First data point from this sweep: 0.0588 (proxy), 0.0386 (true), n = 24.

H-4 (S3 bridge, concrete form: frustration bounds the gap between the two Epstein regimes).
Statement: for a lattice L of rank d and covolume 1, with dominant-term abscissa sigma~(L) (root of
N_1 m^{-s} = rest), phi(L) <= sigma~(L) - d/2, and sigma~ is an explicit decreasing function of the normalised
minimum m(L) and increasing in the kissing data only; hence among lattices of fixed rank, maximising the packing
radius (large m, the s -> infinity limit of Epstein energy minimisation) pushes the zero-free half-plane left. The
bridge candidate: "universally optimal => small sigma~" as an inequality between two functionals of theta_L, testable
on the scale family used for Phi.
Transfer: Remark 2 of 1305.1333 (sigma~_L is smooth off the locus of non-unique shortest vector and blows up on it)
together with Sarnak-Stroembergsson's energy functional; both are Mellin-side functionals of the same theta series.
Metric: rank correlation between Epstein energy at fixed s and sigma~ over a sample of rank-2/3/8 lattices [X].
Kill: no monotone relation in rank 2 (hexagonal vs square vs rectangular family). Prior art: none found (G-6);
caution: Remark 2 shows sigma~ -> infinity near lattices with several shortest vector pairs when multiplicity is
ignored, so the functional must keep multiplicities, as in section 4.

H-5 (S1 genus version through Siegel-Weil, stated so that it can fail).
Statement: for a genus G of positive definite even lattices of rank d >= 5 (level N), the genus-average Epstein zeta
is the Mellin transform of the Siegel Eisenstein series (Siegel-Weil), has an Euler product up to finitely many bad
factors and therefore has no zeros to the right of its abscissa; consequently phi(L) > 0 for L in G iff theta_L is not
the genus Eisenstein series up to a p-finite factor, and one-class genera are exactly the ranks/levels where phi <= 0
can hold. This generalises T1 (level 1: ranks 8, 16).
Transfer: Booker-Thorne Thm 1.1 at level N (eigenform for all p not dividing N) + Righetti's p-finite coefficient ring
(which is exactly what is needed to absorb bad Euler factors) + Davenport-Heilbronn's class-number criterion in rank 2
as the model statement.
Metric: number of genera in a table (e.g. Nebe-Sloane one-class genera, small level) where the predicted dichotomy is
confirmed by certified zeros / certified zero-free half-plane. Kill: a lattice in a multi-class genus whose zeta has
certified no zero right of the abscissa, or a one-class genus lattice with a certified zero there.
Prior art: binary case is Davenport-Heilbronn / Voronin / Lee; higher rank not found. Caveat: Eisenstein spaces of
level N have dimension > 1, so "theta_L is Eisenstein" does not imply an Euler product; the correct criterion is
"theta_L is a Hecke eigenform away from N", and one-class genus is sufficient, not obviously necessary.

H-6 (rate of approach to the extremal line; small, safe).
Statement: zeros of the Leech zeta approach Re s = sigma* at a rate governed by simultaneous Diophantine
approximation of the extremal torus point by (t log p / 2 pi)_p; there is no zero ON the line, and
sigma* - Re rho >> (log |Im rho|)^{-A} fails / holds with an explicit exponent.
Transfer: Bombieri-Mueller's bounds on the asymptotic rate of approach for E(s, Q_1) (known to me only through
1305.1333 and Lee; paper NOT READ - must be read before any claim).
Metric: certified zeros with sigma* - Re rho < 1e-3 found by lattice reduction on the extremal phases (LLL).
Kill: none of the first 50 LLL candidates yields a certified zero closer than the best F8 start (0.7256 -> ?).

Ranking for a 45-minute budget each: H-1 (reuses A3 code, 23 new certified numbers, monotonicity is a clean kept/killed
metric), H-3 (cheap proxy first, new comparison with a published null law), H-5 (highest ceiling, highest risk),
H-4 (cheap, likely to be killed or to need reformulation), H-2 (solid but incremental), H-6 (needs an unread paper).

## 6. Actions for the paper regardless of F9 outcome
- State explicitly phi(L) = sigma_L - d/2 in the notation of Stroembergsson-Soedergren and cite Bombieri-Mueller
  (2008), Bombieri-Ghosh (2011), Righetti (2016, both papers), Lee (2014), Conrey-Ghosh (1994).
- Say that the old bound phi < 1.412 is the dominant-term bound, and that A3 replaces it by the torus value.
- A3 certificate: replace "I did not search the literature" by the result of this sweep (method = Bombieri-Mueller /
  Righetti; value for Leech not found elsewhere; Bombieri-Mueller and Righetti's thesis still unread).
- Before submission: obtain and read Bombieri-Mueller (Forum Math. 20) and Bombieri-Ghosh; they are the two sources
  most likely to contain a general formula that subsumes A3.
