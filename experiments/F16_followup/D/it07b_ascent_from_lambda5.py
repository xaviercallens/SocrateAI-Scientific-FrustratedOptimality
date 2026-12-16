import sys, time, os
import numpy as np
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import perfect_forms, min_vectors, fincke_pohst
from it07_ascent_NQ import NQ, hillclimb

G = perfect_forms(5)["A5^3"]
_, S = min_vectors(G)
dy = np.array([np.outer(v, v).astype(float) for v in S])
m = len(dy)
lam0 = np.array([3 / 35] * 10 + [1 / 35] * 5)
rng = np.random.default_rng(42)
best_val, best_lam = NQ(lam0, dy), lam0
t0 = time.time()
# many restarts seeded at lam0 with big steps/long budget, plus a batch of pure-random big-budget restarts
for trial in range(30):
    lam, val = hillclimb(lam0, dy, rng, steps=3000, scale0=0.2)
    if val > best_val:
        best_val, best_lam = val, lam
for trial in range(60):
    alpha = rng.choice([0.1, 0.3, 1.0, 3.0])
    lam_s = rng.dirichlet(np.ones(m) * alpha)
    lam, val = hillclimb(lam_s, dy, rng, steps=3000, scale0=0.2)
    if val > best_val:
        best_val, best_lam = val, lam
dt = time.time() - t0
print(f"A5^3: 30 seeded-at-Lambda5 + 60 random restarts, 3000 steps each, best N(Q) = {best_val:.9f}  [{dt:.1f}s]")
print("Lambda_5 value was 4.9 exactly; improvement:", best_val - 4.9)
np.save("scratch/it07b_A53_best.npy", best_lam)
