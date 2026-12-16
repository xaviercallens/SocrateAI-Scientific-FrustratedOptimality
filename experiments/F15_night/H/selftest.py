"""F15-H self-tests of arbleaf.py: jets vs finite differences and vs closed forms, G^{-1} = adj G, controls for the
infeasibility and near-zone tests (known feasible forms must not be called infeasible; far forms not near)."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arbleaf import *

random.seed(5)
fails = 0
# 1. jets: value of X and G * I = identity; gradient/Hessian vs central differences (floats)
def Xf(p):
    X, _ = forms([arb(x) for x in p], order2=False)
    return [float(x.v.mid()) for x in X]
for t in range(50):
    p = [random.uniform(1.15, 1.5), random.uniform(1.2, 1.7), random.uniform(0, 0.6), random.uniform(0, 0.6), random.uniform(-0.6, 0.6)]
    X, d = forms([arb(x) for x in p], order2=True)
    G = [[X[0].v, X[3].v, X[4].v], [X[3].v, X[1].v, X[5].v], [X[4].v, X[5].v, X[2].v]]
    I = [[X[6].v, X[9].v, X[10].v], [X[9].v, X[7].v, X[11].v], [X[10].v, X[11].v, X[8].v]]
    for i in range(3):
        for j in range(3):
            s = sum((G[i][k] * I[k][j] for k in range(3)), arb(0))
            if not abs(s - (1 if i == j else 0)) < 1e-30:
                fails += 1
    det = arb_mat(G).det()
    if not abs(det - 1) < 1e-30:
        fails += 1
    eps = 1e-5
    for j in range(5):
        pp = list(p); pm = list(p); pp[j] += eps; pm[j] -= eps
        fp, fm = Xf(pp), Xf(pm)
        for l in range(12):
            fd = (fp[l] - fm[l]) / (2 * eps)
            if abs(fd - float(X[l].g[j].mid())) > 1e-6:
                fails += 1
    eps = 1e-4
    for k, (i, j) in enumerate(PAIRS):
        def f2(si, sj):
            q = list(p); q[i] += si * eps; q[j] += sj * eps
            return Xf(q)
        a1, a2, a3, a4 = f2(1, 1), f2(1, -1), f2(-1, 1), f2(-1, -1)
        for l in range(12):
            fd = (a1[l] - a2[l] - a3[l] + a4[l]) / (4 * eps * eps)
            if abs(fd - float(X[l].h[k].mid())) > 1e-4:
                fails += 1
print("jet / inverse / determinant checks: failures", fails)
# 2. Phi* two formulas agree
for a in [10.79296875, 12.5, 16.0, 20.0, 24.0]:
    A = arb(fq(a))
    if not (phistar(A).overlaps(phistar_bct(A))):
        print("phistar mismatch", a); fails += 1
# 3. mcc representatives (Minkowski reduced, from the near-zone charts: G = C^{-T} C^{-1}) are feasible and near
cnt_inf, cnt_near = 0, 0
for C in CHARTS:
    Cf = arb_mat(C)
    Ci = Cf.inv()
    G = Ci * Ci.transpose()
    p = [float(G[0, 0].mid()), float(G[1, 1].mid()), float(G[0, 1].mid()), float(G[0, 2].mid()), float(G[1, 2].mid())]
    # a tiny dyadic box around p
    lo = tuple(math.floor(x * 2**20) / 2**20 for x in p)
    hi = tuple(l + 2**-20 for l in lo)
    if infeasible_exact(lo, hi):
        cnt_inf += 1
    if near_ok(lo, hi):
        cnt_near += 1
    far = tuple(x + 0.05 for x in lo), tuple(x + 0.05 for x in hi)
    if near_ok(*far):
        print("far box called near", far); fails += 1
print("mcc rep boxes: called infeasible", cnt_inf, "(must be 0); near", cnt_near, "of", len(CHARTS))
# FCC / BCC reduced Gram matrices (scaled to det 1) must not be infeasible
for name, G in [("FCC", [[2, 1, 1], [1, 2, 1], [1, 1, 2]]), ("BCC", [[3, -1, -1], [-1, 3, -1], [-1, -1, 3]])]:
    det = arb_mat([[arb(x) for x in r] for r in G]).det()
    s = 1 / det.root(3)
    Gs = [[float((x * s).mid()) for x in r] for r in G]
    # reduced representative with g12, g13 >= 0 : flip signs of basis vectors if needed
    p = [Gs[0][0], Gs[1][1], abs(Gs[0][1]), abs(Gs[0][2]), Gs[1][2] * (1 if Gs[0][1] * Gs[0][2] >= 0 else -1)]
    lo = tuple(math.floor(x * 2**20) / 2**20 for x in p)
    hi = tuple(l + 2**-20 for l in lo)
    r = infeasible_exact(lo, hi)
    print(name, "p =", [round(x, 6) for x in p], "infeasible:", r)
    if r:
        fails += 1
print("TOTAL failures", fails)
