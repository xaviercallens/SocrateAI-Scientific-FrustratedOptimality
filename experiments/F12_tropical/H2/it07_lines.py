"""it07 (Tier X): lines of the Bain-path phase diagram in (a, u), u <= 1 side (the u >= 1 side is the mirror u -> 1/u, x -> -x).
  u_FCC(a): Bain eigenvalue of FCC = 0 (FCC spinodal).   u_1(a): FCC/BCT coexistence (first order).   u_sn(a): BCT-branch spinodal
  (V' = V'' = 0 at the BCT minimum merging with the barrier).   jump = sqrt2 - c/a at u_1.
Leading-shell (tropical) heuristic for a -> infinity, y = x - X0 < 0, t = beta |y|/3, beta = pi a 2^(1/3):
  V - V_FCC ~ 8 e^{-beta} [ e^t + e^{-2t}/2 - 3/2 - c t^2 ],  c = u e^{beta - beta_b} 4 beta_b / beta^2, beta_b = pi a (3/4) 2^(2/3);
  u_FCC <-> c = 3/2;  u_1 <-> c = c1 := min_t (e^t + e^{-2t}/2 - 3/2)/t^2 at t = t1;  jump of c/a ~ sqrt2 * 3 t1 / beta."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx, fmpq
import bainjet as B
ctx.prec = 200
# universal constants of the heuristic
r = lambda t: (math.exp(t) + math.exp(-2 * t) / 2 - 1.5) / t ** 2
lo, hi = 0.5, 1.5
for _ in range(200):
    m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
    if r(m1) < r(m2): hi = m2
    else: lo = m1
t1 = (lo + hi) / 2; c1 = r(t1)
print("heuristic constants: t1 = %.8f, c1 = %.8f, c1/(3/2) = %.8f, jump * a -> sqrt2*3*t1/(pi 2^(1/3)) = %.6f" % (t1, c1, c1 / 1.5, math.sqrt(2) * 3 * t1 / (math.pi * 2 ** (1 / 3))))
NF, NB = 2 ** (1 / 3), 0.75 * 2 ** (2 / 3)
print("tropical rate: N(FCC) - N(BCC) = %.8f" % (NF - NB))
f = lambda v: float(arb(v).mid())
def roots(fun, xs):
    v = [fun(x) for x in xs]; out = []
    for i in range(len(xs) - 1):
        if (v[i] > 0 and v[i + 1] < 0) or (v[i] < 0 and v[i + 1] > 0):
            lo, hi = xs[i], xs[i + 1]; s = v[i] > 0
            for _ in range(70):
                m = (lo + hi) / 2; w = fun(m)
                if (w > 0) == s: lo = m
                else: hi = m
            out.append((lo + hi) / 2)
    return out
rows = []
print("a | u_sn | u_1 | u_FCC | u_1/u_FCC | c/a at u_1 | jump | jump*a | -log(u_1)/(pi a) | c/a at u_sn")
for a in (10.75, 10.8, 11, 11.5, 12, 13, 13.7479, 14, 16, 20, 24, 30, 40, 60, 80, 120, 200, 400):
    a_ = arb(str(a)); F = B.derivs(a_, B.X0, 2); Bc = B.derivs(a_, -B.X0, 2)
    uF = f(-F[2] / Bc[2])
    def parts(x): return B.derivs(a_, x, 2), B.derivs(a_, -arb(x), 2)
    def h(x):
        p, m = parts(x); return (p[1] * (m[0] - Bc[0]) + (p[0] - F[0]) * m[1]) / (F[0] * Bc[0])
    def g(x):
        p, m = parts(x); return (p[2] * m[1] + p[1] * m[2]) / (F[0] * Bc[0])       # V' = V'' = 0 with u = Theta'(x)/Theta'(-x)
    n = 300
    X0f = f(B.X0); top = X0f - min(0.02, 0.3 / a)
    xs = [arb(-0.02 + (top + 0.02) * i / n) for i in range(n + 1)]
    best = None
    for x in roots(h, xs):
        p, m = parts(x); u = -(p[0] - F[0]) / (m[0] - Bc[0]); V2 = p[2] + u * m[2]
        if u > 0 and V2 > 0: best = (f(u), f(B.ca(x)))
    sn = None
    for x in roots(g, xs):
        p, m = parts(x); u = p[1] / m[1]
        if u > 0 and (sn is None or f(u) < sn[0]) and f(x) > 0: sn = (f(u), f(B.ca(x)))
    u1, ca1 = best if best else (float("nan"), float("nan")); usn, casn = sn if sn else (float("nan"), float("nan"))
    jump = math.sqrt(2) - ca1
    rows.append(dict(a=a, u_sn=usn, u_1=u1, u_FCC=uF, ca_u1=ca1, jump=jump, ca_sn=casn))
    print("%8.4f | %.8e | %.8e | %.8e | %.5f | %.8f | %.6f | %.4f | %.6f | %.6f" % (a, usn, u1, uF, u1 / uF, ca1, jump, jump * a, -math.log(u1) / (math.pi * a) if u1 == u1 else float("nan"), casn))
json.dump(dict(t1=t1, c1=c1, rows=rows), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "it07_lines.json"), "w"), indent=1)
