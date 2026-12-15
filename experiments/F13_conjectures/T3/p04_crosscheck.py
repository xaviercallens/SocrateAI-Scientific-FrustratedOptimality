"""p04 (float, Tier X): cross-check of the U-lemma + 2D lemma conclusion with an independent evaluation of N and N*
(enumeration over |k_i| <= 4 in the D3 basis C0, no use of the p_i / q_j formulas).
Samples M = [[X,U1,U2],[U1,Y,U3],[U2,U3,1]] in the region of it01 (1 <= Y <= X <= 3/2, (Y+1)^3 >= sigma^3 X Y,
|U| <= 1/20), lattice basis = chol(M)^T C0. phi = N* - g(N) (g by inversion of the arc). Claim: phi < 0 when U != 0 and
N >= m0; phi <= 0 when U = 0, with equality iff X = Y."""
import numpy as np, itertools
from scipy.optimize import brentq
rng = np.random.default_rng(13)
C0 = np.array([[1, 0, 0], [0, 1, -1], [1, 1, 1]], float)          # columns (1,0,1), (0,1,1), (0,-1,1)
K = np.array([k for k in itertools.product(range(-4, 5), repeat=3) if k != (0, 0, 0)], float)
tau1 = 1.25; sig3 = (2 + tau1) ** 3 / (4 * tau1); m0 = (1 + 2 ** .5) / 2
Nt = lambda t: (2 + t) * (16 * t) ** (-1 / 3); Nst = lambda t: ((t + 1) ** 3 / (4 * t * t)) ** (1 / 3)
TT = np.linspace(1, 2, 200001); NN = Nt(TT); NS = Nst(TT)
def g(N): return np.interp(N, NN, NS)
def NNs(M):
    G = C0.T @ M @ C0; Gi = np.linalg.inv(G); d = np.linalg.det(G)
    q = np.einsum('ki,ij,kj->k', K, G, K).min(); qs = np.einsum('ki,ij,kj->k', K, Gi, K).min()
    return q / d ** (1 / 3), qs * d ** (1 / 3)
def sample(n, eta):
    out = []
    while len(out) < n:
        X = rng.uniform(1, 1.5); Y = rng.uniform(1, X)
        if (Y + 1) ** 3 < sig3 * X * Y: continue
        U = rng.uniform(-eta, eta, 3) * (rng.random() ** 2)   # more mass near U = 0
        out.append((X, Y, U))
    return out
worst_U = -1; worst_W = -1; nU = nlow = 0
for X, Y, U in sample(60000, 0.05):
    M = np.array([[X, U[0], U[1]], [U[0], Y, U[2]], [U[1], U[2], 1.0]])
    N, Ns = NNs(M)
    if N < m0: nlow += 1; continue
    nU += 1; worst_U = max(worst_U, (Ns - g(N)) / np.abs(U).max())
for _ in range(20000):
    X = rng.uniform(1, 1.5); Y = rng.uniform(1, X)
    if (Y + 1) ** 3 < sig3 * X * Y: continue
    N, Ns = NNs(np.diag([X, Y, 1.0]))
    if N < m0: continue
    worst_W = max(worst_W, (Ns - g(N)) / (X - Y) ** 2 if X > Y else -1)
print(f'U != 0: {nU} samples with N >= m0 ({nlow} with N < m0 skipped); max (N* - g(N))/|U|_inf = {worst_U:.4f} (claim < 0)')
print(f'U = 0, X > Y: max (N* - g(N))/(X - Y)^2 = {worst_W:.4f} (claim < 0)')
for t in [1.42, 1.6, 1.8, 1.95, 2.0]:
    N, Ns = NNs(np.diag([1.0, 1.0, t / 2])); print(f'arc tau {t}: N {N:.6f} = {Nt(t):.6f}, N* {Ns:.6f} = {Nst(t):.6f}')
