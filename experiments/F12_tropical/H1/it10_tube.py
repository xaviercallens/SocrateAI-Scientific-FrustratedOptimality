"""it10: tube lemma along the arc, FCC half tau = (c/a)^2 in [sqrt2, 2]  (Tier B + exact arithmetic).
Arc representative (exact, RESULT.md Lemma 4):  P(tau) = (t, t, a, a, c),  t = tau/(2+tau), a = 4(1+tau)/(2+tau)^2, c = -4/(2+tau)^2,
D(P(tau)) = Darc(tau) = 16 tau/(2+tau)^3,  N*(arc)^3 = g(tau) = (tau+1)^3/(4 tau^2).
Claim T(rho): for every tau in [sqrt2, 2] and every P in P(tau) + [-rho, rho]^5, P != P(tau), one of the 8 functions
   h_D = Darc(tau) - D(P)                          (>= 0 iff N(P) >= N(arc tau), when |v1|^2 = 1 is the minimum)
   h_x = x^T G x - 1,  x in X3                     (>= 0 when v1 is a minimal vector)
   h_y = 4 tau^2 R_y^3 - (tau+1)^3 D^2, y in Y4    (>= 0 necessary for N*(P) >= N*(arc tau))
is < 0 at P.  In words: no lattice with a basis in that box, other than the arc lattice itself, weakly dominates the arc
lattice tau.  Proof scheme as in it07, with tau in a small interval I and all enclosures taken over the hull of
P(I) + [-rho, rho]^5 and over I.
Usage: it10_tube.py rho(fraction) npieces [first_piece last_piece]"""
import sys, os, itertools, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from flint import arb, ctx
ctx.prec = 128
rho_fr = Fr(sys.argv[1]); npieces = int(sys.argv[2])
k0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; k1 = int(sys.argv[4]) if len(sys.argv) > 4 else npieces
X3 = [(0, 1, 0), (0, 0, 1), (1, -1, -1)]
Y4 = [(0, 0, 1), (0, 1, 0), (1, 0, 1), (1, 1, 0)]
def arcP(tau): s = 2 + tau; return [tau / s, tau / s, 4 * (1 + tau) / (s * s), 4 * (1 + tau) / (s * s), -4 / (s * s)]
def Darc(tau): return 16 * tau / ((2 + tau) ** 3)
def Dfun(P): return P[2] * P[3] - P[4] * P[4]
def gradD(P): return [0, 0, P[3], P[2], -2 * P[4]]
def A_and_grad(P, x):
    t2, t3, a, b, c = P; x1, x2, x3 = x; l = x1 + t2 * x2 + t3 * x3
    return l * l + a * (x2 * x2) + c * (2 * x2 * x3) + b * (x3 * x3), [l * (2 * x2), l * (2 * x3), x2 * x2, x3 * x3, 2 * x2 * x3]
def R_and_grad(P, y):
    t2, t3, a, b, c = P; y1, y2, y3 = y; z2 = y2 - t2 * y1; z3 = y3 - t3 * y1; D = Dfun(P)
    R = D * (y1 * y1) + b * z2 * z2 - 2 * c * z2 * z3 + a * z3 * z3
    return R, [-(2 * b * z2 - 2 * c * z3) * y1, -(2 * a * z3 - 2 * c * z2) * y1, b * (y1 * y1) + z3 * z3, a * (y1 * y1) + z2 * z2,
               -2 * c * (y1 * y1) - 2 * z2 * z3]
def hs(P, tau):
    """values and P-gradients of the 8 functions"""
    out = []; D = Dfun(P); gD = gradD(P)
    out.append((Darc(tau) - D, [-g for g in gD]))
    for x in X3:
        A, gA = A_and_grad(P, x); out.append((A - 1, gA))
    for y in Y4:
        R, gR = R_and_grad(P, y)
        out.append((4 * tau * tau * R * R * R - (tau + 1) ** 3 * D * D,
                    [12 * tau * tau * R * R * gR[i] - 2 * (tau + 1) ** 3 * D * gD[i] for i in range(5)]))
    return out
# exact part: h_k(P(tau); tau) = 0 identically. Each h_k(P(tau); tau) (2+tau)^40 is a polynomial in tau of degree < 100,
# so vanishing at 120 distinct rational points proves the identity. Also: at these points every other test vector is
# not shorter (sanity, not needed for the proof).
for i in range(120):
    tau = Fr(141, 100) + Fr(i, 200)
    for v, _ in hs(arcP(tau), tau): assert v == 0
print('exact: h_k(P(tau); tau) = 0 for the 8 functions at 120 rational tau (identity in tau)')
# float sanity check of the gradients (central differences) at tau = 1.7
tau = 1.7; P = arcP(tau); H = hs(P, tau)
for k in range(8):
    for i in range(5):
        e = 1e-6; Pp = list(P); Pm = list(P); Pp[i] += e; Pm[i] -= e
        fd = (hs(Pp, tau)[k][0] - hs(Pm, tau)[k][0]) / (2 * e); assert abs(fd - H[k][1][i]) < 1e-6, (k, i, fd, H[k][1][i])
rho = arb(rho_fr.numerator) / arb(rho_fr.denominator); s2 = arb(2).sqrt()
t0 = time.time(); tot = 0; worst = 0; maxsplit_depth = 2.0
for kp in range(k0, k1):
    lo_t = s2 + (2 - s2) * kp / npieces; hi_t = s2 + (2 - s2) * (kp + 1) / npieces
    T = lo_t.union(hi_t)
    Bx = [(p - rho).union(p + rho) for p in arcP(T)]
    J = [[arb(u) for u in g] for _, g in hs(Bx, T)]
    nW = 0
    for i in range(5):
        for sgn in (-1, 1):
            stack = [tuple((float(sgn), float(sgn)) if j == i else (-1.0, 1.0) for j in range(5))]
            while stack:
                W = stack.pop(); Wa = [arb(l).union(arb(h)) for l, h in W]; ok = False
                for g in J:
                    if (g[0] * Wa[0] + g[1] * Wa[1] + g[2] * Wa[2] + g[3] * Wa[3] + g[4] * Wa[4]) < 0: ok = True; break
                if ok: nW += 1; continue
                w = [h - l for l, h in W]; j = w.index(max(w)); mid = (W[j][0] + W[j][1]) / 2
                if w[j] < 1e-4:
                    print(f'TUBE LEMMA FAILED: piece {kp} tau in [{float(lo_t.mid()):.6f}, {float(hi_t.mid()):.6f}] direction box', W); raise SystemExit(1)
                maxsplit_depth = min(maxsplit_depth, w[j])
                stack.append(W[:j] + ((W[j][0], mid),) + W[j + 1:]); stack.append(W[:j] + ((mid, W[j][1]),) + W[j + 1:])
    tot += nW; worst = max(worst, nW)
print(json.dumps(dict(rho=str(rho_fr), npieces=npieces, pieces_done=[k0, k1], direction_boxes_total=tot, max_per_piece=worst,
                      smallest_split_edge=maxsplit_depth, time_s=round(time.time() - t0, 1),
                      conclusion='CERTIFIED on these pieces: no P != P(tau) in P(tau)+[-rho,rho]^5 weakly dominates the arc lattice tau')))
