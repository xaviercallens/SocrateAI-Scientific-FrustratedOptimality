# DOMAIN.md -- reduction of the domain of Phi_3 to the parameter box (H2h, step 0)

Goal: every positive definite 3x3 Gram matrix G with det G = 1 (covolume-1 lattice L = Z^3 with Gram G) is GL3(Z)-equivalent
to a Gram matrix whose parameters p = (a, b, g12, g13, g23) (a = G11, b = G22, c = G33 solved from det G = 1,
c = N/D, D = ab - g12^2, N = 1 + a g23^2 + b g13^2 - 2 g12 g13 g23) lie in the root box used by certify.py / cert2.py
(runs/c2.json): a in [0.65625, 1.54296875], b in [a, 2.375], g12,g13 in [0, 0.7734375], g23 in [-1.1875, 1.1875],
plus the closed side conditions listed below.  F is a function of the lattice only (theta_G, theta_{G^-1} are
GL3(Z)-invariant), so the minimum of F over all G equals the minimum over the reduced domain.

## Cited statements (all Tier L: not re-proved here, not machine checked)
(M1) Minkowski reduction in dimension <= 4 [Minkowski 1905; Seeber 1831 for n = 3; van der Waerden, Die Reduktionstheorie der
     positiven quadratischen Formen, Acta Math. 96 (1956) 265-309; survey Nguyen-Stehle, "Low-dimensional lattice basis
     reduction revisited", ACM TALG 5 (2009)].  Statement used: every positive definite form in 3 variables is
     GL3(Z)-equivalent to a Minkowski-reduced form: for k = 1,2,3 and every integer vector x with gcd(x_k..x_3) = 1,
     f(x) >= g_kk (and g_{k,k+1} >= 0 in some conventions).  In dimension <= 4 the diagonal of a Minkowski-reduced Gram
     matrix is (lambda_1^2, lambda_2^2, lambda_3^2), the squared successive minima, g11 <= g22 <= g33.
(M2) Minkowski's second theorem [Minkowski, Geometrie der Zahlen 1896; Cassels, Introduction to the Geometry of Numbers,
     VIII Thm V; Gruber-Lekkerkerker]: lambda_1 lambda_2 lambda_3 vol(B^3) <= 2^3 covol(L); vol(B^3) = 4 pi/3, covol = 1
     gives lambda_1 lambda_2 lambda_3 <= 6/pi, hence abc = (lambda_1 lambda_2 lambda_3)^2 <= (6/pi)^2 = 3.6476 < 3.65.
     Also lambda_1^3 vol(B^3) <= 8: a = lambda_1^2 <= (6/pi)^(2/3) = 1.5394 < 1.54296875.
(NOT USED: the sharper "abc <= 2 det" / Hermite constant gamma_3^3 = 2; not verified here.)

## Consequences (elementary, from M1 only, Tier C given M1)
1. Orders: a <= b <= c  (M1, k = 1,2,3 diag), so a b^2 <= abc <= 3.65 and b <= sqrt(3.65/a).
2. Minkowski condition k = 2 with x = (+-1, 1, *): f(+-e1 + e2) >= b gives a >= +-2 g12 i.e. 2|g12| <= a;
   k = 3 with x = (+-1, 0, 1) and (0, +-1, 1): 2|g13| <= a, 2|g23| <= b  [vectors with last coordinate 1].
3. k = 3 with x = (s1, s2, 1): a + b + 2(s1 g13 + s2 g23 + s1 s2 g12) >= 0 for all four sign choices (used as 'minkowski3').
4. Sign normalisation: replacing e2 -> -e2 changes (g12, g23) -> (-g12, -g23), e3 -> -e3 changes (g13, g23) -> (-g13, -g23);
   both preserve the GL3(Z) class, the diagonal and the conditions of items 1-3 (they are symmetric in the signs).  Hence we may
   take g12 >= 0 and g13 >= 0 (g23 free).  [Consistent with 'lo[2] > hi[0]/2 infeasible' etc. in the code.]
5. Lower bound on a: if a < 0.65625 then theta_L(beta) >= (beta a)^(-1/2) > theta_FCC(beta) e^t (Arb check at the start of every
   run, Tier C/B; proof: sublattice Z e1 has Gram a, positive terms, 1D Poisson sum_k e^{-pi x k^2} = x^{-1/2} sum e^{-pi k^2/x} >= x^{-1/2}).
   In that region F >= t already, so it needs no box.
6. Box bounds: b <= sqrt(3.65 / 0.65625) = 2.3584 < 2.375; |g23| <= b/2 <= 1.1875; 0 <= g12, g13 <= a/2 <= 0.7715 < 0.7734375.

## H2h (symmetry) -- result
The Minkowski domain is already a fundamental domain of GL3(Z) up to boundary identifications; the only additional symmetry of
the objective is duality G <-> G^-1 (F is symmetric because the max over {G, G^-1} is built in).  Using it to shrink the domain
would need a computable criterion deciding which of G, G^-1 is "reduced-smaller" as a function of p; no such criterion with
a proof was found.  Not used.  No volume reduction beyond items 1-6 (the infeasibility tests in the code already remove the boxes
violating 1-3: 10-15% of boxes at depth 17).
