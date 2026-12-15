"""it06 (Tier B): the Ising point (mcc, u = 1).  S(x) = (Theta(x) + Theta(-x))/2 (even part), Aodd(x) = (Theta(x) - Theta(-x))/2.
 (1) S''(0) changes sign at a_h (control: F9-H2 bracket of a_h reproduced by an independent code);
 (2) S''''(0) < 0 on the bracket of a_h: the pitchfork at (a_h, u = 1) is SUBCRITICAL (no Ising critical / tricritical point there);
 (3) zeros of S''''(0) in a: brackets of the two sign changes seen in it02 (neither coincides with a_h);
 (4) field susceptibility at mcc: dx/dh = -Aodd'(0)/S''(0), h = (1-u)/(1+u), at a = 12, 16, 24, 40 (enclosures)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx, fmpq
import bainjet as B
ctx.prec = 300
def S(a, n=4):
    d = B.derivs(a, 0, n); return d          # at x = 0: Theta^(k)(0); even part derivative = Theta^(k)(0) for k even, odd part for k odd
def bis(f, lo, hi, tol):
    lo, hi = fmpq(lo), fmpq(hi); slo = f(lo) > 0
    assert (f(lo) > 0 or f(lo) < 0) and (f(hi) > 0 or f(hi) < 0) and (f(hi) > 0) != slo
    while hi - lo > tol:
        m = (lo + hi) / 2; v = f(m)
        if v > 0: p = True
        elif v < 0: p = False
        else: break
        if p == slo: lo = m
        else: hi = m
    return lo, hi
out = {}
lo, hi = bis(lambda a: S(a, 2)[2], 9, 10, fmpq(1, 10 ** 30))
print("a_h in [%s, %s]   (F9-H2: [9.861032025804360777551, ...561])" % (arb(lo).str(35, radius=False), arb(hi).str(35, radius=False)))
ah = arb(lo).union(arb(hi)); d = S(ah, 4)
print("on this bracket: S''''(0)/Theta(0) =", (d[4] / d[0]).str(20), " negative:", bool(d[4] < 0))
assert d[4] < 0
out["a_h"] = [arb(lo).str(35, radius=False), arb(hi).str(35, radius=False)]; out["S4_over_Theta_at_a_h"] = (d[4] / d[0]).str(20)
for nm, (l, h) in (("S4 zero 1", (8, fmpq(33, 4))), ("S4 zero 2", (52, 56))):
    lo, hi = bis(lambda a: S(a, 4)[4], l, h, fmpq(1, 10 ** 30))
    out[nm] = [arb(lo).str(35, radius=False), arb(hi).str(35, radius=False)]
    d = S(arb(lo).union(arb(hi)), 2)
    print(nm, "in [%s, %s];  S''(0)/Theta there: %s" % (out[nm][0], out[nm][1], (d[2] / d[0]).str(12)))
for a in (12, 16, 24, 40):
    d = S(a, 4); chi = -d[1] / d[2]
    print("a = %d: Aodd'(0)/Theta = %s, S''(0)/Theta = %s, dx/dh at h = 0: %s, S''''(0)/Theta = %s" % (a, (d[1] / d[0]).str(12), (d[2] / d[0]).str(12), chi.str(15), (d[4] / d[0]).str(12)))
    out["chi_%d" % a] = chi.str(20)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "it06_mcc.json"), "w"), indent=1)
