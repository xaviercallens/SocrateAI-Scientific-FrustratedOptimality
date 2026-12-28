#!/usr/bin/env python3
"""Shared rigorous interval helpers for the round-6 experiments (H77, H78, H80).

Everything that is used as evidence is integer arithmetic: a real interval is a pair of Python
integers (lo, hi) meaning [lo / 2^P, hi / 2^P], and every operation rounds outward. Floating point
appears in exactly two places, neither of which is evidence: (1) the starting guess of `_log_pt`,
which is then corrected and enclosed with the integer exponential, and (2) the conversion of final
enclosures to decimals for display.

Analytic inputs (classical, not proved here):
  (E1) exp(t) = sum_{j<=J} t^j/j! + R, |R| <= 2 |t|^(J+1)/(J+1)! for |t| <= 1/2.
  (E2) |log(1+d) - d + d^2/2| <= |d|^3 for |d| <= 1/2.
  (E3) Machin: pi = 16 atan(1/5) - 4 atan(1/239); alternating series bracket.
  (E4) Euler-Maclaurin for zeta (Edwards, Riemann's zeta function, 6.4): for N >= 1, M >= 1, Re s > 1 - 2M, s != 1,
         zeta(s) = sum_{n<N} n^-s + N^-s/2 + N^(1-s)/(s-1) + sum_{k=1}^M c_k P_{2k-1}(s) N^(-s-2k+1) + R(s),
       c_k = B_{2k}/(2k)!, P_j(s) = s(s+1)...(s+j-1),
       R(s) = -(P_{2M}(s)/(2M)!) int_N^oo Bt_{2M}(x) x^(-s-2M) dx, |Bt_{2M}(x)| <= |B_{2M}| (Lehmer), hence with a = Re s + 2M
         |R(s)|  <= |c_M| |P_{2M}(s)| N^(1-a)/(a-1),
         |R'(s)| <= |c_M| N^(1-a) ( |P_{2M}'(s)|/(a-1) + |P_{2M}(s)| (log N/(a-1) + 1/(a-1)^2) ).
  (E5) for f > 0 decreasing on [N, oo): int_{N+1}^oo f <= sum_{n>N} f(n) <= int_N^oo f.
  (E6) E_1(a) = int_a^oo e^-t/t dt = (e^-a/a) sum_{j<n} (-1)^j j!/a^j + (-1)^n n! int_a^oo e^-t t^(-n-1) dt,
       0 < int_a^oo e^-t t^(-n-1) dt < e^-a/a^(n+1) (integration by parts), so consecutive partial sums bracket E_1.
"""
from __future__ import annotations

import math
from fractions import Fraction

from round5_lib import bernoulli

P = 128
ONE = 1 << P
G = 64                      # guard bits of the exponential
W = P + G


def _fl(q: Fraction) -> int:
    return (q.numerator << P) // q.denominator


