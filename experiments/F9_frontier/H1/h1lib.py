"""H1 library (Arb, 256 bit). Reuses a COPY of F8 A3 common.py (common_f8.py, unchanged).
Notation: G(s) = L(Delta,s)/(zeta(s)zeta(s-11)) = prod_p g_p(p^-s); l_p = log g_p; m_p(sigma) = -log g_p(p^-sigma) > 0.
S(sigma) = sum_p m_p(sigma) = -log G(sigma)            (all primes, via the L-quotient, enclosed tail)
F(sigma) = sum_p l_p(-p^-sigma) = log[ zeta(s)zeta(s-11) L(Delta x lambda, s) / (zeta(2s)zeta(2s-22)) ]   (torus point z_p = -1)
"""
import sys, os, math, cmath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, acb, ctx
import common_f8 as C
from niemeier import TABLE, HVALS, c_of
ctx.prec = 256
NT = C.NTAU
TAU = C.TAU

def _omega_sieve(N):
    om = [0] * (N + 1); rem = list(range(N + 1))
    for p in range(2, N + 1):
        if rem[p] == p and om[p] == 0:      # p prime (untouched)
            for m in range(p, N + 1, p):
                while rem[m] % p == 0:
                    rem[m] //= p; om[m] += 1
    return om
OMEGA = _omega_sieve(NT)
assert OMEGA[12] == 3 and OMEGA[30] == 3 and OMEGA[64] == 6 and OMEGA[97] == 1
PRIMES = [n for n in range(2, 20000) if OMEGA[n] == 1]

def Lsum(s, N=NT, liouville=False):
    """sum_{n<=N} tau(n) (lambda(n)) n^-s + tail; |tau(n)| <= 2 n^6 [L Deligne + d(n) <= 2 sqrt n]; tail <= 2 N^(7-s)/(s-7)."""
    s = arb(s); tot = arb(0)
    for n in range(1, N + 1):
        t = TAU[n]
        if t:
            if liouville and (OMEGA[n] & 1): t = -t
            tot += t * arb(n) ** (-s)
    sl = arb(s.lower())
    tail = 2 * arb(N) ** (7 - sl) / (sl - 7)
    return tot + arb(0, tail.upper())

def S_of(s, N=NT):
    s = arb(s)
    return -(Lsum(s, N) / (s.zeta() * (s - 11).zeta())).log()

def F_of(s, N=NT):
    s = arb(s)
    return (s.zeta() * (s - 11).zeta() * Lsum(s, N, True) / ((2 * s).zeta() * (2 * s - 22).zeta())).log()

def m_p(p, s):
    return -C.g_p(p, TAU[p], arb(p) ** (-arb(s))).log()

def lminus_p(p, s):
    return C.g_p(p, TAU[p], -(arb(p) ** (-arb(s)))).log()

def w_target(h):
    """(log(1/|c|) as arb, imag part: 0 if c<0 else pi)."""
    c = c_of(h)
    re = -(arb(abs(c.numerator)) / arb(c.denominator)).log()
    return re, (arb(0) if c < 0 else arb.pi())

# ---------- floats (Tier X helpers only) ----------
def S_float(sf, N=4000):
    import math
    return float(S_of(arb(sf), N).mid())
def F_float(sf, N=4000):
    return float(F_of(arb(sf), N).mid())
def lf(p, sf, th):
    x = p ** (-sf) * cmath.exp(1j * th); P = float(p) ** 11
    return cmath.log((1 - x) * (1 - P * x) / (1 - TAU[p] * x + P * x * x))
def bisect(f, lo, hi, it=60):
    flo = f(lo)
    for _ in range(it):
        m = 0.5 * (lo + hi); fm = f(m)
        if (fm > 0) == (flo > 0): lo, flo = m, fm
        else: hi = m
    return 0.5 * (lo + hi)
