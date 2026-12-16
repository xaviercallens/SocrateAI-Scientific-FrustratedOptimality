"""Float exploration [X]: reduced chart representatives p = (g11,g22,g12,g13,g23) (det G = 1) of BCC and FCC,
Hessian of Phi_a(p) = log sum_{z != 0} (e^{-pi a z.Gz} + e^{-pi a z.G^-1 z}) there, and d^2/da^2 Phi."""
import itertools, math, sys
import numpy as np
R = 4
Z = np.array([z for z in itertools.product(range(-R, R + 1), repeat=3) if any(z)], dtype=float)

def gram(p):
    g11, g22, g12, g13, g23 = p
    D = g11 * g22 - g12 ** 2
    N = 1 + g11 * g23 ** 2 + g22 * g13 ** 2 - 2 * g12 * g13 * g23
    g33 = N / D
    return np.array([[g11, g12, g13], [g12, g22, g23], [g13, g23, g33]])

def phi(p, a):
    G = gram(p); Gi = np.linalg.inv(G)
    q1 = np.einsum('ni,ij,nj->n', Z, G, Z); q2 = np.einsum('ni,ij,nj->n', Z, Gi, Z)
    q = np.concatenate([q1, q2]); m = q.min()
    return -math.pi * a * m + math.log(np.exp(-math.pi * a * (q - m)).sum())

def hess(p, a, h=1e-4):
    p = np.array(p, float); H = np.zeros((5, 5))
    for i in range(5):
        for j in range(5):
            e = np.zeros(5); f = np.zeros(5); e[i] = h; f[j] = h
            H[i, j] = (phi(p + e + f, a) - phi(p + e - f, a) - phi(p - e + f, a) + phi(p - e - f, a)) / (4 * h * h)
    return H

def bct(A, C):
    sA, sC = math.sqrt(A), math.sqrt(C)
    return np.array([[sA, 0, 0], [0, sA, 0], [sA / 2, sA / 2, sC / 2]])

def reduced(G, tol):
    g11, g22, g33 = G[0, 0], G[1, 1], G[2, 2]
    g12, g13, g23 = G[0, 1], G[0, 2], G[1, 2]
    ok = g11 <= g22 + tol and g22 <= g33 + tol and -tol <= g12 <= g11 / 2 + tol and -tol <= g13 <= g11 / 2 + tol and abs(g23) <= g22 / 2 + tol
    for s1, s2 in itertools.product([-1, 1], repeat=2):
        ok = ok and g11 + g22 + 2 * (s1 * g13 + s2 * g23 + s1 * s2 * g12) >= -tol  # |b1 s1 + b2 s2 + b3|^2 >= g33
    return ok

def reps(B, tol):
    G0 = B @ B.T
    out = []
    rng = range(-2, 3)
    for U in itertools.product(rng, repeat=9):
        U = np.array(U, float).reshape(3, 3)
        if abs(abs(np.linalg.det(U)) - 1) > 1e-9:
            continue
        G = U @ G0 @ U.T
        if reduced(G, tol):
            p = (G[0, 0], G[1, 1], G[0, 1], G[0, 2], G[1, 2])
            if not any(np.allclose(p, q, atol=1e-9) for q, _ in out):
                out.append((p, U.astype(int)))
    return out

if __name__ == "__main__":
    a = 10.7445209427591
    for name, B in [("BCC", bct(2 ** (2 / 3), 2 ** (2 / 3))), ("FCC", bct(2 ** (1 / 3), 2 ** (4 / 3))), ("mcc", bct(2 ** 0.5, 2.0))]:
        print(name, "det", np.linalg.det(B))
        for p, U in reps(B, 1e-9):
            H = hess(p, a)
            ev = np.linalg.eigvalsh(H)
            d2a = (phi(p, a + 1e-3) - 2 * phi(p, a) + phi(p, a - 1e-3)) / 1e-6
            print("  p =", np.round(p, 6), "U =", U.tolist(), "Phi =", round(phi(p, a), 9), "Hess eig", np.round(ev, 3), "Phi_aa", d2a)
