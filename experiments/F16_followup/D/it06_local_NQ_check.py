"""it06 [X]: local check around Lambda_5's exact A5^3-cone point (lam0): perturb lam within the simplex and
see whether N(Q(lam)) = N(P(lam)^-1) can exceed 4.9 nearby (quick, non-exhaustive; complements it05)."""
import sys
import numpy as np
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
from common import perfect_forms, min_vectors, fincke_pohst

G = perfect_forms(5)["A5^3"]
_, S = min_vectors(G)
dy = np.array([np.outer(v, v).astype(float) for v in S])
m = len(dy)
lam0 = np.array([3 / 35] * 10 + [1 / 35] * 5)
P0 = np.tensordot(lam0, dy, axes=1)
Q0 = np.linalg.inv(P0)
N0 = fincke_pohst(Q0, min(np.diag(Q0)))[0][0]
print("N(Q(lam0)) =", N0, "(expect 4.9)")

rng = np.random.default_rng(3)
best = N0
worst_P = None
for scale in [1e-3, 1e-2, 3e-2, 0.1]:
    hits = 0
    for _ in range(2000):
        d = rng.normal(size=m) * scale
        lam = lam0 + d - d.mean()  # keep sum = 1
        if (lam < 0).any():
            continue
        P = np.tensordot(lam, dy, axes=1)
        try:
            if np.linalg.eigvalsh(P).min() < 1e-9:
                continue
            Q = np.linalg.inv(P)
            Nq = fincke_pohst(Q, min(np.diag(Q)))[0][0]
        except Exception:
            continue
        if Nq > best:
            best = Nq
            hits += 1
    print(f"scale={scale}: best N(Q) so far = {best:.6f}  (hits this scale: {hits})")
print("final best N(Q) found near lam0 =", best, " vs N(Q(lam0))=4.9")
