"""float probe (Tier X) of criterion (N) of F12-H4 Lemma 5 at a0 on rays z = s * dir: prints min over s of (LHS - RHS)/sum X_k^2."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near_bb import setup, phi, Ttilde
from common import *
a0 = float(sys.argv[1]); t0 = math.pi * a0
Xz, M, scale = setup(); cl = Ttilde(a0) / (16 * t0)
p = (2 - S2) / 4
def lhs_rhs(z):
    sig = (abs(z[0]) / p + math.sqrt(4 * z[1] ** 2 + 4 * z[2] ** 2 + 2 * S2 * (z[3] ** 2 + z[4] ** 2))) / t0
    ph = float(phi(np.array([sig]))[0])
    fro2 = 1.5 * z[0] ** 2 / p ** 2 + 4 * z[1] ** 2 + 4 * z[2] ** 2 + 2 * S2 * (z[3] ** 2 + z[4] ** 2)
    X = Xz @ z; f = X - ph / t0 * np.array([np.sum((z @ M[k]) ** 2) for k in range(8)])
    return np.exp(f).sum() / 8 - 1 - cl * ph * fro2, np.sum(X ** 2)
rng = np.random.default_rng(0)
dirs = [np.eye(5)[i] for i in range(5)] + [-np.eye(5)[0]] + [rng.normal(size=5) for _ in range(200)]
worst = []
for d in dirs:
    d = d / np.max(np.abs(d))
    vals = [lhs_rhs(s * d) for s in np.linspace(0.005, float(sys.argv[2]), 60)]
    worst.append((min(v[0] / v[1] for v in vals), d.round(2).tolist()))
worst.sort()
for w in worst[:6]: print(f"{w[0]:+.4e}", w[1])
