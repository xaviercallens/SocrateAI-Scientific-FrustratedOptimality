import time
from flint import arb, acb, ctx
T=40
def Z(s):
    def f(t, an):
        lt = t.log(analytic=an); th = acb(0).modular_theta(acb(0, 1) * t)
        return ((s - 1) * lt).exp() * (th[3] ** 3 - 1) + ((acb(1)/2 - s) * lt).exp() * th[1] ** 3
    return (-1 / s + acb.integral(f, acb(1), acb(T))) * (acb.pi() ** s) / s.gamma()
for prec in (400, 160):
    ctx.prec = prec
    for rad in (0, 1e-6, 1e-2, 0.1):
        s = acb(arb(1.8).union(arb(1.8 + rad)), arb(20.0).union(arb(20.0 + rad)))
        t0 = time.time(); z = Z(s); print(prec, rad, round(time.time() - t0, 3), z.abs_upper().str(3) if hasattr(z,'abs_upper') else '')
