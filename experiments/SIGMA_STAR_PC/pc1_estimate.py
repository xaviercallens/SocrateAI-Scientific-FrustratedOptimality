"""Stage 1A, standard estimate BEFORE the freeze (tier X, floating point): for x = g (reduced series) and x = b (NaCl),
min over the torus of the primes <= M of |sum over M-smooth n <= N of x(n) n^-sigma chi(n)| (multi-start L-BFGS, an upper
estimate of the true minimum) against the slack = sum over non-smooth n <= N of |x(n)| n^-sigma + tail beyond N
(heuristic 2 pi N^(3/2-sigma)/(sigma-3/2) times the |x|/r3 density on (N/2, N]). A strip can certify only where min > slack.
Usage: python -I pc1_estimate.py M N"""
import sys, os
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pc_coef import nacl_b, reduced_g, spf_table, r3_table

M, N = int(sys.argv[1]), int(sys.argv[2])
spf = spf_table(N); b = nacl_b(N); g = reduced_g(b, spf); r3 = r3_table(N)
pr = [p for p in range(2, M + 1) if all(p % q for q in range(2, int(p ** .5) + 1))]
n = np.arange(N + 1); rest = n.copy(); V = np.zeros((len(pr), N + 1))
for i, p in enumerate(pr):
    while True:
        m = (rest % p == 0) & (rest > 0)
        if not m.any(): break
        V[i] += m; rest = np.where(m, rest // p, rest)
smooth = rest == 1; smooth[0] = False
rng = np.random.default_rng(1)
for name, x in (("g", g), ("b", b)):
    idx = np.nonzero(smooth & (x != 0))[0]; Vs = V[:, idx]; lg = np.log(idx)
    dens = np.abs(x[N // 2 + 1:]).sum() / r3[N // 2 + 1:].sum()
    print("series", name, "M", M, "N", N, "smooth terms", len(idx))
    for s in (2.00, 2.05, 2.10, 2.15, 2.20, 2.24):
        w = x[idx] * np.exp(-s * lg)
        def f(ph):
            e = w * np.exp(1j * (ph @ Vs)); F = e.sum(); J = Vs @ (1j * e)
            return abs(F) ** 2, 2 * (F.conjugate() * J).real
        best = min(minimize(f, rng.uniform(-np.pi, np.pi, len(pr)), jac=True, method="L-BFGS-B").fun for _ in range(60))
        ns = np.nonzero(~smooth & (x != 0))[0]; ns = ns[ns > 0]
        slack = (np.abs(x[ns]) * ns.astype(float) ** -s).sum() + dens * 2 * np.pi * N ** (1.5 - s) / (s - 1.5)
        print("  sigma %.2f  min|main| ~ %.4f  slack %.4f  margin %+.4f" % (s, best ** .5, slack, best ** .5 - slack), flush=True)
