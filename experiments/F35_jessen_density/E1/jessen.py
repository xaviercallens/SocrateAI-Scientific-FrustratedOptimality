"""F35: Jessen density of charged NaCl by Monte Carlo on the Bohr torus. See ../PREREG.md. Exit 2 if a control fails.
Run: python3 -I jessen.py [K] [N]"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard

def r3(N):
    r1 = np.zeros(N + 1, dtype=np.int64)
    x = 0
    while x * x <= N:
        r1[x * x] += 1 if x == 0 else 2; x += 1
    r2 = np.convolve(r1, r1)[:N + 1]
    return np.convolve(r2, r1)[:N + 1]

def spf_sieve(N):
    spf = np.zeros(N + 1, dtype=np.int64)
    for p in range(2, N + 1):
        if spf[p] == 0:
            spf[p::p][spf[p::p] == 0] = p
    return spf

def logF(a, N, sigmas, K, block, seed):
    """log|F_sigma(theta)| for K torus samples, all sigmas, common samples. Returns array (K, len(sigmas))."""
    rng = np.random.default_rng(seed); spf = spf_sieve(N)
    n = np.arange(1, N + 1); idx = np.nonzero(a[1:])[0]            # indices n-1 with a(n) != 0
    w = np.array([a[1:][idx] * (n[idx] ** (-s)) for s in sigmas])     # (S, M)
    out = np.empty((K, len(sigmas)))
    for b0 in range(0, K, block):
        kb = min(block, K - b0)
        th = rng.uniform(0, 2 * np.pi, size=(kb, N + 1))
        ph = np.zeros((kb, N + 1))
        for m in range(2, N + 1):
            p = spf[m]; ph[:, m] = ph[:, m // p] + th[:, p]
        E = np.exp(1j * ph[:, 1:][:, idx])                            # (kb, M)
        out[b0:b0 + kb] = np.log(np.abs(E @ w.T))
    return out

def block_se(x, nblocks=100):
    m = x[: len(x) // nblocks * nblocks].reshape(nblocks, -1).mean(axis=1)
    return x.mean(), m.std(ddof=1) / math.sqrt(nblocks)

def density(L, i1m, i1p, i2m, i2p, h):
    d = ((L[:, i2p] - L[:, i2m]) - (L[:, i1p] - L[:, i1m])) / (2 * h) / (2 * math.pi)
    return block_se(d)

if __name__ == "__main__":
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
    h = 0.01; s1, s2 = 1.55, 2.30; T2 = 9.0647202836
    G = Guard()
    r = r3(max(N, 50000)); a = np.array([(-1) ** k * r[k] for k in range(len(r))], dtype=float)
    assert r[1] == 6 and r[2] == 12 and r[3] == 8 and r[4] == 6 and r[5] == 24
    sig = [s1 - h, s1 + h, s2 - h, s2 + h, 1.55, 1.7, 1.9, 2.1, 2.3, 6.0]
    L = logF(a[: N + 1], N, sig, K, 500, 35)
    c, se = density(L, 0, 1, 2, 3, h)
    phis = [block_se(L[:, i])[0] for i in range(4, 9)]
    conv = all(phis[i - 1] + phis[i + 1] - 2 * phis[i] > -1e-3 for i in range(1, 4))
    tailL2 = math.sqrt(sum(float(r[k]) ** 2 * k ** (-2 * s1) for k in range(N + 1, 50001)))
    print(f"c = {c:.6f} +/- {se:.6f} per unit t (N={N}, K={K}); L2 tail 20000<n<=50000 at s1: {tailL2:.4g}", flush=True)
    # C1 truncation stability (K/4 samples, N and 50000, same seed)
    K1 = K // 4
    La = logF(a[: N + 1], N, sig[:4], K1, 500, 35); Lb = logF(a[:50001], 50000, sig[:4], K1, 200, 35)
    ca, sa = density(La, 0, 1, 2, 3, h); cb, sb = density(Lb, 0, 1, 2, 3, h)
    G.control("C1_truncation_stability", abs(ca - cb) <= 3 * math.hypot(sa, sb), {"N": [ca, sa], "50000": [cb, sb]})
    G.control("C2_phi_convex", conv, [round(x, 6) for x in phis])
    G.control("C3_phi6_is_log6", abs(block_se(L[:, 9])[0] - math.log(6)) < 1e-3, block_se(L[:, 9])[0])
    # C4 planted: f = 1 + b 2^-s, density log2/2pi if log2 b in (s1, s2)
    rng = np.random.default_rng(7); thp = rng.uniform(0, 2 * np.pi, K)
    def planted(b):
        L4 = np.stack([np.log(np.abs(1 + b * 2.0 ** (-s) * np.exp(1j * thp))) for s in sig[:4]], axis=1)
        return density(L4, 0, 1, 2, 3, h)
    pin, pout = planted(2 ** 1.9), planted(2 ** 2.6)
    G.control("C4_planted", abs(pin[0] - math.log(2) / (2 * math.pi)) <= 3 * pin[1] + 1e-12 and abs(pout[0]) <= 3 * pout[1] + 1e-12,
              {"inside": pin, "outside": pout, "expected": math.log(2) / (2 * math.pi)})
    G.require()
    res = {"c": c, "se": se, "N": N, "K": K, "h": h, "pred_F40": c * 5.0 * T2, "tol_F40": max(2, 3 * se * 5.0 * T2),
           "insample_F37": c * 11.2 * T2, "phi_grid": phis}
    print(json.dumps(res, indent=1))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jessen_results.json"), "w"), indent=1)
    print("OK")
