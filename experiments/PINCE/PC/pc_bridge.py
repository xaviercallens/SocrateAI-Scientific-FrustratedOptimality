"""PC bridge: (1) the F41 diamond shell counts and the h117 |a_zns| are the same coefficients; (2) at s = 2.196 the two
margins differ only through the tail bound. Reads the repo scripts' own functions; no new method."""
import sys, os, importlib.util, io, contextlib
from fractions import Fraction as F
W = sys.argv[1]
X = os.path.join(W, "experiments/XCHECK_ramanujan_round10"); sys.path.insert(0, X)
src = open(os.path.join(X, "h117.py")).read().split("one = F(1)")[0]   # definitions only (lines 1-54), no statement evaluated
g = {"__name__": "h117defs"}; exec(compile(src, "h117.py", "exec"), g)
ABS, N117 = g["ABS"]["zns"], g["N"]
f41 = open(os.path.join(W, "experiments/F41_diamond_dominance/E1/dom_diamond_v3.py")).read()
defs = f41.split("G = Guard()")[0].split("from flint import arb, ctx")[1]
from flint import arb, ctx
h = {"arb": arb, "ctx": ctx}; exec("from flint import arb, ctx\n" + defs, h)
cnt = h["counts"]("diamond"); N41 = h["N"]
diff = [n for n in range(1, N41 + 1) if F(cnt.get(n, 0)) != F(ABS[n])]
print("N41 =", N41, " N117 =", N117, " coefficient mismatches for n <= N41:", len(diff), diff[:5])
if diff or len(cnt) == 0:
    sys.exit("FAIL: coefficient mismatch")   # V2 finding F2: a mismatch used to exit with rc = 0
print("first shell: F41", min(cnt.items()), " h117 |a_zns(3)| =", ABS[3])
s = arb(2196) / 1000
first = arb(4) * (arb(3) / 4) ** (-s)
part = sum((arb(k) * (arb(n) / 4) ** (-s) for n, k in sorted(cnt.items()) if n != 3), arb(0))
t41 = h["tail_d"](s)
print("s = 2.196 (units n/4): first", first.str(10), " partial(n<=20000, n!=3)", part.str(10), " F41 tail", t41.str(10))
print("  F41 S = (partial+tail)/first =", ((part + t41) / first).str(10), "  without tail:", (part / first).str(10))
t117 = g["tail"]("zns", F(2196, 1000), g["ROOT"]); p117 = g["partial"]("zns", F(2196, 1000), 4, N117); d117 = g["table"](F(2196, 1000))[3] * ABS[3]
print("  h117 S = (partial(n<=20164)+tail)/first in [%.8f, %.8f]; tail/first in [%.6f, %.6f]" % (
    float((p117 + t117).lo / d117.hi), float((p117 + t117).hi / d117.lo), float(t117.lo / d117.hi), float(t117.hi / d117.lo)))
def dec(x, k, up):   # outward decimal rounding of an exact fraction
    q = F(x) * 10 ** k; n = -((-q.numerator) // q.denominator) if up else q.numerator // q.denominator
    return "%d.%0*d" % (n // 10 ** k, k, n % 10 ** k)
print("  h117 outward: S in [%s, %s]; partial/first in [%s, %s]" % (
    dec(F((p117 + t117).lo) / F(d117.hi), 6, False), dec(F((p117 + t117).hi) / F(d117.lo), 6, True),
    dec(F(p117.lo) / F(d117.hi), 6, False), dec(F(p117.hi) / F(d117.lo), 6, True)))
print("  F41 tail/first =", (t41 / first).str(8))
