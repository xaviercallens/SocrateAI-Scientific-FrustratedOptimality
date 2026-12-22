"""F46 (P1 step 1): first-shell dominance thresholds of uncharged cubic Epstein sums (tier X, EpsteinLib float).
Z_L(s) = sum_{x in L, x != 0} |x|^{-2s} in integer norms: cs = Z^3; fcc = D3 = {x in Z^3: x1+x2+x3 even}; bcc = all coordinates
of the same parity (doubled coordinates). No zero with Re s = sigma if a1 n1^-sigma > Z_L(sigma) - a1 n1^-sigma."""
import numpy as np, epsteinlib as E
from scipy.optimize import brentq
L = {"cs": (np.eye(3), 1, 6, 2, 12), "fcc": (np.array([[1., 1., 0.], [1., 0., 1.], [0., 1., 1.]]), 2, 12, 4, 6),
     "bcc": (np.array([[2., 0., 1.], [0., 2., 1.], [0., 0., 1.]]), 3, 8, 4, 6)}
for name, (A, n1, a1, n2, a2) in L.items():
    z = lambda s: E.epstein_zeta(2 * s, A, np.zeros(3), np.zeros(3)).real
    # sanity: first shell from a direct count
    f = lambda s: 2 * a1 * n1 ** -s - z(s)
    sig = brentq(f, 1.6, 4.0, xtol=1e-12)
    T = 2 * np.pi / np.log(n2 / n1)
    print("%-4s shells (%d,%d) (%d,%d) same sign -> phase (k+1/2)T, T=2pi/ln(%d/%d)=%.10f ; dominance sigma*=%.6f ; Z(2)=%.12f" % (name, n1, a1, n2, a2, n2, n1, T, sig, z(2)))
