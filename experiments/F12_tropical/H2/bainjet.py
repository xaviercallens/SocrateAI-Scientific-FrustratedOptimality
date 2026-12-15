"""Arb jets of the Bain-path theta function (F12-H2).  Own file of H2; the tail bound is the one of F9-H2 arbtheta.py.

Bain path at covolume one, coordinate x = log(c/a) - log 2^(1/4):
    A(x) = sqrt2 exp(-2x/3), C(x) = 2 exp(4x/3)   (A^2 C = 4),  BCT(A,C) = {(sqrtA i, sqrtA j, sqrtC k)}, (i,j,k) in Z^3 u (Z+1/2)^3.
    x = 0 mcc, x = +X0 FCC, x = -X0 BCC, X0 = log(2)/4.   Duality (F9-H2 Lemma 1): BCT(x)* is isometric to BCT(-x).
    Theta_a(x) := theta_BCT(x)(a) - 1 = t3(aA)^2 t3(aC) + t2(aA)^2 t2(aC) - 1.
    V_{a,u}(x) = Theta_a(x) + u Theta_a(-x).
jet(a, x, n) returns the Taylor coefficients c_0..c_n of y -> Theta_a(x + y) (c_k = Theta^(k)(x)/k!), as arb balls
enclosing the exact values when a, x are balls (interval arithmetic + enclosed series tails).
"""
from flint import arb, ctx
ctx.prec = 300
PI = arb.pi()
X0 = arb(2).log() / 4

def tail_bound(x, p, m0):
    """2*sum_{m >= m0, step 1} m^p exp(-pi x m^2) <= 2 m0^p exp(-pi x m0^2)/(1-r), r = (1+1/m0)^p exp(-pi x (2 m0+1)) < 1/2."""
    xl = arb(x.lower())
    m0 = arb(m0)
    r = (1 + 1/m0) ** p * (-PI * xl * (2*m0 + 1)).exp()
    assert r < arb("0.5"), "tail ratio not < 1/2"
    return 2 * m0 ** p * (-PI * xl * m0 * m0).exp() / (1 - r)

def mu(x, p, h, skip0=False):
    """Enclosure of sum_{n in Z + h/2} n^p exp(-pi x n^2), p even >= 0; skip0 drops n = 0 (h = 0, p = 0)."""
    x = arb(x)
    N = 4
    while True:
        try:
            tb = tail_bound(x, p, N + 1 + (0.5 if h else 0))
            if tb < arb(2) ** (-ctx.prec - 20) or N > 4000: break
        except AssertionError:
            pass
        N += 2
    s = arb(0)
    if h == 0:
        if p == 0 and not skip0: s += 1
        for n in range(1, N + 1):
            s += 2 * arb(n) ** p * (-PI * x * n * n).exp()
        tb = tail_bound(x, p, N + 1)
    else:
        for n in range(0, N + 1):
            v = arb(2*n + 1) / 2
            s += 2 * v ** p * (-PI * x * v * v).exp()
        tb = tail_bound(x, p, arb(2*N + 3) / 2)
    return s + arb(0, tb.upper())

# ---- truncated polynomial arithmetic (lists of arb, index = degree) ----
def pmul(f, g, n):
    r = [arb(0)] * (n + 1)
    for i, fi in enumerate(f):
        for j, gj in enumerate(g):
            if i + j <= n: r[i + j] = r[i + j] + fi * gj
    return r
def padd(f, g): return [x + y for x, y in zip(f, g)]

def expm1_poly(c, n):
    """Taylor coefficients (degree 0..n) of y -> exp(c y) - 1."""
    r = [arb(0)]; t = arb(1)
    for k in range(1, n + 1):
        t = t * c / k; r.append(t)
    return r

def theta1d_jet(s0, delta, h, n, m1=False):
    """Coefficients of y -> t_h(s0 + delta(y)), delta a polynomial with zero constant term, exact up to degree n:
    t_h(s0 + d) = sum_k (-pi)^k mu_{2k}^{(h)}(s0) d^k / k!.  m1: constant term without the '1' (h = 0)."""
    res = [arb(0)] * (n + 1)
    res[0] = mu(s0, 0, h, skip0=m1)
    dk = [arb(1)] + [arb(0)] * n
    fact = arb(1)
    for k in range(1, n + 1):
        dk = pmul(dk, delta, n); fact = fact * k
        ck = (-PI) ** k * mu(s0, 2 * k, h) / fact
        res = [r + ck * d for r, d in zip(res, dk)]
    return res

def jet(a, x, n=4):
    a = arb(a); x = arb(x)
    sA = a * arb(2).sqrt() * (-2 * x / 3).exp()
    sC = a * 2 * (4 * x / 3).exp()
    dA = [sA * c for c in expm1_poly(arb(-2) / 3, n)]
    dC = [sC * c for c in expm1_poly(arb(4) / 3, n)]
    eA = theta1d_jet(sA, dA, 0, n, m1=True)      # t3(aA) - 1
    eC = theta1d_jet(sC, dC, 0, n, m1=True)      # t3(aC) - 1
    tA = theta1d_jet(sA, dA, 1, n)
    tC = theta1d_jet(sC, dC, 1, n)
    # (1+eA)^2 (1+eC) - 1 = (2 eA + eA^2)(1 + eC) + eC
    two_eA = [2 * c for c in eA]
    q = padd(two_eA, pmul(eA, eA, n))
    one_eC = [1 + eC[0]] + eC[1:]
    ip = padd(pmul(q, one_eC, n), eC)
    return padd(ip, pmul(pmul(tA, tA, n), tC, n))

def derivs(a, x, n=4):
    """[Theta, Theta', ..., Theta^(n)] at x."""
    c = jet(a, x, n); f = arb(1); out = []
    for k in range(n + 1):
        if k > 0: f = f * k
        out.append(c[k] * f)
    return out

def Vderivs(a, u, x, n=4):
    """derivatives 0..n in x of V_{a,u}(x) = Theta_a(x) + u Theta_a(-x)."""
    p = derivs(a, x, n); m = derivs(a, -arb(x), n)
    return [p[k] + arb(u) * (-1) ** k * m[k] for k in range(n + 1)]

def ca(x):
    return (arb(2).root(4) * arb(x).exp())
