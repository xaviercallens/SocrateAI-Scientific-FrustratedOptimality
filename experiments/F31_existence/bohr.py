"""F31 exploration: Bohr-torus existence criterion for rebel zeros. EXPLORATORY (materials already seen), tier X. Producer: Claude (Sonnet 5.5).
Idea (Bohr; Jessen-Tornehave): on Re s = sigma, t -> (p^(-it))_p is dense in the torus T^primes (Kronecker). Z(sigma+it) = sum a(n) n^-sigma prod_p eps_p^(k_p(n)) is a function of eps. If min over the torus of |Z| is 0
(with a transversal zero), Z has zeros arbitrarily close to the line; if the minimum is > 0 there are none to the right of it. sigma_B(Z) = sup{sigma : min_torus |Z_sigma| = 0}, here estimated by multi-start gradient descent on N-term truncations.
Usage: python3 bohr.py <material> <N> <sigma list comma> """
import sys, numpy as np, math, json, itertools
sys.path.insert(0, "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F29_harmonic_holdout")
def coefs_general(kind, N):
    # integer-vector crystals; n = |X|^2 in the crystal's own integer units
    r = int(N ** 0.5) + 1; a = np.zeros(N + 1); ax = np.arange(-r, r + 1)
    X, Y = np.meshgrid(ax, ax, indexing="ij")
    for z in ax:
        n = X * X + Y * Y + z * z; m = (n > 0) & (n <= N); x, y = X[m], Y[m]
        if kind == "nacl": c = (-1.0) ** ((x + y + z) & 1)
        elif kind == "col": c = (-1.0) ** ((x + y) & 1)
        elif kind == "tri3": c = np.cos(2 * np.pi * ((x + y + z) % 3) / 3)
        elif kind == "pent": c = np.cos(2 * np.pi * ((x + 2 * y + 3 * z) % 5) / 5)
        elif kind == "pent2": c = np.cos(2 * np.pi * ((x + y + 2 * z) % 5) / 5)
        elif kind == "cscl":      # doubled coordinates: all even +1, all odd -1
            ev = (x % 2 == 0) & (y % 2 == 0) & (z % 2 == 0); od = (x % 2 != 0) & (y % 2 != 0) & (z % 2 != 0); c = ev * 1.0 - od * 1.0
        elif kind == "zns":       # x4 coordinates: Zn at 2*D3 (+1), S at 2*D3 + (1,1,1) (-1)
            ev = (x % 2 == 0) & (y % 2 == 0) & (z % 2 == 0) & (((x // 2 + y // 2 + z // 2) % 2) == 0)
            od = (x % 2 != 0) & (y % 2 != 0) & (z % 2 != 0) & ((((x - 1) // 2 + (y - 1) // 2 + (z - 1) // 2) % 2) == 0); c = ev * 1.0 - od * 1.0
        np.add.at(a, n[m], c)
    return a
def primes_upto(N): return [p for p in range(2, N + 1) if all(p % q for q in range(2, int(p ** .5) + 1))]
def build(kind, N):
    a = coefs_general(kind, N); ns = np.array([n for n in range(1, N + 1) if abs(a[n]) > 1e-9]); P = primes_upto(N)
    K = np.zeros((len(ns), len(P)))
    for i, n in enumerate(ns):
        m = int(n)
        for j, p in enumerate(P):
            while m % p == 0: K[i, j] += 1; m //= p
            if m == 1: break
    return ns, a[ns], K
def minabs(ns, an, K, sigma, starts=40, iters=200, seed=0):
    w = an * ns ** (-sigma); rng = np.random.default_rng(seed); best = 1e9
    nz = K.shape[1]
    for _ in range(starts):
        th = rng.uniform(0, 2 * np.pi, nz); lr = 0.3
        for it in range(iters):
            e = np.exp(-1j * (K @ th)); Z = np.sum(w * e)
            g = np.real(np.conj(Z) * ((-1j * (w * e)) @ K)) * 2      # d|Z|^2/dtheta
            th = th - lr * g / (1 + np.abs(g).max()); 
            if it % 70 == 69: lr *= 0.5
        e = np.exp(-1j * (K @ th)); best = min(best, abs(np.sum(w * e)))
    return best
if __name__ == "__main__":
    kind, N = sys.argv[1], int(sys.argv[2]); sig = [float(x) for x in sys.argv[3].split(",")]
    ns, an, K = build(kind, N); out = []
    for s in sig:
        m = minabs(ns, an, K, s); out.append((s, m)); print(f"{kind} sigma={s:.2f} min_torus|Z|={m:.4f}  (dominance: |a1|n1^-s = {abs(an[0])*ns[0]**-s:.3f}, rest abs sum = {np.sum(np.abs(an[1:])*ns[1:]**-s):.3f})", flush=True)
