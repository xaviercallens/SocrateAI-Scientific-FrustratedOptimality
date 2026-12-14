"""Tier B + C: exclusion for ALL sigma >= SIG0 = 13.412 (no cited dominance theorem needed).
For sigma >= SIG0 write y = 2^-sigma, y0 = 2^-SIG0. With c_k>0:
  A(sigma) = -sum_k c_k (-y)^k >= c_1 y - sum_{k>=2} c_k y^k = 2 c_1 y - m_2(y), m_2(y) = -log g_2(y) = sum c_k y^k.
  (2 c_1 y - m_2(y))/y = 2 c_1 - sum_{k>=2}... = c_1 - sum_{k>=2} c_k y^{k-1}  is non-decreasing in sigma;
  M(sigma)/y = sum_{p>=3,k} c_{p,k} p^{-k sigma} 2^sigma is non-increasing in sigma.
So 2 c_1 y0 - m_2(y0) > M(SIG0) implies A(sigma) > M(sigma) for all sigma >= SIG0; with |ell_2| >= A (Lemma P2).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import common as C
ctx.prec = 256
for sc, expect in (("13.412", True), ("12.7", False)):
    s0 = arb(sc)
    y0 = arb(2) ** (-s0)
    c1 = arb(C.ckp(2, -24, 1)[1])
    m2 = -C.g_p(2, -24, y0).log()
    lhs = 2 * c1 * y0 - m2
    M = C.M_of(s0)
    ok = bool(lhs > M.upper())
    print(f"sigma0 = {sc}: 2 c1 y0 - m2 = {lhs.str(12)}  M = {M.str(12)}  holds: {ok} (expected {expect})")
    assert ok == expect
