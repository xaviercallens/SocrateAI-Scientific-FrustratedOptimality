"""Verifier: mcc dynamical matrix D(q) = sum_{l != 0} Phi(l)(1 - cos 2 pi q.l) computed fully in REAL space
(narrow and wide Gaussians, no Poisson), python-flint arb midpoints + mpmath eigsy. Truncation |l|^2 < R2w with
R2w chosen so dropped wide terms < 1e-(dps) [X: no tail ball]. Compares with phonon.py's Schur ratio m3/m2."""
import sys, json, itertools, math
from flint import arb, ctx
import mpmath as mp
a = float(sys.argv[1]); dps = int(sys.argv[2]); ctx.prec = int(dps * 3.4) + 20; mp.mp.dps = dps
PI = arb.pi(); A4 = arb(2).root(4); S2 = arb(2).sqrt(); aa = arb(a)
B = [[A4, arb(0), arb(0)], [arb(0), A4, arb(0)], [A4 / 2, A4 / 2, S2 / 2]]
R2w = (dps + 10) * math.log(10) * a / math.pi
nb = int(math.sqrt(R2w) * 1.2) + 2          # mcc: |n_c| <= |x| * ||col of B^-1||, col norms <= 1.1
pts = []
for n in itertools.product(range(-nb, nb + 1), repeat=3):
    if not any(n): continue
    x = [n[0] * B[0][c] + n[1] * B[1][c] + n[2] * B[2][c] for c in range(3)]
    r2 = x[0] * x[0] + x[1] * x[1] + x[2] * x[2]
    if r2.mid() > R2w: continue
    en = (-PI * aa * r2).exp(); ew = aa ** arb(-1.5) * (-PI * r2 / aa).exp()
    c1 = en * 4 * PI ** 2 * aa ** 2 + ew * 4 * PI ** 2 / aa ** 2
    c0 = en * 2 * PI * aa + ew * 2 * PI / aa
    pts.append((x, c1, c0))
Bs = mp.matrix([[float(0)] * 3] * 3)
Bm = mp.matrix([[mp.mpf(B[r][c].mid().str(dps + 5, radius=False)) for c in range(3)] for r in range(3)])
G = (Bm ** -1).T
def D(t):
    q = [arb(sum(mp.mpf(t[r]) * G[r, c] for r in range(3)).__str__()) if False else None for c in range(3)]
    qq = [sum(t[r] * G[r, c] for r in range(3)) for c in range(3)]
    q = [arb(mp.nstr(v, dps + 5)) for v in qq]
    M = [[arb(0)] * 3 for _ in range(3)]
    for x, c1, c0 in pts:
        w = 1 - (2 * PI * (q[0] * x[0] + q[1] * x[1] + q[2] * x[2])).cos()
        for i in range(3):
            for j in range(i, 3):
                M[i][j] += w * (c1 * x[i] * x[j] - (c0 if i == j else 0))
    return mp.matrix([[mp.mpf(M[min(i, j)][max(i, j)].mid().str(dps, radius=False)) for j in range(3)] for i in range(3)])
scale = mp.exp(-mp.pi * a * (1 + mp.sqrt(2)) / 2)
tests = [("grid", [mp.mpf(1) / 16, 0, 0]), ("grid", [0, mp.mpf(1) / 16, mp.mpf(1) / 16]), ("grid", [mp.mpf(15) / 16, mp.mpf(1) / 16, mp.mpf(15) / 16]),
         ("grid", [mp.mpf(1) / 2, mp.mpf(1) / 2, mp.mpf(1) / 2]),
         ("offgrid", [mp.mpf("0.0371"), mp.mpf("0.0123"), mp.mpf("0.9911")]), ("offgrid", [mp.mpf("0.3141"), mp.mpf("0.2718"), mp.mpf("0.5772")]),
         ("offgrid", [mp.mpf("0.03125"), 0, 0]), ("nearGamma", [mp.mpf("1e-3"), mp.mpf("2e-3"), mp.mpf("-1.5e-3")])]
for kind, t in tests:
    M = D(t)
    E = sorted(mp.eigsy(M)[0][i] for i in range(3))
    m2 = M[0, 0] * M[1, 1] - M[0, 1] ** 2; m3 = mp.det(M)
    print(json.dumps(dict(a=a, kind=kind, t=[mp.nstr(x, 6) for x in t], npts=len(pts), eig_min_over_scale=mp.nstr(E[0] / scale, 10),
                          eigs=[mp.nstr(e, 6) for e in E], schur_over_scale=mp.nstr(m3 / m2 / scale, 10))), flush=True)
