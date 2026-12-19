"""Independent point evaluator for F40 control C0: Lambda by direct acb.integral on [1,300], different tolerances; Z = Lambda pi^s / Gamma(s). Same theta formulas as the manuscript (nacl: theta4^3, theta2^3)."""
from flint import arb, acb, ctx
ctx.prec = 1100
def zpoint(c):
    s = acb(c); PI = arb.pi()
    def f(t, an):
        lt = t.log(analytic=an); q = acb(0).modular_theta(acb(0, 1) * t)
        return ((s - 1) * lt).exp() * (q[3] ** 3 - 1) + ((acb(1) / 2 - s) * lt).exp() * q[1] ** 3
    I = acb.integral(f, acb(1), acb(300), rel_tol=arb(2) ** -700, abs_tol=arb(2) ** -900)
    tail = arb("1e-250"); I += acb(arb(0, tail), arb(0, tail))
    return (I - 1 / s) * (PI ** s) / s.gamma()
