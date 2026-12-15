"""it08 (Tier B + C tail): the u = 1 axis and the last sign needed for the statements.
 (1) F2 > 0 on [1, 1.49]  (with B2 > 0 on [1, a_B - 1e-12] from it03: V''_{a,u}(X0) > 0 for every u > 0 there).
 (2) lambda1(a) := F2 + B2 = V''_{a,1}(X0) (Bain eigenvalue of FCC and of BCC at u = 1): bracket of its zero a_s (control: F9-H2 it10,
     computed there from the 5x5 Hessian), > 0 on [1, a_s - 1e-12], < 0 on [a_s + 1e-12, 30], tail a >= 30.
 (3) S2(a) := V''_{a,1}(0)/2 = Theta_a''(0): < 0 on [1, a_h - 1e-12], > 0 on [a_h + 1e-12, 30] (independent of F9-H2 Theorem C)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx, fmpq
import bainjet as B
t0 = time.time()
def ball(lo, hi): return arb(lo).union(arb(hi))
def certify(fun, lo, hi, want, prec=128, minw=fmpq(1, 10 ** 30)):
    ctx.prec = prec; stack = [(fmpq(lo), fmpq(hi))]; n = 0
    while stack:
        l, h = stack.pop(); v = fun(ball(l, h))
        if (v > 0) if want > 0 else (v < 0): n += 1; continue
        assert h - l > minw, "cannot certify near %s" % arb(l).str(20)
        m = (l + h) / 2; stack.append((l, m)); stack.append((m, h))
    ctx.prec = 300; return n
def bis(f, lo, hi, tol=fmpq(1, 10 ** 40)):
    lo, hi = fmpq(lo), fmpq(hi); slo = f(lo) > 0
    assert (f(lo) > 0 or f(lo) < 0) and (f(hi) > 0 or f(hi) < 0) and (f(hi) > 0) != slo
    while hi - lo > tol:
        m = (lo + hi) / 2; v = f(m)
        if v > 0: p = True
        elif v < 0: p = False
        else: raise SystemExit("undecided")
        if p == slo: lo = m
        else: hi = m
    return lo, hi
ctx.prec = 300
eps = fmpq(1, 10 ** 12); out = {}
nF2 = lambda a: (lambda d: d[2] / d[0])(B.derivs(a, B.X0, 2))
out["F2>0 on [1,1.49]"] = certify(nF2, 1, fmpq(149, 100), +1); print("F2 > 0 on [1, 1.49]:", out["F2>0 on [1,1.49]"], "pieces", flush=True)
def lam1(a):
    F = B.derivs(a, B.X0, 2); Bc = B.derivs(a, -B.X0, 2); return (F[2] + Bc[2]) / Bc[0]
lo, hi = bis(lam1, 12, 16)
out["a_s"] = [arb(lo).str(45, radius=False), arb(hi).str(45, radius=False)]
print("a_s in [%s, %s]   (F9-H2 it10: [13.74789730491248863738965, ...39642])" % tuple(out["a_s"]))
assert lo >= fmpq("1374789730491248863738965/100000000000000000000000") and hi <= fmpq("1374789730491248863739642/100000000000000000000000")
out["lam1>0 on [1, a_s-1e-12]"] = certify(lam1, 1, lo - eps, +1); print("lambda1 > 0 on [1, a_s - 1e-12]:", out["lam1>0 on [1, a_s-1e-12]"], "pieces  %.0fs" % (time.time() - t0), flush=True)
out["lam1<0 on [a_s+1e-12, 30]"] = certify(lam1, hi + eps, 30, -1); print("lambda1 < 0 on [a_s + 1e-12, 30]:", out["lam1<0 on [a_s+1e-12, 30]"], "pieces  %.0fs" % (time.time() - t0), flush=True)
# tail a >= 30 (numbers of it03: leading terms and remainders at a1 = 30, times e^{beta}):
#   F2 e^{beta_F} <= (24 b^2 - 96 b)/9 + R_F with R_F <= 1.63e-46 for a >= 30;  -B2 e^{beta_B} >= 64 b_B/9 - 1.38e-11
#   F2 + B2 < 0  <=  ((24 b^2)/9 + 1) e^{-(beta_F - beta_B)} < 64 b_B / 9 - 1, and the left side decreases in a for a >= 30 while the right side increases.
PI = arb.pi(); a1 = arb(30); NF = arb(2).root(3); NB = 3 * arb(2).root(3) ** 2 / 4
bF, bB = PI * a1 * NF, PI * a1 * NB
lhs = (24 * bF ** 2 / 9 + 1) * (-(bF - bB)).exp(); rhs = 64 * bB / 9 - 1
assert lhs < rhs and 2 / a1 < PI * (NF - NB)
print("tail a >= 30: (24 b^2/9 + 1) e^{-(bF-bB)} = %s < 64 bB/9 - 1 = %s ; a^2 e^{-pi a (NF-NB)} decreasing since 2/a < pi (NF - NB)" % (lhs.str(8), rhs.str(8)))
S2 = lambda a: (lambda d: d[2] / d[0])(B.derivs(a, 0, 2))
lo, hi = bis(S2, 9, 10)
out["a_h"] = [arb(lo).str(45, radius=False), arb(hi).str(45, radius=False)]; print("a_h in [%s, %s]" % tuple(out["a_h"]))
out["S2<0 on [1, a_h-1e-12]"] = certify(S2, 1, lo - eps, -1); print("S2 < 0 on [1, a_h - 1e-12]:", out["S2<0 on [1, a_h-1e-12]"], "pieces  %.0fs" % (time.time() - t0), flush=True)
out["S2>0 on [a_h+1e-12, 30]"] = certify(S2, hi + eps, 30, +1); print("S2 > 0 on [a_h + 1e-12, 30]:", out["S2>0 on [a_h+1e-12, 30]"], "pieces  %.0fs" % (time.time() - t0), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "it08_axis.json"), "w"), indent=1)
