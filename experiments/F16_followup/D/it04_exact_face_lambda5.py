import sys, itertools
from fractions import Fraction as Fr
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
from common import perfect_forms, min_vectors

G = perfect_forms(5)["A5^3"]
_, S = min_vectors(G)
Svecs = [tuple(int(x) for x in v) for v in S]
assert len(Svecs) == 15

lam = [Fr(3, 35)] * 10 + [Fr(1, 35)] * 5
assert sum(lam) == 1

def qf(M, z):
    return sum(z[i] * M[i][j] * z[j] for i in range(5) for j in range(5))

P = [[sum(lam[k] * Svecs[k][i] * Svecs[k][j] for k in range(15)) for j in range(5)] for i in range(5)]
print("P (exact Gram, sum lam=1):")
for row in P:
    print(" ", row)

# exact min of P
box = 3
best = None
for z in itertools.product(range(-box, box + 1), repeat=5):
    if not any(z) or next(x for x in z if x) < 0:
        continue
    q = qf(P, z)
    if best is None or q < best:
        best = q
print("N(P) exact =", best, "(expect 2/5)")
assert best == Fr(2, 5)

# exact inverse via Gaussian elimination over Fractions
n = 5
M = [list(P[i]) + [Fr(int(i == j)) for j in range(n)] for i in range(n)]
for c in range(n):
    p = next(r for r in range(c, n) if M[r][c] != 0)
    M[c], M[p] = M[p], M[c]
    pv = M[c][c]
    M[c] = [x / pv for x in M[c]]
    for r in range(n):
        if r != c and M[r][c] != 0:
            f = M[r][c]
            M[r] = [x - f * y for x, y in zip(M[r], M[c])]
Q = [row[n:] for row in M]

def det(A):
    n = len(A)
    M = [list(r) for r in A]
    s = Fr(1)
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c] != 0), None)
        if p is None:
            return Fr(0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            s = -s
        s *= M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return s

detP = det(P)
print("det(P) exact =", detP, "= (2/7)^5 ?", detP == Fr(2, 7) ** 5)

box2 = 3
bestQ = None
for z in itertools.product(range(-box2, box2 + 1), repeat=5):
    if not any(z) or next(x for x in z if x) < 0:
        continue
    q = qf(Q, z)
    if bestQ is None or q < bestQ:
        bestQ = q
print("N(Q) exact =", bestQ, "(expect: raw N(Q) such that N(Q)*(2/7) = 7/5, i.e. N(Q)=49/10)")
print("check N(Q)*det(P)^(1/5) == 7/5 i.e. N(Q) == (7/5)/(2/7) =", Fr(7,5)/Fr(2,7))
