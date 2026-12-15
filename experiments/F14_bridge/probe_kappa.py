# Tier X probe: curvature kappa = F''(0)/F(0), F(u) = e^{u d/4} theta(e^u), for even unimodular lattices of rank 24,
# theta = E12 + c Delta, c = 24h - 65520/691 (h = Coxeter number, 24h roots). Also E8 (d=8) and the A2 check.
from mpmath import mp, mpf, exp, pi, sqrt, log
from fractions import Fraction
mp.dps = 40
NMAX = 40
def sigma(n, k): return sum(d**k for d in range(1, n+1) if n % d == 0)
# Delta = q prod (1-q^n)^24
P = [0]*(NMAX+1); P[0] = 1
for n in range(1, NMAX+1):
    for _ in range(24):
        for i in range(NMAX, n-1, -1): P[i] -= P[i-n]
tau = [0] + [P[n-1] for n in range(1, NMAX+1)]
assert tau[1:5] == [1, -24, 252, -1472]
def kappa_from_coeffs(a, d):
    # theta(t) = sum a_n e^{-2 pi n t}; F(u) = e^{u d/4} theta(e^u)
    num = den = mpf(0); k = mpf(d)/4
    for n, an in enumerate(a):
        w = exp(-2*pi*n); x = 2*pi*n
        num += an * w * ((k - x)**2 - x); den += an * w
    return num/den
def niemeier(h):
    c = Fraction(24*h) - Fraction(65520, 691)
    a = [Fraction(1)] + [Fraction(65520, 691)*sigma(n, 11) + c*tau[n] for n in range(1, NMAX+1)]
    assert all(x.denominator == 1 for x in a), h
    return [int(x) for x in a], c
# Coxeter numbers of the 24 Niemeier lattices (F9-H1 final_table.md)
H = {'Leech':0,'A1^24':2,'A2^12':3,'A3^8':4,'A4^6':5,'A5^4D4':6,'D4^6':6,'A6^4':7,'A7^2D5^2':8,'A8^3':9,'A9^2D6':10,'D6^4':10,
     'A11D7E6':12,'E6^4':12,'A12^2':13,'D8^3':14,'A15D9':16,'A17E7':18,'D10E7^2':18,'D12^2':22,'A24':25,'D16E8':30,'E8^3':30,'D24':46}
SIG = {0:12.926341700473,2:12.569074758974,3:12.194126786028,4:12.00289,5:12.02348,6:12.03006,7:12.03279,8:12.03385,9:12.03408,
       10:12.03387,12:12.03284,13:12.03218,14:12.03150,16:12.03011,18:12.02878,22:12.02636,25:12.02479,30:12.02255,46:12.01761}
rows = []
for name, h in H.items():
    a, c = niemeier(h)
    rows.append((name, h, float(c), float(kappa_from_coeffs(a, 24)), SIG[h]-12))
e8 = [1] + [240*sigma(n, 3) for n in range(1, NMAX+1)]
print('E8 kappa =', float(kappa_from_coeffs(e8, 8)), '(bridge doc: ~6.982)')
print('%-10s %3s %10s %14s %10s' % ('lattice','h','c(h)','kappa','phi'))
for r in sorted(set(rows), key=lambda r: r[1]):
    print('%-10s %3d %10.3f %14.6f %10.6f' % r)
# rank correlations over the 19 distinct h (Spearman)
import itertools
d = {}
for r in rows: d[r[1]] = r
hs = sorted(d)
def rank(v): s = sorted(range(len(v)), key=lambda i: v[i]); rk = [0]*len(v); [rk.__setitem__(i, j) for j, i in enumerate(s)]; return rk
def spearman(x, y):
    rx, ry = rank(x), rank(y); n = len(x); return 1 - 6*sum((a-b)**2 for a, b in zip(rx, ry))/(n*(n*n-1))
phi = [d[h][4] for h in hs]; absc = [abs(d[h][2]) for h in hs]; kap = [d[h][3] for h in hs]
print('Spearman(phi, |c|) =', round(spearman(phi, absc), 3), ' Spearman(phi, kappa) =', round(spearman(phi, kap), 3), ' Spearman(|c|, kappa) =', round(spearman(absc, kap), 3), ' n =', len(hs))
