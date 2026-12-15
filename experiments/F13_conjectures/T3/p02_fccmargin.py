"""p02 (float, Tier X diagnostic): FCC-end lemma in metric coordinates M (Gram of the lattice in the frame of FCC = D3).
N(M) = min_{v in D3} v^T M v / (4 det M)^(1/3);  N*(M) = min_{w in D3*} w^T M^-1 w (4 det M)^(1/3).
M = diag(x, y, z) + off-diagonal u = (u12, u13, u23); chamber x >= y >= z.
f_ij(M) = q_j(M) - ghat(p_i(M)),  j: 4 dual vectors (+-1,+-1,+-1)/2, i: (0,1,1), (0,1,-1).
Margin muF(w) = max over |u|_inf = 1 of min_ij grad_u f_ij(w) . u  (need < 0)."""
import numpy as np, itertools
from scipy.optimize import linprog, brentq
Darc = lambda tau: 16 * tau / (2 + tau)**3
Garc = lambda tau: (tau + 1)**3 / (4 * tau**2)
NF = 2 ** (1 / 3)
def g(N):  # arc N* as a function of N, N <= NF
    N = min(N, NF)
    if N >= NF: return Garc(2.0) ** (1 / 3)
    tau = brentq(lambda t: Darc(t) ** (-1 / 3) - N, 1.0, 2.0); return Garc(tau) ** (1 / 3)
WS = [np.array(s) / 2 for s in [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]]
VS = [np.array((0, 1, 1)), np.array((0, 1, -1))]
def Mof(x, y, z, u):
    return np.array([[x, u[0], u[1]], [u[0], y, u[2]], [u[1], u[2], z]])
def fs(M):
    d = np.linalg.det(M); s = (4 * d) ** (1 / 3); Mi = np.linalg.inv(M)
    q = [w @ Mi @ w * s for w in WS]; p = [v @ M @ v / s for v in VS]
    return np.array([qj - g(pi) for qj in q for pi in p])
def margin(x, y, z, h=1e-7):
    gr = np.array([(fs(Mof(x, y, z, h * e)) - fs(Mof(x, y, z, -h * e))) / (2 * h) for e in np.eye(3)]).T  # (8, 3)
    best = -np.inf
    for i in range(3):
        for sg in (-1, 1):
            c = np.zeros(4); c[3] = -1
            r = linprog(c, A_ub=np.hstack([-gr, np.ones((8, 1))]), b_ub=np.zeros(8),
                        bounds=[(sg, sg) if j == i else (-1, 1) for j in range(3)] + [(None, None)], method='highs')
            best = max(best, -r.fun)
    return best
if __name__ == '__main__':
    print('FCC:', margin(1, 1, 1))
    for tau in [1.98, 1.95, 1.9, 1.85, 1.8, 1.7, 1.6]:
        print(f'arc tau {tau}: z = {tau/2:.3f}  muF {margin(1, 1, tau / 2):+.4f}')
    # chamber x >= y >= z, normalised z = 1: x = 1 + e1 + e2, y = 1 + e2
    worst = -np.inf
    for e1 in np.linspace(0, 0.12, 13):
        for e2 in np.linspace(0, 0.12, 13):
            if e1 + e2 > 0.12: continue
            m = margin(1 + e1 + e2, 1 + e2, 1.0); worst = max(worst, m)
    print('worst muF over chamber x/z <= 1.12:', worst)
