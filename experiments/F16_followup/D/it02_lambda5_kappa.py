import sys, numpy as np
F15D = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/D"
sys.path.insert(0, F15D)
from common import perfect_forms, min_vectors, fincke_pohst

for name, path, seed_label in [("A5^3", f"{F15D}/scratch/it08_A5^3_s11_best.npy", "it08 A5^3 s11 best (reaches m=7/5 per it10)"),
                                ("D5", f"{F15D}/scratch/it08_D5_s12_best.npy", "it08 D5 s12 best")]:
    lam = np.load(path)
    G = perfect_forms(5)[name]
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    P = np.tensordot(lam, dy, axes=1)
    N = fincke_pohst(P, min(np.diag(P)))[0][0]
    Q = np.linalg.inv(P)
    Ns = fincke_pohst(Q, min(np.diag(Q)))[0][0]
    D = np.exp(np.linalg.slogdet(P)[1] / 5)
    mm = min(N / D, Ns * D)
    print(f"{name}: {seed_label}")
    print(f"  sum(lam) = {lam.sum():.9f}  (raw, as loaded)")
    lam_n = lam / lam.sum()
    Pn = np.tensordot(lam_n, dy, axes=1)
    Nn = fincke_pohst(Pn, min(np.diag(Pn)))[0][0]
    print(f"  N(P(lam)) raw = {N:.9f}   N(P(lam)) with sum(lam)=1 normalisation = {Nn:.9f}  (cone cap c(Pi)=0.4 for both cones)")
    print(f"  true m (normalised by det) = {mm:.9f}")
