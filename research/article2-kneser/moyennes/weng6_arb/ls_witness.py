#!/usr/bin/env python3
"""Lagarias-Suzuki witness for the zero counter (ADD_WENG6_2026-12-23.md, section 1). Written with AI assistance.
I(T, s) = -zeta*(2s) T^(s-1)/(s-1) + zeta*(2-2s) T^(-s)/s, zeta*(s) = pi^(-s/2) Gamma(s/2) zeta(s); critical line Re s = 1/2.
Theorem 2 of arXiv:math/0412039: for T >= 1 all zeros are on the line. The counter (sign changes on the line, winding number
on the right half of the rectangle, the same functions as weng6_arb.py) must return 0 off the line for T = 1 and T = 2 in
1 <= Im s <= 160. T = 1/2 is run as an observation. Exit code 1 if the positive witness fails. Usage: ls_witness.py"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, acb, ctx
import weng6_arb as W
ctx.prec = 300
pi = arb.pi(); half = arb(1) / 2
def zs(s): return pi ** (-s / 2) * (s / 2).gamma() * s.zeta()
def I(T, s): return -zs(2 * s) * T ** (s - 1) / (s - 1) + zs(2 - 2 * s) * T ** (-s) / s
HT = 160; LSPU = 50; SSPU = 20; NH = 120; bad = False
for Tn, Td, role in ((1, 1, "positive witness"), (2, 1, "positive witness"), (1, 2, "observation")):
    T = arb(Tn) / Td
    line = []; unsure = 0
    for j in range((HT - 1) * LSPU + 1):
        v = I(T, acb(half, 1 + arb(j) / LSPU)); re = v.real
        unsure += re.contains(0); line.append(float((re * (pi * (1 + arb(j) / LSPU) / 2).exp()).mid()))   # e^{pi t/2}: scale only
    def phases(points):
        out = []
        for s in points:
            v = I(T, s); sc = (pi * s.imag / 2).exp(); out.append(math.atan2(float((v.imag * sc).mid()), float((v.real * sc).mid())))
        return out
    sr = half + arb(9) / 4
    b0, m0 = W.unwrap(phases([acb(half + arb(9) / 4 * i / NH, 1) for i in range(NH + 1)]))
    sd, m1 = W.unwrap(phases([acb(sr, 1 + arb(j) / SSPU) for j in range((HT - 1) * SSPU + 1)]))
    tp, m2 = W.unwrap(phases([acb(half + arb(9) / 4 * i / NH, HT) for i in range(NH + 1)]))
    total = (b0 + sd - tp) / math.pi
    on, cand = W.count_line(line, 0, len(line) - 1)
    off = round(total) - on
    print(f"T = {Tn}/{Td} ({role}): window 1 <= Im s <= {HT}: total {total:.4f} -> {round(total)}, on the line {on}, off the line {off}, "
          f"avoided-crossing candidates {len(cand)}, sign-unsure points {unsure}, largest phase step {max(m0, m1, m2):.3f}", flush=True)
    if role == "positive witness" and (off != 0 or abs(total - round(total)) > 0.01): bad = True      # criterion of the addendum: 0 off the line, integer total
print("WITNESS:", "FAILED" if bad else "positive witness passed (0 off the line for T = 1 and T = 2)"); sys.exit(1 if bad else 0)
