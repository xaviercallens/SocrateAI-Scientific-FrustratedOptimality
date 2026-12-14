"""Controls for T1 (exact arithmetic + Arb).  Run:
  taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I controls_rank24_e8.py

(ii) Rank 24: for the 24 Niemeier lattices, theta_L = E_12 + c_L Delta with
     c_L = N_2(L) - 65520/691, N_2 = number of norm-2 vectors = number of roots of the root
     system (0 for Leech).  N_2 is computed from the root-system components
     (|A_n| = n(n+1), |D_n| = 2n(n-1), |E6| = 72, |E7| = 126, |E8| = 240); we check
     rank 24 and the identity N_2 = 24 h (h = Coxeter number, common to all components:
     h(A_n) = n+1, h(D_n) = 2n-2, h(E6,E7,E8) = 12,18,30), then c_L != 0 exactly.
     Leech check: q^2 coefficient of E_12 + c Delta must be 196560 (kissing number).
(iii) Negative control E8 (rank 8, k = 4): theta = E_4, c = 0, and
     Z(s) = 2^{-s} 240 zeta(s) zeta(s-3) has NO zero in Re s > 4.  Certified lower bound
     |zeta(w)| >= zeta(2u)/zeta(u) for Re w = u > 1 (Euler product), hence
     |240 zeta(s) zeta(s-3)| >= 240 * zeta(2s)/zeta(s) * zeta(2s-6)/zeta(s-3) > 0  (s real part).
     We also certify on a grid with Arb that the lower bound is positive (it is, analytically).
"""
import sys
from flint import fmpq, arb, acb, ctx

ctx.prec = 128
NIEMEIER = {  # root systems (Conway-Sloane SPLAG ch.16 / standard list)
    "A1^24": [("A", 1)] * 24, "A2^12": [("A", 2)] * 12, "A3^8": [("A", 3)] * 8,
    "A4^6": [("A", 4)] * 6, "A5^4 D4": [("A", 5)] * 4 + [("D", 4)], "D4^6": [("D", 4)] * 6,
    "A6^4": [("A", 6)] * 4, "A7^2 D5^2": [("A", 7)] * 2 + [("D", 5)] * 2, "A8^3": [("A", 8)] * 3,
    "A9^2 D6": [("A", 9)] * 2 + [("D", 6)], "D6^4": [("D", 6)] * 4,
    "A11 D7 E6": [("A", 11), ("D", 7), ("E", 6)], "E6^4": [("E", 6)] * 4,
    "A12^2": [("A", 12)] * 2, "D8^3": [("D", 8)] * 3, "A15 D9": [("A", 15), ("D", 9)],
    "A17 E7": [("A", 17), ("E", 7)], "D10 E7^2": [("D", 10), ("E", 7), ("E", 7)],
    "D12^2": [("D", 12)] * 2, "A24": [("A", 24)], "D16 E8": [("D", 16), ("E", 8)],
    "E8^3": [("E", 8)] * 3, "D24": [("D", 24)], "Leech": [],
}
def nroots(t, n): return {"A": n * (n + 1), "D": 2 * n * (n - 1)}.get(t, {6: 72, 7: 126, 8: 240}.get(n))
def cox(t, n): return {"A": n + 1, "D": 2 * n - 2}.get(t, {6: 12, 7: 18, 8: 30}.get(n))

A12 = fmpq(65520, 691)
ok = True
print("lattice      rank  h   N_2   c = N_2 - 65520/691   c != 0")
for name, comps in NIEMEIER.items():
    rk = sum(n for _, n in comps) if comps else 24
    N2 = sum(nroots(t, n) for t, n in comps)
    hs = {cox(t, n) for t, n in comps}
    h = hs.pop() if len(hs) == 1 else None
    if comps and (h is None or N2 != 24 * h): ok = False
    if rk != 24: ok = False
    c = fmpq(N2) - A12
    ok &= (c != 0)
    print(f"{name:12s} {rk:4d} {str(h):>3s} {N2:5d}   {str(c):>14s} ~ {float(c.p)/float(c.q):10.4f}   {c != 0}")
print("count =", len(NIEMEIER))
# Leech q^2 check: E_12 coefficient A*sigma_11(2) and tau(2) = -24
cL = fmpq(0) - A12
q2 = A12 * (1 + 2 ** 11) + cL * (-24)
print("Leech: theta coefficient of q^2 =", q2, "(must be 196560 = kissing number):", q2 == 196560)
ok &= (q2 == 196560)
# task-text check: the value 196560 - 65520/691 is NOT the right c for Leech (196560 is N_4, not N_2)
print("note: c(Leech) = -65520/691 =", float(cL.p) / float(cL.q), " (the q^1 coefficient of theta_Leech is N_2 = 0)")

# (iii) E8 negative control
def zlow(u):  # lower bound for |zeta(u+it)|, u > 1 real arb
    return (2 * u).zeta() / u.zeta()
minlb = None
for j in range(1, 401):
    sig = arb(4) + arb(j) / 100          # 4.01 .. 8.00
    lb = 240 * zlow(sig) * zlow(sig - 3)
    minlb = lb if minlb is None else (lb if bool(lb < minlb) else minlb)
    if not bool(lb > 0): ok = False
print("E8: min over sigma in [4.01, 8] of certified lower bound of |240 zeta(s)zeta(s-3)| =", minlb.str(8))
print("    (as sigma -> 4+, bound ~ 240*zeta(8)/zeta(4) * zeta(2+2e)/zeta(1+e) -> 0: no zero, but no uniform gap)")
# E8 cusp part: dim S_4 = 0 so c = 0 exactly
print("E8: c = N_2 - A_4 = 240 - 240 =", 240 - 240)
print("NEGATIVE CONTROL E8 (no zero in Re s > 4, c = 0):", "PASS" if bool(minlb > 0) else "FAIL")
print("RANK-24 CONTROL (24 lattices, all c != 0, Leech q^2 = 196560):", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
