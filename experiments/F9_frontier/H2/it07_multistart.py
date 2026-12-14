"""it7-it10 (Tier X, float64): multi-start minimisation of T_a(L) - 2 = sum_{x in L\\0} e^{-pi a |x|^2} + (same for L^*)
over the 5-dimensional space of covolume-one lattices; it11-12 controls with a single Gaussian (must return FCC, a > 1).
Parametrisation: basis rows of a lower-triangular B, diag (e^p0, e^p1, e^{-p0-p1}), off-diagonal p2,p3,p4; G = B B^T.
Before summation G and G^{-1} are each reduced (pairwise size reduction, energy is GL3(Z)-invariant) and the sum runs
over the half box |n_i| <= N (N = 4 in the search, N = 8 for the final values).
Usage: python it07_multistart.py MODE NSTART SEED   MODE in {mix, single}
"""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize

def reduce_gram(G):
    G = G.copy()
    for _ in range(60):
        changed = False
        for i in range(3):
            for j in range(3):
                if i == j: continue
                m = np.rint(G[i, j] / G[j, j])
                if m != 0:
                    U = np.eye(3); U[i, j] = -m          # b_i -= m b_j
                    G = U @ G @ U.T; changed = True
        if not changed: break
    return G

def box(N):
    r = np.arange(-N, N + 1)
    P = np.array(np.meshgrid(r, r, r, indexing="ij")).reshape(3, -1).T
    # half space
    keep = (P[:, 0] > 0) | ((P[:, 0] == 0) & (P[:, 1] > 0)) | ((P[:, 0] == 0) & (P[:, 1] == 0) & (P[:, 2] > 0))
    return P[keep].astype(float)
BOX4, BOX8 = box(4), box(8)

def S(G, a, P=BOX4):
    Gr = reduce_gram(G)
    q = np.einsum("ni,ij,nj->n", P, Gr, P)
    return 2.0 * np.exp(-math.pi * a * q).sum()

def gram(p):
    B = np.array([[math.exp(p[0]), 0, 0], [p[2], math.exp(p[1]), 0], [p[3], p[4], math.exp(-p[0] - p[1])]])
    return B @ B.T

def E(p, a, mode, P=BOX4):
    G = gram(p)
    if mode == "single": return S(G, a, P)
    return S(G, a, P) + S(np.linalg.inv(G), a, P)

def S_ld(G, a):
    """same sum in numpy longdouble on the box N = 8 (G given in longdouble, reduced in longdouble)."""
    G = np.array(G, dtype=np.longdouble)
    for _ in range(60):
        ch = False
        for i in range(3):
            for j in range(3):
                if i == j: continue
                m = np.rint(G[i, j] / G[j, j])
                if m != 0:
                    U = np.eye(3, dtype=np.longdouble); U[i, j] = -m
                    G = U @ G @ U.T; ch = True
        if not ch: break
    P = BOX8.astype(np.longdouble)
    q = np.einsum("ni,ij,nj->n", P, G, P)
    return 2 * np.exp(-np.pi * np.longdouble(a) * q).sum()

def inv_ld(G):
    G = np.array(G, dtype=np.longdouble)
    c = np.empty((3, 3), dtype=np.longdouble)
    for i in range(3):
        for j in range(3):
            r = [x for x in range(3) if x != i]; s_ = [x for x in range(3) if x != j]
            c[j, i] = (-1) ** (i + j) * (G[r[0], s_[0]] * G[r[1], s_[1]] - G[r[0], s_[1]] * G[r[1], s_[0]])
    det = G[0, 0] * c[0, 0] + G[0, 1] * c[1, 0] + G[0, 2] * c[2, 0]
    return c / det

def gram_ld(p):
    p = np.array(p, dtype=np.longdouble); o = np.longdouble(0)
    B = np.array([[np.exp(p[0]), o, o], [p[2], np.exp(p[1]), o], [p[3], p[4], np.exp(-p[0] - p[1])]], dtype=np.longdouble)
    return B @ B.T

def E_ld(p, a, mode):
    G = gram_ld(p)
    return float(S_ld(G, a)) if mode == "single" else float(S_ld(G, a) + S_ld(inv_ld(G), a))

