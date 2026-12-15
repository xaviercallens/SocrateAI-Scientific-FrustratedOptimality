"""it02 (Tier B, exact rational arithmetic): minima, kissing numbers, isodualities, automorphism group orders.
For a Gram Q of determinant det, the covolume-one normalised minimum is N = m / det^{1/d}."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from exact import *

def gram_D(d):
    G = [[F(0)] * d for _ in range(d)]
    for i in range(d):
        G[i][i] = F(2)
    for i in range(d - 2):
        G[i][i + 1] = G[i + 1][i] = F(-1)
    G[d - 3][d - 1] = G[d - 1][d - 3] = F(-1)
    return G

def report(name, Q):
    dt = det(Q); m, Z = exact_min(Q)
    Qi = inv(Q); mi, Zi = exact_min(Qi)
    print(f"{name}: det = {dt}, min = {m} (kissing {len(Z)}); dual: det = {det(Qi)}, min = {mi} (kissing {len(Zi)})")
    return dt, m, mi

d = 4
D4 = gram_D(4)
report("D4", D4)
# D4 similar to D4*: is D4 isometric to 2 * D4* (both det 4)?
B = [[2 * x for x in r] for r in inv(D4)]
U = isometries(D4, B)
print("D4 ~ 2 D4*: isometry found:", bool(U), U[0] if U else None, "det U =", int_det(U[0]) if U else None)
aut = isometries(D4, D4, count_all=True)
print("|Aut(D4)| =", len(aut))
print("normalised: N(D4) = 2/4^(1/4) = sqrt2 ; N(D4*) = 1/(1/4)^(1/4) = sqrt2 (exact, from the mins above)")

L5 = mat([[7, 2, 2, 2, 6], [2, 7, 2, 2, 6], [2, 2, 7, 2, 6], [2, 2, 2, 7, 6], [6, 6, 6, 6, 13]], 5)
dt, m, mi = report("Bavard Lambda_5", L5)
assert dt == 1 and m == F(7, 5) and mi == F(7, 5)
U = isometries(L5, inv(L5))
print("Lambda_5 isodual (U with U L5^{-1} U^T = L5):", bool(U), U[0] if U else None)
aut = isometries(L5, L5, count_all=True)
print("|Aut(Lambda_5)| =", len(aut))
D5 = gram_D(5)
report("D5", D5)
print("normalised D5: N = 2/4^(1/5), N* = 1/(1/4)^(1/5) = 4^(1/5); min(N,N*) = 4^(1/5)")
print("7/5 > 4^(1/5) <=> (7/5)^5 > 4:", F(7, 5) ** 5, "> 4 :", F(7, 5) ** 5 > 4)
# Hermite bound: N <= gamma_5 = 8^(1/5): 7/5 < 8^(1/5) <=> (7/5)^5 < 8
print("(7/5)^5 < 8 (below gamma_5):", F(7, 5) ** 5 < 8)
