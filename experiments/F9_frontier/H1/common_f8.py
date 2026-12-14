"""A3 common: rigorous (Arb) building blocks for sup Re rho of the Leech Epstein zeta function.

Normalisation (checked against experiments/F1_leech_zeros/leech_zeta.py):
  Z(s) = sum_{n>=2} a(n) n^{-s},  a(n) = (65520/691)(sigma_11(n) - tau(n)),
  Z(s) = (65520/691) (zeta(s) zeta(s-11) - L(Delta, s)).
G(s) = L(Delta,s)/(zeta(s)zeta(s-11)) = prod_p g_p(p^{-s}),
  g_p(x) = (1-x)(1-p^11 x)/(1 - tau(p) x + p^11 x^2).
-log g_p(x) = sum_k c_{p,k} x^k, c_{p,k} = (1 + p^{11k} - alpha^k - beta^k)/k > 0 (Deligne).

All quantities returned are arb/acb enclosures. Run with: python -I, taskset -c 2,3.
"""
from flint import arb, acb, fmpz_poly, fmpz, ctx

ctx.prec = 256
import os
NTAU = int(os.environ.get("A3_NTAU", "300000"))  # L(Delta,s) summed to n <= NTAU, tail by Deligne + d(n) <= 2 sqrt(n)


def tau_list(N):
    """tau(n), 1<=n<=N, exactly, via Delta = q * (eta^3/q^{1/8})^8 and Jacobi:
    prod(1-q^n)^3 = sum_{m>=0} (-1)^m (2m+1) q^{m(m+1)/2}."""
    c = [0] * (N + 1)
    m = 0
    while m * (m + 1) // 2 <= N:
        c[m * (m + 1) // 2] = (-1) ** m * (2 * m + 1)
        m += 1
    P = fmpz_poly(c)
    P2 = P.mul_low(P, N + 1)
    P4 = P2.mul_low(P2, N + 1)
    P8 = P4.mul_low(P4, N + 1)
    co = [int(x) for x in P8.coeffs()] + [0] * (N + 2)
    return [0] + co[:N]   # tau(n) = coeff of q^{n-1} in prod(1-q^n)^24


TAU = tau_list(NTAU)
assert TAU[1] == 1 and TAU[2] == -24 and TAU[3] == 252 and TAU[4] == -1472 and TAU[5] == 4830
assert TAU[11] == 534612 and TAU[23] == 18643272


def L_delta(s, N=NTAU):
    """Enclosure of L(Delta, s) for real arb s with s > 7 (ball s allowed)."""
    s = arb(s)
    tot = arb(0)
    for n in range(1, N + 1):
        if TAU[n]:
            tot += TAU[n] * arb(n) ** (-s)
    # |tau(n)| <= d(n) n^{11/2} <= 2 n^6 ; sum_{n>N} 2 n^{6-s} <= 2 N^{7-s}/(s-7)
    sl = arb(s.lower())
    tail = 2 * arb(N) ** (7 - sl) / (sl - 7)
    return tot + arb(0, tail.upper())


def zz(s):
    s = arb(s)
    return s.zeta() * (s - 11).zeta()


def G_real(s):
    """G(sigma) = L(Delta,sigma)/(zeta(sigma)zeta(sigma-11)) = prod_p g_p(p^-sigma), sigma > 12."""
    return L_delta(s) / zz(s)


def g_p(p, tp, x):
    """g_p(x) for arb or acb x; tp = tau(p)."""
    P11 = arb(p) ** 11
    return (1 - x) * (1 - P11 * x) / (1 - tp * x + P11 * x * x)


def A_of(s):
    """A(sigma) = log g_2(-2^-sigma) = ell_2 at theta = pi (real, > 0)."""
    y = arb(2) ** (-arb(s))
    return g_p(2, -24, -y).log()


def M_of(s):
    """M(sigma) = sum_{p>=3} -log g_p(p^-sigma) = -log( G(sigma) / g_2(2^-sigma) )."""
    s = arb(s)
    y = arb(2) ** (-s)
    return -(G_real(s) / g_p(2, -24, y)).log()


def h_of(s):
    """h = A - M = log F, F(sigma) = g_2(-2^-sigma) prod_{p>=3} g_p(p^-sigma)."""
    return A_of(s) - M_of(s)


def ell(p, tp, sigma, theta):
    """ell_p(sigma, theta) = log g_p(p^-sigma e^{i theta}) (principal branch; |.| small)."""
    x = acb(arb(p) ** (-arb(sigma))) * acb(0, arb(theta)).exp()
    return g_p(p, tp, x).log()


def ckp(p, tp, K):
    """Exact c_{p,k} * k (integers) for k = 1..K: 1 + p^{11k} - (alpha^k + beta^k)."""
    t = [2, tp]
    for k in range(2, K + 1):
        t.append(tp * t[-1] - p ** 11 * t[-2])
    return [None] + [1 + p ** (11 * k) - t[k] for k in range(1, K + 1)]
