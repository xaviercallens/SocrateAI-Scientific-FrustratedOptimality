"""diagnostic (Tier X, no new iteration): size of the cone at mcc. c* = min over |d|_inf = 1 of max_k (-grad h_k(P0) . d)
for the 8 active functions of it07 (LP on each of the 10 faces), and the same in the Euclidean norm of the E-coordinates
is NOT computed. Conversion: N^3 - m0^3 <= h_x / D and N*^3 - m0^3 <= h_y / D^2, D(P0) = m0^-3."""
import numpy as np, itertools
from scipy.optimize import linprog
s2 = 2 ** .5; m0 = (1 + s2) / 2; m03 = m0 ** 3
P0 = np.array([s2 - 1, s2 - 1, 2 * s2 - 2, 2 * s2 - 2, 4 * s2 - 6])
def D(P): return P[2] * P[3] - P[4] ** 2
def hx(P, x):
    l = x[0] + P[0] * x[1] + P[1] * x[2]; A = l * l + P[2] * x[1] ** 2 + 2 * P[4] * x[1] * x[2] + P[3] * x[2] ** 2
    return (A ** 3 - m03 * D(P)) / D(P) / (3 * m0 ** 2)          # first-order bound on N - m0
def hy(P, y):
    z2 = y[1] - P[0] * y[0]; z3 = y[2] - P[1] * y[0]
    R = D(P) * y[0] ** 2 + P[3] * z2 ** 2 - 2 * P[4] * z2 * z3 + P[2] * z3 ** 2
    return (R ** 3 - m03 * D(P) ** 2) / D(P) ** 2 / (3 * m0 ** 2)  # first-order bound on N* - m0
F = [lambda P, x=x: hx(P, x) for x in [(1, 0, 0), (0, 0, 1), (0, 1, 0), (1, -1, -1)]] + \
    [lambda P, y=y: hy(P, y) for y in [(0, 0, 1), (0, 1, 0), (1, 0, 1), (1, 1, 0)]]
G = np.array([[(f(P0 + e * np.eye(5)[i]) - f(P0 - e * np.eye(5)[i])) / (2 * e) for i in range(5)] for f in F for e in [1e-6]])
print('gradients of the 8 first-order bounds on N - m0 (4 rows) and N* - m0 (4 rows) at P0:'); print(np.round(G, 5))
best = 9
for i in range(5):
    for sg in (-1, 1):
        # variables (d, s): minimise s subject to -G d <= s, d_i = sg, |d_j| <= 1   (s = max_k -g_k.d >= needed decrease rate)
        c = np.zeros(6); c[5] = 1
        A = np.hstack([-G, -np.ones((8, 1))]); b = np.zeros(8)
        bounds = [(-1, 1)] * 5 + [(None, None)]; bounds[i] = (sg, sg)
        r = linprog(c, A_ub=A, b_ub=b, bounds=bounds); best = min(best, r.fun)
        print(f'face d_{i} = {sg:+d}: min over the face of max_k(-g_k.d) = {r.fun:.6f} at d = {np.round(r.x[:5], 4)}')
print('c* =', best, ' => to first order  min(N, N*) <= m0 - c* |P - P0|_inf  near mcc (float, first order only)')
