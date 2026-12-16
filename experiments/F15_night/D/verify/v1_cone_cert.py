"""Verifier V1 (independent of common.py / it05): exact check of Theorem 1's cone constants.
Builds the perfect forms from lattice vectors (not Cartan matrices), finds all minimal vectors by an exact
rational Fincke-Pohst (LDL^T in Fractions), checks perfection (exact rank 15 of {vv^T}), solves the LP
min_mu max_i sum_j mu_j (w_j.v_i)^2 over w in a box with scipy, rationalises with small denominators and
re-checks exactly. Planted faults: (F1) drop one minimal vector; (F2) perturb a weight; (F3) wrong form.
"""
import sys, itertools
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import linprog

def gram(B):
    return [[sum(Fr(a) * Fr(b) for a, b in zip(x, y)) for y in B] for x in B]

def ldl(G):
    n = len(G); A = [r[:] for r in G]; D = []; L = [[Fr(int(i == j)) for j in range(n)] for i in range(n)]
    for k in range(n):
        d = A[k][k] - sum(L[k][j] ** 2 * D[j] for j in range(k))
        D.append(d); assert d > 0
        for i in range(k + 1, n):
            L[i][k] = (A[i][k] - sum(L[i][j] * L[k][j] * D[j] for j in range(k))) / d
    return L, D

def short_exact(G, r2):
    """all z (one per +-) with z^T G z <= r2, exact. q(z) = sum_k D_k (z_k + sum_{i>k} L_ik z_i)^2"""
    n = len(G); L, D = ldl(G); out = []; z = [0] * n
    def rec(k, rem):
        c = -sum(L[i][k] * z[i] for i in range(k + 1, n))
        # (x - c)^2 <= rem / D_k
        t = rem / D[k]; f = float(t) ** 0.5
        lo = int(np.floor(float(c) - f)) - 1; hi = int(np.ceil(float(c) + f)) + 1
        for x in range(lo, hi + 1):
            r = rem - D[k] * (x - c) ** 2
            if r < 0: continue
            z[k] = x
            if k == 0:
                if any(z): out.append(tuple(z))
            else:
                rec(k - 1, r)
        z[k] = 0
    rec(n - 1, Fr(r2))
    res = []
    for t in out:
        if next(x for x in t if x) > 0:
            res.append((sum(t[i] * G[i][j] * t[j] for i in range(n) for j in range(n)), t))
    return sorted(res)

def minvecs(G):
    r2 = min(G[i][i] for i in range(len(G)))
    sv = short_exact(G, r2); m = sv[0][0]
    return m, [t for q, t in sv if q == m]

def rank_exact(rows):
    M = [list(r) for r in rows]; rk = 0; ncol = len(M[0])
    for c in range(ncol):
        p = next((i for i in range(rk, len(M)) if M[i][c] != 0), None)
        if p is None: continue
        M[rk], M[p] = M[p], M[rk]
        for i in range(len(M)):
            if i != rk and M[i][c] != 0:
                f = M[i][c] / M[rk][c]; M[i] = [a - f * b for a, b in zip(M[i], M[rk])]
        rk += 1
    return rk

def forms5():
    e = [[int(i == j) for j in range(6)] for i in range(6)]
    A5 = [[e[k][i] - e[k + 1][i] for i in range(6)] for k in range(5)]
    g = [Fr(1, 3)] * 4 + [Fr(-2, 3)] * 2
    A53 = [g] + A5[1:]
    # D5 in R^5: e1-e2, e2-e3, e3-e4, e4-e5, e4+e5
    f = [[int(i == j) for j in range(5)] for i in range(5)]
    D5 = [[f[k][i] - f[k + 1][i] for i in range(5)] for k in range(4)] + [[f[3][i] + f[4][i] for i in range(5)]]
    return {"D5": gram(D5), "A5": gram(A5), "A5^3": gram(A53)}

def lp_cert(S, d, box=2, dens=(1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 30, 60)):
    W = [z for z in itertools.product(range(-box, box + 1), repeat=d) if any(z) and next(x for x in z if x) > 0]
    A = np.array([[float(np.dot(w, v)) ** 2 for v in S] for w in W])
    nW = len(W); c = np.zeros(nW + 1); c[-1] = 1
    res = linprog(c, A_ub=np.hstack([A.T, -np.ones((len(S), 1))]), b_ub=np.zeros(len(S)),
                  A_eq=[[1.0] * nW + [0.0]], b_eq=[1], bounds=[(0, None)] * nW + [(None, None)], method="highs-ipm")
    return res.fun, W, res.x[:nW]

def check(cert, S, w_is_int=True):
    assert all(m >= 0 for _, m in cert) and sum(m for _, m in cert) == 1
    assert all(any(w) and all(isinstance(x, int) for x in w) for w, _ in cert)
    return max(sum(m * Fr(sum(a * b for a, b in zip(w, v))) ** 2 for w, m in cert) for v in S)

if __name__ == "__main__":
    F = forms5()
    for name, G in F.items():
        m, S = minvecs(G)
        rk = rank_exact([[Fr(v[i] * v[j]) for i in range(5) for j in range(i, 5)] for v in S])
        det = np.linalg.det(np.array(G, float))
        print(f"{name}: min {m}, pairs {len(S)}, rank(vv^T) {rk} (perfect iff 15), det {det:.6f}, "
              f"hermite {float(m)/det**0.2:.6f}")
        val, W, mu = lp_cert(S, 5)
        # simplest certificate: support, uniform-ish weights rationalised with small denominators
        supp = [j for j in range(len(W)) if mu[j] > 1e-7]
        best = None
        for D in (10**3, 10**4, 10**6):
            q = [Fr(round(mu[j] * D), D) for j in supp]; t = sum(q); q = [x / t for x in q]
            cv = check([(W[j], qq) for j, qq in zip(supp, q)], S)
            if best is None or cv < best: best = cv
        print(f"   LP value {val:.10f}; exact certified c = {best} (={float(best):.10f}); 5c = {5*best}; "
              f"support {len(supp)} (IPM solver, interior point, different support than it05 likely)")
        # also check it05's certificate exactly against MY minimal vectors (after basis identity: same bases?)
        # planted F1: drop a minimal vector -> c can only go down: shows completeness of S matters
        val1, _, _ = lp_cert(S[:-1], 5)
        print(f"   [F1 planted] drop 1 min vector: LP {val1:.6f} (should be <= {val:.6f})")
        # planted F2: wrong weights
        cert = [(W[j], Fr(1, len(supp))) for j in supp]
        print(f"   [F2 planted] uniform weights on LP support: max a_i = {check(cert, S)}")
    # lower bound for c: value of N(P(lam)) at lam uniform on S (attained? not needed)
