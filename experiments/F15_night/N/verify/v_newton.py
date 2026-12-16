"""Verifier: is a refined configuration a local minimum? Parameters: 9 entries of B (rescaled to density one inside)
and the fractional positions of points 1..k-1 (point 0 fixed). Expected zero modes: 3 rotations + 1 scale.
Gradient and Hessian by central differences in mpmath (dps 60). Output relative to m: g/m and eig(H)/m. [X]"""
import sys, json, mpmath as mp
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from v_energy import load, m_poisson, R2_for
a = float(sys.argv[1]); mp.mp.dps = int(sys.argv[3]) if len(sys.argv) > 3 else 60
h = mp.mpf(sys.argv[4]) if len(sys.argv) > 4 else mp.mpf("1e-8")
Bf, P, q, d = load(sys.argv[2]); k = len(P)
B0 = [mp.mpf(x) for row in Bf for x in row]
S0 = [mp.mpf(P[i][c]) / q + (mp.mpf(d[i][c]) if d else 0) for i in range(1, k) for c in range(3)]
th0 = B0 + S0; n = len(th0)
R2 = R2_for(a, mp.mp.dps)
def f(th):
    B = mp.matrix([th[0:3], th[3:6], th[6:9]])
    B = B * mp.cbrt(k / abs(mp.det(B)))
    s = [[mp.mpf(0)] * 3] + [th[9 + 3 * i: 12 + 3 * i] for i in range(k - 1)]
    return m_poisson(a, B, s, R2)
m0 = f(th0)
def at(i, di, j=None, dj=0):
    t = list(th0); t[i] += di
    if j is not None: t[j] += dj
    return f(t)
g = [(at(i, h) - at(i, -h)) / (2 * h) for i in range(n)]
H = mp.matrix(n, n)
fp = {}; fm = {}
for i in range(n):
    fp[i] = at(i, h); fm[i] = at(i, -h)
    H[i, i] = (fp[i] - 2 * m0 + fm[i]) / h ** 2
for i in range(n):
    for j in range(i + 1, n):
        v = (at(i, h, j, h) - at(i, h, j, -h) - at(i, -h, j, h) + at(i, -h, j, -h)) / (4 * h * h)
        H[i, j] = H[j, i] = v
E, Q = mp.eigsy(H / m0)
import pickle; pickle.dump(dict(g=[str(x) for x in g], H=[[str(H[i,j]) for j in range(n)] for i in range(n)], m0=str(m0)), open(sys.argv[2].split("/")[-1] + f".a{int(a)}.hess.pkl", "wb"))
gr = mp.matrix([gi / m0 for gi in g]); nz = [i for i in range(n) if abs(E[i]) > mp.mpf("1e-4")]
step = [sum(-Q[r, i] * sum(Q[c, i] * gr[c] for c in range(n)) / E[i] for i in nz) for r in range(n)]
newton = {}
for fr in ["1", "0.5", "0.1"]:
    newton[fr] = mp.nstr(f([th0[r] + mp.mpf(fr) * step[r] for r in range(n)]) / m0 - 1, 8)
nd = sum((sum(Q[c, i] * gr[c] for c in range(n))) ** 2 / E[i] for i in nz) / 2

ev = sorted([E[i] for i in range(n)])
out = dict(newton_rel_change=newton, newton_decrement_rel=mp.nstr(nd, 6), step_max=mp.nstr(max(abs(x) for x in step), 5), a=a, file=sys.argv[2], k=k, m=mp.nstr(m0, 20), grad_rel_max=mp.nstr(max(abs(x) for x in g) / m0, 5),
           hess_eig_rel=[mp.nstr(x, 6) for x in ev])
# descent probe along the most negative non-zero-mode direction, if any
imin = min(range(n), key=lambda i: E[i])
v = [Q[r, imin] for r in range(n)]
probe = {}
for t in ["1e-4", "1e-3", "1e-2", "3e-2", "1e-1"]:
    tt = mp.mpf(t)
    probe[t] = [mp.nstr(f([th0[r] + tt * v[r] for r in range(n)]) / m0 - 1, 6),
                mp.nstr(f([th0[r] - tt * v[r] for r in range(n)]) / m0 - 1, 6)]
out["probe_lowest_eigvec"] = probe
print(json.dumps(out))
