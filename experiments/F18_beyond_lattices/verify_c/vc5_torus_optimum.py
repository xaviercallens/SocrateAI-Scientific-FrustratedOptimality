"""F18c verifier's own remark (float, heuristic, Tier C; NOT part of the round, checked by nobody).
How far is the argument criterion from the truth?  On the Bohr torus the phases of z_p = p^-s (p inert) and of w = 5^-s are
independent.  A zero of the torus function needs  sum_p Log((1-z_p)/(1+z_p)) + Log((1-w)/(1+3w)) = i*pi (mod 2 pi i),
i.e. imaginary part pi AND real part 0.  A'(sigma) = max of the imaginary part alone.  Here: I0(sigma) = max of the
imaginary part subject to real part = 0 (Lagrange multiplier lam: each factor maximises Im + lam*Re on its own circle;
lam is chosen so that the total real part vanishes).  The root sigma* of I0(sigma) = pi is where torus zeros disappear.
Inert p <= 5000: numerical maximisation on the circle; p > 5000: first-order term 2 p^-sigma (cubic term < 1e-9),
with sum_{p > 5000} p^-sigma from the Moebius formula (mpmath) minus the partial sum.
Usage: python3 -I vc5_torus_optimum.py
"""
import math, cmath, sys
from mpmath import mp, mpf, zeta, log as mlog
mp.dps = 25
N = 5000
sv = bytearray([1]) * (N + 1); sv[0] = sv[1] = 0
for i in range(2, int(N ** 0.5) + 1):
    if sv[i]: sv[i * i::i] = bytearray(len(sv[i * i::i]))
INERT = [p for p in range(2, N + 1) if sv[p] and p % 5 in (2, 3)]
def mobius(n):
    m = 1; d = 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0: return 0
            m = -m
        d += 1
    return -m if n > 1 else m
def L(s): return mpf(5) ** (-s) * (zeta(s, mpf(1) / 5) - zeta(s, mpf(2) / 5) - zeta(s, mpf(3) / 5) + zeta(s, mpf(4) / 5))
def Pin(a, K=90):
    a = mpf(a); P = mpf(0); Pc = mpf(0)
    for k in range(1, K + 1):
        m = mobius(k)
        if not m: continue
        P += m * mlog(zeta(k * a)) / k
        Pc += m * (mlog(L(k * a)) if k % 2 else mlog(zeta(k * a) * (1 - mpf(5) ** (-k * a)))) / k
    return float((P - mpf(5) ** (-a) - Pc) / 2)
def best(fun, lam):
    """max over theta of Im f + lam Re f, f = fun(theta) complex; returns f at the maximiser (grid + golden refinement)."""
    g = lambda th: (lambda v: v.imag + lam * v.real)(fun(th))
    n = 64; k0 = max(range(n), key=lambda k: g(2 * math.pi * k / n))
    a, b = 2 * math.pi * (k0 - 1) / n, 2 * math.pi * (k0 + 1) / n; q = (math.sqrt(5) - 1) / 2
    c, d = b - q * (b - a), a + q * (b - a)
    for _ in range(70):
        if g(c) > g(d): b = d
        else: a = c
        c, d = b - q * (b - a), a + q * (b - a)
    return fun((a + b) / 2)
def total(sig, lam, tailP):
    tot = 0j
    for p in INERT:
        r = p ** -sig
        tot += best(lambda th: cmath.log((1 - r * cmath.exp(1j * th)) / (1 + r * cmath.exp(1j * th))), lam)
    r = 5 ** -sig
    tot += best(lambda th: cmath.log((1 - r * cmath.exp(1j * th)) / (1 + 3 * r * cmath.exp(1j * th))), lam)
    n = math.sqrt(1 + lam * lam)        # first-order tail: f = 2 rho e^{i phi}, best direction (lam + i)/n
    tot += 2 * tailP * complex(lam, 1) / n
    return tot
def I0(sig):
    tailP = Pin(sig) - sum(p ** -sig for p in INERT)
    a0 = total(sig, 0.0, tailP)
    lo, hi = -1.0, 0.0                   # real part at lam = 0 is > 0 (5-part has modulus > 1 at its tangent point)
    assert total(sig, lo, tailP).real < 0 < a0.real
    for _ in range(36):
        mid = (lo + hi) / 2
        if total(sig, mid, tailP).real > 0: hi = mid
        else: lo = mid
    v = total(sig, (lo + hi) / 2, tailP)
    return a0, (lo + hi) / 2, v
rows = {}
for sig in (1.125, 1.130, 1.131, 1.132, 1.133):
    a0, lam, v = I0(sig); rows[sig] = v.imag
    r = 5 ** -sig
    print("sigma = %.3f  max Im (lam=0) = %.9f [A' check]  Re there = %.6f [= log sqrt((1-r^2)/(1-9r^2)) = %.6f]  lam* = %.6f  I0 = %.9f  Re = %.1e  A'-I0 = %.6f  I0-pi = %+.6f" % (
        sig, a0.imag, a0.real, 0.5 * math.log((1 - r * r) / (1 - 9 * r * r)), lam, v.imag, v.real, a0.imag - v.imag, v.imag - math.pi), flush=True)
ks = sorted(rows); 
for a, b in zip(ks, ks[1:]):
    if (rows[a] - math.pi) * (rows[b] - math.pi) < 0:
        print("root of I0(sigma) = pi by linear interpolation: sigma* ~ %.5f" % (a + (b - a) * (rows[a] - math.pi) / (rows[a] - rows[b])))
