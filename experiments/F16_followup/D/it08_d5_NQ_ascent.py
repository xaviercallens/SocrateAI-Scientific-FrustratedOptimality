import sys, os, time
import numpy as np
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import perfect_forms, min_vectors, fincke_pohst
from it07_ascent_NQ import NQ, hillclimb

G = perfect_forms(5)["D5"]
_, S = min_vectors(G)
dy = np.array([np.outer(v, v).astype(float) for v in S])
m = len(dy)
rng = np.random.default_rng(99)

# also check the it08 D5 best point directly (raw N(P)=0.393189, true m=1.390907)
lamD5 = np.load(f"{F15D}/scratch/it08_D5_s12_best.npy")
P = np.tensordot(lamD5, dy, axes=1)
Q = np.linalg.inv(P)
Np = fincke_pohst(P, min(np.diag(P)))[0][0]
Nq = fincke_pohst(Q, min(np.diag(Q)))[0][0]
print(f"D5 it08-best point: N(P)={Np:.6f}  N(Q)={Nq:.6f}  N(P)*N(Q)={Np*Nq:.6f}  (49/25=1.96 target, 2 is the generic cap)")

best_val, best_lam = NQ(lamD5, dy), lamD5
t0 = time.time()
for trial in range(30):
    lam, val = hillclimb(lamD5, dy, rng, steps=3000, scale0=0.2)
    if val > best_val:
        best_val, best_lam = val, lam
for trial in range(60):
    alpha = rng.choice([0.1, 0.3, 1.0, 3.0])
    lam0 = rng.dirichlet(np.ones(m) * alpha)
    lam, val = hillclimb(lam0, dy, rng, steps=3000, scale0=0.2)
    if val > best_val:
        best_val, best_lam = val, lam
dt = time.time() - t0
print(f"D5 cone: 90 restarts (30 seeded at it08-best, 60 random), 3000 steps, global max N(Q) found = {best_val:.8f}  [{dt:.1f}s]")
print("compare: A5^3 cone's global max N(Q) (Lambda_5) = 4.9 exactly")
np.save("scratch/it08_D5_NQbest.npy", best_lam)
