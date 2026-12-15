"""it01 (kill test, Tier X): Bain profile of V_{a,u} at a = 16 and 24 across the FCC boundary.
Midpoint Arb arithmetic used as a multiprecision float (no certification here)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import bainjet as B
ctx.prec = 200
def mid(v): return arb(v.mid())
def newton(a, u, x, it=60):
    for _ in range(it):
        d = B.Vderivs(a, u, x, 2); step = mid(d[1] / d[2]); x = mid(x - step)
        if abs(step) < arb(10) ** -40: break
    return x
out = {}
for a in (16, 24):
    X0 = mid(B.X0)
    F = B.derivs(a, X0, 4); Bc = B.derivs(a, -X0, 4)
    uF = mid(-F[2] / Bc[2]); kap = mid(F[3] - uF * Bc[3]); mu4 = mid(F[4] + uF * Bc[4])
    print("a =", a, " u_FCC =", uF.str(15, radius=False), " kappa/Theta_FCC =", (kap / F[0]).str(8, radius=False),
          " V''''/Theta_FCC =", (mu4 / F[0]).str(8, radius=False))
    # grid of Theta(x), Theta(-x)
    n = 1200; xs = [arb(-45 + 105 * i / n) / 100 for i in range(n + 1)]      # x in [-0.45, 0.60]
    P = [B.jet(a, x, 0)[0] for x in xs]; M = [B.jet(a, -x, 0)[0] for x in xs]
    def gmin(u):
        vals = [float(((p + u * m) / (F[0] + u * Bc[0])).mid()) for p, m in zip(P, M)]
        i = min(range(n + 1), key=lambda k: vals[k]); x = newton(a, u, mid(xs[i]))
        V = B.Vderivs(a, u, x, 2); VF = F[0] + u * Bc[0]
        return x, float(((V[0] - VF) / VF).mid()), float((V[2] / V[0]).mid())
    rows = []
    for f in ("0.5", "0.8", "0.9", "0.95", "0.98", "0.99", "0.995", "0.999", "1.0", "1.001", "1.01", "1.05"):
        u = mid(uF * arb(f)); x, rel, curv = gmin(u)
        rows.append((f, float(u.mid()), float(B.ca(x).mid()), rel, curv))
        print("  u/u_FCC = %-6s u = %.10f  global min on the Bain path: c/a = %.10f  (V - V_FCC)/V_FCC = %+.3e  V''/V = %.4g" % rows[-1])
    # bisection for the coexistence value u_1: smallest u with a non-FCC global minimum
    lo, hi = uF * arb("0.3"), uF
    def isF(u):
        x, rel, c = gmin(u); return abs(float((x - X0).mid())) < 1e-12 or rel >= 0
    assert isF(lo) and not isF(hi)
    for _ in range(50):
        m = mid((lo + hi) / 2)
        if isF(m): lo = m
        else: hi = m
    x, rel, curv = gmin(hi)
    print("  coexistence u_1 = %.12f (u_1/u_FCC = %.8f): BCT minimum at c/a = %.10f, jump of c/a = %.6f, FCC still a local min there (V''_FCC > 0)"
          % (float(hi.mid()), float((hi / uF).mid()), float(B.ca(x).mid()), 2 ** 0.5 - float(B.ca(x).mid())))
    out[a] = dict(u_FCC=float(uF.mid()), kappa_rel=float((kap / F[0]).mid()), u_1=float(hi.mid()), ca_at_u1=float(B.ca(x).mid()), rows=rows)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "it01_kill.json"), "w"), indent=1)
