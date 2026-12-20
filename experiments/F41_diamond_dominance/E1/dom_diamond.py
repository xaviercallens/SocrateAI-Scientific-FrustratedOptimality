"""F41: dominance half-plane of the diamond zeta. See ../PREREG.md. Exit 2 if a control fails. Run: python3 -I dom_diamond.py"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, ctx
import numpy as np
ctx.prec = 200
N = 20000; PI = arb.pi(); R = arb(N).sqrt(); H = arb(3).sqrt() / 2
def tail3(s): return (R / (R - H)) ** (2 * s) * 4 * PI * (R - H) ** (3 - 2 * s) / (2 * s - 3)
def tail_d(s): return arb(4) ** s * tail3(s)
def counts(mode):
    r = int(N ** 0.5) + 1; cnt = {}
    rng = np.arange(-r, r + 1)
    for a in range(-r, r + 1):
        b, c = np.meshgrid(rng, rng, indexing="ij"); n4 = a * a + b * b + c * c
        if mode == "diamond":
            ev = ((a % 2 == 0) & (b % 2 == 0) & (c % 2 == 0) & ((a + b + c) % 4 == 0)); od = ((a % 2 != 0) & (b % 2 != 0) & (c % 2 != 0) & ((a + b + c) % 4 == 3))
            m = (ev | od)
        else:   # wrong lattice: all same parity only
            m = ((a % 2 == b % 2) & (b % 2 == c % 2))
        m = m & (n4 > 0) & (n4 <= N)
        u, k = np.unique(n4[m], return_counts=True)
        for x, y in zip(u.tolist(), k.tolist()): cnt[x] = cnt.get(x, 0) + y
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
G.control("C2_Z4_matches_F22b_direct_sum", lo.lower() <= arb("13.69098664761") + arb("3e-7") and hi.upper() >= arb("13.69098664761") - arb("3e-7"), {"ours_lo": lo.str(12), "ours_hi": hi.upper().str(12), "F22b": "13.69098664761"})
zw = z_at(wrong, 4)
G.control("C3_wrong_lattice_differs", abs(float((zw - z4).mid())) > 1e-3, {"wrong": zw.str(10), "right": z4.str(10)})
items = sorted(cnt.items()); n1, a1 = items[0]
def margin(s):
    s = arb(s); rest = sum((arb(k) * (arb(n) / 4) ** (-s) for n, k in items[1:]), arb(0)) + tail_d(s)
    return arb(a1) * (arb(n1) / 4) ** (-s) - rest
step = 0.0005; k_lo, k_hi = int(round(1.6 / step)), int(round(3.5 / step))
assert margin(k_hi * step).lower() > 0, "no dominance up to 3.5"
while k_hi - k_lo > 1:
    mid = (k_lo + k_hi) // 2
    if margin(mid * step).lower() > 0: k_hi = mid
    else: k_lo = mid
sd = k_hi * step; print("diamond sigma_dom =", sd)
G.control("PRED_sigma_dom_in_2_to_3.5", 2.0 <= sd <= 3.5, sd)
json.dump({"diamond_sigma_dom": sd}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dom_diamond_results.json"), "w"))
G.require(); print("OK")
