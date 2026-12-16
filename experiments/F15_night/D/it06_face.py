r"""it06 [X]: geometry of the region where the dyadic product bound is nearly tight.
For a perfect cone C(Pi) with c(Pi) = 2/5 (D5, A5^3): the set F_kappa = {lam in simplex : N(P(lam)) >= kappa}.
F_{2/5} is the face where N(L)N(L*) <= 2 can be tight; m(L) >= U forces lam in F_{U^2/5}.
We compute (cutting-plane LPs): the vertices / extent of F_kappa (min and max of each lam_i), the dimension of
P(F_kappa) in Sym(5), and the maximum of the TRUE m = min(N(P)/D^(1/5), N(P^-1) D^(1/5)) over F_kappa by multistart.
"""
import sys
import numpy as np
from scipy.optimize import linprog, minimize
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import perfect_forms, min_vectors, fincke_pohst, sym_vec


def poly_cuts(dy, kappa, obj, V, maxit=200):
    """max obj.lam over {lam in simplex, v^T P v >= kappa for v in all of Z^d} by cutting planes."""
    m = len(dy)
    d = dy.shape[1]
    for it in range(maxit):
        if V:
            A = -np.array([[v @ D @ v for D in dy] for v in V])
            b = -kappa * np.ones(len(V))
        else:
            A, b = None, None
        r = linprog(-obj, A_ub=A, b_ub=b, A_eq=[np.ones(m)], b_eq=[1], bounds=[(0, None)] * m, method="highs")
        if r.status != 0:
            return None, V
        lam = r.x
        P = np.tensordot(lam, dy, axes=1)
        if np.linalg.eigvalsh(P).min() <= 1e-12:
            # singular P: N(P) = 0 along kernel vectors; add an integer vector near the kernel
            w, U = np.linalg.eigh(P)
            k = U[:, 0]
            cand = np.round(k / np.max(np.abs(k)) * np.arange(1, 6)[:, None]).astype(int)
            new = [c for c in cand if any(c) and c @ P @ c < kappa - 1e-9]
        else:
            sv = fincke_pohst(P, kappa * (1 - 1e-10))
            new = [np.array(z) for q, z in sv if q < kappa - 1e-9]
        if not new:
            return (-r.fun, lam), V
        known = {tuple(v) for v in V}
        V = V + [v for v in new[:50] if tuple(v) not in known]
    return None, V


def true_mm(P):
    d = len(P)
    s, ld = np.linalg.slogdet(P)
    if s <= 0:
        return 0.0
    D = np.exp(ld / d)
    N = fincke_pohst(P, min(np.diag(P)))[0][0]
    Q = np.linalg.inv(P)
    Ns = fincke_pohst(Q, min(np.diag(Q)))[0][0]
    return min(N / D, Ns * D)


if __name__ == "__main__":
    name = sys.argv[1]
    kappa = float(sys.argv[2])
    G = perfect_forms(5)[name]
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    m = len(dy)
    V = [np.array(v) for v in S]
    lo, hi, pts = [], [], []
    for i in range(m):
        e = np.zeros(m); e[i] = 1
        r1, V = poly_cuts(dy, kappa, e, V)
        r2, V = poly_cuts(dy, kappa, -e, V)
        hi.append(r1[0] if r1 else np.nan); lo.append(-r2[0] if r2 else np.nan)
        if r1: pts.append(r1[1])
        if r2: pts.append(r2[1])
    rng = np.random.default_rng(1)
    for _ in range(60):
        r, V = poly_cuts(dy, kappa, rng.normal(size=m), V)
        if r: pts.append(r[1])
    Ps = np.array([sym_vec(np.tensordot(p, dy, axes=1)) for p in pts])
    dimP = np.linalg.matrix_rank(Ps - Ps[0], tol=1e-7)
    print(f"cone {name} kappa={kappa}: |V cuts|={len(V)}")
    print("  lam_i range on F:", " ".join(f"[{a:.3f},{b:.3f}]" for a, b in zip(lo, hi)))
    print(f"  affine dim of P(F) (from {len(pts)} LP vertices) = {dimP}")
    mms = [true_mm(np.tensordot(p, dy, axes=1)) for p in pts]
    print(f"  true m at the LP vertices: max {max(mms):.6f}, min {min(mms):.6f}")
    # random convex combinations of vertices (F is convex)
    best = 0
    for _ in range(3000):
        w = rng.dirichlet(np.ones(len(pts)) * 0.3)
        lam = w @ np.array(pts)
        best = max(best, true_mm(np.tensordot(lam, dy, axes=1)))
    print(f"  true m at 3000 random points of F: max {best:.6f}")
    np.save(f"scratch/it06_pts_{name}_{kappa}.npy", np.array(pts))
