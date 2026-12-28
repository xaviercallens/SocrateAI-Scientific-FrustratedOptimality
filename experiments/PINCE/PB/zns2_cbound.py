"""Control C-bound of ADDENDUM_PB_ZNS2 (tag prereg/PINCE-PB-ZNS2): T = {2, 3, 17}, s = 1.93, at c2 u in {1, 2, 5, 10, 20, 40},
|R(u)| = |Theta(1/u) - C u^(3/2)| (Arb, 256 bits) must lie below SA u^(3/2) E (3/4)(1 + 2E)^2, E = sum_{m>=1} e^(-c2 u m^2),
c2 = pi/(64 q^2). False arm: the same bound with 4 c2 must fail at least once."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = ["pb_stageB2.py", "2,3,17", "-"]
import pb_stageB2 as P
from flint import arb, acb
s = acb(arb("1.93")); Wq, Vt, Vh, Wh, SA, Wmax = P.weights(s); C = P.polar_C(Vh, Wh)
c2 = P.PI / (64 * P.q * P.q)
def bound(cc, u):
    E = sum(((-cc * u * k * k).exp() for k in range(1, 60)), arb(0)) + 2 * (-cc * u * 3600).exp()
    return SA * u ** arb(1.5) * E * arb("0.75") * (1 + 2 * E) ** 2
fails = 0
for m in (1, 2, 5, 10, 20, 40):
    u = arb(m) / c2
    R = abs(P.Theta(Vh, Wh, 1 / acb(u)) - C * acb(u) ** arb(1.5))
    B, Bf = bound(c2, u), bound(4 * c2, u)
    assert R < B, f"bound fails at c2 u = {m}"
    if not R < Bf: fails += 1
    print(f"c2 u = {m:2d}: |R| = {R.str(5)}  bound = {B.str(5)}  ratio <= {(R / B).upper().str(3)}  4c2-bound = {Bf.str(5)}", flush=True)
print("true bound holds at all six points; false arm (4 c2):", fails, "failures ->", "discriminates" if fails else "DOES NOT discriminate")
