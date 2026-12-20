import sys, numpy as np
kind, M, N, s = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
starts = int(sys.argv[5]) if len(sys.argv) > 5 else 400
def coefs(kind, nmax):
    # count of lattice points by |x|^2 = n with charges, mirror of torus.rs: read from the Rust binary is not possible, so recompute
    a = np.zeros(nmax + 1); r = int(nmax ** 0.5) + 1
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            for z in range(-r, r + 1):
                n2 = x*x + y*y + z*z
                if kind == "cscl":  # CsCl: Cs at integer points, Cl at half-integer: ions at (2x,2y,2z)/2 scaled: n = (X^2+Y^2+Z^2), all even (+1) or all odd (-1)
                    if n2 == 0 or n2 > nmax: continue
                    par = {x % 2, y % 2, z % 2}
                    if len(par) == 1: a[n2] += 1 if x % 2 == 0 else -1
    return a
a = coefs(kind, N)
pr = [p for p in range(2, M + 1) if all(p % q for q in range(2, int(p**0.5) + 1))]
W, K = [], []
for n in range(1, N + 1):
    if abs(a[n]) < 1e-9: continue
    v = [0]*len(pr); r = n
    for j, p in enumerate(pr):
        while r % p == 0: v[j] += 1; r //= p
    if r == 1: W.append(a[n] * n ** -s); K.append(v)
W = np.array(W); K = np.array(K, float)
rng = np.random.default_rng(1); best = 9
for t in range(starts):
    th = rng.uniform(-np.pi, np.pi, len(pr)); lr = 0.05
    for it in range(400):
        ph = K @ th; z = (W * np.exp(-1j * ph)).sum()
        g = (np.conj(z) * (W * -1j * np.exp(-1j * ph))).real @ K   # d|z|^2/2
        th -= lr * g / max(1e-12, abs(z))
        if it % 100 == 99: lr *= 0.5
    v = abs((W * np.exp(-1j * (K @ th))).sum()); best = min(best, v)
print(kind, M, N, s, "terms", len(W), "dim", len(pr), "min|Z_S| over", starts, "starts:", round(best, 5))
