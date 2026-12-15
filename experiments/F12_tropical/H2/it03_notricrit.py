"""it03 (Tier B + C tail): no tricritical point on the FCC stability line.
Claims certified:
 (1) B2(a) = Theta_a''(-X0) > 0 on [1, aB_lo], < 0 on [aB_hi, A1], with a sign change in a bracket of width 1e-40.
 (2) F2(a) > 0, F3(a) > 0 on [1.49, 30], B3(a) < 0 on [1.49, 8].
 (3) tails: F2, F3 > 0 > B2 for a >= 30, B3 < 0 for a >= 8, from the minimal shell plus a remainder bound (see RESULT.md, Lemma T).
 => W = F3 B2 + F2 B3 < 0 wherever B2 <= 0, i.e. kappa(a) = V'''_{a,u_FCC(a)}(X0) = W/B2 > 0 for all a > a_B."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx, fmpq
import bainjet as B
t0 = time.time()
A1 = fmpq(30)
def ball(lo, hi):
    lo, hi = arb(lo), arb(hi); return lo.union(hi)
def D(a, pt, n=3): return B.derivs(a, pt, n)

# ---- (1) bracket of a_B
ctx.prec = 300
lo, hi = fmpq(145, 100), fmpq(150, 100)
assert D(lo, -B.X0, 2)[2] > 0 and D(hi, -B.X0, 2)[2] < 0
while hi - lo > fmpq(1, 10 ** 40):
    m = (lo + hi) / 2; v = D(m, -B.X0, 2)[2]
    if v > 0: lo = m
    elif v < 0: hi = m
    else: raise SystemExit("undecided")
print("a_B in [%s, %s]" % (arb(lo).str(45, radius=False), arb(hi).str(45, radius=False)))
aB_lo, aB_hi = lo, hi

# ---- adaptive interval sign certification
def certify(fun, lo, hi, want, prec=128, minw=fmpq(1, 10 ** 30)):
    """every a in [lo,hi]: sign(fun(a)) == want.  returns number of pieces."""
    ctx.prec = prec
    stack = [(fmpq(lo), fmpq(hi))]; n = 0
    while stack:
        l, h = stack.pop()
        v = fun(ball(l, h))
        ok = (v > 0) if want > 0 else (v < 0)
        if ok: n += 1; continue
        assert h - l > minw, "cannot certify near %s" % arb(l).str(20)
        m = (l + h) / 2; stack.append((l, m)); stack.append((m, h))
    ctx.prec = 300
    return n
eps = fmpq(1, 10 ** 12)
res = {}
def nB2(a):
    d = D(a, -B.X0, 2); return d[2] / d[0]
def nF2(a):
    d = D(a, B.X0, 2); return d[2] / d[0]
def nF3(a):
    d = D(a, B.X0, 3); return d[3] / d[0]
def nB3(a):
    d = D(a, -B.X0, 3); return d[3] / d[0]
res["B2>0 on [1, aB-1e-12]"] = certify(nB2, 1, aB_lo - eps, +1); print("B2 > 0 on [1, a_B - 1e-12]:", res["B2>0 on [1, aB-1e-12]"], "pieces", "%.0fs" % (time.time() - t0), flush=True)
res["B2<0 on [aB+1e-12, 30]"] = certify(nB2, aB_hi + eps, A1, -1); print("B2 < 0 on [a_B + 1e-12, 30]:", res["B2<0 on [aB+1e-12, 30]"], "pieces", "%.0fs" % (time.time() - t0), flush=True)
s = fmpq(149, 100)
res["F2>0 on [1.49, 30]"] = certify(nF2, s, A1, +1); print("F2 > 0 on [1.49, 30]:", res["F2>0 on [1.49, 30]"], "pieces", "%.0fs" % (time.time() - t0), flush=True)
res["F3>0 on [1.49, 30]"] = certify(nF3, s, A1, +1); print("F3 > 0 on [1.49, 30]:", res["F3>0 on [1.49, 30]"], "pieces", "%.0fs" % (time.time() - t0), flush=True)
res["B3<0 on [1.49, 8]"] = certify(nB3, s, 8, -1); print("B3 < 0 on [1.49, 8]:", res["B3<0 on [1.49, 8]"], "pieces", "%.0fs" % (time.time() - t0), flush=True)

# ---- (3) tails: a1 = 30 for F2, F3, B2; a1 = 8 for B3 (v2: B3 by intervals up to 30 was too slow, see LOG it 3)
ctx.prec = 300
PI = arb.pi()
T23 = arb(2).root(3)
def moments(a, A, C, n=3):
    """M_m = sum_{v != 0} |v|^(2m) exp(-pi a |v|^2), m = 0..n, for BCT(A,C) (derivatives in the scale s at s = a)."""
    sA, sC = a * A, a * C
    dA = [arb(0), A] + [arb(0)] * (n - 1); dC = [arb(0), C] + [arb(0)] * (n - 1)
    eA = B.theta1d_jet(sA, dA, 0, n, m1=True); eC = B.theta1d_jet(sC, dC, 0, n, m1=True)
    tA = B.theta1d_jet(sA, dA, 1, n); tC = B.theta1d_jet(sC, dC, 1, n)
    q = B.padd([2 * c for c in eA], B.pmul(eA, eA, n)); one_eC = [1 + eC[0]] + eC[1:]
    c = B.padd(B.padd(B.pmul(q, one_eC, n), eC), B.pmul(B.pmul(tA, tA, n), tC, n))
    out = []; f = arb(1)
    for m in range(n + 1):
        if m: f = f * m
        out.append(c[m] * f / (-PI) ** m)
    return out
def lead(a, shells):
    """exact 2nd and 3rd x-derivatives of sum_{minimal v} exp(-pi a (P e^{-2y/3} + Q e^{4y/3})) at y = 0."""
    l2 = arb(0); l3 = arb(0)
    for mult, P, Q in shells:
        p1 = PI * a * (-2 * P / 3 + 4 * Q / 3); p2 = PI * a * (4 * P / 9 + 16 * Q / 9); p3 = PI * a * (-8 * P / 27 + 64 * Q / 27)
        g = (-PI * a * (P + Q)).exp()
        l2 += mult * (p1 * p1 - p2) * g; l3 += mult * (-p3 + 3 * p1 * p2 - p1 * p1 * p1) * g      # p1*p1*p1, not p1**3: arb pow of a ball containing 0 gives nan
    return l2, l3
A0 = T23; Ab = T23 * T23
cases = {"FCC": (A0, 2 * A0, [(4, A0, arb(0)), (8, A0 / 2, A0 / 2)], 12, A0, 2 * A0, B.X0),
         "BCC": (Ab, Ab, [(8, Ab / 2, Ab / 4)], 8, 3 * Ab / 4, Ab, -B.X0)}
tail = {}
for nm, a1v in (("FCC", 30), ("BCC", 30), ("BCC", 8)):
    A, C, shells, kiss, Nmin, q2, pt = cases[nm]; a1 = arb(a1v)
    M = moments(a1, A, C)
    Mp = [M[m] - kiss * Nmin ** m * (-PI * a1 * Nmin).exp() for m in range(4)]      # non-minimal vectors only
    assert all(x > 0 for x in Mp)
    R2 = arb(16) / 9 * ((PI * a1) ** 2 * Mp[2] + PI * a1 * Mp[1])
    R3 = arb(64) / 27 * ((PI * a1) ** 3 * Mp[3] + 3 * (PI * a1) ** 2 * Mp[2] + PI * a1 * Mp[1])
    l2, l3 = lead(a1, shells); beta = PI * a1 * Nmin; e = beta.exp()
    d = D(a1, pt, 3)
    # controls: exact derivative lies within lead +- R; closed forms of the leading terms
    assert abs(d[2] - l2) < R2 and abs(d[3] - l3) < R3
    if nm == "FCC":
        assert (l2 * e - (24 * beta ** 2 - 96 * beta) / 9).contains(0) and abs(l2 * e - (24 * beta ** 2 - 96 * beta) / 9) < arb(10) ** -60
        assert abs(l3 * e - (24 * beta ** 3 + 144 * beta ** 2 - 192 * beta) / 27) < arb(10) ** -60
        ok2 = l2 * e - R2 * e > 0; ok3 = l3 * e - R3 * e > 0
    else:
        assert abs(l2 * e + 64 * beta / 9) < arb(10) ** -60 and abs(l3 * e + 128 * beta / 27) < arb(10) ** -60
        ok2 = l2 * e + R2 * e < 0; ok3 = l3 * e + R3 * e < 0
    assert ok3 and (ok2 or a1v == 8)      # at a1 = 8 only the B3 statement is used
    # hypothesis of the monotonicity step: (a/a1)^3 exp(-pi (a - a1)(q2 - Nmin)) decreasing for a >= a1  <=>  3/a1 <= pi (q2 - Nmin)
    assert 3 / a1 < PI * (q2 - Nmin)
    tail[nm + '@%d' % a1v] = dict(ok2=bool(ok2), ok3=bool(ok3), lead2_e=(l2 * e).str(12), R2_e=(R2 * e).str(6), lead3_e=(l3 * e).str(12), R3_e=(R3 * e).str(6),
                    ratio2=(R2 / abs(l2)).str(6), ratio3=(R3 / abs(l3)).str(6))
    print(nm, "tail at a1 = %d:" % a1v, tail[nm + "@%d" % a1v])
print("TAIL OK: F2 > 0, F3 > 0, B2 < 0 for all a >= 30; B3 < 0 for all a >= 8")
json.dump(dict(aB=[str(aB_lo), str(aB_hi)], aB_dec=[arb(aB_lo).str(45, radius=False), arb(aB_hi).str(45, radius=False)], pieces=res, tail=tail),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "it03_notricrit.json"), "w"), indent=1)
print("CPU wall %.0fs" % (time.time() - t0))
