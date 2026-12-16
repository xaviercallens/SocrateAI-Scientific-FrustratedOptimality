"""it09 [X]: direct hill-climbing ascent of the RAW PRODUCT N(P(lam))*N(Q(lam)) (= normalised N(L)*N(L*)
exactly, det cancels) over the simplex of each perfect cone (D5, A5^3), independent of it05/it06/it07's
separate-factor exploration and of F15's SLSQP-based it08/V4. Many restarts, including seeded at the known
optima. Checks the kill (raw product > 49/25 = 1.96 + margin) with a fresh method."""
import sys, os, time
import numpy as np
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import perfect_forms, min_vectors, fincke_pohst


def raw_product(lam, dy):
    P = np.tensordot(lam, dy, axes=1)
    try:
        ev_min = np.linalg.eigvalsh(P).min()
        if ev_min < 1e-9:
            return -1.0
        Np = fincke_pohst(P, min(np.diag(P)))[0][0]
        Q = np.linalg.inv(P)
        Nq = fincke_pohst(Q, min(np.diag(Q)))[0][0]
        return Np * Nq
    except Exception:
        return -1.0


def hillclimb(lam0, dy, rng, steps=2500, scale0=0.15):
    lam = lam0.copy()
    val = raw_product(lam, dy)
    scale = scale0
    for i in range(steps):
        d = rng.normal(size=len(lam)) * scale
        cand = lam + d - d.mean()
        if (cand < 0).any():
            continue
        v = raw_product(cand, dy)
        if v > val:
            lam, val = cand, v
        else:
            scale *= 0.996
    return lam, val


for name, seed_file in [("A5^3", f"{F15D}/scratch/it08_A5^3_s11_best.npy"),
                         ("D5", f"{F15D}/scratch/it08_D5_s12_best.npy")]:
    G = perfect_forms(5)[name]
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    m = len(dy)
    rng = np.random.default_rng(2026)
    lam_seed = np.load(seed_file)
    best_val, best_lam = raw_product(lam_seed, dy), lam_seed
    t0 = time.time()
    for trial in range(25):
        lam, val = hillclimb(lam_seed, dy, rng)
        if val > best_val:
            best_val, best_lam = val, lam
    for trial in range(60):
        alpha = rng.choice([0.1, 0.3, 1.0, 3.0])
        lam0 = rng.dirichlet(np.ones(m) * alpha)
        lam, val = hillclimb(lam0, dy, rng)
        if val > best_val:
            best_val, best_lam = val, lam
    dt = time.time() - t0
    mm = np.sqrt(best_val)
    print(f"{name}: 85 restarts, best raw product N(P)*N(Q) = {best_val:.9f}  (=> min(N,N*) <= sqrt = {mm:.9f})  "
          f"target 49/25=1.96 (mm=1.4); kill margin = {1.96 + 1e-9 - best_val:.2e}  [{dt:.1f}s]")
