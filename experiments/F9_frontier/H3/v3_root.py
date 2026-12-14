"""Tier B root of zeta(v)(3^v - 1) = (1 + 2^-v)(3^v + 1)  (candidate closed form for v_3; that this root equals
v_3 = sup Re of zeros of sum_{n>=3} n^-u is only Tier X, see torus_x.py)."""
from flint import arb, ctx
ctx.prec = 256
f = lambda v: v.zeta() * (arb(3) ** v - 1) - (1 + arb(2) ** (-v)) * (arb(3) ** v + 1)
lo, hi = arb("2.2"), arb("3")
assert f(lo) > 0 and f(hi) < 0
while hi - lo > arb("1e-30"):
    m = arb(((lo + hi) / 2).mid()); v = f(m)
    if v > 0: lo = m
    elif v < 0: hi = m
    else: break
print("root in [", lo.str(32, radius=False), ",", hi.str(32, radius=False), "]")
