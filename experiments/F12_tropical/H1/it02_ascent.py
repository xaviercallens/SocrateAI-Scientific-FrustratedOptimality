"""it02: local ascent (vectorised random hill-climb, nonsmooth objective) of F_s = min(N, N* - s) for a grid of s.
s = 0 tests (a); the grid of s traces the Pareto front and tests (b). Tier X."""
import numpy as np, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
npop = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
iters = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
def start(n):
    P = np.empty((n, 5))
    P[:, 0] = rng.uniform(-.5, .5, n); P[:, 1] = rng.uniform(-.5, .5, n)
    P[:, 2] = rng.uniform(0.6, 1.3, n); P[:, 3] = P[:, 2] * rng.uniform(1.0, 1.6, n)
    P[:, 4] = P[:, 2] * rng.uniform(-.5, .5, n)
    return P
def valid(P): return (P[:, 2] > 0.2) & (P[:, 2] * P[:, 3] - P[:, 4] ** 2 > 0.05)
out = []; neval = 0; cnt_a = 0; cnt_b = 0; gmaxexc = -9; gbest = -9
for s in [0.0, -0.08, -0.0694, -0.05, -0.03, -0.015, -0.005, 0.005, 0.015, 0.03, 0.05, 0.0694, 0.08]:
    P = start(npop); N, Ns = NNs(P); F = np.minimum(N, Ns - s); step = np.full(npop, 0.05)
    for it in range(iters):
        Q = P + step[:, None] * rng.standard_normal((npop, 5)) * (rng.random((npop, 5)) < 0.6)
        ok = valid(Q); Q[~ok] = P[~ok]
        N2, Ns2 = NNs(Q); F2 = np.minimum(N2, Ns2 - s); neval += npop
        m = np.minimum(N2, Ns2); e = arc_excess(N2, Ns2)
        cnt_a += int((m > M0 + 1e-9).sum()); cnt_b += int((e > 1e-9).sum())
        gmaxexc = max(gmaxexc, e.max()); gbest = max(gbest, m.max())
        acc = F2 > F
        P[acc] = Q[acc]; F[acc] = F2[acc]; N[acc] = N2[acc]; Ns[acc] = Ns2[acc]
        step = np.where(acc, step * 1.3, step * 0.93); step = np.clip(step, 1e-9, 0.2)
    i = F.argmax()
    # arc optimum of F_s
    Fa = np.minimum(arcN(_T := np.linspace(1, 2 ** .5, 400001)), arcNs(_T) - s); k = Fa.argmax()
    rec = dict(s=s, best_F=float(F[i]), arc_best_F=float(Fa[k]), arc_t=float(_T[k]), N=float(N[i]), Ns=float(Ns[i]),
               excess_of_best=float(arc_excess(N[i], Ns[i])), frac_within_1em6=float((F > F[i] - 1e-6).mean()),
               n_distinct_local=int(len(np.unique(np.round(F, 5)))), P=P[i].tolist())
    out.append(rec); print(json.dumps(rec), flush=True)
print(json.dumps(dict(n_evals=neval, counter_a=cnt_a, counter_b=cnt_b, global_best_minNN=gbest, M0=M0,
                      global_max_arc_excess=gmaxexc)))
