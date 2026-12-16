# Independent brute-force check of b2_leech.py on lambda <= 60 with Fractions and an explicit membership test of S.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction
from mlib import niemeier_coeffs
X = 60
a = niemeier_coeffs(0, 2 * X)
def inS(q):  # q = 2^v * prod p^e (odd p, e >= 0 integer), need v + sum e >= 0
    if q.numerator <= 0: return False
    num, den = q.numerator, q.denominator
    v = 0
    while den % 2 == 0: den //= 2; v -= 1
    if den != 1: return False
    while num % 2 == 0: num //= 2; v += 1
    om = 0; t = num; p = 3
    while t > 1:
        while t % p == 0: t //= p; om += 1
        p += 2
    return v + om >= 0
# all elements <= X: candidates r/2^j
els = sorted({Fraction(r, 2 ** j) for j in range(0, 12) for r in range(1, X * 2 ** j + 1) if inS(Fraction(r, 2 ** j))})
m = {}
for lam in els:
    if lam == 1: m[lam] = Fraction(1); continue
    s = Fraction(0)
    for n in range(3, int(2 * lam) + 1):
        q = lam / Fraction(n, 2)
        if q in m: s += Fraction(a[n], a[2]) * m[q]
    m[lam] = -s
S = 0.0; out = {}
for lam in els:
    S += abs(float(m[lam]))
print('brute force: elements <= %d: %d, S(60) = %.12e' % (X, len(els), S))
# numeric inverse check at s = 40
s = 40
Zh = 1 + sum(a[n] / a[2] * (n / 2) ** -s for n in range(3, 2 * X + 1))
Ms = sum(float(m[l]) * float(l) ** -s for l in els)
print('Zhat(40) * Minv(40) - 1 =', Zh * Ms - 1)
