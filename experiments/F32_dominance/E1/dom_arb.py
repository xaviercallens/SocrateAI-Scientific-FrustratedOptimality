"""F32: certify the dominance half-plane in Arb. See ../PREREG.md. Exit 2 if a control fails."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, ctx
ctx.prec = 200
D = os.path.dirname(os.path.abspath(__file__)); N = 20000
PI = arb.pi(); R = arb(N).sqrt(); H = arb(3).sqrt() / 2
def tail(s):                       # bound for sum over integer v, |v|^2 > N, of |v|^(-2 s); s > 3/2
    return (R / (R - H)) ** (2 * s) * 4 * PI * (R - H) ** (3 - 2 * s) / (2 * s - 3)
def margin(coef, s, tailscale=1):  # |a1| n1^-s - (sum_{n != n1, n<=N} |a|n^-s + tail) ; certified if lower end > 0
    n1, a1 = coef[0]; s = arb(s)
    rest = sum((arb(a) * arb(n) ** (-s) for n, a in coef[1:]), arb(0)) + tail(s) * tailscale
    return arb(a1) * arb(n1) ** (-s) - rest
def sigma_dom(coef, tailscale=1, lo=1.6, hi=3.5, step=0.0005):
    # monotone: bisection on the grid
    k_lo, k_hi = int(round(lo / step)), int(round(hi / step))
    assert margin(coef, k_hi * step, tailscale).lower() > 0
    while k_hi - k_lo > 1:
        mid = (k_lo + k_hi) // 2
        if margin(coef, mid * step, tailscale).lower() > 0: k_hi = mid
        else: k_lo = mid
    return k_hi * step
G = Guard(); G.pi_check(PI); res = {}
C = {m: [tuple(x) for x in json.load(open(os.path.join(D, f"coef_{m}.json")))] for m in ("nacl", "col", "pent2", "tri3", "pent", "cscl", "zns")}
# C1: tail formula vs exact r3 sum on [N, 2N] at s = 2.2 (r3 by enumeration of lattice points)
import itertools, math
s = 2.2; r = int((2 * N) ** 0.5) + 1; ex = 0.0
for x in range(-r, r + 1):
    for y in range(-r, r + 1):
        z2 = x * x + y * y
        for z in range(0, r + 1):
            n = z2 + z * z
            if N < n <= 2 * N: ex += (1 if z == 0 else 2) * n ** -s
G.control("C1_tail_exceeds_exact_N_2N", tail(2.2) > arb(ex), {"formula": tail(2.2).str(8), "exact": ex})
out = {}
for m in C:
    out[m] = sigma_dom(C[m]); print(m, "sigma_dom =", out[m], flush=True)
second = {"nacl": 2.2895, "cscl": 2.3615, "zns": 2.1955}
for m, v in second.items(): G.control(f"C2_second_hand_{m}", v - 0.001 <= out[m] <= v + 0.02, {"ours": out[m], "handoff": v})   # addendum 1
def float_sigma(coef):                     # plain float, full sum to N, no tail
    n1, a1 = coef[0]; lo, hi = 1.6, 3.5
    for _ in range(60):
        mid = (lo + hi) / 2
        if sum(a * n ** -mid for n, a in coef[1:]) / (a1 * n1 ** -mid) > 1: lo = mid
        else: hi = mid
    return hi
for m in C: fs = float_sigma(C[m]); G.control(f"C5_above_float_{m}", out[m] >= fs - 0.001, {"ours": out[m], "float_full_sum": round(fs, 4)})   # addendum 1
for m in ("nacl", "pent2"):
    d = abs(sigma_dom(C[m], tailscale=1e-3) - out[m]); G.control(f"C3_tail_not_decisive_{m}", d < 0.01, d)
for m in C: G.control(f"C4_monotone_{m}", margin(C[m], out[m] + 0.1).lower() > 0, None)
G.require(); res = {"sigma_dom": out, "controls": G.results}
json.dump(res, open(os.path.join(D, "dom_results.json"), "w"), indent=1); print("DONE", json.dumps(out))
