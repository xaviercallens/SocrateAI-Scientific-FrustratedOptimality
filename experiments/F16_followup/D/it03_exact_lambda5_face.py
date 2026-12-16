import sys, numpy as np
from fractions import Fraction as Fr
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
from common import perfect_forms, min_vectors, fincke_pohst

lam = np.load(f"{F15D}/scratch/it08_A5^3_s11_best.npy")
print("lam (float):", np.round(lam, 8))
G = perfect_forms(5)["A5^3"]
_, S = min_vectors(G)
print("|S| =", len(S))

# try to rationalise with a modest common denominator
for den in [10, 12, 15, 20, 24, 30, 40, 48, 60, 120, 240]:
    q = [Fr(round(x * den), den) for x in lam]
    if abs(float(sum(q)) - 1) < 1e-9 and max(abs(float(a) - b) for a, b in zip(q, lam)) < 1e-6:
        print(f"den={den}: lam rationalises cleanly: {q}")
        lam_r = q
        break
else:
    print("no clean small-denominator rationalisation found up to 240; using float lam rounded to 1e-6 denominators")
    lam_r = [Fr(round(x * 10**6), 10**6) for x in lam]

tot = sum(lam_r)
lam_r = [x / tot for x in lam_r]
print("sum(lam_r) =", sum(lam_r))

Svecs = [tuple(int(x) for x in v) for v in S]
P_exact = [[sum(lam_r[k] * Svecs[k][i] * Svecs[k][j] for k in range(len(Svecs))) for j in range(5)] for i in range(5)]
print("P_exact (Gram of L*, exact Fractions):")
for row in P_exact:
    print(" ", row)

# exact minimum of P_exact by box search (small box since entries are O(1))
def qf(M, z):
    return sum(z[i] * M[i][j] * z[j] for i in range(5) for j in range(5))

best = None
box = 3
import itertools
for z in itertools.product(range(-box, box + 1), repeat=5):
    if not any(z):
        continue
    if next(x for x in z if x) < 0:
        continue
    q = qf(P_exact, z)
    if best is None or q < best:
        best = q
print("exact N(P_exact) by box", box, "=", best, "=", float(best))
