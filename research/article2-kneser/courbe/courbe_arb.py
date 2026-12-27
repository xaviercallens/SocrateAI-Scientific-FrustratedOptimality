#!/usr/bin/env python3
"""Article 2, PREREG_COURBE: second evaluator (python-flint Arb, 60 digits) for the same closed form. Written after the
freeze because the frozen mpmath script needs about five hours; it changes no criterion. tau by the recurrence
(n-1) tau(n) = -24 sum_{k<n} sigma(k) tau(n-k)... not used: tau comes from flint's own q-series, an independent route.
Written with AI assistance. Usage: courbe_arb.py [p2]"""
import sys
from flint import arb, ctx, fmpz_poly, fmpz
ctx.dps = 60
N = 6000
def tau_table(n):
    # independent route: tau(m) from Ramanujan's recurrence via eta^24 = (eta^3)^8, eta^3 = sum (-1)^k (2k+1) q^(k(k+1)/2)
    c = [0] * n; k = 0
    while k * (k + 1) // 2 < n:
        c[k * (k + 1) // 2] = (-1) ** k * (2 * k + 1); k += 1
    p = fmpz_poly(c); r = fmpz_poly([1])
    for _ in range(8):
        r = fmpz_poly((r * p).coeffs()[:n])
    co = r.coeffs(); t = [0] + [int(co[i]) if i < len(co) else 0 for i in range(n)]
    assert t[1] == 1 and t[2] == -24 and t[3] == 252 and t[11] == 534612 and t[12] == -370944
    return t
def liouville(n):
    lam = [1] * (n + 1); x = list(range(n + 1))
    for p in range(2, n + 1):
        if x[p] == p and p > 1 and all(p % q for q in range(2, int(p ** 0.5) + 1)):
            for m in range(p, n + 1, p):
                while x[m] % p == 0: x[m] //= p; lam[m] = -lam[m]
    return lam
T = tau_table(N + 1); LAM = liouville(N); CO = [(arb(m).log(), LAM[m] * T[m]) for m in range(1, N + 1)]
def F(sg):
    L = arb(0)
    for lg, a in CO: L += a * (-sg * lg).exp()
    return (sg.zeta() * (sg - 11).zeta() * L / ((2 * sg).zeta() * (2 * sg - 22).zeta())).log()
def root(c, lo="12.05", hi="60"):
    lo, hi = arb(lo), arb(hi); w = (1 / abs(c)).log(); assert F(lo) > w and F(hi) < w
    for _ in range(140):
        mid = arb(((lo + hi) / 2).mid())
        if F(mid) > w: lo = mid
        elif F(mid) < w: hi = mid
        else: break
    return (lo + hi) / 2
f = lambda x, d=14: x.str(d, radius=False)
r2, r3 = root(arb(-674) / 1365), root(arb(-219) / 910)
print("C1 h = 2:", f(r2, 22), "| h = 3:", f(r3, 22), flush=True)
tgt = arb(2073).log() / arb(2).log(); print("target log2(2073) =", f(tgt, 10))
print("eps, root, root - log2(1/eps), gap to the target")
for k in range(1, 9):
    eps = arb(10) ** (-k); r = root(-1 + eps); d = r - (1 / eps).log() / arb(2).log()
    print(f"   1e-{k}  {f(r)}  {f(d, 10)}  {f(d - tgt, 3)}", flush=True)
if len(sys.argv) > 1:
    c2 = arb(-674) / 1365; prev = None; ok = True; out = []
    for i in range(1, 201):
        c = -1 + (c2 + 1) * i / 200; r = root(c)
        if prev is not None and not (r < prev): ok = False
        prev = r
        if i in (1, 10, 40, 80, 120, 160, 200): out.append(f"{f(c, 5)}: {f(r, 8)}")
    print("P2 monotone on 200 values:", ok, "|", "; ".join(out))
