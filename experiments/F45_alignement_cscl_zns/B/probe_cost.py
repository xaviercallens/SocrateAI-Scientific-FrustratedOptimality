"""F45 stage-B cost probe (dry run, prereg/F45). Lambda_CsCl(s) = -1/s + 4^-s int_{1/4}^inf v^(1/2-s) (th3^3 - th4^3)(v) dv
+ int_1^inf t^(s-1) (th3(4t)^3 - th2(4t)^3 - 1) dt, truncated at Tc (tails below 2^-prec). Times one value; checks at t = 45 against s = 2 EpsteinLib-validated value."""
import sys, time
from flint import acb, arb, ctx
def th(k, a):      # theta_k(nome exp(-pi a)) as acb, a real positive acb
    q = acb(0).modular_theta(acb(0, 1) * a); return q[{1: 0, 2: 1, 3: 2, 4: 3}[k] if False else {2: 1, 3: 2, 4: 3}[k]]
def Z(s, prec, Tc):   # Tc >= t/2 + 30 so the dropped tails (~e^{-pi Tc}) are far below e^{-pi t/2}; rigorous tail balls still to add
    ctx.prec = prec; s = acb(s)
    f1 = lambda v, an: (acb(0.5) - s).__rpow__(v) if False else (v ** (acb(0.5) - s)) * (th(3, v) ** 3 - th(4, v) ** 3)
    f2 = lambda t, an: (t ** (s - 1)) * (th(3, 4 * t) ** 3 - th(2, 4 * t) ** 3 - 1)
    I1 = acb.integral(f1, acb(0.25), acb(Tc)); I2 = acb.integral(f2, acb(1), acb(Tc))
    lam = -1 / s + acb(4) ** (-s) * I1 + I2
    return lam * acb.pi() ** s / s.gamma()
t0 = time.time(); ctx.prec = 100
v = Z(acb(2), 100, 40); print("Z_CsCl(2) =", v, " (EpsteinLib -0.44887402100684759)", "%.1fs" % (time.time() - t0), flush=True)
for t, prec in ((45.3097, 250), (200, 600), (500, 1300)):
    t0 = time.time(); v = Z(acb(1.8, t), prec, int(t / 2) + 30); print("t=%g prec=%d |Z|=%s  time %.1fs" % (t, prec, abs(v).str(5), time.time() - t0), flush=True)
