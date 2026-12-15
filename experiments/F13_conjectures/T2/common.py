"""F13/T2 common code (Tier X, floating point): short vectors, reduction, max-min objective, sequential LP ascent.

Lattices are given by Gram matrices Q (d x d, symmetric positive definite). Covolume one <=> det Q = 1.
N(L) = min_{z != 0} z^T Q z ; the dual lattice has Gram Q^{-1} in the dual basis, N(L*) = min z^T Q^{-1} z.
"""
import numpy as np
from scipy.optimize import linprog


def normalize(Q):
    d = Q.shape[0]
    return Q / np.linalg.det(Q) ** (1.0 / d)


def pair_reduce(Q):
    """Greedy pairwise size reduction (b_i -= k b_j while it shortens b_i). Returns (Qr, U) with Qr = U Q U^T.
    Only an efficiency device: enumeration below is exact whatever the basis."""
    d = Q.shape[0]
    Q = Q.copy()
    U = np.eye(d, dtype=np.int64)
    changed = True
    it = 0
    while changed and it < 1000:
        changed = False
        it += 1
        for i in range(d):
            for j in range(d):
                if i == j:
                    continue
                k = int(np.rint(Q[i, j] / Q[j, j]))
                if k != 0:
                    # b_i <- b_i - k b_j
                    new_ii = Q[i, i] - 2 * k * Q[i, j] + k * k * Q[j, j]
                    if new_ii < Q[i, i] * (1 - 1e-13):
                        E = np.eye(d, dtype=np.int64)
                        E[i, j] = -k
                        Q = E @ Q @ E.T
                        U = E @ U
                        changed = True
        order = np.argsort(np.diag(Q), kind="stable")
        if np.any(order != np.arange(d)):
            Q = Q[np.ix_(order, order)]
            U = U[order]
    return 0.5 * (Q + Q.T), U


def short_vectors(Q, r2):
    """All integer z != 0 (one of each +-pair) with z^T Q z <= r2 (Fincke-Pohst, exact up to float rounding).
    Returns (Z int array (n,d), norms)."""
    d = Q.shape[0]
    R = np.linalg.cholesky(Q).T  # Q = R^T R, R upper
    out = []
    z = np.zeros(d, dtype=np.int64)

    def rec(i, partial):
        c = R[i, i + 1:] @ z[i + 1:]
        rho2 = r2 - partial
        if rho2 < 0:
            return
        rho = np.sqrt(rho2)
        rii = R[i, i]
        lo = int(np.ceil((-c - rho) / rii - 1e-12))
        hi = int(np.floor((rho - c) / rii + 1e-12))
        for zi in range(lo, hi + 1):
            z[i] = zi
            t = rii * zi + c
            p = partial + t * t
            if p <= r2 * (1 + 1e-12):
                if i == 0:
                    out.append(z.copy())
                else:
                    rec(i - 1, p)
        z[i] = 0

    rec(d - 1, 0.0)
    if not out:
        return np.zeros((0, d), dtype=np.int64), np.zeros(0)
    Z = np.array(out)
    nz = np.any(Z != 0, axis=1)
    Z = Z[nz]
    # keep one of +-z: first nonzero coordinate positive
    first = Z[np.arange(len(Z)), np.argmax(Z != 0, axis=1)]
    Z = Z[first > 0]
    nr = np.einsum("ni,ij,nj->n", Z, Q, Z)
    return Z, nr


def minimum(Q, rel=0.0):
    """Squared minimum, and vectors with norm <= min*(1+rel) (one per +-pair)."""
    Qr, U = pair_reduce(Q)
    b = np.min(np.diag(Qr))
    Z, nr = short_vectors(Qr, b * (1 + 1e-9) * (1 + rel))
    m = nr.min()
    sel = nr <= m * (1 + rel) + 1e-15
    # map back to original basis coordinates: vector = z^T U (rows of U are new basis in old coords)
    return m, Z[sel] @ U, nr[sel]


def maxmin_value(Q):
    Q = normalize(Q)
    return min(minimum(Q)[0], minimum(np.linalg.inv(Q))[0])


def kissing(Q, tol=1e-7):
    m, Z, nr = minimum(Q, rel=tol)
    return m, 2 * len(Z)


def shells(Q, nshell=6, tol=1e-6):
    """First nshell distinct norms (relative clustering tol) and their counts (+- both counted)."""
    Qr, _ = pair_reduce(Q)
    m = minimum(Qr)[0]
    r = m * 2.5
    while True:
        Z, nr = short_vectors(Qr, r)
        nr = np.sort(nr)
        vals, cnts = [], []
        for x in nr:
            if vals and abs(x - vals[-1]) <= tol * vals[-1]:
                cnts[-1] += 2
            else:
                vals.append(x)
                cnts.append(2)
        if len(vals) > nshell:
            return np.array(vals[:nshell]), np.array(cnts[:nshell])
        r *= 1.5


