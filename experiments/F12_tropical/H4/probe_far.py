import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import far_bb as fb
from common import *
a0, Zt, Zp, rounds = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
t0 = math.pi * a0; eps0 = fb.eps_of(a0)
Dmax = (N0 - math.log(8 * (1 + eps0)) / t0) ** -3
up = lambda x: math.ceil(x * 64) / 64
R22, R33 = up(math.sqrt(fb.CM * Dmax)), up(fb.CM * Dmax)
lo = np.array([[1.0, 1.0, 0.0, 0.0, -R22 / 2]]); hi = np.array([[R22, R33, 0.5, 0.5, R22 / 2]])
VP, VD = fb.vec_list(1), fb.vec_list(2); CH = fb.charts()
p = (2 - S2) / 4; scale = np.array([p, S2 / 4, S2 / 2, 2 ** -0.25, 2 ** -0.25]); Zbox = np.array([Zt, Zp, Zp, Zp, Zp])
for it in range(rounds):
    code = fb.evaluate(lo, hi, t0, eps0, VP, VD, CH, Zbox, scale)
    lo, hi = lo[code == 0], hi[code == 0]
    j = np.argmax(hi - lo, axis=1); idx = np.arange(len(lo)); mid = (lo[idx, j] + hi[idx, j]) / 2
    lo2, hi2 = lo.copy(), hi.copy(); hi[idx, j] = mid; lo2[idx, j] = mid
    lo = np.concatenate([lo, lo2]); hi = np.concatenate([hi, hi2])
c = (lo + hi) / 2
print("open:", len(c)); np.set_printoptions(precision=4, suppress=True, linewidth=160)
print("coordinate ranges of open boxes: min", c.min(axis=0), "max", c.max(axis=0))
# classify open boxes: true float value at centre
def info(g):
    G = np.array([[1, g[2], g[3]], [g[2], g[0], g[4]], [g[3], g[4], g[1]]]); D = np.linalg.det(G)
    if D <= 0: return D, None, None
    Gi = np.linalg.inv(G)
    qp = np.sort(np.einsum('vi,ij,vj->v', VD, G, VD) / D ** (1 / 3))[:6]
    qd = np.sort(np.einsum('vi,ij,vj->v', VD, Gi, VD) * D ** (1 / 3))[:6]
    return D, qp, qd
rng = np.random.default_rng(0)
Ds = np.array([info(g)[0] for g in c[rng.choice(len(c), min(len(c), 3000), replace=False)]])
print("det at centres: quantiles", np.quantile(Ds, [0, .1, .5, .9, 1]))
for g in c[rng.choice(len(c), 8, replace=False)]:
    D, qp, qd = info(g); print(g, "D=%.4f" % D, "\n   primal", qp, "\n   dual  ", qd)
# diagnose individual open boxes
print("---- diagnosis, widths", (hi - lo)[0])
sel = rng.choice(len(c), 6, replace=False)
l, h = lo[sel], hi[sel]
(g22, g33, g12, g13, g23), D, A = fb.gram_quantities(l, h)
print("D natural interval:", np.c_[D.lo, D.hi])
import types
# re-run pieces of evaluate to get q bounds
code = fb.evaluate(l, h, t0, eps0, VP, VD, CH, Zbox, scale)
for b in range(len(sel)):
    g = c[sel[b]]; Dt, qp, qd = info(g)
    allq = np.sort(np.concatenate([np.sort(np.einsum('vi,ij,vj->v', VP, np.array([[1, g[2], g[3]], [g[2], g[0], g[4]], [g[3], g[4], g[1]]]), VP) / Dt ** (1 / 3)), qd]))[:8]
    print("centre", g, "true 8 smallest q:", allq, " centre value:", np.exp(t0 * (N0 - allq)).sum() / 8)
# distribution of centre margins over open boxes, and distance to the Bain arc / mcc charts
vals = []
for g in c[rng.choice(len(c), 1500, replace=False)]:
    G = np.array([[1, g[2], g[3]], [g[2], g[0], g[4]], [g[3], g[4], g[1]]]); Dt = np.linalg.det(G); Gi = np.linalg.inv(G)
    allq = np.sort(np.concatenate([np.einsum('vi,ij,vj->v', VP, G, VP) / Dt ** (1 / 3), np.einsum('vi,ij,vj->v', VD, Gi, VD) * Dt ** (1 / 3)]))[:8]
    vals.append([math.log(np.exp(t0 * (N0 - allq)).sum() / 8), allq[0], (allq < N0).sum(), Dt ** (-1 / 3)])
vals = np.array(vals)
print("log centre value quantiles:", np.quantile(vals[:, 0], [0, .05, .25, .5, .75, 1]))
print("smallest q quantiles:", np.quantile(vals[:, 1], [0, .25, .5, .75, 1]), " N(L)=1/D^(1/3) quantiles:", np.quantile(vals[:, 3], [0, .25, .5, .75, 1]))
print("number of pairs below N0: counts", np.bincount(vals[:, 2].astype(int)))
