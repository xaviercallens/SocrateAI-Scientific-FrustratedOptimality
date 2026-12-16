"""It04 control: compare phonon.D (wide part by Poisson) with a direct real-space float sum of both Gaussians, at a = 2 (no precision issue)."""
import math, itertools, phonon as P
from flint import arb
a = 2.0
Bf = [[float(x.mid()) for x in r] for r in P.B]
Bs = [[float(x.mid()) for x in r] for r in P.Bstar]
def comb(n, M): return [sum(n[i] * M[i][c] for i in range(3)) for c in range(3)]
L = [comb(n, Bf) for n in itertools.product(range(-9, 10), repeat=3) if any(n)]
for t in [(0.1, 0.2, 0.3), (0.5, 0.0, 0.0), (0.37, 0.81, 0.05)]:
    q = comb(t, Bs)
    D = [[0.0] * 3 for _ in range(3)]
    for x in L:
        rr = sum(v * v for v in x); ww = 1 - math.cos(2 * math.pi * sum(x[c] * q[c] for c in range(3)))
        b = 1 / a
        en = math.exp(-math.pi * a * rr); ew = a ** -1.5 * math.exp(-math.pi * b * rr)
        for i in range(3):
            for j in range(3):
                D[i][j] += ww * (en * (4 * math.pi**2 * a**2 * x[i] * x[j] - (2 * math.pi * a if i == j else 0))
                                 + ew * (4 * math.pi**2 * b**2 * x[i] * x[j] - (2 * math.pi * b if i == j else 0)))
    M = P.D([arb(v) for v in q], a, arb(0))
    err = max(abs(float(M[i][j].mid()) - D[i][j]) for i in range(3) for j in range(3))
    print(t, "max abs diff", err, "max entry", max(abs(D[i][j]) for i in range(3) for j in range(3)))
