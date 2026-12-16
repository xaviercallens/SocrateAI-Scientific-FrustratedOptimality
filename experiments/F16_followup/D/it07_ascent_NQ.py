"""it07 [X]: targeted ascent (greedy hill-climb + basin hopping) maximising N(Q(lam)) = N(P(lam)^-1) over the
simplex of a perfect cone, to test (not prove) the conjecture N(Q(lam)) <= 49/10 globally on the A5^3 cone
(it06 found this is a LOCAL max at Lambda_5's point; this checks more broadly, many restarts, bigger steps)."""
import sys, time
import numpy as np
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
from common import perfect_forms, min_vectors, fincke_pohst


def NQ(lam, dy):
    P = np.tensordot(lam, dy, axes=1)
    try:
        if np.linalg.eigvalsh(P).min() < 1e-9:
            return -1.0
        Q = np.linalg.inv(P)
        return fincke_pohst(Q, min(np.diag(Q)))[0][0]
    except Exception:
        return -1.0


def hillclimb(lam0, dy, rng, steps=400, scale0=0.05):
    lam = lam0.copy()
    val = NQ(lam, dy)
    scale = scale0
    for i in range(steps):
        d = rng.normal(size=len(lam)) * scale
        cand = lam + d - d.mean()
        if (cand < 0).any():
            continue
        v = NQ(cand, dy)
        if v > val:
            lam, val = cand, v
        else:
            scale *= 0.995
    return lam, val


def run(name, n_restarts=40, seed=0):
    G = perfect_forms(5)[name]
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    m = len(dy)
    rng = np.random.default_rng(seed)
    best_val, best_lam = -1, None
    t0 = time.time()
    for r in range(n_restarts):
        alpha = rng.choice([0.2, 0.5, 1.0, 2.0, 5.0])
        lam0 = rng.dirichlet(np.ones(m) * alpha)
        lam, val = hillclimb(lam0, dy, rng)
        if val > best_val:
            best_val, best_lam = val, lam
    dt = time.time() - t0
    print(f"{name}: {n_restarts} random-start hill-climbs, best N(Q) = {best_val:.8f}  [{dt:.1f}s]")
    return best_val, best_lam


if __name__ == "__main__":
    name = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    best_val, best_lam = run(name, n, seed)
    np.save(f"scratch/it07_{name}_best.npy", best_lam)
