"""Exact rational lattice arithmetic (Tier B: no floating point anywhere). Pure Python Fractions.

exact_min: box enumeration with the Cauchy-Schwarz bound z_i^2 <= (z^T Q z) (Q^{-1})_{ii}, so every z with
z^T Q z <= r2 lies in the box |z_i| <= floor(sqrt(r2 (Q^{-1})_ii)); r2 = min_i Q_ii is an upper bound for the min.
isometries: backtracking over the images of the basis vectors (all integer U with U B U^T = A).
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt


def mat(rows, scale=1):
    return [[F(x) / scale for x in r] for r in rows]


def inv(A):
    n = len(A)
    M = [list(A[i]) + [F(int(i == j)) for j in range(n)] for i in range(n)]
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
    n = len(A)
    M = [list(r) for r in A]
    s = F(1)
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c] != 0), None)
        if p is None:
            return F(0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            s = -s
        s *= M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return s


def qf(Q, z, w=None):
    w = z if w is None else w
    n = len(Q)
    return sum(z[i] * Q[i][j] * w[j] for i in range(n) for j in range(n) if z[i] and w[j])


def floor_sqrt_frac(x):
    """floor(sqrt(x)) for a nonnegative Fraction x, exactly."""
    k = isqrt(x.numerator // x.denominator)
    while F((k + 1) ** 2) <= x:
        k += 1
    while F(k * k) > x:
        k -= 1
    return k


def vectors_upto(Q, r2):
    """All z != 0 with z^T Q z <= r2 (both signs), exact."""
    Qi = inv(Q)
    n = len(Q)
    bnd = [floor_sqrt_frac(r2 * Qi[i][i]) for i in range(n)]
    out = []
    for z in product(*[range(-b, b + 1) for b in bnd]):
        if any(z):
            v = qf(Q, z)
            if v <= r2:
                out.append((v, z))
    return out


def exact_min(Q):
    r2 = min(Q[i][i] for i in range(len(Q)))
    vs = vectors_upto(Q, r2)
    m = min(v for v, _ in vs)
    return m, [z for v, z in vs if v == m]


def isometries(A, B, count_all=False):
    """Integer U (rows u_i) with u_i^T B u_j = A_ij for all i, j. Returns list (first one, or all)."""
    n = len(A)
    r2 = max(A[i][i] for i in range(n))
    vs = vectors_upto(B, r2)
    cand = [[z for v, z in vs if v == A[i][i]] for i in range(n)]
    sols = []

    def rec(i, chosen):
        if i == n:
            sols.append([list(u) for u in chosen])
            return not count_all
        for u in cand[i]:
            if all(qf(B, chosen[j], u) == A[j][i] for j in range(i)):
                if rec(i + 1, chosen + [u]):
                    return True
        return False

    rec(0, [])
    return sols


def int_det(U):
    return det([[F(x) for x in r] for r in U])
