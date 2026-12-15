"""Shared float helpers for F12-H1 (Tier X). Lattices of covolume one in R^3.
Parametrisation P = (t2, t3, a, b, c): Gram matrix
  G = [[1, t2, t3], [t2, a + t2^2, c + t2 t3], [t3, c + t2 t3, b + t3^2]],  det G = D = a b - c^2
(v1 of squared norm 1, the projection of the lattice on v1-perp has Gram [[a, c], [c, b]]).
N(L) = min_x x^T G x / D^(1/3),  N(L*) = min_y y^T G^{-1} y * D^(1/3)  (scale-invariant).
"""
import numpy as np, itertools
R = 3
VEC = np.array([v for v in itertools.product(range(-R, R + 1), repeat=3)
                if v != (0, 0, 0) and (v > (0, 0, 0))], dtype=float)   # one of each +-pair
M0 = (1 + 2 ** 0.5) / 2

def gram(P):
    t2, t3, a, b, c = [P[..., i] for i in range(5)]
    G = np.empty(P.shape[:-1] + (3, 3))
    G[..., 0, 0] = 1; G[..., 0, 1] = G[..., 1, 0] = t2; G[..., 0, 2] = G[..., 2, 0] = t3
    G[..., 1, 1] = a + t2 * t2; G[..., 1, 2] = G[..., 2, 1] = c + t2 * t3; G[..., 2, 2] = b + t3 * t3
    return G, a * b - c * c

def NNs(P):
    """returns N(L), N(L*) (float, enumeration over |x_i| <= R)"""
    G, D = gram(P)
    Gi = np.linalg.inv(G)
    q = np.einsum('vi,...ij,vj->...v', VEC, G, VEC).min(-1)
    qs = np.einsum('vi,...ij,vj->...v', VEC, Gi, VEC).min(-1)
    return q / np.cbrt(D), qs * np.cbrt(D)

# BCT arc, t = c/a in [1, sqrt2]:  N = (2/t)^(2/3) (1/2 + t^2/4),  N* = (t/2)^(2/3) (1 + 1/t^2)
def arcN(t):  return (2 / t) ** (2 / 3) * (0.5 + t * t / 4)
def arcNs(t): return (t / 2) ** (2 / 3) * (1 + 1 / (t * t))
_T = np.linspace(1, 2 ** 0.5, 200001)
_AN, _ANS = arcN(_T), arcNs(_T)
def arc_excess(N, Ns):
    """N* minus the arc value of N* at the arc point with the same N (N clipped to the arc range).
    > 0 means: not dominated by the arc."""
    return Ns - np.interp(np.clip(N, _AN[0], _AN[-1]), _AN, _ANS)
