"""it04 (Tier B): certified FCC / BCT coexistence points on the Bain path (first-order transition), a in {11, 12, 16, 24, 40}.
Unknowns (x, u): V'_{a,u}(x) = 0 and V_{a,u}(x) = V_{a,u}(X0).  u enters linearly:
   u(x) = -(Theta(x) - Theta_F)/(Theta(-x) - Theta_B),    h(x) := Theta'(x)(Theta(-x) - Theta_B) + (Theta(x) - Theta_F) Theta'(-x) = 0.
A sign change of h between two rational points proves a zero x1 in between (h continuous); then with X = [lo, hi] as a ball:
u1 in u(X); checks: V''_{a,u}(x) > 0 on X x u(X) (strict local minimum), V''_{a,u}(X0) > 0 for u in u(X) (FCC strict local minimum on the
path, i.e. u1 < u_FCC), 0 < u1, and the jump sqrt2 - 2^(1/4) e^x > 0."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx, fmpq
import bainjet as B
ctx.prec = 300
def ball(lo, hi): return arb(lo).union(arb(hi))
out = {}
for a in (11, 12, 16, 24, 40):
    F = B.derivs(a, B.X0, 2); Bc = B.derivs(a, -B.X0, 2)
    def parts(x):
        p = B.derivs(a, x, 2); m = B.derivs(a, -arb(x), 2); return p, m
    def h(x):
        p, m = parts(x); return (p[1] * (m[0] - Bc[0]) + (p[0] - F[0]) * m[1]) / (F[0] * Bc[0])   # V' = Theta'(x) - u Theta'(-x)
    def uof(x):
        p, m = parts(x); return -(p[0] - F[0]) / (m[0] - Bc[0])
    # float search: sign changes of h on a grid, keep roots with u > 0 and V'' > 0
    n = 400; xs = [fmpq(-16, 100) + fmpq(32, 100) * i / n for i in range(n + 1)]
    hv = [h(x) for x in xs]
    cands = []
    for i in range(n):
        if (hv[i] > 0 and hv[i + 1] < 0) or (hv[i] < 0 and hv[i + 1] > 0):
            lo, hi = xs[i], xs[i + 1]; slo = hv[i] > 0
            while hi - lo > fmpq(1, 10 ** 30):
                m_ = (lo + hi) / 2; v = h(m_)
                if v > 0: pos = True
                elif v < 0: pos = False
                else: break
                if pos == slo: lo = m_
                else: hi = m_
            cands.append((lo, hi))
    print("a = %d: %d sign changes of h on [-0.16, 0.16]" % (a, len(cands)))
    for lo, hi in cands:
        X = ball(lo, hi); u = uof(X); p, m = parts(X)
        V2 = p[2] + u * m[2]; V2F = F[2] + u * Bc[2]
        kind = "min" if V2 > 0 else ("max" if V2 < 0 else "?")
        ca = B.ca(X); jump = arb(2).sqrt() - ca
        uF = -F[2] / Bc[2]
        ok = bool(u > 0) and bool(V2 > 0) and bool(V2F > 0) and bool(jump > 0) and bool(h(lo) * h(hi) < 0)
        print("   x in [%s +- 1e-30]  u1 = %s  c/a = %s  jump = %s  %s  V''(x)/V = %s  V''(X0)/V_F = %s  u1/u_FCC = %s  CERTIFIED COEXISTENCE: %s"
              % (arb(lo).str(20, radius=False), u.str(25), ca.str(25), jump.str(12), kind, (V2 / (p[0] + u * m[0])).str(8),
                 (V2F / (F[0] + u * Bc[0])).str(8), (u / uF).str(10), ok))
        if kind == "min" and ok:
            out[a] = dict(x=[str(lo), str(hi)], x_dec=arb(lo).str(30, radius=False), u1=u.str(30), ca=ca.str(30), jump=jump.str(20), u_FCC=uF.str(30),
                          u1_dual=(1 / u).str(30), ca_dual=(arb(2).sqrt() / ca).str(30))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "it04_coex.json"), "w"), indent=1)
