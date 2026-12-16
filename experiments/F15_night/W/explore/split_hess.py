"""[X] Split the chart Hessian of Phi_a at the BCC/FCC chart points into P = (pi a)^2 X'^T Cov X' (covariance part,
PSD) and N = (pi a) * (-E[d2q]) (curvature of the quadratic forms), and find the smallest r with r P + N PD."""
import numpy as np, math, itertools, importlib.util
spec = importlib.util.spec_from_file_location('reps', 'reps.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
Zs = R.Z
def qs(p):
    G = R.gram(p); Gi = np.linalg.inv(G)
    return np.concatenate([np.einsum('ni,ij,nj->n', Zs, G, Zs), np.einsum('ni,ij,nj->n', Zs, Gi, Zs)])
def parts(p, a, h=1e-5):
    p = np.array(p, float); q0 = qs(p)
    dq = np.zeros((5, len(q0))); d2q = np.zeros((5, 5, len(q0)))
    for i in range(5):
        e = np.zeros(5); e[i] = h
        dq[i] = (qs(p + e) - qs(p - e)) / (2 * h)
        for j in range(5):
            f = np.zeros(5); f[j] = h
            d2q[i, j] = (qs(p + e + f) - qs(p + e - f) - qs(p - e + f) + qs(p - e - f)) / (4 * h * h)
    c = math.pi * a
    w = np.exp(-c * (q0 - q0.min())); w /= w.sum()
    mu = dq @ w
    P = c * c * ((dq - mu[:, None]) * w) @ (dq - mu[:, None]).T
    N = -c * np.einsum('ijn,n->ij', d2q, w)
    return P, N, q0, w
a = 10.7445209427591
for name, p in [("BCC", (1.1905507889761497, 1.1905507889761497, 0.3968502629920499, 0.3968502629920499, -0.3968502629920499)),
                ("FCC0", (1.2599210498948732,) * 2 + (0.6299605249474366,) * 3),
                ("FCC1", (1.2599210498948732, 1.2599210498948732, 0.6299605249474366, 0.6299605249474366, 0.0))]:
    P, N, q0, w = parts(p, a)
    H = P + N
    print(name, "eig H", np.round(np.linalg.eigvalsh(H), 3), "eig P", np.round(np.linalg.eigvalsh(P), 2), "eig N", np.round(np.linalg.eigvalsh(N), 2))
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2
        if np.linalg.eigvalsh(m * P + N).min() > 0: hi = m
        else: lo = m
    print("   smallest r with rP + N PD:", round(hi, 5), " weight in first shells:", round(w[q0 < q0.min() + 0.1].sum(), 6))
