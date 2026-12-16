# V5: independent B3 check (verifier's coefficients, exhaustive identity check, planted faults).
import sys, os, math
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import tau, sigma_k, niemeier, e8

N = 1000
s11 = sigma_k(N, 11); t = tau(N)
HS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
pairs = [(m, n) for m in range(1, N + 1) for n in range(m, N // m + 1) if math.gcd(m, n) == 1]

def D(a):
    best = Fraction(0); arg = None
    for m, n in pairs:
        num = abs(a[m] * a[n] - a[1] * a[m * n]); den = abs(a[m] * a[n]) + abs(a[1] * a[m * n])
        if num * best.denominator > best.numerator * den:
            best = Fraction(num, den); arg = (m, n)
    return best, arg

print('pairs (coprime, m <= n, mn <= 1000):', len(pairs))
dE8, argE8 = D(e8(N)); print('E8: D =', dE8, arg if (arg := argE8) else '')
bad = 0
for h in HS:
    a = niemeier(h, N, s11, t)
    # identity, exhaustively on all pairs, in integers: 691^2 (a(m)a(n) - a(1)a(mn)) = -65520 (691*24h - 65520) u(m) u(n)
    for m, n in pairs:
        lhs = 691 ** 2 * (a[m] * a[n] - a[1] * a[m * n])
        rhs = -65520 * (691 * 24 * h - 65520) * (s11[m] - t[m]) * (s11[n] - t[n])
        if lhs != rhs:
            bad += 1
    d, arg = D(a)
    print('h = %2d  D_1000 = %.17e  argmax %s' % (h, float(d), arg))
print('identity failures over all pairs and all 18 h:', bad)
print('s11(n) > |tau(n)| for 2 <= n <= 1000:', all(s11[n] > abs(t[n]) for n in range(2, N + 1)))
# planted faults
a = e8(N); a[35] += 1
print('PLANT E8 with a(35) += 1: D =', float(D(a)[0]), '(must be > 1e-12)')
a = niemeier(4, N, s11, t); a = [x if i == 0 else 24 * 4 * s11[i] // 1 for i, x in enumerate(a)]  # fake multiplicative
print('PLANT A3^8 replaced by 96 sigma_11 (multiplicative): D =', float(D(a)[0]), '(must be 0)')
