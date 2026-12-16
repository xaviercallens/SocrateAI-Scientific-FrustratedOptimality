r"""it10 [X]: shells of the best end-point of it08 (L* = P(lam) normalised, L = its inverse) up to norm 2.7,
compared with Lambda_5 (shells (7/5,20),(8/5,10),(2,20),(13/5,10) for L and L*, F13-T2 VERIFY V1)."""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import perfect_forms, min_vectors, fincke_pohst
for name in sys.argv[1:]:
    G = perfect_forms(5)[name]
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    lam = np.load(f"scratch/it08_{name}_s{11 if name == 'A5^3' else 12}_best.npy")
    P = np.tensordot(lam, dy, axes=1)
    P = P / np.linalg.det(P) ** 0.2
    for lab, M in [("L*", P), ("L", np.linalg.inv(P))]:
        sv = fincke_pohst(M, 2.7)
        vals = np.round([2 * 0 + q for q, z in sv], 6)
        u, c = np.unique(vals, return_counts=True)
        print(name, lab, [(float(a), 2 * int(b)) for a, b in zip(u, c)])
