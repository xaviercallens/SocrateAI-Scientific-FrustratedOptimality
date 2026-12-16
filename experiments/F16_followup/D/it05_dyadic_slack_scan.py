"""it05 [X]: is the generic dyadic-trace constant 5 (N(Q) <= 5/sum(lam)) ever close to tight when the
decomposition is restricted to the FIXED generator set S(Pi) of a perfect cone (not an arbitrary integer
decomposition)? At Lambda_5's exact A5^3-cone point we found N(Q)=49/10=4.9 (slack 1/10, it04). Sample lam
randomly over the simplex of each cone (sum lam=1) and record max N(Q(lam)) by float Fincke-Pohst, to see
whether 4.9 is close to the true supremum over the cone, or whether other points get much closer to 5
(which would rule out a cheap cone-specific sharpening of the dyadic step)."""
import sys
import numpy as np
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
from common import perfect_forms, min_vectors, fincke_pohst

rng = np.random.default_rng(7)
for name in ["A5^3", "D5"]:
    G = perfect_forms(5)[name]
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    m = len(dy)
    best = 0.0
    best_lam = None
    n_sing = 0
    for trial in range(4000):
        # mix of uniform-dirichlet and sparse (near-vertex / near-edge) samples
        alpha = rng.choice([0.1, 0.3, 1.0, 3.0])
        lam = rng.dirichlet(np.ones(m) * alpha)
        P = np.tensordot(lam, dy, axes=1)
        try:
            ev = np.linalg.eigvalsh(P)
            if ev.min() < 1e-6:
                n_sing += 1
                continue
            Q = np.linalg.inv(P)
            Nq = fincke_pohst(Q, min(np.diag(Q)))[0][0]
        except Exception:
            n_sing += 1
            continue
        if Nq > best:
            best, best_lam = Nq, lam
    print(f"{name}: over 4000 samples, max N(Q(lam)) = {best:.6f} (singular/near-sing skipped: {n_sing})")
    print(f"   (dyadic generic cap = 5; slack at this max = {5 - best:.6f}; Lambda_5's slack was 0.1 exactly)")
