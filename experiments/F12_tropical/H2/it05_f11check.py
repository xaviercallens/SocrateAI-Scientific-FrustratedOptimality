"""it05 (Tier X cross-check): the Bain-path minimiser of V_{a,u} against the 28 BCT ground states of F11-E (RESULT_E.md, 5D float search).
Reads the F11 table (read only); Newton on V' from the F11 c/a; reports max |c/a difference| and the relative V difference."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import bainjet as B
ctx.prec = 200
src = "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F11_rust_phase/RESULT_E.md"
rows = []
for line in open(src):
    c = [s.strip() for s in line.strip().strip("|").split("|")]
    if len(c) >= 14 and c[3] == "ground state":
        rows.append((float(c[0]), float(c[1]), float(c[5]), float(c[6])))
print(len(rows), "rows read")
mx = 0; mv = 0; out = []
for a, u, ca, V in rows:
    a_, u_ = arb(str(a)), arb(str(u)); x = arb(ca).log() - arb(2).log() / 4
    for _ in range(80):
        d = B.Vderivs(a_, u_, x, 2); st = arb((d[1] / d[2]).mid()); x = arb((x - st).mid())
        if abs(st) < arb(10) ** -35: break
    d = B.Vderivs(a_, u_, x, 2); ca2 = float(B.ca(x).mid()); V2 = float(d[0].mid())
    VF = B.jet(a_, B.X0, 0)[0] + u_ * B.jet(a_, -B.X0, 0)[0]; VB = B.jet(a_, -B.X0, 0)[0] + u_ * B.jet(a_, B.X0, 0)[0]
    lowest = bool(d[0] < VF) and bool(d[0] < VB)
    mx = max(mx, abs(ca2 - ca)); mv = max(mv, abs(V2 - V) / V)
    out.append(dict(a=a, u=u, ca_F11=ca, ca_bain=ca2, V_F11=V, V_bain=V2, curv=float((d[2] / d[0]).mid()), below_FCC_BCC=lowest))
    print("a=%5.1f u=%5.2f  c/a F11 %.10f  Bain %.10f  diff %+.1e  V rel diff %+.1e  V''/V %.4g  below FCC and BCC: %s"
          % (a, u, ca, ca2, ca2 - ca, (V2 - V) / V, out[-1]["curv"], lowest))
print("max |c/a diff| = %.2e ; max rel V diff = %.2e ; all below FCC/BCC: %s" % (mx, mv, all(o["below_FCC_BCC"] for o in out)))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "it05_f11check.json"), "w"), indent=1)
