"""it01: baseline. (1) m_L(1) for FCC, BCC, mcc at a = 16 (Arb); D = m_FCC(1) - m_mcc(1) must match F9-H2 Theorem B.
(2) Independent control of the formula E_L(v) = 1/v - a^(-3/2) + P + Q: direct real-space summation over lattice points
(high precision, truncated at |x| large; NOT rigorous, Tier X) at v = 1 and v = 1.3 for the three lattices."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
from h3lib import *
import itertools
a = 16
for n in ("FCC", "BCC", "mcc"):
    print(n, "m(1) =", show(m(n, a, 1)), " P =", show(P(n, a, 1), 12), " Q =", show(Q(n, a, 1), 12))
Dv = m("FCC", a, 1) - m("mcc", a, 1)
print("D(16) = m_FCC(1) - m_mcc(1) =", show(Dv), " [F9-H2: +1.439108393654919e-26]")
print("m_BCC(1) - m_FCC(1) =", show(m("BCC", a, 1) - m("FCC", a, 1)), "(must contain 0)")
print("relative gain D/(T_a(FCC)-2) =", show(Dv / m("FCC", a, 1), 12))
def direct(name, v, R=26):
    A, C = [float(t) for t in LAT[name]]
    sA, sC = arb(LAT[name][0]), arb(LAT[name][1])
    s = arb(v).root(3) ** 2; pi = arb.pi(); tot = arb(0)
    import math
    nA = int(R / math.sqrt(A)) + 2; nC = int(R / math.sqrt(C)) + 2
    for h in (0, 1):
        for i in range(-nA, nA + 1):
            for j in range(-nA, nA + 1):
                for k in range(-nC, nC + 1):
                    x, y, z = i + h / 2, j + h / 2, k + h / 2
                    if h == 0 and i == 0 and j == 0 and k == 0: continue
                    if A * (x * x + y * y) + C * z * z > R * R: continue
                    r2 = s * (sA * (arb(2*i + h)**2 + arb(2*j + h)**2) + sC * arb(2*k + h)**2) / 4
                    tot += (-pi * a * r2).exp() + arb(a) ** (-1.5) * (-pi * r2 / a).exp()
    return tot
for v in (1, arb("1.3")):
    for n in ("FCC", "BCC", "mcc"):
        formula = 1 / arb(v) - arb(a) ** (-1.5) + m(n, a, v)
        d = direct(n, v)
        print("v =", v, n, " direct - formula =", (d - formula).str(5), " formula E =", formula.str(40))
