"""it05: density window. (1) Brackets of v_- < 1 < v_+ with m_mcc(v_-) = m_FCC(v_-), m_mcc(v_+) = m_BCC(v_+) (bisection,
certified signs at the ends).  (2) For EVERY v0 in [v_- + eps, v_+ - eps]: E_mcc(v0) < envelope(v0) of the FCC and BCC curves,
by the supporting-line Lemma 3 with monotone bounds on cells [x0, x1]:
   lower bound of m_L on [x0 - delta, x1 + delta]:  c_L = P_L(x1 + delta) + (theta_{L*}(a (x0 - delta)^(-2/3)) - 1)/(x1 + delta)
   upper bound of m_mcc on [x0, x1]:                u   = P_mcc(x0) + (theta_mcc*(a x1^(-2/3)) - 1)/x0
   checks: min_L c_L > u   and   delta^2/((x1 + delta) x1^2) >= min_L c_L."""
import sys, os, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction
from h3lib import *
import arbtheta as T
a = arb(16)
fa = lambda q: arb(q.numerator) / arb(q.denominator)
def sgn(x): return 1 if x > 0 else (-1 if x < 0 else 0)
def bis(f, lo, hi, tol=Fraction(1, 10 ** 25)):
    slo, shi = sgn(f(fa(lo))), sgn(f(fa(hi))); assert slo * shi == -1
    while hi - lo > tol:
        mid = (lo + hi) / 2; s = sgn(f(fa(mid)))
        if s == slo: lo = mid
        elif s == shi: hi = mid
        else: break
    assert sgn(f(fa(lo))) == slo and sgn(f(fa(hi))) == shi
    return lo, hi
fp = lambda v: m("mcc", 16, v) - m("BCC", 16, v)      # < 0 near 1, > 0 beyond v_+
fm = lambda v: m("mcc", 16, v) - m("FCC", 16, v)      # < 0 near 1, > 0 below v_-
vp = bis(fp, Fraction(1), Fraction(11, 10)); vm = bis(fm, Fraction(9, 10), Fraction(1))
print("v_+ in [", fa(vp[0]).str(28), ",", fa(vp[1]).str(28), "]")
print("v_- in [", fa(vm[0]).str(28), ",", fa(vm[1]).str(28), "]   v_- * v_+ =", (fa(vm[0]) * fa(vp[0])).str(28))
print("density window among the three lattices: rho in (1/v_+, 1/v_-) = (", (1 / fa(vp[1])).str(20), ",", (1 / fa(vm[0])).str(20), ")")
delta = arb(10) ** (-12)
def lower_L(name, x0, x1):
    As, Cs = dual(LAT[name]); A, C = LAT[name]
    return T.theta_m1(a * (x1 + delta).root(3) ** 2, A, C) + T.theta_m1(a / (x0 - delta).root(3) ** 2, As, Cs) / (x1 + delta)
def upper_mcc(x0, x1):
    A, C = LAT["mcc"]; As, Cs = dual(LAT["mcc"])
    return T.theta_m1(a * x0.root(3) ** 2, A, C) + T.theta_m1(a / x1.root(3) ** 2, As, Cs) / x0
worst = [None]
def cell(x0, x1, st, depth=0):
    X0, X1 = arb(x0), arb(x1)
    c = min(lower_L("FCC", X0, X1).lower(), lower_L("BCC", X0, X1).lower()); c = arb(c)
    u = upper_mcc(X0, X1)
    if c > u and delta ** 2 / ((X1 + delta) * X1 ** 2) > c:
        st[0] += 1
        r = float(((c - u) / c).lower())
        if worst[0] is None or r < worst[0]: worst[0] = r
        return True
    if depth > 14: st[1].append((x0, x1)); return False
    mid = (x0 + x1) / 2
    return cell(x0, mid, st, depth + 1) & cell(mid, x1, st, depth + 1)
def geom(lo, hi, r):
    xs = [lo]
    while xs[-1] * r < hi: xs.append(xs[-1] * r)
    return xs + [hi]
eps = 1e-9
lo, hi = float(vm[1]) + eps, float(vp[0]) - eps
assert arb(lo) > fa(vm[1]) and arb(hi) < fa(vp[0])
pts = sorted([lo + t for t in geom(1e-10, 1 - lo, 1.1)] + [hi - t for t in geom(1e-10, hi - 1, 1.1)] + [lo, hi])
pts = [p for i, p in enumerate(pts) if i == 0 or p > pts[i - 1]]
assert pts[0] == lo and pts[-1] == hi
t0 = time.time(); st = [0, []]
ok = all([cell(x0, x1, st) for x0, x1 in zip(pts, pts[1:])])
print("E_mcc(v0) < envelope_{FCC,BCC}(v0) for every v0 in [%.17g, %.17g]: %s  cells %d  failures %d  time %.1fs" % (lo, hi, ok, st[0], len(st[1]), time.time() - t0))
print("smallest certified (c - m_mcc)/c over cells: %.3e" % worst[0])
json.dump({"v_plus": [str(vp[0]), str(vp[1])], "v_minus": [str(vm[0]), str(vm[1])], "window_v": [repr(lo), repr(hi)], "certified": ok,
           "cells": st[0], "delta": "1e-12", "eps": eps}, open("it05_window.json", "w"), indent=1)
