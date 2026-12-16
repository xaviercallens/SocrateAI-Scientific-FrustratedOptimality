"""Common helpers for F15/D: perfect forms, minimal vectors, short vectors (float64 / exact)."""
import itertools
import numpy as np
from fractions import Fraction as Fr


def cartan_A(n):
    G = 2 * np.eye(n, dtype=int)
    for i in range(n - 1):
        G[i, i + 1] = G[i + 1, i] = -1
    return G


def cartan_D(n):
    G = cartan_A(n)
    # D_n: node n-1 attached to n-3 instead of n-2
    G[n - 1, n - 2] = G[n - 2, n - 1] = 0
    G[n - 1, n - 3] = G[n - 3, n - 1] = -1
    return G


def gram_A5_3():
    """A5^3 (index 3 over A5): basis g=[2] glue, b2..b5 (b_k = e_k - e_{k+1}); entries in (1/3)Z.
    Returned as 3*Gram (integer matrix) and the scale 3."""
    e = np.eye(6)
    b = [e[k] - e[k + 1] for k in range(5)]
    g = np.array([1, 1, 1, 1, -2, -2]) / 3.0
    B = np.array([g, b[1], b[2], b[3], b[4]])
    G3 = np.rint(3 * B @ B.T).astype(int)
    return G3, 3


def perfect_forms(d):
    """Integer Gram matrices (scaled) of the perfect forms in dimension d (classification [L])."""
    if d == 3:
        return {"A3": cartan_A(3)}
    if d == 4:
        return {"D4": cartan_D(4), "A4": cartan_A(4)}
    if d == 5:
        G3, _ = gram_A5_3()
        return {"D5": cartan_D(5), "A5": cartan_A(5), "A5^3": G3}
    raise ValueError(d)


def short_vectors(G, r2, box=None):
    """All z != 0 (one per +- pair) with z^T G z <= r2, float enumeration via Cauchy-Schwarz box."""
    G = np.asarray(G, float)
    n = len(G)
    Gi = np.linalg.inv(G)
    bnd = [int(np.floor(np.sqrt(r2 * Gi[i, i]) + 1e-9)) for i in range(n)]
    if box is not None:
        bnd = [min(b, box) for b in bnd]
    out = []
    for z in itertools.product(*[range(-b, b + 1) for b in bnd]):
        if not any(z):
            continue
        # one per pair: first nonzero positive
        fnz = next(x for x in z if x)
        if fnz < 0:
            continue
        v = np.array(z)
        q = v @ G @ v
        if q <= r2 + 1e-9:
            out.append((q, z))
    out.sort()
    return out


def min_vectors(G):
    n = len(G)
    r2 = min(G[i][i] for i in range(n))
    sv = short_vectors(G, r2)
    m = sv[0][0]
    return m, [np.array(z) for q, z in sv if abs(q - m) < 1e-9]


def sym_vec(M):
    n = len(M)
    return np.array([M[i, j] * (1 if i == j else np.sqrt(2)) for i in range(n) for j in range(i, n)])


def vec_min_norm(P, maxbox=6):
    """Exact-in-float minimum of P (Fincke-Pohst via Cholesky box), returns (min, vector)."""
    P = np.asarray(P, float)
    n = len(P)
    r2 = min(P[i, i] for i in range(n))
    sv = short_vectors(P, r2)
    return sv[0][0], np.array(sv[0][1])


def fincke_pohst(P, r2, limit=200000):
    """All z != 0 (one per +- pair) with z^T P z <= r2 (float, Cholesky-based recursion)."""
    P = np.asarray(P, float)
    n = len(P)
    # P = R^T R with R upper triangular; use LDL-like q_ii, q_ij
    L = np.linalg.cholesky(P)  # P = L L^T
    R = L.T
    q = np.zeros((n, n))
    for i in range(n):
        q[i, i] = R[i, i] ** 2
        for j in range(i + 1, n):
            q[i, j] = R[i, j] / R[i, i]
    out = []
    z = [0] * n

    def rec(k, rem):
        # coordinates k..n-1 fixed? we go from last to first
        c = -sum(q[k, j] * z[j] for j in range(k + 1, n))
        w = np.sqrt(max(rem, 0) / q[k, k])
        lo, hi = int(np.ceil(c - w - 1e-12)), int(np.floor(c + w + 1e-12))
        for x in range(lo, hi + 1):
            z[k] = x
            r = rem - q[k, k] * (x - c) ** 2
            if r < -1e-12:
                continue
            if k == 0:
                if any(z):
                    out.append(tuple(z))
                    if len(out) > limit:
                        raise RuntimeError("fincke_pohst: too many vectors (ill-conditioned form)")
            else:
                rec(k - 1, r)
        z[k] = 0

    rec(n - 1, r2 + 1e-9)
    res = []
    for t in out:
        fnz = next(x for x in t if x)
        if fnz > 0:
            v = np.array(t)
            res.append((float(v @ P @ v), t))
    res.sort()
    return res
