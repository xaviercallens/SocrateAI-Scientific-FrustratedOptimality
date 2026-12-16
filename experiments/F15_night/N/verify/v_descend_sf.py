"""Verifier: descend from a refined k=2 configuration in mpmath with a fixed finite-difference Hessian as
preconditioner (saddle-free: abs of eigenvalues; pseudo-inverse on modes with |eig| > 1e-4 m) and a backtracking line search. Reports the energy and
whether 2c tends to an integer vector (k = 2: lattice iff 2c in Z^3). [X]"""
import sys, json, pickle, mpmath as mp
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from v_energy import load, m_poisson, R2_for, setup, mcc
a = float(sys.argv[1]); mp.mp.dps = int(sys.argv[3]); iters = int(sys.argv[5]) if len(sys.argv) > 5 else 30
Bf, P, q, d = load(sys.argv[2]); k = len(P); assert k == 2
th = [mp.mpf(x) for row in Bf for x in row] + [mp.mpf(P[1][c]) / q + (mp.mpf(d[1][c]) if d else 0) for c in range(3)]
n = len(th); R2 = R2_for(a, mp.mp.dps)
Bm, sm = setup(mcc(), [[0, 0, 0]], 1, None); mM = m_poisson(a, Bm, sm, R2)
def f(t):
    B = mp.matrix([t[0:3], t[3:6], t[6:9]]); B = B * mp.cbrt(k / abs(mp.det(B)))
    return m_poisson(a, B, [[mp.mpf(0)] * 3, t[9:12]], R2)
pk = pickle.load(open(sys.argv[4], "rb"))
H = mp.matrix([[mp.mpf(x) for x in row] for row in pk["H"]]); m0 = f(th)
E, Q = mp.eigsy(H / m0); nz = [i for i in range(n) if abs(E[i]) > mp.mpf("1e-4")]
h = mp.mpf("1e-12")
cur = m0
print(json.dumps(dict(it=0, gap_rel=mp.nstr(cur / mM - 1, 10))), flush=True)
for it in range(1, iters + 1):
    g = []
    for i in range(n):
        tp = list(th); tp[i] += h; tm = list(th); tm[i] -= h
        g.append((f(tp) - f(tm)) / (2 * h) / m0)
    proj = [sum(Q[c, i] * g[c] for c in range(n)) for i in nz]
    step = [sum(-Q[r, i] * proj[j] / abs(E[i]) for j, i in enumerate(nz)) for r in range(n)]
    best = None
    for fr in ["1", "0.5", "0.25", "0.1", "0.03", "0.01", "0.003"]:
        t = [th[r] + mp.mpf(fr) * step[r] for r in range(n)]
        v = f(t)
        if best is None or v < best[0]:
            best = (v, t, fr)
    if best[0] >= cur:
        print(json.dumps(dict(it=it, stop="no decrease", gnorm=mp.nstr(max(abs(x) for x in g), 5))), flush=True); break
    cur, th = best[0], best[1]
    c = th[9:12]; frac2 = max(abs(2 * x - mp.nint(2 * x)) for x in c)
    print(json.dumps(dict(it=it, gap_rel=mp.nstr(cur / mM - 1, 10), fr=best[2], gnorm=mp.nstr(max(abs(x) for x in g), 5),
                          dist_2c_to_Z3=mp.nstr(frac2, 5), c=[mp.nstr(x, 10) for x in c])), flush=True)
B = mp.matrix([th[0:3], th[3:6], th[6:9]]); B = B * mp.cbrt(k / abs(mp.det(B)))
json.dump(dict(B=[[float(B[r, c]) for c in range(3)] for r in range(3)], P=[[0, 0, 0], [0, 0, 0]], q=1,
               d=[[0.0, 0.0, 0.0], [float(x) for x in th[9:12]]]), open(sys.argv[6], "w"))
