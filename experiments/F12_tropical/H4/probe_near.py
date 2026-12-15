"""float probe (Tier X): where does the polynomial first-shell bound Gamma_low fail? random sampling in the z-box."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
from near_bb import setup, phi, Ttilde
a0 = float(sys.argv[1]); Zt = float(sys.argv[2]); Zp = float(sys.argv[3])
t0 = math.pi * a0
Xz, M, scale = setup()
rng = np.random.default_rng(1)
n = 2_000_000
z = rng.uniform(-1, 1, (n, 5)) * np.array([Zt, Zp, Zp, Zp, Zp])
p = (2 - S2) / 4
sig = (np.abs(z[:, 0]) / p + np.sqrt(4 * z[:, 1] ** 2 + 4 * z[:, 2] ** 2 + 2 * S2 * (z[:, 3] ** 2 + z[:, 4] ** 2))) / t0
ph = phi(sig)
zM = np.einsum('ni,kij->nkj', z, M)
f = z @ Xz.T - (ph / t0)[:, None] * (zM ** 2).sum(axis=2)
G = np.exp(f).mean(axis=1)
zn = np.abs(z).max(axis=1)
bad = G <= 1
print(f"a0={a0}: fraction with Gamma_low<=1: {bad.mean():.4f}; sigma max {sig.max():.3f}")
if bad.any():
    zb = z[bad]
    print(" bad points: min |tau| =", np.abs(zb[:, 0]).min(), " min max-perp =", np.abs(zb[:, 1:]).max(axis=1).min())
    i = np.argmin(np.abs(zb).max(axis=1)); print(" bad point with smallest sup norm:", zb[i])
    # ratio statistic: log G / |z|^2 minimal directions
r = np.log(G) / (z ** 2).sum(axis=1)
i = np.argmin(r); print(" min log(G)/|z|^2 =", r[i], "at", z[i])
