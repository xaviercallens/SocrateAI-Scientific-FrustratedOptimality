"""it03: local ascent done properly for a nonsmooth max-min: epigraph form
   max tau  s.t.  x^T G x / D^(1/3) >= tau (all x in VEC),  y^T G^-1 y D^(1/3) - s >= tau (all y in VEC)
solved by SLSQP from random starts, for a grid of s. Tier X."""
import numpy as np, sys, json, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from scipy.optimize import minimize
warnings.filterwarnings('ignore')
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
nstart = int(sys.argv[2]) if len(sys.argv) > 2 else 150
def allq(P):
    G, D = gram(P); Gi = np.linalg.inv(G); cb = np.cbrt(D)
    return np.einsum('vi,ij,vj->v', VEC, G, VEC) / cb, np.einsum('vi,ij,vj->v', VEC, Gi, VEC) * cb
def run(s, P0):
    def cons(z):
        q, qs = allq(z[:5]); return np.concatenate([q - z[5], qs - s - z[5]])
    z0 = np.append(P0, min(allq(P0)[0].min(), allq(P0)[1].min() - s))
    r = minimize(lambda z: -z[5], z0, jac=lambda z: np.array([0, 0, 0, 0, 0, -1.]), method='SLSQP',
                 constraints=[dict(type='ineq', fun=cons)],
                 bounds=[(-.7, .7), (-.7, .7), (.3, 2), (.3, 3), (-1, 1), (0, 2)], options=dict(maxiter=300, ftol=1e-15))
    P = r.x[:5]
    if P[2] * P[3] - P[4] ** 2 < 0.05: return None
    N, Ns = NNs(P[None]); return float(N[0]), float(Ns[0]), P
SG = [0.0, -0.08, -0.0694, -0.06, -0.05, -0.04, -0.03, -0.02, -0.01, -0.005, 0.005, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.0694, 0.08]
cnt_a = cnt_b = 0; gexc = -9; nrun = 0
T = np.linspace(1, 2 ** .5, 400001)
for s in SG:
    res = []
    for i in range(nstart):
        P0 = np.array([rng.uniform(-.5, .5), rng.uniform(-.5, .5), rng.uniform(.6, 1.3), 0, 0])
        P0[3] = P0[2] * rng.uniform(1, 1.6); P0[4] = P0[2] * rng.uniform(-.5, .5)
        o = run(s, P0)
        if o is None: continue
        nrun += 1; N, Ns, P = o; e = float(arc_excess(N, Ns))
        cnt_a += (min(N, Ns) > M0 + 1e-9); cnt_b += (e > 1e-9); gexc = max(gexc, e)
        res.append((min(N, Ns - s), N, Ns, e, P.tolist()))
    res.sort(key=lambda r: -r[0])
    Fa = np.minimum(arcN(T), arcNs(T) - s); k = Fa.argmax()
    F = np.array([r[0] for r in res])
    rec = dict(s=s, best_F=res[0][0], arc_best_F=float(Fa[k]), arc_t=float(T[k]), N=res[0][1], Ns=res[0][2],
               excess_of_best=res[0][3], n_ok=len(res), frac_at_best_1e8=float((F > F[0] - 1e-8).mean()),
               local_values=sorted(set(np.round(F, 6).tolist()), reverse=True)[:6], P=res[0][4])
    print(json.dumps(rec), flush=True)
print(json.dumps(dict(n_runs=nrun, counter_a=int(cnt_a), counter_b=int(cnt_b), max_arc_excess=gexc, M0=M0)))
