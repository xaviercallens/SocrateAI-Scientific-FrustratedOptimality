"""it02 (Tier X scan): one-variable quantities on a grid of a.
  F2 = Theta_a''(X0) (Bain curvature of theta_FCC(a)), B2 = Theta_a''(-X0) (same for BCC), F3, B3 third derivatives.
  u_FCC(a) = -F2/B2 (zero of V''_{a,u}(X0)); kappa(a) = V'''(X0) on that line = F3 - u_FCC B3 = -W/B2... sign(kappa) = sign(W/(-B2)),
  W(a) := F3 B2 + F2 B3  (kappa = W / B2).  A 'tricritical' point would be a zero of W with B2 < 0.
  S4 = fourth derivative at mcc of the even part (u = 1)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import bainjet as B
ctx.prec = 200
rows = []
grid = [1 + i * 0.05 for i in range(1, 20)] + [2 + 0.25 * i for i in range(0, 32)] + [10 + 0.5 * i for i in range(0, 20)] + list(range(20, 81, 4)) + [100, 150, 200, 300]
print("a | F2/Theta_F | B2/Theta_B | u_FCC | kappa/Theta_F | W/(Theta_F Theta_B) | V''(0)/V(0) at u=1 | V''''(0)/V(0) at u=1")
for a in grid:
    a_ = arb(str(a)); F = B.derivs(a_, B.X0, 4); Bc = B.derivs(a_, -B.X0, 4); M = B.derivs(a_, 0, 4)
    f = lambda v: float(v.mid())
    uF = -F[2] / Bc[2]; kap = F[3] - uF * Bc[3]; W = F[3] * Bc[2] + F[2] * Bc[3]
    r = dict(a=a, F2=f(F[2] / F[0]), B2=f(Bc[2] / Bc[0]), uFCC=f(uF), kappa=f(kap / F[0]), W=f(W / (F[0] * Bc[0])),
             S2=f(M[2] / M[0]), S4=f(M[4] / M[0]), F3=f(F[3] / F[0]), B3=f(Bc[3] / Bc[0]))
    rows.append(r)
    print("%7.3f | %+.5e | %+.5e | %+.6e | %+.5e | %+.5e | %+.5e | %+.5e" % (a, r["F2"], r["B2"], r["uFCC"], r["kappa"], r["W"], r["S2"], r["S4"]))
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "it02_scan.json"), "w"), indent=1)
sg = lambda v: (v > 0) - (v < 0)
for key in ("F2", "B2", "W", "F3", "B3", "S2", "S4"):
    ch = [(rows[i]["a"], rows[i + 1]["a"]) for i in range(len(rows) - 1) if sg(rows[i][key]) != sg(rows[i + 1][key])]
    print("sign changes of", key, ":", ch)
