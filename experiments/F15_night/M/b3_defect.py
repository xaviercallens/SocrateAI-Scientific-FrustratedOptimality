# F14-B3 (frozen): D_N(L) = max over coprime m, n with mn <= N of
#   |a(m)a(n) - a(1)a(mn)| / (|a(m)a(n)| + |a(1)a(mn)|),  N = 1000.
# Exact rational arithmetic (fractions.Fraction); the max is an exact rational, printed also as a float.
# Lattices with a(1) != 0: E8 and the 23 Niemeier lattices with roots (19 distinct theta series incl. none for h=0).
# Convention (stated here, before computing): pairs with m = 1 or n = 1 give 0 identically and are included;
# a pair whose denominator is 0 cannot occur since a(k) > 0 for k >= 1 when a(1) > 0 (checked below).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction
from mlib import niemeier_coeffs, e8_coeffs, sigma_k_table, tau_table, H, E12C

N = 1000
s11 = sigma_k_table(N, 11)
tau = tau_table(N)

def defect(a):
    best = Fraction(0); arg = None
    for m in range(1, N + 1):
        for n in range(m, N // m + 1):
            if math.gcd(m, n) != 1:
                continue
            num = abs(a[m] * a[n] - a[1] * a[m * n])
            den = abs(a[m] * a[n]) + abs(a[1] * a[m * n])
            assert den > 0
            v = Fraction(num, den)
            if v > best:
                best, arg = v, (m, n)
    return best, arg

rows = []
d, arg = defect(e8_coeffs(N))
rows.append(('E8', '-', d, arg))
seen = {}
for name, h in H.items():
    if h == 0:
        continue
    if h not in seen:
        a = niemeier_coeffs(h, N, s11, tau)
        assert all(x > 0 for x in a[1:]), name
        seen[h] = defect(a)
    d, arg = seen[h]
    rows.append((name, h, d, arg))

# [C] identity check: a(m)a(n) - a(1)a(mn) = -E c (s11(m)-tau(m)) (s11(n)-tau(n)) for coprime m, n
for h in (2, 4, 46):
    a = niemeier_coeffs(h, N, s11, tau); c = Fraction(24 * h) - E12C
    for (m, n) in [(2, 3), (5, 7), (8, 125), (31, 32)]:
        lhs = a[m] * a[n] - a[1] * a[m * n]
        rhs = -E12C * c * (s11[m] - tau[m]) * (s11[n] - tau[n])
        assert lhs == rhs, (h, m, n)
print('identity a(m)a(n)-a(1)a(mn) = -E c (s11-tau)(m)(s11-tau)(n) checked on 12 (h, m, n) triples: OK')
print('%-10s %3s %24s %12s  argmax(m,n)' % ('lattice', 'h', 'D_1000 (float of exact)', 'D==0?'))
for name, h, d, arg in rows:
    print('%-10s %3s %24.17e %12s  %s' % (name, h, float(d), d == 0, arg))
print('KILL check: D(E8) > 1e-12 ?', rows[0][2] > Fraction(1, 10**12), '; any Niemeier with D == 0 ?',
      any(r[2] == 0 for r in rows[1:]))
