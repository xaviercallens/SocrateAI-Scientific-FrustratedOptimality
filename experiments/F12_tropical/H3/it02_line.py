"""it02: supporting-line certificate with slope -1 (tangent of 1/v at v = 1) and monotone bounds.
Line l(v) = 1 - a^(-3/2) + c - (v - 1).  E_L(v) - l(v) = (v-1)^2/v + m_L(v) - c.
[C] |v-1| >= delta: (v-1)^2/v >= delta^2/(1+delta) and m_L > 0.
[C] |v-1| <= delta: P_L decreasing in v, theta_{L*}(a v^(-2/3)) - 1 increasing in v, 1/v decreasing, so
    m_L(v) >= c_L := P_L(1+delta) + (theta_{L*}(a (1-delta)^(-2/3)) - 1)/(1+delta).
[B] c := min(c_FCC, c_BCC) (lower ends), check c <= delta^2/(1+delta), and margin c - m_mcc(1) > 0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h3lib import *
import arbtheta as T, json
a = 16
delta = arb(10) ** (-9)
def c_L(name):
    As, Cs = dual(LAT[name])
    return P(name, a, 1 + delta) + T.theta_m1(arb(a) / (1 - delta).root(3) ** 2, As, Cs) / (1 + delta)
cF, cB = c_L("FCC"), c_L("BCC")
c = arb(min(cF.lower(), cB.lower()))           # a number <= both enclosures
assert c <= cF and c <= cB
far = delta ** 2 / (1 + delta)
assert c < far, "far region not covered"
mm = m("mcc", a, 1); mF = m("FCC", a, 1)
margin = c - mm
assert margin > 0
print("delta =", delta.str(3), " c_FCC =", show(cF), " c_BCC =", show(cB))
print("far-region bound delta^2/(1+delta) =", far.str(5), " > c: True")
print("margin lower bound  c - m_mcc(1) =", show(margin))
print("lattice-only gap    D            =", show(mF - mm))
print("METRIC M = margin/(T_a(FCC)-2)   >=", show(margin / mF, 15))
print("loss (D - margin)/D <=", ((mF - c) / (mF - mm)).str(5))
print("margin / E_mcc(1) >=", (margin / (1 - arb(a) ** (-1.5) + mm)).str(8))
json.dump({"delta": "1e-9", "c": c.str(40), "margin_lower": margin.str(40), "M_lower": (margin / mF).str(30)}, open("it02_line.json", "w"), indent=1)
