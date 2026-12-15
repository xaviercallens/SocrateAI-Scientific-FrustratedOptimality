"""it03: tilted supporting line + convexity of m_L (first-order bound), and an explicit chord (upper bound):
two-sided certified bracket of the Maxwell gain  G := min(E_FCC, E_BCC)(1) - envelope(1).
Line l(v) = 1 - a^(-3/2) + c - (1 + sigma)(v - 1), t = v - 1:  E_L(v) - l(v) = t^2/v + m_L(v) - c + sigma t.
[C] m_L is convex on (0, 2] (RESULT.md Lemma 2), so m_L(v) >= m_L(1) + m_L'(1) t there.
[C] |t| <= delta:  >= t^2/(1+delta) + b_L t + m_L(1) - c >= m_L(1) - c - b_L^2 (1+delta)/4,  b_L = m_L'(1) + sigma.
[C] t >= delta: >= delta (delta/(1+delta) - |sigma|);  t <= -delta: >= delta (delta - |sigma|)   (m_L > 0).
[B] c := min_L lower(m_L(1) - b_L^2 (1+delta)/4); check the two far bounds exceed c.
Upper bound: chord between FCC at v = 1 - s and BCC at v = 1 + s, weights 1/2:
   chord(1) - (1 - a^(-3/2)) = s^2/(1 - s^2) + (m_FCC(1-s) + m_BCC(1+s))/2."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h3lib import *
import json
a = 16
delta = arb(10) ** (-6)
mF, mB, mm = m("FCC", a, 1), m("BCC", a, 1), m("mcc", a, 1)
dF, dB = dm1("FCC", a), dm1("BCC", a)
print("m_FCC'(1) =", show(dF), "  m_BCC'(1) =", show(dB))
Delta = dF - dB
sigma = arb(float(((-(dF + dB) / 2)).mid()))        # an exact double; any value is admissible
bF, bB = dF + sigma, dB + sigma
cF = mF - bF ** 2 * (1 + delta) / 4; cB = mB - bB ** 2 * (1 + delta) / 4
c = arb(min(cF.lower(), cB.lower()))
assert c <= cF and c <= cB
far1 = delta * (delta / (1 + delta) - abs(sigma)); far2 = delta * (delta - abs(sigma))
assert delta / (1 + delta) > abs(sigma) and far1 > c and far2 > c
gain_upper = mF - c                                  # G <= this
s = arb(float((Delta / 4).mid()))
chord = s ** 2 / (1 - s ** 2) + (m("FCC", a, 1 - s) + m("BCC", a, 1 + s)) / 2
gain_lower = mF - chord                              # G >= this
assert gain_lower > 0
margin = c - mm
assert margin > 0
print("sigma =", sigma.str(12), " Delta = m_F'(1) - m_B'(1) =", show(Delta), " Delta^2/16 =", show(Delta ** 2 / 16, 15))
print("far bounds:", far1.str(5), far2.str(5), " > c =", c.str(20))
print("Maxwell gain G in [", gain_lower.str(15), ",", gain_upper.str(15), "]")
print("coexistence volumes of the test chord: v_FCC = 1 - s, v_BCC = 1 + s, s =", s.str(12))
print("G / D in [", (gain_lower / (mF - mm)).str(8), ",", (gain_upper / (mF - mm)).str(8), "]")
print("margin lower bound c - m_mcc(1) =", show(margin, 40))
print("lattice-only gap D              =", show(mF - mm, 40))
print("METRIC M = margin/(T_a(FCC)-2) >=", show(margin / mF, 30))
print("upper bound of the true margin/(T-2) (from the chord) =", show((chord - mm) / mF, 30))
json.dump({"delta": "1e-6", "sigma": sigma.str(30), "c": c.str(60), "margin_lower": margin.str(50), "M_lower": (margin / mF).str(40),
           "gain_lower": gain_lower.str(30), "gain_upper": gain_upper.str(30), "s": s.str(30)}, open("it03_tilted.json", "w"), indent=1)
