"""Tier B: own check that Z(s) != 0 for Re s >= 13.412 (dominance of the n=2 term), and the branch condition m_2+M < 2 pi.
|a(n)| <= c (sigma_11(n) + d(n) n^{11/2}) (c = 65520/691, Deligne |tau(n)| <= d(n) n^{11/2}).
sum_n sigma_11(n) n^-s = zeta(s)zeta(s-11),  sum_n d(n) n^{11/2-s} = zeta(s-5.5)^2.
Sum_{n>=3} f(n) (2/n)^sigma is non-increasing in sigma for f >= 0, so it suffices to test sigma = 13.412:
   c [ (zeta zeta(-11) - 1 - (1+2^11) 2^-s) + (zeta(s-5.5)^2 - 1 - 2*2^{5.5-s}) ] 2^s  <  a(2) = 196560.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import common as C
ctx.prec = 256
s = arb("13.412")
c = arb(65520) / 691
lhs = c * ((C.zz(s) - 1 - (1 + arb(2) ** 11) * arb(2) ** (-s))
           + ((s - arb("5.5")).zeta() ** 2 - 1 - 2 * arb(2) ** (arb("5.5") - s))) * arb(2) ** s
print("dominance lhs =", lhs.str(15), " rhs = 196560  holds:", bool(lhs < 196560))
# branch condition  m_2 + M < 2 pi  at sigma = 12.8 (both decrease in sigma)
s0 = arb("12.8")
m2 = -C.g_p(2, -24, arb(2) ** (-s0)).log()
M = C.M_of(s0)
print("m_2 + M at 12.8 =", (m2 + M).str(10), " < 2pi:", bool(m2 + M < 2 * arb.pi()))
