"""it07: local lemma at mcc (Tier B + exact arithmetic).
Claim: for every P in B = P0 + [-r, r]^5, P != P0, at least one of the 8 polynomials h_k is < 0 at P, where
  h_x(P) = (x^T G x)^3 - m0^3 D      (>= 0 is necessary for N(L)  >= m0, since N  <= x^T G x D^(-1/3))
  h_y(P) = R_y^3 - m0^3 D^2          (>= 0 is necessary for N(L*) >= m0, since N* <= (R_y / D) D^(1/3)), R_y = D y^T G^-1 y
for the 4 + 4 pairs of minimal vectors x of mcc and y of mcc*.
Proof scheme: (i) h_k(P0) = 0 exactly (Q(sqrt2), Fractions). (ii) mean value theorem: h_k(P) = grad h_k(xi_k) . (P - P0),
xi_k in B. (iii) J_k = Arb enclosure of grad h_k over B. (iv) cover the surface of the cube |d|_inf = 1 by boxes W and
check for each W: exists k with sup(J_k . W) < 0. Then for P = P0 + |d|_inf d', d' in W: h_k(P) < 0.
Usage: it07_local.py r(as fraction)"""
import sys, os, itertools, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from q2 import *
from flint import arb, ctx
ctx.prec = 128
r_fr = Fr(sys.argv[1])
XS = [(1, 0, 0)] + [v for v in itertools.product((-1, 0, 1), repeat=3) if v > (0, 0, 0) and v != (1, 0, 0)]
from math import gcd
YS = [v for v in itertools.product((-2, -1, 0, 1, 2), repeat=3) if v > (0, 0, 0) and gcd(gcd(v[0], v[1]), v[2]) == 1 and sum(abs(k) for k in v) <= 4]
def Dfun(P): return P[2] * P[3] - P[4] * P[4]
def gradD(P): return [0, 0, P[3], P[2], -2 * P[4]]
def A_and_grad(P, x):
    t2, t3, a, b, c = P; x1, x2, x3 = x; l = x1 + t2 * x2 + t3 * x3
    return l * l + a * (x2 * x2) + c * (2 * x2 * x3) + b * (x3 * x3), [l * (2 * x2), l * (2 * x3), x2 * x2, x3 * x3, 2 * x2 * x3]
def R_and_grad(P, y):
    t2, t3, a, b, c = P; y1, y2, y3 = y; z2 = y2 - t2 * y1; z3 = y3 - t3 * y1; D = Dfun(P)
    R = D * (y1 * y1) + b * z2 * z2 - 2 * c * z2 * z3 + a * z3 * z3
    g = [-(2 * b * z2 - 2 * c * z3) * y1, -(2 * a * z3 - 2 * c * z2) * y1, b * (y1 * y1) + z3 * z3, a * (y1 * y1) + z2 * z2,
         -2 * c * (y1 * y1) - 2 * z2 * z3]
    return R, g
def h_x(P, x, m03):
    A, gA = A_and_grad(P, x); D = Dfun(P); gD = gradD(P)
    return A * A * A - m03 * D, [3 * A * A * gA[i] - m03 * gD[i] for i in range(5)]
def h_y(P, y, m03):
    R, gR = R_and_grad(P, y); D = Dfun(P); gD = gradD(P)
    return R * R * R - m03 * D * D, [3 * R * R * gR[i] - 2 * m03 * D * gD[i] for i in range(5)]
# (i) exact part
r2 = SQRT2
P0e = [r2 - 1, r2 - 1, 2 * r2 - 2, 2 * r2 - 2, 4 * r2 - 6]
m0e = (1 + r2) / 2; m03e = m0e ** 3
assert Dfun(P0e) * m03e == Q2(1), 'D(P0) = m0^-3'
act = []
for x in XS:
    v, _ = h_x(P0e, x, m03e)
    assert v.sign() >= 0, ('primal vector shorter than v1 at P0', x)
    if v == Q2(0): act.append(('x', x))
for y in YS:
    v, _ = h_y(P0e, y, m03e)
    assert v.sign() >= 0, ('dual vector too short at P0', y)
    if v == Q2(0): act.append(('y', y))
print('exact: D(P0) m0^3 = 1; all listed h >= 0 at P0; active (h = 0 exactly):', act)
# float sanity check of the gradient formulas by central differences
import math
P0f = [float(e) for e in P0e]; m03f = float(m03e)
for kind, v in act:
    f = (lambda P: h_x(P, v, m03f)) if kind == 'x' else (lambda P: h_y(P, v, m03f))
    g = f(P0f)[1]
    for i in range(5):
        e = 1e-6; Pp = list(P0f); Pm = list(P0f); Pp[i] += e; Pm[i] -= e
        fd = (f(Pp)[0] - f(Pm)[0]) / (2 * e)
        assert abs(fd - g[i]) < 1e-7, (kind, v, i, fd, g[i])
    print(kind, v, 'grad h at P0 (float):', [round(float(u), 6) for u in g])
# (iii) Arb enclosures of the gradients over B
s2 = arb(2).sqrt(); m03 = ((1 + s2) / 2) ** 3
r = arb(r_fr.numerator) / arb(r_fr.denominator)
P0a = [s2 - 1, s2 - 1, 2 * s2 - 2, 2 * s2 - 2, 4 * s2 - 6]
Bx = [(p - r).union(p + r) for p in P0a]
J = [(h_x(Bx, v, m03) if kind == 'x' else h_y(Bx, v, m03))[1] for kind, v in act]
J = [[arb(u) for u in g] for g in J]
print('max radius of the gradient enclosures over B:', max(float(u.rad()) for g in J for u in g))
# (iv) cover the cube surface
t0 = time.time(); nW = 0; nsplit = 0; minw = 2.0; used = {}
for i in range(5):
    for sgn in (-1, 1):
        stack = [tuple((float(sgn), float(sgn)) if j == i else (-1.0, 1.0) for j in range(5))]
        while stack:
            W = stack.pop(); Wa = [arb(l).union(arb(h)) for l, h in W]; ok = False
            for k, g in enumerate(J):
                S = g[0] * Wa[0] + g[1] * Wa[1] + g[2] * Wa[2] + g[3] * Wa[3] + g[4] * Wa[4]
                if S < 0: ok = True; used[k] = used.get(k, 0) + 1; break
            if ok: nW += 1; continue
            w = [h - l for l, h in W]; j = w.index(max(w)); mid = (W[j][0] + W[j][1]) / 2
            if not (W[j][0] < mid < W[j][1]) or w[j] < 1e-6:
                print('LOCAL LEMMA FAILED at direction box', W); raise SystemExit(1)
            minw = min(minw, w[j]); nsplit += 1
            stack.append(W[:j] + ((W[j][0], mid),) + W[j + 1:]); stack.append(W[:j] + ((mid, W[j][1]),) + W[j + 1:])
print(json.dumps(dict(r=str(r_fr), n_active=len(act), direction_boxes=nW, splits=nsplit, smallest_split_edge=minw,
                      used_constraints={str(act[k]): v for k, v in used.items()}, time_s=round(time.time() - t0, 1),
                      conclusion='CERTIFIED: for every P in B(P0, r), P != P0, some active h_k(P) < 0')))
