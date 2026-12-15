"""it01: >= 1e6 random lattices, count counterexamples to (a) and (b). Tier X."""
import numpy as np, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from common import _AN, _ANS
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
ntot = 0; best = -1; bestP = None; cnt_a = 0; cnt_b = 0; maxexc = -9; excP = None
assert np.all(np.diff(_AN) > 0) and np.all(np.diff(_ANS) < 0)
for chunk in range(60):
    n = 20000
    P = np.empty((n, 5))
    P[:, 0] = rng.uniform(-.5, .5, n); P[:, 1] = rng.uniform(-.5, .5, n)
    P[:, 2] = rng.uniform(0.6, 1.3, n); P[:, 3] = P[:, 2] * rng.uniform(1.0, 1.6, n)
    P[:, 4] = P[:, 2] * rng.uniform(-.5, .5, n)
    N, Ns = NNs(P); m = np.minimum(N, Ns); e = arc_excess(N, Ns)
    ntot += n; cnt_a += int((m > M0 + 1e-9).sum()); cnt_b += int((e > 1e-9).sum())
    i = m.argmax()
    if m[i] > best: best, bestP = m[i], P[i].tolist()
    j = e.argmax()
    if e[j] > maxexc: maxexc, excP = e[j], (P[j].tolist(), N[j], Ns[j])
print(json.dumps(dict(n=ntot, counter_a=cnt_a, counter_b=cnt_b, best_minNN=best, M0=M0, bestP=bestP,
                      max_arc_excess=maxexc, excP=excP)))
