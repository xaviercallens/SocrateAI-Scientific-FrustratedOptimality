"""F18c verifier: the Moebius circle of c.1, exact and sampled.
(a) exact rational identities (fractions): for rational r in (0, 1/3) and rational points w = r*(1-u^2 + 2iu)/(1+u^2)
    of the circle |w| = r, |M(w) - c|^2 = R^2 exactly, with M(w) = (1-w)/(1+3w), c = (1+3r^2)/(1-9r^2), R = 4r/(1-9r^2);
    c - R = (1-r)/(1+3r) > 0;  (R/c) = 4r/(1+3r^2);  c^2 - R^2 = (1-r^2)/(1-9r^2)  (squared modulus at the tangent points).
(b) mpmath, 30 digits: max over 200001 phases of |arg M(r e^{i theta})| against asin(4r/(1+3r^2)) for several r, incl. r = 5^-sigma,
    and sharpness: the tangent point M = sqrt(c^2 - R^2) e^{i bound} pulled back by w = (1 - M)/(1 + 3M) has |w| = r.
(c) 4r/(1+3r^2) < 1 iff r < 1/3 (or r > 1): values near 1/3.  d/dr > 0 on (0, 1/sqrt3).
Usage: python3 -I vc2_mobius_circle.py
"""
from fractions import Fraction as Fr
import random, sys
random.seed(18)
bad = 0
for _ in range(2000):
    r = Fr(random.randint(1, 3332), 10000); u = Fr(random.randint(-500, 500), 97)
    wr = r * (1 - u * u) / (1 + u * u); wi = r * 2 * u / (1 + u * u)
    assert wr * wr + wi * wi == r * r
    # M = (1 - w)/(1 + 3w) = (1 - w)(1 + 3 conj w)/|1 + 3w|^2
    den = (1 + 3 * wr) ** 2 + 9 * wi * wi
    mr = ((1 - wr) * (1 + 3 * wr) - 3 * wi * wi) / den; mi = (-(1 - wr) * 3 * wi - wi * (1 + 3 * wr)) / den
    c = (1 + 3 * r * r) / (1 - 9 * r * r); R = 4 * r / (1 - 9 * r * r)
    ok = ((mr - c) ** 2 + mi ** 2 == R * R) and (c - R == (1 - r) / (1 + 3 * r)) and (c + R == (1 + r) / (1 - 3 * r)) \
         and (R / c == 4 * r / (1 + 3 * r * r)) and (c * c - R * R == (1 - r * r) / (1 - 9 * r * r)) and c - R > 0 and mr > 0 and R / c < 1
    bad += not ok
print("(a) exact checks on 2000 random rational (r, w): failures =", bad)
from mpmath import mp, mpf, asin, atan2, cos, sin, pi, acos, sqrt, mpc, arg
mp.dps = 30
worst_gap = 0; viol = 0
for r in [mpf("0.01"), mpf("0.1"), mpf(5) ** mpf("-1.133"), mpf(5) ** mpf("-1.05"), mpf(5) ** -1, mpf("0.3"), mpf("0.333")]:
    b = asin(4 * r / (1 + 3 * r * r)); n = 200000; mx = mpf(0)
    for k in range(n + 1):
        th = 2 * pi * k / n; w = mpc(r * cos(th), r * sin(th)); a = abs(arg((1 - w) / (1 + 3 * w)))
        if a > mx: mx = a
    # tangent point: M = c + R e^{i phi} with the tangent from 0: |M|^2 = c^2 - R^2, arg M = asin(R/c); solve w = (1 - M)/(1 + 3M)
    c = (1 + 3 * r * r) / (1 - 9 * r * r); R = 4 * r / (1 - 9 * r * r); m = sqrt(c * c - R * R); M = m * mpc(cos(b), sin(b))
    wt = (1 - M) / (1 + 3 * M)
    viol += mx > b
    print("(b) r = %-28s bound = %s  sampled max = %s  bound - max = %s  |w_tangent| - r = %s  arg M(w_t) - bound = %s" % (
        mp.nstr(r, 20), mp.nstr(b, 18), mp.nstr(mx, 18), mp.nstr(b - mx, 3), mp.nstr(abs(wt) - r, 3), mp.nstr(arg((1 - wt) / (1 + 3 * wt)) - b, 3)))
print("(b) violations of the bound:", viol)
for r in (Fr(1, 3) - Fr(1, 10 ** 6), Fr(1, 3), Fr(1, 3) + Fr(1, 10 ** 6), Fr(1, 5)):
    print("(c) r = %s  4r/(1+3r^2) - 1 = %.3e" % (r, float(4 * r / (1 + 3 * r * r) - 1)))
sys.exit(1 if (bad or viol) else 0)
