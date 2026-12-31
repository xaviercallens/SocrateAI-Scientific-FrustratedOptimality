"""Standard crude estimate made BEFORE the freeze (skill numerical-search-rigor, section 0.3): float first-term dominance
threshold sigma_dom = smallest sigma with |x(1)| > sum_{n>=2} |x(n)| n^-sigma, for x = b (NaCl, F32 certified 2.2900) and x = g.
Tail beyond N: heuristic 2 pi N^(3/2-sigma)/(sigma-3/2) times the ratio sum|x|/sum r3 on (N/2, N]. Tier X, not a bound.
Usage: python -I pc_dominance_float.py [N]"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pc_coef import nacl_b, reduced_g, spf_table, r3_table

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
b = nacl_b(N); g = reduced_g(b, spf_table(N)); r3 = r3_table(N)
n = np.arange(N + 1, dtype=float); n[0] = 1


def excess(x, s):
    w = np.abs(x[2:]) * n[2:] ** -s
    dens = np.abs(x[N // 2 + 1:]).sum() / r3[N // 2 + 1:].sum()
    tail = dens * 2 * np.pi * N ** (1.5 - s) / (s - 1.5)
    return w.sum() + tail - abs(x[1])


def thresh(x):
    lo, hi = 1.6, 3.5
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if excess(x, mid) > 0 else (lo, mid)
    return hi


print("N", N)
print("b(1..12)", b[1:13].tolist())
print("g(1..12)", g[1:13].tolist())
print("sigma_dom(Z) float %.4f  (F32 certified 2.2900)" % thresh(b))
print("sigma_dom(G) float %.4f" % thresh(g))
for s in (2.0, 2.2):
    print("sigma %.1f: sum_{n>=2}|b| n^-s = %.4f, |g| = %.4f" % (s, excess(b, s) + 6, excess(g, s) + 6))
