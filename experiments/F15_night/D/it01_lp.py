"""it01 [X]: dual-minimum LP bound (Poisson / sign-uncertainty type) for m(L) = min(N(L), N(L*)), covolume one.

Argument (hand, [C], written in RESULT.md): if f is an even Schwartz radial function on R^d with
  f(x) <= 0 for |x|^2 >= t,  fhat(y) >= 0 for |y|^2 >= t,  fhat(0) > f(0),
then no covolume-one lattice has N(L) >= t and N(L*) >= t (Poisson: sum_L f = sum_{L*} fhat gives
f(0) >= sum_L f = sum_L* fhat >= fhat(0)). WLOG f is a -1 Fourier eigenfunction (replace f by f - fhat).
So: find f in span{L_k^(d/2-1)(2 pi s) e^{-pi s}: k odd} (eigenvalue (-1)^k), f(0) = -1, f(s) <= 0 for s >= t.
This script: LP feasibility on a grid, bisection on t. Floating point only.
"""
import sys
import numpy as np
from scipy.special import eval_genlaguerre
from scipy.optimize import linprog


def basis(d, K, s):
    al = d / 2 - 1
    ks = [k for k in range(1, K + 1, 2)]
    return ks, np.array([eval_genlaguerre(k, al, 2 * np.pi * s) * np.exp(-np.pi * s) for k in ks]).T


def feasible(d, t, K, smax=None, n=3000):
    ks, _ = basis(d, K, np.array([0.0]))
    smax = smax or (t + 4.0 + K / np.pi)
    s = np.concatenate([np.linspace(t, smax, n), smax * np.linspace(1, 6, 400)])
    _, B = basis(d, K, s)
    # scale rows by exp(+pi s) * 1/(1+s)^K to avoid underflow: sign unchanged
    w = np.exp(np.pi * s) / (1 + s) ** K
    A = B * w[:, None]
    _, B0 = basis(d, K, np.array([0.0]))
    # variables c; maximise slack e: A c + e <= 0 ; B0 c = -1 ; |c| <= 1e6
    m = len(ks)
    c_obj = np.zeros(m + 1); c_obj[-1] = -1
    A_ub = np.hstack([A, np.ones((len(s), 1))])
    b_ub = np.zeros(len(s))
    A_eq = np.hstack([B0, np.zeros((1, 1))])
    res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=[-1.0],
                  bounds=[(-1e6, 1e6)] * m + [(None, 1.0)], method="highs")
    if res.status != 0:
        return False, None, None
    return res.x[-1] > 1e-9, res.x[:-1], ks


def bisect(d, K, lo, hi, it=40):
    best = None
    for _ in range(it):
        mid = (lo + hi) / 2
        ok, c, ks = feasible(d, mid, K)
        if ok:
            hi, best = mid, (c, ks)
        else:
            lo = mid
    return hi, best


if __name__ == "__main__":
    for d in [int(x) for x in sys.argv[1].split(",")]:
        for K in [int(x) for x in sys.argv[2].split(",")]:
            t, _ = bisect(d, K, 0.5, 3.0, it=30)
            print(f"d={d} K={K} LP bound t* ~ {t:.6f}", flush=True)