def lp_ascent(Q0, iters=400, r0=0.05, rel_active=None, verbose=False, tol=1e-13, dual=True):
    """Sequential LP ascent of min(N(L), N(L*)) over det-one Gram matrices.
    Linearisation at Q: v^T (Q+D) v >= t (v near-shortest of L), w^T (P - P D P) w >= t (w near-shortest of L*,
    P = Q^{-1}), tr(P D) = 0, |D_ij| <= r. Step accepted if the true value increases, else r halves."""
    d = Q0.shape[0]
    Q = normalize(Q0)
    Q, _ = pair_reduce(Q)
    iu = np.triu_indices(d)
    nv = len(iu[0])

    def sym(x):
        D = np.zeros((d, d))
        D[iu] = x
        return D + D.T - np.diag(np.diag(D))

    def lin(M):  # coefficient row: <M, D> as function of upper-tri vars
        c = 2 * M[iu]
        c[iu[0] == iu[1]] /= 2
        return c

    value = maxmin_value if dual else (lambda X: minimum(normalize(X))[0])  # dual=False: planted-fault control
    val = value(Q)
    r = r0
    hist = []
    for k in range(iters):
        P = np.linalg.inv(Q)
        m1 = minimum(Q)[0]
        m2 = minimum(P)[0]
        cur = min(m1, m2) if dual else m1
        ra = rel_active if rel_active is not None else max(4 * r, 1e-9)
        _, Z1, _ = minimum(Q, rel=ra)
        _, Z2, _ = minimum(P, rel=ra)
        A, b = [], []
        # variables: x (nv), t ; maximize t -> minimize -t
        for v in Z1:
            vv = np.outer(v, v).astype(float)
            # -(v^T Q v + <vv,D>) + t <= 0
            A.append(np.concatenate([-lin(vv), [1.0]]))
            b.append(v @ Q @ v)
        for w in (Z2 if dual else []):
            Pw = P @ w
            M = np.outer(Pw, Pw)
            # -(w^T P w - <M, D>) + t <= 0
            A.append(np.concatenate([lin(M), [1.0]]))
            b.append(w @ P @ w)
        Aeq = [np.concatenate([lin(P), [0.0]])]
        bounds = [(-r, r)] * nv + [(None, None)]
        res = linprog(np.concatenate([np.zeros(nv), [-1.0]]), A_ub=np.array(A), b_ub=np.array(b),
                      A_eq=np.array(Aeq), b_eq=[0.0], bounds=bounds, method="highs")
        if res.status != 0:
            r /= 2
            if r < 1e-15:
                break
            continue
        D = sym(res.x[:nv])
        QD = Q + D
        if not np.all(np.isfinite(QD)) or np.min(np.linalg.eigvalsh(QD)) <= 1e-12 * np.max(np.diag(Q)):
            r /= 2
            continue
        Qn = normalize(QD)
        vn = value(Qn)
        pred = res.x[-1] - cur
        if vn > val + tol * val:
            Q, _ = pair_reduce(Qn)
            val = vn
            r = min(r * 1.5, 0.2)
        else:
            r /= 2
        hist.append((k, val, r, pred))
        if verbose and k % 20 == 0:
            print(k, val, r, pred, flush=True)
        if r < 1e-14 or (pred < 1e-15 * val and r < 1e-8):
            break
    return Q, val, hist


def random_gram(d, rng, spread=0.6):
    B = np.tril(rng.normal(size=(d, d)))
    B[np.diag_indices(d)] = np.exp(spread * rng.normal(size=d))
    Q = B @ B.T
    return normalize(Q)


# ---------- classical lattices ----------
def gram_A(d):
    return 2 * np.eye(d) - np.eye(d, k=1) - np.eye(d, k=-1)


def gram_D(d):
    G = 2 * np.eye(d)
    for i in range(d - 2):
        G[i, i + 1] = G[i + 1, i] = -1
    G[d - 3, d - 1] = G[d - 1, d - 3] = -1
    return G


def gram_bavard_L5():
    """Bavard arXiv:1411.2142 eq. (53), Lambda_5 (min 7/5, det 1 claimed)."""
    return np.array([[7, 2, 2, 2, 6], [2, 7, 2, 2, 6], [2, 2, 7, 2, 6], [2, 2, 2, 7, 6], [6, 6, 6, 6, 13]]) / 5.0


def gram_bavard_L5hat():
    return np.array([[7, 2, 2, 4, 4], [2, 7, 2, 4, 4], [2, 2, 7, 4, 4], [4, 4, 4, 8, 3], [4, 4, 4, 3, 8]]) / 5.0


def gram_bavard_L5c():
    return np.array([[7, -3, -3, 2, 2], [-3, 7, 2, -3, 2], [-3, 2, 7, 2, -3], [2, -3, 2, 7, -3],
                     [2, 2, -3, -3, 7]]) / 5.0


def gram_bavard_L50():
    """Bavard eq. (52), Lambda_5^0, gamma = (2 - sqrt2)^{1/2}, prefactor 1/(2 gamma)."""
    g = np.sqrt(2 - np.sqrt(2))
    g2 = g * g
    M = np.array([[2 + g - g2, -1, g2 - 1, g2 - 1, -1],
                  [-1, 2, -g2, 0, g2],
                  [g2 - 1, -g2, 2, -g2, 0],
                  [g2 - 1, 0, -g2, 2, -g2],
                  [-1, g2, 0, -g2, 2]])
    return M / (2 * g)
