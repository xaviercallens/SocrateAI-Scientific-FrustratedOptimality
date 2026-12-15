"""it00: self-test of bainjet.py against F9-H2 arbtheta.py (values) and finite differences (derivatives)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F9_frontier/H2")
from flint import arb
import bainjet as B, arbtheta as T
for a in (2, 12, 16, 40):
    for nm, x in (("FCC", B.X0), ("BCC", -B.X0), ("mcc", arb(0))):
        v = B.jet(a, x, 0)[0]; w = T.theta_m1(a, *T.LAT[nm])
        assert v.overlaps(w); print(a, nm, v.str(20), "rel diff", ((v - w) / w).str(5))
    d = B.derivs(a, B.X0, 5); e = B.derivs(a, -B.X0, 5); m = B.derivs(a, 0, 5)
    print("  FCC' / Theta:", (d[1] / d[0]).str(5), " BCC':", (e[1] / e[0]).str(5), "(must contain 0: cubic symmetry)")
    # finite differences at a generic point
    x = arb("0.07"); h = arb(10) ** -20
    dd = B.derivs(a, x, 5)
    for k in range(1, 5):
        fd = (B.derivs(a, x + h, k - 1)[k - 1] - B.derivs(a, x - h, k - 1)[k - 1]) / (2 * h)
        print("  k=%d rel diff to FD: %s" % (k, ((dd[k] - fd) / dd[k]).str(5)))
    # duality: V_{a,1} even -> odd derivatives vanish at 0
    V = B.Vderivs(a, 1, 0, 5); print("  V'(0)/V, V'''(0)/V at u=1:", (V[1] / V[0]).str(5), (V[3] / V[0]).str(5))
