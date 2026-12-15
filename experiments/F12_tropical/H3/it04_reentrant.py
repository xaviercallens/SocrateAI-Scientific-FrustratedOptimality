"""it04: sign of H(v) := E_FCC(v) - E_BCC(v) as a function of the specific volume v at a = 16 (lattice level).
H(v) = G(a v^(2/3)) - G(a v^(-2/3))/v,  G(s) = theta_FCC(s) - theta_BCC(s);  for s < 1 use Poisson G(s) = -s^(-3/2) G(1/s).
Duality [C]: H(1/v) = -v H(v), so only v > 1 is computed.  Output: point signs, bracket of the outer root v* (bisection,
signs certified at the two ends), adaptive certified sign cover of [1 + 1e-12, v* - w] and [v* + w, 1e4]."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h3lib import *
import arbtheta as T, json, time
a = arb(16)
F, B = LAT["FCC"], LAT["BCC"]
def G(s):
    s = arb(s)
    if s.mid() >= 1:
        return T.theta_m1(s, *F) - T.theta_m1(s, *B)
    r = 1 / s
    return -(r * r.sqrt()) * (T.theta_m1(r, *F) - T.theta_m1(r, *B))
def H(v):
    v = arb(v); w = v.root(3) ** 2
    return G(a * w) - G(a / w) / v
def sgn(x):
    return 1 if x > 0 else (-1 if x < 0 else 0)
print("point values (v > 1: low density; by duality H(1/v) = -v H(v)):")
for v in ("1.000001", "1.01", "1.3", "2", "8", "32", "64", "128", "512", "4096"):
    h = H(arb(v)); print("  v =", v, " H =", h.str(12), " sign", sgn(h), " H/m_FCC(v) =", (h / m("FCC", 16, arb(v))).str(8))
for v in ("0.5", "0.001953125"):
    h = H(arb(v)); print("  v =", v, " H =", h.str(12), " sign", sgn(h))
# outer root: bisection on exact binary rationals
from fractions import Fraction
lo, hi = Fraction(2), Fraction(512)
assert sgn(H(arb(2))) == 1 and sgn(H(arb(512))) == -1
while hi - lo > Fraction(1, 10 ** 30):
    mid = (lo + hi) / 2
    s = sgn(H(arb(mid.numerator) / arb(mid.denominator)))
    if s == 1: lo = mid
    elif s == -1: hi = mid
    else: break
fa = lambda q: arb(q.numerator) / arb(q.denominator)
assert sgn(H(fa(lo))) == 1 and sgn(H(fa(hi))) == -1
print("outer root v* in [", fa(lo).str(32), ",", fa(hi).str(32), "], a^(3/2) = 64;  rho* = 1/v* =", (1 / fa(lo)).str(20))
# certified sign cover: geometric grids (in v-1, |v-64|), each cell subdivided adaptively (at most 12 levels)
def cover(x0, x1, want, stats, depth=0):
    """certify sign(H) == want on [x0, x1] (doubles), subdividing."""
    ball = arb(x0).union(arb(x1))        # rigorous hull of the two doubles (no rounding issue)
    assert ball.contains(arb(x0)) and ball.contains(arb(x1))
    if sgn(H(ball)) == want:
        stats[0] += 1; return True
    if depth > 12: stats[1].append((x0, x1)); return False
    mid = (x0 + x1) / 2
    return cover(x0, mid, want, stats, depth + 1) & cover(mid, x1, want, stats, depth + 1)
def geom(lo, hi, r):
    xs = [lo]
    while xs[-1] * r < hi: xs.append(xs[-1] * r)
    return xs + [hi]
t0 = time.time(); w = 1e-9
# region A = [1 + 1e-12, 64 - w]: cells 1 + t (t geometric up to 7) and 64 - t (t geometric from w to 56)
ptsA = [1 + t for t in geom(1e-12, 7.0, 1.05)] + sorted(64 - t for t in geom(w, 56.0, 1.05))
ptsB = [64 + t for t in geom(w, 1e4 - 64, 1.05)]
assert ptsA == sorted(ptsA) and ptsA[0] == 1 + 1e-12 and ptsA[-1] == 64 - w
st1 = [0, []]; ok1 = all([cover(x0, x1, 1, st1) for x0, x1 in zip(ptsA, ptsA[1:])])
print("H > 0 on [1 + 1e-12, 64 - 1e-9]:", ok1, " boxes", st1[0], " failures", len(st1[1]), flush=True)
st2 = [0, []]; ok2 = all([cover(x0, x1, -1, st2) for x0, x1 in zip(ptsB, ptsB[1:])])
print("H < 0 on [64 + 1e-9, 1e4]:", ok2, " boxes", st2[0], " failures", len(st2[1]), " time %.1fs" % (time.time() - t0))
# H(64) = G(256) - G(1)/64 and G(1) = 0 exactly (FCC* = BCC): sign of G(256) without cancellation
g256 = T.theta_m1(arb(256), *F) - T.theta_m1(arb(256), *B)
print("G(256) =", g256.str(10), " => H(64) = G(256) < 0:", bool(g256 < 0), "; outer root in (64 - 1e-9, 64)")
json.dump({"vstar_lo": str(lo), "vstar_hi": str(hi), "cover_pos": ok1, "cover_neg": ok2, "boxes": [st1[0], st2[0]]}, open("it04_reentrant.json", "w"), indent=1)
