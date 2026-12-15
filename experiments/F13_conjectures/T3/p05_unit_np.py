"""p05 part 2 (numpy venv): independent evaluation of f_ij = q_j - ghat(p_i) with numpy inverse/determinant and a
brentq inversion of the arc, central differences in U, compared with the Arb enclosures of p05_unit_arb.py."""
import json, numpy as np
from scipy.optimize import brentq
P = json.load(open('scratch/p05_arb.json'))
tau1 = 1.25
Nt = lambda t: (2 + t) * (16 * t) ** (-1 / 3); Nst = lambda t: ((t + 1) ** 3 / (4 * t * t)) ** (1 / 3)
NF, N1 = Nt(2.0), Nt(tau1)
def g(N):
    if N >= NF: return Nst(2.0)
    if N >= N1: return Nst(brentq(lambda t: Nt(t) - N, 1.0, 2.0, xtol=1e-15))
    h = 1e-6; s = (g(N1 + h) - g(N1)) / h; return g(N1) + s * (N - N1)
WS = [np.array(w) / 2 for w in [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]]; VS = [np.array(v, float) for v in [(0, 1, 1), (0, 1, -1)]]
def f(X, Y, U):
    M = np.array([[X, U[0], U[1]], [U[0], Y, U[2]], [U[1], U[2], 1.0]]); d = np.linalg.det(M); Mi = np.linalg.inv(M)
    return [w @ Mi @ w * (4 * d) ** (1 / 3) - g(v @ M @ v / (4 * d) ** (1 / 3)) for v in VS for w in WS]
bad = 0; worst = 0
for p in P:
    h = 1e-6; fd = []
    for k in range(3):
        Up = list(p['U']); Um = list(p['U']); Up[k] += h; Um[k] -= h
        fd.append((np.array(f(p['X'], p['Y'], Up)) - np.array(f(p['X'], p['Y'], Um))) / (2 * h))
    fd = np.array(fd).T   # (8, 3), order: i outer, j inner (as ulemma.grads)
    for ij in range(8):
        for k in range(3):
            lo, hi = p['g'][ij][k]; tol = 1e-5
            if not (lo - tol <= fd[ij, k] <= hi + tol): bad += 1
            worst = max(worst, max(lo - fd[ij, k], fd[ij, k] - hi, 0))
print(f'{len(P)} points x 8 functions x 3 partials: {bad} finite differences outside the Arb enclosure (+-1e-5); worst excess {worst:.2e}')