def bct_ld(A, C):
    A, C = np.longdouble(A), np.longdouble(C)
    return np.array([[A, 0, A/2], [0, A, A/2], [A/2, A/2, A/2 + C/4]], dtype=np.longdouble)

def bct(A, C):
    return np.array([[A, 0, A/2], [0, A, A/2], [A/2, A/2, A/2 + C/4]])
t = 2 ** (1/3)
REF = {"BCC": bct(t*t, t*t), "FCC": bct(t, 2*t), "mcc": bct(math.sqrt(2), 2.0)}

def shells(G, k=14):
    Gr = reduce_gram(G); q = np.sort(np.einsum("ni,ij,nj->n", BOX8, Gr, BOX8))[:k // 2]
    return q

def classify(G, sym=True):
    """nearest reference by the 7 shortest +-pairs of L and of L^* (isometry invariants); returns (name, distance)."""
    sig = np.concatenate([shells(G), shells(np.linalg.inv(G))])
    best = None
    for n, R in REF.items():
        for RR in ((R, np.linalg.inv(R)) if sym else (R,)):
            d = np.abs(sig - np.concatenate([shells(RR), shells(np.linalg.inv(RR))])).max()
            nm = n
            if best is None or d < best[1]: best = (nm, d)
    return best

def run(mode, a, nstart, rng):
    def f(p):
        try:
            v = E(p, a, mode)
            return math.log(v) if (v > 0 and np.isfinite(v)) else 1e3
        except Exception:
            return 1e3
    res = []
    for s in range(nstart):
        p0 = rng.normal(0, 0.45, 5)
        r = minimize(f, p0, method="BFGS", options={"gtol": 1e-9, "maxiter": 400})
        r = minimize(f, r.x, method="Nelder-Mead", options={"xatol": 1e-11, "fatol": 1e-15, "maxiter": 4000, "maxfev": 4000})
        res.append((E_ld(r.x, a, mode), r.x))
    return res

if __name__ == "__main__":
    mode, nstart, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    rng = np.random.default_rng(seed)
    alist = [float(x) for x in sys.argv[4].split(",")]
    out = {}
    for a in alist:
        t0 = time.time()
        tl = np.longdouble(2) ** (np.longdouble(1) / 3)
        REFL = {"BCC": bct_ld(tl*tl, tl*tl), "FCC": bct_ld(tl, 2*tl), "mcc": bct_ld(np.sqrt(np.longdouble(2)), 2)}
        ref = {n: float(S_ld(G, a) + S_ld(inv_ld(G), a)) if mode == "mix" else float(S_ld(G, a)) for n, G in REFL.items()}
        res = run(mode, a, nstart, rng)
        vals = np.array([r[0] for r in res])
        ib = int(vals.argmin()); Gb = gram(res[ib][1]); cl = classify(Gb, mode == "mix")
        base = "mcc" if mode == "mix" else "FCC"
        rel = (vals.min() - ref[base]) / ref[base]
        # distinct local minima (by value, relative 1e-7)
        distinct = []
        for v, p in sorted(res, key=lambda r: r[0]):
            if not distinct or abs(v - distinct[-1][0]) > 1e-7 * abs(v):
                c = classify(gram(p), mode == "mix"); distinct.append([v, 1, c[0], float(c[1])])
            else: distinct[-1][1] += 1
        print(f"[{mode}] a={a}: refs " + ", ".join(f"{n}={v:.12e}" for n, v in ref.items()))
        print(f"    best = {vals.min():.12e}  (best - {base})/{base} = {rel:.3e}; nearest reference: {cl[0]} (shell distance {cl[1]:.2e}); {time.time()-t0:.0f}s")
        for d in distinct[:6]:
            print(f"    local min value {d[0]:.12e}  hits {d[1]:3d}  nearest {d[2]} (dist {d[3]:.2e})  rel to {base}: {(d[0]-ref[base])/ref[base]:.3e}")
        out[str(a)] = {"ref": ref, "best": float(vals.min()), "rel_to_" + base: float(rel), "nearest": cl[0], "dist": float(cl[1]),
                       "distinct": distinct[:10], "best_gram": reduce_gram(Gb).tolist()}
        sys.stdout.flush()
    json.dump(out, open(f"it07_{mode}_seed{seed}_{sys.argv[4].replace(",", "_")}.json", "w"), indent=1)
