"""it10: a_s = scale at which FCC and BCC stop being local minima of T_a (sign change of the doubly degenerate
'E-type' Hessian eigenvalue, entry [0][0] in the tetragonal frame). Arb bisection; signs certified at both ends."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, fmpq
import arbtheta as T, hess as Hs
def e(a, lat="FCC"):
    g, H = Hs.T_grad_hess(arb(a), *T.LAT[lat]); return H
lo, hi = fmpq(12), fmpq(16)
assert e(lo)[0][0] > 0 and e(hi)[0][0] < 0
while hi - lo > fmpq(1, 10 ** 20):
    m = (lo + hi) / 2; v = e(m)[0][0]
    if v > 0: lo = m
    elif v < 0: hi = m
    else: break
print("a_s in [", arb(lo).str(25, radius=False), ",", arb(hi).str(25, radius=False), "]")
for lat in ("FCC", "BCC"):
    for x in (lo, hi):
        H = e(x, lat); print(lat, "diag signs at", "lo" if x == lo else "hi", ["+" if H[i][i] > 0 else "-" if H[i][i] < 0 else "?" for i in range(5)])
