"""Exact arithmetic in Q(sqrt2) with Fractions (no sympy on this machine). Element p + q sqrt2."""
from fractions import Fraction as Fr
import math
class Q2:
    __slots__ = ('p', 'q')
    def __init__(s, p=0, q=0): s.p, s.q = Fr(p), Fr(q)
    @staticmethod
    def c(x): return x if isinstance(x, Q2) else Q2(x)
    def __add__(s, o): o = Q2.c(o); return Q2(s.p + o.p, s.q + o.q)
    __radd__ = __add__
    def __neg__(s): return Q2(-s.p, -s.q)
    def __sub__(s, o): o = Q2.c(o); return Q2(s.p - o.p, s.q - o.q)
    def __rsub__(s, o): return Q2.c(o) - s
    def __mul__(s, o): o = Q2.c(o); return Q2(s.p * o.p + 2 * s.q * o.q, s.p * o.q + s.q * o.p)
    __rmul__ = __mul__
    def inv(s):
        n = s.p * s.p - 2 * s.q * s.q
        assert n != 0
        return Q2(s.p / n, -s.q / n)
    def __truediv__(s, o): return s * Q2.c(o).inv()
    def __rtruediv__(s, o): return Q2.c(o) * s.inv()
    def __pow__(s, n):
        r = Q2(1)
        for _ in range(n): r = r * s
        return r
    def __eq__(s, o): o = Q2.c(o); return s.p == o.p and s.q == o.q
    def __hash__(s): return hash((s.p, s.q))
    def sign(s):
        """exact sign of p + q sqrt2"""
        if s.q == 0: return (s.p > 0) - (s.p < 0)
        if s.p == 0: return (s.q > 0) - (s.q < 0)
        sp_, sq_ = (s.p > 0) - (s.p < 0), (s.q > 0) - (s.q < 0)
        if sp_ == sq_: return sp_
        d = s.p * s.p - 2 * s.q * s.q          # sign(p + q r) with opposite signs: compare p^2 with 2 q^2
        return sp_ * ((d > 0) - (d < 0))
    def __lt__(s, o): return (s - o).sign() < 0
    def __le__(s, o): return (s - o).sign() <= 0
    def __gt__(s, o): return (s - o).sign() > 0
    def __ge__(s, o): return (s - o).sign() >= 0
    def __float__(s): return float(s.p) + float(s.q) * math.sqrt(2)
    def __repr__(s):
        if s.q == 0: return str(s.p)
        if s.p == 0: return f'({s.q})*sqrt2'
        return f'{s.p} + ({s.q})*sqrt2'
SQRT2 = Q2(0, 1)