def _ce(q: Fraction) -> int:
    return -((-q.numerator << P) // q.denominator)


class RI:
    """Closed real interval [lo/2^P, hi/2^P], lo <= hi integers."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo: int, hi: int):
        assert lo <= hi
        self.lo = lo
        self.hi = hi

    @staticmethod
    def of(x) -> "RI":
        if isinstance(x, RI):
            return x
        if isinstance(x, int):
            return RI(x << P, x << P)
        if isinstance(x, Fraction):
            return RI(_fl(x), _ce(x))
        raise TypeError(type(x))

    @staticmethod
    def span(a: Fraction, b: Fraction) -> "RI":
        return RI(_fl(Fraction(a)), _ce(Fraction(b)))

    def __neg__(self):
        return RI(-self.hi, -self.lo)

    def __add__(self, o):
        o = RI.of(o)
        return RI(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __sub__(self, o):
        o = RI.of(o)
        return RI(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return RI.of(o) - self

    def __mul__(self, o):
        if isinstance(o, int):
            return RI(self.lo * o, self.hi * o) if o >= 0 else RI(self.hi * o, self.lo * o)
        o = RI.of(o)
        a = self.lo * o.lo
        b = self.lo * o.hi
        c = self.hi * o.lo
        d = self.hi * o.hi
        return RI(min(a, b, c, d) >> P, -((-max(a, b, c, d)) >> P))

    __rmul__ = __mul__

    def inv(self):
        assert self.lo > 0 or self.hi < 0, "division by an interval containing 0"
        if self.lo > 0:
            return RI((ONE * ONE) // self.hi, -((-ONE * ONE) // self.lo))
        return -((-self).inv())

    def __truediv__(self, o):
        if isinstance(o, int) and o > 0:
            return RI(self.lo // o, -((-self.hi) // o))
        return self * RI.of(o).inv()

    def __rtruediv__(self, o):
        return RI.of(o) * self.inv()

    def mag(self) -> "RI":
        """Point interval at max |x|."""
        m = max(abs(self.lo), abs(self.hi))
        return RI(m, m)

    def abs(self) -> "RI":
        if self.lo >= 0:
            return self
        if self.hi <= 0:
            return -self
        return RI(0, max(-self.lo, self.hi))

    def pm(self) -> "RI":
        """[-m, m] with m = max |x|."""
        m = max(abs(self.lo), abs(self.hi))
        return RI(-m, m)

    def meet(self, o: "RI") -> "RI":
        lo, hi = max(self.lo, o.lo), min(self.hi, o.hi)
        assert lo <= hi, "empty intersection: two enclosures of the same number disagree"
        return RI(lo, hi)

    def overlaps(self, o: "RI") -> bool:
        return max(self.lo, o.lo) <= min(self.hi, o.hi)

    def mid(self) -> "RI":
        m = (self.lo + self.hi) >> 1
        return RI(m, m)

    def gt(self, q) -> bool:
        return self.lo > RI.of(q).hi

    def ge(self, q) -> bool:
        return self.lo >= RI.of(q).hi

    def lt(self, q) -> bool:
        return self.hi < RI.of(q).lo

    def le(self, q) -> bool:
        return self.hi <= RI.of(q).lo

    def contains(self, q) -> bool:
        o = RI.of(q)
        return self.lo <= o.lo and o.hi <= self.hi

    def fl(self) -> list:
        """Decimal display only."""
        return [self.lo / ONE, self.hi / ONE]

    def width(self) -> float:
        return (self.hi - self.lo) / ONE


ZERO = RI(0, 0)
UNIT = RI(ONE, ONE)


def _exp_pt(x: int) -> tuple:
    """Enclosure (lo, hi), scale 2^P, of exp(x / 2^P). Integer arithmetic at scale 2^W, by (E1)."""
    X = x << G
    m = max(0, X.bit_length() - W + 8)          # |X| / 2^m < 2^(W-8): reduced argument |t| < 2^-8
    tl = X >> m
    th = tl + 1 if X & ((1 << m) - 1) else tl
    one = 1 << W
    slo = shi = one
    tlo = thi = one
    for j in range(1, 26):
        a, b, c, d = tlo * tl, tlo * th, thi * tl, thi * th
        tlo = (min(a, b, c, d) >> W) // j
        thi = -((-(-((-max(a, b, c, d)) >> W))) // j)
        slo += tlo
        shi += thi
    slo -= 1                                     # remainder 2 |t|^26 / 26! < 2^-207 < 2^-W
    shi += 1
    assert slo > 0
    for _ in range(m):
        slo = (slo * slo) >> W
        shi = -((-(shi * shi)) >> W)
    return slo >> G, -((-shi) >> G)


def exp_iv(x) -> RI:
    x = RI.of(x)
    return RI(_exp_pt(x.lo)[0], _exp_pt(x.hi)[1])


def _log_pt(x: int) -> tuple:
    """Enclosure (lo, hi), scale 2^P, of log(x / 2^P), x > 0. The float is only a starting guess:
    log x = y0 + log(x exp(-y0)), and the second term is enclosed by (E2) with the integer exponential."""
    assert x > 0
    y0 = math.log(x) - P * math.log(2.0)
    Y = int(round(y0 * (1 << 60))) << (P - 60)
    elo, ehi = _exp_pt(-Y)
    zlo = (x * elo) >> P
    zhi = -((-(x * ehi)) >> P)
    dlo, dhi = zlo - ONE, zhi - ONE
    dm = max(abs(dlo), abs(dhi))
    assert dm < (1 << (P - 30)), "bad starting guess in log"
    d2hi = -((-(dm * dm)) >> P)
    d2lo = 0 if dlo <= 0 <= dhi else (min(abs(dlo), abs(dhi)) ** 2) >> P
    d3 = -((-(d2hi * dm)) >> P) + 1
    return Y + dlo - (d2hi + 1) // 2 - d3 - 1, Y + dhi - d2lo // 2 + d3 + 1


def log_iv(x) -> RI:
    x = RI.of(x)
    assert x.lo > 0
    return RI(_log_pt(x.lo)[0], _log_pt(x.hi)[1])


_LOGN: dict = {}


def logn(n: int) -> RI:
    if n not in _LOGN:
        _LOGN[n] = ZERO if n == 1 else log_iv(RI.of(n))
    return _LOGN[n]


def _atan_inv(q: int) -> tuple:
    """Fractions (lo, hi) with lo <= atan(1/q) <= hi (alternating series, 60 terms and 61 terms)."""
    s = Fraction(0)
    part = []
    for k in range(62):
        s += Fraction((-1) ** k, (2 * k + 1) * q ** (2 * k + 1))
        part.append(s)
    return part[61], part[60]                    # odd index: below; even index: above


_PI = None


def pi_iv() -> RI:
    global _PI
    if _PI is None:
        a5, a239 = _atan_inv(5), _atan_inv(239)
        _PI = RI(_fl(16 * a5[0] - 4 * a239[1]), _ce(16 * a5[1] - 4 * a239[0]))
    return _PI


def pow_iv(x: RI, k: int) -> RI:
    r = UNIT
    for _ in range(k):
        r = r * x
    return r


_BC: list = []


def bern_c(M: int) -> list:
    """[None, c_1, ..., c_M], c_k = B_{2k}/(2k)! as Fractions."""
    global _BC
    if len(_BC) <= M:
        b = bernoulli(2 * M + 2)
        _BC = [None] + [b[2 * k] / math.factorial(2 * k) for k in range(1, M + 2)]
    return _BC


def _em_parts(J: RI, N: int, M: int, second: bool):
    """Naive interval enclosures over J of A, A', A'' and of the remainder bounds, where by (E4)
    zeta(s) = N^(1-s)/(s-1) + A(s) + R(s), A = sum_{n<N} n^-s + N^-s/2 + sum_k c_k P_{2k-1}(s) N^(-s-2k+1)."""
    c = bern_c(M)
    LN = logn(N)
    A = ZERO
    A1 = ZERO
    A2 = ZERO
    for n in range(1, N):
        ln = logn(n)
        t = exp_iv(-(J * ln))
        A = A + t
        t1 = t * ln
        A1 = A1 - t1
        if second:
            A2 = A2 + t1 * ln
    Ns = exp_iv(-(J * LN))                       # N^-s
    A = A + Ns / 2
    A1 = A1 - (Ns * LN) / 2
    if second:
        A2 = A2 + (Ns * LN * LN) / 2
    # P_j, P_j', P_j'' by the product rule, j = 1 .. 2M
    Pj, P1, P2 = UNIT, ZERO, ZERO
    Ninv = Fraction(1, N)
    scale = Fraction(1)                          # N^-(2k-1)
    L2 = LN * LN
    for j in range(1, 2 * M + 1):
        f = J + (j - 1)
        P2 = P2 * f + P1 * 2
        P1 = P1 * f + Pj
        Pj = Pj * f
        if j % 2 == 1:
            k = (j + 1) // 2
            scale = Ninv ** (2 * k - 1)
            w = Ns * RI.of(c[k] * scale)
            A = A + w * Pj
            A1 = A1 + w * (P1 - LN * Pj)
            if second:
                A2 = A2 + w * (P2 - 2 * (LN * P1) + L2 * Pj)
    am1 = J.lo + ((2 * M - 1) << P)              # a - 1 at the left end, scale 2^P
    assert am1 > 0, "Euler-Maclaurin needs Re s > 1 - 2M"
    am1 = RI(am1, am1)
    cm = RI.of(abs(c[M]) * Ninv ** (2 * M - 1))
    base = cm * Ns.mag()                         # |c_M| N^(1-a) (N^-s is decreasing in s)
    Rb = base * Pj.mag() / am1
    R1b = base * (P1.mag() / am1 + Pj.mag() * (LN / am1 + UNIT / (am1 * am1)))
    return A, A1, A2, Rb, R1b


def zeta_em(J, N: int, M: int):
    """Enclosures over the real interval J (1 not required outside J) of
    E(s) = zeta(s) - N^(1-s)/(s-1) and E'(s). Mean-value form when J is not a point."""
    J = RI.of(J)
    if J.lo == J.hi:
        A, A1, _, Rb, R1b = _em_parts(J, N, M, False)
    else:
        A, A1, A2, Rb, R1b = _em_parts(J, N, M, True)
        c = J.mid()
        Ac, A1c, _, _, _ = _em_parts(c, N, M, False)
        d = J - c
        A = A.meet(Ac + A1 * d)
        A1 = A1.meet(A1c + A2 * d)
    return A + Rb.pm(), A1 + R1b.pm()


def zeta_h(J, pairs):
    """Enclosures over J of h(s) = (s-1) zeta(s) and h'(s), intersected over the (N, M) in `pairs`."""
    J = RI.of(J)
    out = None
    for N, M in pairs:
        if J.lo + ((2 * M - 1) << P) <= 0:
            continue
        E, E1 = zeta_em(J, N, M)
        Nm = exp_iv(-((J - 1) * logn(N)))        # N^(1-s)
        sm1 = J - 1
        h = sm1 * E + Nm
        h1 = E + sm1 * E1 - logn(N) * Nm
        out = (h, h1) if out is None else (out[0].meet(h), out[1].meet(h1))
    assert out is not None
    return out


def zeta_and_deriv(J, pairs):
    """Enclosures of zeta and zeta' over J, J at positive distance from 1."""
    J = RI.of(J)
    h, h1 = zeta_h(J, pairs)
    r = (J - 1).inv()
    z = h * r
    return z, h1 * r - h * r * r


def dirichlet_zeta(J, N: int):
    """zeta, zeta' over J, J.lo > 1, by the partial sum to N and the integral tail (E5)."""
    J = RI.of(J)
    z = ZERO
    z1 = ZERO
    for n in range(1, N + 1):
        ln = logn(n)
        t = exp_iv(-(J * ln))
        z = z + t
        z1 = z1 - t * ln
    a1 = RI(J.lo - ONE, J.lo - ONE)              # a - 1 at the left end
    assert a1.lo > 0
    LN = logn(N)
    tN = exp_iv(-(a1 * LN))                      # N^(1-a)
    tail = tN / a1
    tail1 = tN * (LN / a1 + UNIT / (a1 * a1))
    return z + RI(0, tail.hi), z1 - RI(0, tail1.hi)


def dirichlet_L(J, tau: list, N: int):
    """L(Delta, .), L'(Delta, .) over J, J.lo > 7: partial sum to N and Hecke's bound |tau(n)| <= (6/5) n^6."""
    J = RI.of(J)
    L = ZERO
    L1 = ZERO
    for n in range(1, N + 1):
        ln = logn(n)
        t = exp_iv(-(J * ln)) * tau[n]
        L = L + t
        L1 = L1 - t * ln
    a7 = RI(J.lo - 7 * ONE, J.lo - 7 * ONE)
    assert a7.lo > 0
    LN = logn(N)
    tN = exp_iv(-(a7 * LN)) * RI.of(Fraction(6, 5))
    tail = tN / a7
    tail1 = tN * (LN / a7 + UNIT / (a7 * a7))
    return L + tail.pm(), L1 + tail1.pm()


def Jk(a: RI, ea: RI, k: int) -> RI:
    """int_1^oo exp(-a y) y^k dy = exp(-a) sum_{j=0}^k k!/(k-j)! a^-(j+1), k >= 0 integer; ea = exp(-a)."""
    ai = a.inv()
    s = ZERO
    term = ai
    for j in range(k + 1):
        s = s + term
        term = term * ai * (k - j)
    return ea * s


def E1_iv(a: RI, ea: RI) -> RI:
    """Enclosure of E_1(a), a >= 2 pi, by (E6): consecutive partial sums with n = 6 and n = 7 (or 12, 13)."""
    n = 6 if a.lo < (12 << P) else 12
    ai = a.inv()
    part = []
    s = ZERO
    term = UNIT
    for j in range(n + 1):
        s = s + term
        part.append(s)
        term = -(term * ai * (j + 1))
    lo_hi = (part[n - 1] * ea * ai, part[n] * ea * ai)   # S_n and S_{n+1}: one below, one above
    return RI(min(lo_hi[0].lo, lo_hi[1].lo), max(lo_hi[0].hi, lo_hi[1].hi))


def mellin_Lambda(s: int, tau: list, NM: int = 12, deriv: bool = False):
    """Lambda(s) = int_1^oo Delta(iy) (y^(s-1) + y^(11-s)) dy for an integer 1 <= s <= 11, and optionally
    Lambda'(s) = int_1^oo Delta(iy) log y (y^(s-1) - y^(11-s)) dy; Delta(iy) = sum tau(n) exp(-2 pi n y).
    Terms n <= NM in closed form; the tail by |tau(n)| <= (6/5) n^6 and, for a = 2 pi n >= 13 > k + 2,
    J_k(a) <= e^-a and int e^-ay y^k log y <= J_{k+1}(a) <= e^-a, so
    |tail| <= (12/5) sum_{n>NM} n^6 e^(-2 pi n) <= (12/5) (NM+1)^6 e^(-2 pi (NM+1)) / (1 - 1/100)
    (ratio of consecutive terms (1+1/n)^6 e^(-2 pi) < 1/100)."""
    assert 1 <= s <= 11 and NM >= 12
    tp = pi_iv() * 2
    Lam = ZERO
    Lam1 = ZERO
    for n in range(1, NM + 1):
        a = tp * n
        ea = exp_iv(-a)
        Lam = Lam + (Jk(a, ea, s - 1) + Jk(a, ea, 11 - s)) * tau[n]
        if deriv:
            def Mk(k: int) -> RI:
                m = E1_iv(a, ea) / a
                for i in range(1, k + 1):
                    m = (m * i + Jk(a, ea, i - 1)) / a
                return m
            Lam1 = Lam1 + (Mk(s - 1) - Mk(11 - s)) * tau[n]
    tail = exp_iv(-(tp * (NM + 1))) * RI.of(Fraction(12, 5) * (NM + 1) ** 6 * Fraction(100, 99))
    return Lam + tail.pm(), (Lam1 + tail.pm()) if deriv else None


def euler_gamma() -> RI:
    """gamma = H_N - log N - T, T = sum_{n>=N} (log(1+1/n) - 1/(n+1)); from
    x - x^2/2 < log(1+x) < x - x^2/2 + x^3/3 and (E5): 1/N - 1/(2(N-1)) <= T <= 1/N - 1/(2N) + 1/(6(N-1)^2)."""
    N = 4000
    H = ZERO
    for n in range(1, N + 1):
        H = H + RI.of(Fraction(1, n))
    T = RI.span(Fraction(1, N) - Fraction(1, 2 * (N - 1)), Fraction(1, N) - Fraction(1, 2 * N) + Fraction(1, 6 * (N - 1) ** 2))
    return H - logn(N) - T


def certify(a: Fraction, b: Fraction, pred, width0: Fraction, max_depth: int = 14):
    """Adaptive subdivision of [a, b]: pred(RI) must return True on every leaf.
    Returns (ok, leaves, smallest leaf width, first failing interval or None)."""
    a, b = Fraction(a), Fraction(b)
    n0 = max(1, math.ceil((b - a) / width0))
    stack = [(a + (b - a) * i / n0, a + (b - a) * (i + 1) / n0, 0) for i in range(n0)]
    leaves = 0
    wmin = b - a
    while stack:
        x, y, d = stack.pop()
        if pred(RI.span(x, y)):
            leaves += 1
            wmin = min(wmin, y - x)
            continue
        if d >= max_depth:
            return False, leaves, wmin, [float(x), float(y)]
        m = (x + y) / 2
        stack.append((x, m, d + 1))
        stack.append((m, y, d + 1))
    return True, leaves, wmin, None


if __name__ == "__main__":
    # self-test of the helpers (not an experiment)
    e1 = exp_iv(RI.of(1))
    assert e1.contains(Fraction(27182818284590452353602874713527, 10 ** 31)) is False and e1.width() < 1e-30
    assert abs(e1.fl()[0] - math.e) < 1e-15
    assert log_iv(e1).contains(Fraction(1)) and log_iv(e1).width() < 1e-30
    assert abs(pi_iv().fl()[0] - math.pi) < 1e-15 and pi_iv().width() < 1e-30
    PAIRS = [(1, 4), (1, 6), (4, 10)]
    z0, d0 = zeta_and_deriv(RI.of(0), PAIRS)
    assert z0.contains(Fraction(-1, 2)), z0.fl()
    l2pi = log_iv(pi_iv() * 2)
    assert (d0 / z0).overlaps(l2pi), ((d0 / z0).fl(), l2pi.fl())
    assert zeta_and_deriv(RI.of(-1), PAIRS)[0].contains(Fraction(-1, 12))
    assert zeta_and_deriv(RI.of(-3), PAIRS)[0].contains(Fraction(1, 120))
    assert zeta_and_deriv(RI.of(-5), [(1, 6), (4, 10)])[0].contains(Fraction(-1, 252))
    z2 = zeta_and_deriv(RI.of(2), [(6, 10)])[0]
    assert z2.overlaps(pi_iv() * pi_iv() / 6) and z2.width() < 1e-12, z2.fl()
    zi, _ = zeta_and_deriv(RI.span(Fraction(-1), Fraction(-15, 16)), PAIRS)
    assert zi.contains(Fraction(-1, 12)) and zi.width() < 3e-2, zi.fl()
    g = euler_gamma()
    assert abs(g.fl()[0] - 0.5772156649015329) < 1e-6 and g.width() < 1e-6, g.fl()
    dz, dz1 = dirichlet_zeta(RI.of(9), 60)
    ez, ez1 = zeta_and_deriv(RI.of(9), [(6, 10)])
    assert dz.overlaps(ez) and dz1.overlaps(ez1)
    print("round6_lib self-test ok", z0.fl(), (d0 / z0).fl(), z2.fl(), g.fl())
