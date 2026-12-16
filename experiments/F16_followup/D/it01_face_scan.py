r"""it01 [X]: reuse F15/D's it06_face.py machinery (cutting-plane LP for F_kappa = {lam in simplex :
N(P(lam)) >= kappa}, true m sampled on F_kappa) at SEVERAL kappa values between the Reduction-R threshold
0.392 (U=7/5) and the exact-tight face 0.4 (U=sqrt2), to see empirically where max_true_m(kappa) crosses 7/5.
Not a certified bound: this is diagnostic only, to decide whether a local (Lemma-L-style) argument near the
face is plausible, before spending the iteration budget on a full certified B&B.
Code logic copied from ../../F15_night/D/it06_face.py (same author, same night's track); only the driver loop
and sample counts are new (smaller, to fit the iteration budget).
"""
import sys, time
import numpy as np
from scipy.optimize import linprog
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
from common import perfect_forms, min_vectors, fincke_pohst, sym_vec


def poly_cuts(dy, kappa, obj, V, maxit=200):
    m = len(dy)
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


def scan(name, kappas, nsample=400, seed=1):
    G = perfect_forms(5)[name]
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    m = len(dy)
    out = []
    for kappa in kappas:
        t0 = time.time()
        V = [np.array(v) for v in S]
        pts = []
        for i in range(m):
            e = np.zeros(m); e[i] = 1
            r1, V = poly_cuts(dy, kappa, e, V)
            r2, V = poly_cuts(dy, kappa, -e, V)
            if r1: pts.append(r1[1])
            if r2: pts.append(r2[1])
        rng = np.random.default_rng(seed)
        for _ in range(nsample):
            r, V = poly_cuts(dy, kappa, rng.normal(size=m), V)
            if r: pts.append(r[1])
        mms = [true_mm(np.tensordot(p, dy, axes=1)) for p in pts]
        best = max(mms) if mms else float("nan")
        # also random convex combos within the found vertex set (F is convex)
        for _ in range(nsample):
            w = rng.dirichlet(np.ones(len(pts)) * 0.3)
            lam = w @ np.array(pts)
            best = max(best, true_mm(np.tensordot(lam, dy, axes=1)))
        dt = time.time() - t0
        print(f"name={name} kappa={kappa:.5f}  |V cuts|={len(V)}  pts={len(pts)}  max_true_m={best:.9f}  "
              f"[{dt:.1f}s]", flush=True)
        out.append((kappa, best))
    return out


if __name__ == "__main__":
    name = sys.argv[1]
    kappas = [float(x) for x in sys.argv[2].split(",")]
    nsample = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    scan(name, kappas, nsample)
