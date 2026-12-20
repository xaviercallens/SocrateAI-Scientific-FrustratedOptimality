"""F41 v3 (addenda 1 and 3: lower tail over both D3 cosets): dominance half-plane of the diamond zeta. See ../PREREG.md, Addendum 1. Exit 2 if a control fails;
nothing is printed as a verdict or written before every control passed. Run: python3 -I dom_diamond_v2.py"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, ctx
ctx.prec = 200
N = 20000; PI = arb.pi(); R = arb(N).sqrt(); H = arb(3).sqrt() / 2
def tail3(s): return (R / (R - H)) ** (2 * s) * 4 * PI * (R - H) ** (3 - 2 * s) / (2 * s - 3)
def tail_d(s): return arb(4) ** s * tail3(s)
def counts(mode):
    r = int(N ** 0.5) + 1; cnt = {}
    for a in range(-r, r + 1):
        a2 = a * a
        for b in range(-r, r + 1):
            ab = a2 + b * b
            if ab > N: continue
            for c in range(-r, r + 1):
                n4 = ab + c * c
                if n4 == 0 or n4 > N: continue
                if mode == "diamond":
                    pa, pb, pc = a % 2, b % 2, c % 2
                    ok = (pa == 0 and pb == 0 and pc == 0 and (a + b + c) % 4 == 0) or (pa == 1 and pb == 1 and pc == 1 and (a + b + c) % 4 == 3)
                else:
                    ok = (a % 2 == b % 2) and (b % 2 == c % 2)
                if ok: cnt[n4] = cnt.get(n4, 0) + 1
    return cnt
def z_at(cnt, s): return sum((arb(k) * (arb(n) / 4) ** (-arb(s)) for n, k in sorted(cnt.items())), arb(0))
G = Guard(); G.pi_check(PI)
cnt = counts("diamond"); wrong = counts("wrong")
G.control("C4_first_shells", cnt.get(3) == 4 and cnt.get(8) == 12 and cnt.get(11) == 12, {"3": cnt.get(3), "8": cnt.get(8), "11": cnt.get(11)})
import math
s = 2.2; r = int((2 * N) ** 0.5) + 1; ex = 0.0
for x in range(-r, r + 1):
    for y in range(-r, r + 1):
        z2 = x * x + y * y
        for z in range(0, r + 1):
            n = z2 + z * z
            if N < n <= 2 * N: ex += (1 if z == 0 else 2) * n ** -s
G.control("C1_tail_exceeds_exact_N_2N", tail3(2.2) > arb(ex), {"formula": tail3(2.2).str(8), "exact": ex})
z4 = z_at(cnt, 4); lo = z4; hi = z4 + tail_d(4)
# C2 (a1): the bracket [Z_trunc(4), Z_trunc(4) + tail_d(4)] must contain F22b's theta-function value of Z(4)
# (F22b/VERIFY.md, 13.6909866476136507574895, independent third evaluation), as a true Arb inclusion.
TH = arb("13.6909866476136507574895") + arb(0, arb("1e-21"))
G.control("C2_Z4_bracket_contains_F22b_theta_value", lo.upper() < TH.lower() and TH.upper() < hi.lower(), {"lo": lo.str(15), "hi": hi.str(15), "theta": TH.str(22)})
# C5 (a1): tail_d(s) must exceed a rigorous LOWER bound of the true tail sum_{v in diamond, |v|^2 > N/4} |v|^(-2s),
# taken over the sublattice D3 (cell volume 2, covering radius 1): >= (1/2) int_{|y| > R+1} (|y|+1)^(-2s) dy, R = sqrt(N)/2.
def lower_tail_D3(s):
    s = arb(s); rho = arb(1); T0 = arb(N).sqrt() / 2 + 2 * rho
    return 2 * 2 * PI * (T0 ** (3 - 2 * s) / (2 * s - 3) - 2 * rho * T0 ** (2 - 2 * s) / (2 * s - 2) + rho * rho * T0 ** (1 - 2 * s) / (2 * s - 1))
c5 = {str(x): (tail_d(arb(x)).str(8), lower_tail_D3(arb(x)).str(8)) for x in ("2.2", "2.2065", "3")}
G.control("C5_tail_exceeds_lower_bound_of_true_tail", all(tail_d(arb(x)).lower() > lower_tail_D3(arb(x)).upper() for x in ("2.2", "2.2065", "3")), c5)
zw = z_at(wrong, 4)
G.control("C3_wrong_lattice_differs", abs(float((zw - z4).mid())) > 1e-3, {"wrong": zw.str(10), "right": z4.str(10)})
items = sorted(cnt.items()); n1, a1 = items[0]
def margin(k):  # s = k/2000 exactly
    s = arb(k) / 2000; rest = sum((arb(k) * (arb(n) / 4) ** (-s) for n, k in items[1:]), arb(0)) + tail_d(s)
    return arb(a1) * (arb(n1) / 4) ** (-s) - rest
# C6 (a1): the margin used must lie below an independent upper bound of the true margin,
# a1*(n1/4)^(-s) - (Z_trunc(s) - a1*(n1/4)^(-s)) - lower_tail_D3(s); catches a margin with the tail dropped or shrunk.
def true_margin_upper(k):
    s = arb(k) / 2000; t1 = arb(a1) * (arb(n1) / 4) ** (-s)
    return 2 * t1 - z_at(cnt, s) - lower_tail_D3(s)
G.control("C6_margin_below_upper_bound_of_true_margin", all(margin(k).upper() < true_margin_upper(k).lower() for k in (4400, 4413, 4500, 6000)), None)
k_lo, k_hi = 3200, 7000                      # s = 1.6 and 3.5, step 1/2000
G.control("B0_dominance_at_3.5", margin(k_hi).lower() > 0, None)
G.require()
while k_hi - k_lo > 1:
    mid = (k_lo + k_hi) // 2
    if margin(mid).lower() > 0: k_hi = mid
    else: k_lo = mid
G.control("B1_bisection_brackets", margin(k_hi).lower() > 0 and not margin(k_lo).lower() > 0, {"k_lo": k_lo, "k_hi": k_hi})
G.control("PRED_sigma_dom_in_2_to_3.5", 4000 <= k_hi <= 7000, f"{k_hi}/2000")
G.require()
sd = f"{k_hi}/2000"; print("diamond sigma_dom =", sd, "=", k_hi / 2000, " margin there:", margin(k_hi).str(10))
json.dump({"diamond_sigma_dom": sd, "version": "a3"}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dom_diamond_v3_results.json"), "w"))
print("OK")
