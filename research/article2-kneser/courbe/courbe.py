#!/usr/bin/env python3
"""Article 2, PREREG_COURBE: sigma*(c) for -1 < c <= -674/1365 by the closed form of Theorem B (H1). Tier X numbers.
Written with AI assistance. Usage: courbe.py"""
import sys
from mpmath import mp, mpf, zeta, log, findroot
mp.dps = 40
N = 6000
def tau_table(n, flip2=False):
    # Delta = q prod (1 - q^k)^24: Euler's pentagonal series raised to the 24th power, exact integers
    pent = {}
    k = 0
    while True:
        done = True
        for kk in ([0] if k == 0 else [k, -k]):
            e = kk * (3 * kk - 1) // 2
            if e < n: pent[e] = pent.get(e, 0) + (-1 if kk % 2 else 1); done = False
        if done: break
        k += 1
    sp = sorted(pent.items()); cur = [0] * n; cur[0] = 1
    for _ in range(24):
        nxt = [0] * n
        for i, v in enumerate(cur):
            if v:
                for e, s in sp:
                    if i + e >= n: break
                    nxt[i + e] += v * s
        cur = nxt
    t = [0] + cur[:n]                      # t[m] = tau(m), m >= 1
    assert t[1] == 1 and t[2] == -24 and t[3] == 252 and t[11] == 534612
    if flip2:                              # mutant: sign of tau(2) flipped, multiplicativity not restored
        t[2] = 24
    return t
def liouville(n):
    lam = [1] * (n + 1); x = list(range(n + 1))
    for p in range(2, n + 1):
        if x[p] == p and all(p % q for q in range(2, int(p ** 0.5) + 1)):
            for m in range(p, n + 1, p):
                while x[m] % p == 0: x[m] //= p; lam[m] = -lam[m]
    return lam
LAM = liouville(N)
def make_F(t):
    co = [(m, LAM[m] * t[m]) for m in range(1, N + 1)]
    def F(sg):
        sg = mpf(sg); L = sum(a * mpf(m) ** (-sg) for m, a in co)
        return log(zeta(sg) * zeta(sg - 11) * L / (zeta(2 * sg) * zeta(2 * sg - 22)))
    return F
def root(F, c, lo=mpf("12.05"), hi=mpf(60)):
    w = log(1 / abs(mpf(c))); assert F(lo) > w > F(hi), (F(lo), w, F(hi))
    for _ in range(140):
        mid = (lo + hi) / 2
        if F(mid) > w: lo = mid
        else: hi = mid
    return (lo + hi) / 2
F = make_F(tau_table(N + 1)); fails = []
def check(name, ok, detail):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    if not ok: fails.append(name)
c2, c3 = mpf(-674) / 1365, mpf(-219) / 910
r2, r3 = root(F, c2), root(F, c3)
check("C1 control h = 2", abs(r2 - mpf("12.569074758974")) < 1e-9, mp.nstr(r2, 20))
check("C1 control h = 3", abs(r3 - mpf("12.194126786028")) < 1e-9, mp.nstr(r3, 20))
if fails: print("STOP: control failed"); sys.exit(1)
rm = root(make_F(tau_table(N + 1, flip2=True)), c2)
check("C2 mutant tau(2) flipped changes the root", abs(rm - r2) > 1e-6, f"{mp.nstr(rm, 14)} (gap {mp.nstr(abs(rm - r2), 3)})")
print("\nP1: eps, root, root - log2(1/eps)   [target log2(2073) = %s]" % mp.nstr(mp.log(2073, 2), 8))
d = []
for k in range(1, 9):
    eps = mpf(10) ** (-k); r = root(F, -1 + eps); d.append(r - mp.log(1 / eps, 2))
    print(f"   1e-{k}  {mp.nstr(r, 14)}  {mp.nstr(d[-1], 10)}")
tgt = mp.log(2073, 2); sel = d[2:6]
ok = all(abs(x - tgt) <= mpf("0.02") for x in sel) and all(abs(sel[i + 1] - tgt) <= abs(sel[i] - tgt) for i in range(3))
print("P1:", "held" if ok else "refuted", "(gaps to the target at eps = 1e-3..1e-6: " + ", ".join(mp.nstr(x - tgt, 3) for x in sel) + ")")
cs = [(-1 + (c2 + 1) * mpf(i) / 200) for i in range(1, 201)]; rs = [root(F, c) for c in cs]
print("P2:", "held" if all(rs[i] > rs[i + 1] for i in range(199)) else "refuted", f"(200 values of c from {mp.nstr(cs[0], 6)} to {mp.nstr(cs[-1], 6)}; roots from {mp.nstr(rs[0], 8)} down to {mp.nstr(rs[-1], 12)})")
print("sample of the curve (c, sigma*):", "; ".join(f"{mp.nstr(cs[i], 5)}: {mp.nstr(rs[i], 8)}" for i in (0, 9, 39, 79, 119, 159, 199)))
print("Leech itself (c = -1), certified in H1: 12.9263417005 — the curve passes above this value for c < %s" % mp.nstr(next(c for c, r in zip(cs, rs) if r < mpf("12.9263417005")), 5))
