"""it06 (Tier X: grid minimisation, Arb midpoints only, Bain path only): for each specific volume v, minimise over c/a = u in
[0.95, 1.5] the lattice-dependent energy m_BCT(u; v) = (theta_L(a v^(2/3)) - 1) + (theta_{L*}(a v^(-2/3)) - 1)/v, L = BCT(u) of
covolume one.  Reports argmin u, and the relative gain over min(FCC, BCC) at the same v."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h3lib import *
import arbtheta as T
a = arb(16)
def mb(u, v):
    A, C = T.bain(arb(u)); v = arb(v); w = v.root(3) ** 2
    return float((T.theta_m1(a * w, A, C) + T.theta_m1(a / w, 2 / A, 4 / C) / v).mid())
S2 = 2 ** 0.5
def argmin(v):
    lo, hi, n = 0.95, 1.5, 111
    for _ in range(5):
        us = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
        fs = [mb(u, v) for u in us]; i = min(range(n), key=fs.__getitem__)
        lo, hi = us[max(i - 1, 0)], us[min(i + 1, n - 1)]
    return us[i], fs[i]
rows = []
print("   v        rho      argmin c/a   m_min           (min(FCC,BCC) - m_min)/min(FCC,BCC)   m_mcc/m_min - 1")
for v in [0.90, 0.95, 0.97, 0.98, 0.985, 0.99, 0.993, 0.995, 0.997, 0.999, 1.0, 1.001, 1.003, 1.005, 1.007, 1.01, 1.015, 1.02, 1.03, 1.05, 1.10]:
    u, f = argmin(v); e = min(mb(1.0, v), mb(S2, v)); mc = mb(2 ** 0.25, v)
    rows.append((v, u, f, (e - f) / e, mc / f - 1))
    print("%7.4f  %8.5f  %10.7f  %.9e   %.6e   %.3e" % (v, 1 / v, u, f, (e - f) / e, mc / f - 1))
json.dump(rows, open("it06_bct_scan.json", "w"), indent=1)
