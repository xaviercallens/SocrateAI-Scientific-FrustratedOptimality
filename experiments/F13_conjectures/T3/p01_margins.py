"""p01 (float, Tier X diagnostic): first-order cone margin of the CHART tube lemma along the FCC half of the arc.
Chart: P = P(tau) + d, d in V = {d1 + d2 = 0} (4-dim, transverse to the arc). Tests that vanish on the arc:
  A_x(P) - 1, x in X3 (P not reduced if < 0)
  psi_y(P) = R_y(P)^3 - D(P)^2 Garc(tau*(D(P))), y in Y4  (< 0: strictly dominated by the arc lattice with the same N)
Margin mu(tau) = max over d in V, |d|_inf = 1, of min_k grad_k . d.  The tube lemma needs mu < 0."""
import numpy as np, itertools
from scipy.optimize import linprog, brentq
X3 = [(0, 1, 0), (0, 0, 1), (1, -1, -1)]
Y4 = [(0, 0, 1), (0, 1, 0), (1, 0, 1), (1, 1, 0)]
def arcP(tau): s = 2 + tau; return np.array([tau / s, tau / s, 4 * (1 + tau) / s**2, 4 * (1 + tau) / s**2, -4 / s**2])
Darc = lambda tau: 16 * tau / (2 + tau)**3
Garc = lambda tau: (tau + 1)**3 / (4 * tau**2)
def taustar(D): return brentq(lambda t: Darc(t) - D, 1.0, 2.6)
def A(P, x):
    t2, t3, a, b, c = P; x1, x2, x3 = x; l = x1 + t2 * x2 + t3 * x3
    return l * l + a * x2 * x2 + 2 * c * x2 * x3 + b * x3 * x3
def R(P, y):
    t2, t3, a, b, c = P; y1, y2, y3 = y; z2 = y2 - t2 * y1; z3 = y3 - t3 * y1; D = a * b - c * c
    return D * y1 * y1 + b * z2 * z2 - 2 * c * z2 * z3 + a * z3 * z3
def tests(P):
    D = P[2] * P[3] - P[4]**2; G = Garc(taustar(D))
    return np.array([A(P, x) - 1 for x in X3] + [R(P, y)**3 - D * D * G for y in Y4])
Vb = np.array([[1, -1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 1]], float)
def margin(tau, h=1e-7):
    P = arcP(tau); g = np.array([(tests(P + h * v) - tests(P - h * v)) / (2 * h) for v in Vb]).T  # (7, 4)
    best = -np.inf
    for i in range(4):
        for sg in (-1, 1):
            # maximise s s.t. g d >= s, d_i = sg, |d_j| <= 1 ; variables (d0..d3, s)
            c = np.zeros(5); c[4] = -1
            Aub = np.hstack([-g, np.ones((7, 1))]); bub = np.zeros(7)
            bnds = [(sg, sg) if j == i else (-1, 1) for j in range(4)] + [(None, None)]
            r = linprog(c, A_ub=Aub, b_ub=bub, bounds=bnds, method='highs'); best = max(best, -r.fun)
    return best
if __name__ == '__main__':
    print('check tests vanish on arc:', max(abs(tests(arcP(t))).max() for t in np.linspace(1.42, 1.99, 20)))
    for tau in [2**.5, 1.5, 1.6, 1.7, 1.8, 1.85, 1.9, 1.93, 1.95, 1.97, 1.98, 1.99, 1.995, 1.999]:
        print(f'tau {tau:.4f}  2-tau {2-tau:.4f}  margin mu {margin(tau):+.3e}')
