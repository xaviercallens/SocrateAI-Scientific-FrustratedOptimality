r"""it09 [B, exact rational]: normalised N and N* of the three perfect forms of dimension 5 (Korkine-Zolotarev list [L]).
Used in Lemma B (RESULT.md): a local maximiser of m = min(N, N*) has N = N*.
Exact: min by Cauchy-Schwarz box enumeration in Fractions (box complete since z_i^2 <= r2 (G^-1)_ii);
comparison N^5 / det vs N*^5 det (both rational) decides which side is smaller, with no float.
"""
import sys
from fractions import Fraction as Fr
from itertools import product
from math import isqrt
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import perfect_forms


def inv(A):
    n = len(A)
    M = [list(A[i]) + [Fr(int(i == j)) for j in range(n)] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [row[n:] for row in M]


def det(A):
    n = len(A); M = [list(r) for r in A]; s = Fr(1)
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c] != 0), None)
        if p is None: return Fr(0)
        if p != c: M[c], M[p] = M[p], M[c]; s = -s
        s *= M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]; M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return s


def exact_min(G):
    n = len(G); Gi = inv(G); r2 = min(G[i][i] for i in range(n))
    bnd = []
    for i in range(n):
        x = r2 * Gi[i][i]; k = isqrt(x.numerator // x.denominator)
        while Fr((k + 1) ** 2) <= x: k += 1
        bnd.append(k)
    best = None; cnt = 0
    for z in product(*[range(-b, b + 1) for b in bnd]):
        if any(z):
            q = sum(z[i] * G[i][j] * z[j] for i in range(n) for j in range(n))
            if best is None or q < best: best, cnt = q, 1
            elif q == best: cnt += 1
    return best, cnt


for name, G in perfect_forms(5).items():
    G = [[Fr(int(x)) for x in r] for r in G]
    D = det(G); N, k = exact_min(G); Ns, ks = exact_min(inv(G))
    # normalised: Nn = N / D^(1/5), Nsn = Ns * D^(1/5);  Nn > Nsn  <=>  N^5 / D > Ns^5 * D  <=> N^5 > Ns^5 D^2
    lhs, rhs = N ** 5, Ns ** 5 * D ** 2
    rel = ">" if lhs > rhs else ("<" if lhs < rhs else "=")
    print(f"{name}: det {D}, N {N} ({k} vectors), N* {Ns} ({ks} vectors); normalised N {rel} normalised N*;"
          f"  N_n = {float(N / D ** Fr(1, 5) if False else float(N) / float(D) ** 0.2):.6f}, N*_n = {float(Ns) * float(D) ** 0.2:.6f}")
