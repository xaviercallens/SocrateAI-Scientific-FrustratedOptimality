"""VERIFY (own code, float [X]): counterexample search in the window. Minimise r(L) = log V_a(L) - log V_a(mcc) over
covolume-one lattices (basis = upper triangular with det 1, 5 free parameters, Nelder-Mead, LLL-free: sums are over a
large box of the Gram-reduced basis via a crude Lagrange/Gauss reduction before each evaluation).
usage: v_search.py nstarts seed a1 a2 ...
"""
import sys
import numpy as np
from scipy.optimize import minimize

R = 4
Z = np.array([(i, j, k) for i in range(-R, R + 1) for j in range(-R, R + 1) for k in range(-R, R + 1) if (i, j, k) != (0, 0, 0)], float)


def reduce_basis(B):
    B = B.copy()
    for _ in range(50):
        changed = False
        for i in range(3):
            for j in range(3):
                if i == j:
                    continue
                m = np.round(B[i] @ B[j] / (B[j] @ B[j]))
                if m != 0:
                    nb = B[i] - m * B[j]
                    if nb @ nb < B[i] @ B[i] - 1e-15:
                        B[i] = nb
                        changed = True
        if not changed:
            break
    return B


def V(a, B):
    B = reduce_basis(B)
    G = B @ B.T
    Gd = np.linalg.inv(G)
    q = np.einsum('ni,ij,nj->n', Z, G, Z)
    qd = np.einsum('ni,ij,nj->n', Z, Gd, Z)
    m = min(q.min(), qd.min())
    return np.log(np.exp(-np.pi * a * (q - m)).sum() + np.exp(-np.pi * a * (qd - m)).sum()) - np.pi * a * m


def basis(p):
    a, b = np.exp(p[0]), np.exp(p[1])
    c = 1.0 / (a * b)
    return np.array([[a, 0, 0], [p[2], b, 0], [p[3], p[4], c]])


x, y = 2 ** 0.25, 2 ** 0.5
MCC = np.array([[x, 0, 0], [0, x, 0], [x / 2, x / 2, y / 2]])
u = 0.25 ** (1 / 3)
BCC = np.array([[-u, u, u], [u, -u, u], [u, u, -u]])


def main():
    n, seed = int(sys.argv[1]), int(sys.argv[2])
    rng = np.random.default_rng(seed)
    for a in map(float, sys.argv[3:]):
        vm = V(a, MCC)
        print(f"a = {a}: r(BCC) = {V(a, BCC) - vm:.4e}")
        ends = []
        for s in range(n):
            p0 = rng.normal(0, 0.4, 5)
            res = minimize(lambda p: V(a, basis(p)) - vm, p0, method='Nelder-Mead', options={'xatol': 1e-10, 'fatol': 1e-14, 'maxiter': 20000, 'maxfev': 40000})
            ends.append(res.fun)
        ends = np.array(ends)
        print(f"  {n} starts: min r = {ends.min():.3e}; ends < -1e-12: {(ends < -1e-12).sum()}; sorted ends {np.round(np.sort(ends), 8)[:12]}")


if __name__ == "__main__":
    main()
