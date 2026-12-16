"""V4 [X]: independent free search for max m = min(N(L), N(L*)) in d=5 (no cones, no SLSQP).
Lattice kept as a basis B (rows), LLL-reduced each step; Q = B B^T normalised to det 1.
Ascent: LP on the active set (vectors of L and L* within delta of m), linearised in a tangent H
(tr(P H) = 0), box trust region, accept only if the TRUE m increases. Different code and method from it08/it11.
Usage: v4_free_search.py nstarts seed
"""
import sys, json, time
import numpy as np
from scipy.optimize import linprog

def lll(B, delta=0.99):
    B = B.copy(); n = len(B); U = np.eye(n)
    def gs(B):
        Bs = np.zeros_like(B); mu = np.zeros((n, n))
        for i in range(n):
            Bs[i] = B[i]
            for j in range(i):
                mu[i, j] = B[i] @ Bs[j] / (Bs[j] @ Bs[j]); Bs[i] -= mu[i, j] * Bs[j]
        return Bs, mu
    k = 1; Bs, mu = gs(B)
    while k < n:
        for j in range(k - 1, -1, -1):
            q = np.rint(mu[k, j])
            if q:
                B[k] -= q * B[j]; U[k] -= q * U[j]; Bs, mu = gs(B)
        if Bs[k] @ Bs[k] >= (delta - mu[k, k - 1] ** 2) * (Bs[k - 1] @ Bs[k - 1]):
            k += 1
        else:
            B[[k, k - 1]] = B[[k - 1, k]]; U[[k, k - 1]] = U[[k - 1, k]]; Bs, mu = gs(B); k = max(k - 1, 1)
    return B, np.rint(U)

def short(G, r2):
    n = len(G); L = np.linalg.cholesky(G)  # G = L L^T ; q(z) = |L^T z|^2
    R = L.T  # upper
    out = []; z = np.zeros(n)
    def rec(k, rem):
        c = -sum(R[k, j] * z[j] for j in range(k + 1, n)) / R[k, k]
        w = np.sqrt(max(rem, 0)) / abs(R[k, k])
        for x in range(int(np.ceil(c - w - 1e-9)), int(np.floor(c + w + 1e-9)) + 1):
            z[k] = x; r = rem - (R[k, k] * (x - c)) ** 2
            if r < -1e-9: continue
            if k == 0:
                if z.any(): out.append(z.copy())
            else: rec(k - 1, r)
        z[k] = 0
    rec(n - 1, r2)
    return out

def m_and_active(B, delta):
    Q = B @ B.T; d = np.linalg.det(Q); Q = Q / d ** 0.2; P = np.linalg.inv(Q)
    Bq, Uq = lll(B); Gq = Bq @ Bq.T / d ** 0.2
    C = np.linalg.inv(B).T; Cr, Uc = lll(C); Gp = Cr @ Cr.T * d ** 0.2
    nq = min(np.diag(Gq)); npp = min(np.diag(Gp))
    m0 = min(nq, npp)
    vs = [z @ Uq for z in short(Gq, m0 + delta + 1e-9)]   # coordinates in the B basis
    ws = [z @ Uc for z in short(Gp, m0 + delta + 1e-9)]
    vals_v = [v @ Q @ v for v in vs]; vals_w = [w @ P @ w for w in ws]
    nv = min(vals_v) if vals_v else nq
    nw = min(vals_w) if vals_w else npp
    return min(nv, nw), nv, nw, Q, P, vs, ws

def step(B, s, delta=0.08):
    m, nv, nw, Q, P, vs, ws = m_and_active(B, delta)
    iu = np.triu_indices(5); k = len(iu[0])
    def E(i, j):
        M = np.zeros((5, 5)); M[i, j] = M[j, i] = 1; return M
    Es = [E(i, j) for i, j in zip(*iu)]
    rows = []; rhs = []
    for v in vs:
        rows.append([-(v @ e @ v) for e in Es] + [1]); rhs.append(v @ Q @ v)
    for w in ws:
        pw = P @ w; rows.append([(pw @ e @ pw) for e in Es] + [1]); rhs.append(w @ P @ w)
    Aeq = [[np.sum(P * e) for e in Es] + [0]]
    res = linprog(np.r_[np.zeros(k), -1], A_ub=rows, b_ub=rhs, A_eq=Aeq, b_eq=[0],
                  bounds=[(-s, s)] * k + [(None, None)], method="highs")
    if not res.success: return None, m
    H = sum(h * e for h, e in zip(res.x[:k], Es))
    Qn = Q + H
    try:
        Ln = np.linalg.cholesky(Qn)
    except np.linalg.LinAlgError:
        return None, m
    return Ln, m

def ascend(B):
    s = 0.05; m = m_and_active(B, 0.0)[0]; it = 0
    while s > 1e-10 and it < 3000:
        it += 1
        Bn, _ = step(B, s)
        if Bn is None: s /= 2; continue
        Bn, _ = lll(Bn)
        mn = m_and_active(Bn, 0.0)[0]
        if mn > m + 1e-13: B, m = Bn, mn; s = min(s * 1.5, 0.1)
        else: s /= 2
    return B, m

if __name__ == "__main__":
    ns, seed = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    res = []; t0 = time.time()
    for i in range(ns):
        B = rng.standard_normal((5, 5)); B, _ = lll(B)
        try:
            B, m = ascend(B)
        except Exception as e:
            print(f"start {i}: FAILED {type(e).__name__} {e}", flush=True); continue
        mm, nv, nw, Q, P, vs, ws = m_and_active(B, 1e-6)
        print(f"start {i}: m = {m:.12f}  N={nv:.9f} N*={nw:.9f}  active {len(vs)}+{len(ws)}  t={time.time()-t0:.0f}s", flush=True)
        res.append(m)
        if m > 1.4 + 1e-9: np.save(f"scratch_v4_above_{seed}_{i}.npy", B)
    r = np.array(res)
    print("SUMMARY", json.dumps({"n": len(r), "max": float(r.max()), "n_at_1.4": int((abs(r - 1.4) < 1e-6).sum()),
                                 "n_above": int((r > 1.4 + 1e-9).sum()), "top": sorted(set(np.round(r, 6)))[-6:]}))
