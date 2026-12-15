"""it06: Arb certificate of the branch and bound of it05 (Tier B).
The recursion is redone here from the root box, so that coverage of Omega does not depend on the float run:
a box found in the float leaf table is checked with Arb against its recorded exclusion code (if the check fails, every
test is tried, and if all fail the box is bisected); a box not in the table is bisected (widest edge, exact midpoint).
Exclusion tests on a box X (all certain Arb comparisons, 128 bits):
  1: D - Dmax > 0;  2: a - b > 0 or |c| - a/2 > 0;  10+i: x_i^T G x_i - 1 < 0;  100+j: R_{y_j}^3 - m0^3 D^2 < 0;
  3: X inside B = P0 + [-r, r]^5.
Usage: it06_certify.py leaves_<r>.npy-converted text (leaves_<r>.txt) r"""
import sys, itertools, time, json
from flint import arb, ctx
ctx.prec = 128
fn, r_str = sys.argv[1], sys.argv[2]
from fractions import Fraction as Fr
r_loc = arb(Fr(r_str).numerator) / arb(Fr(r_str).denominator)
s2 = arb(2).sqrt(); m0 = (1 + s2) / 2; m03 = m0 ** 3; Dmax = 40 * s2 - 56
assert (Dmax * m03 - 1).contains(0) and abs(float((Dmax * m03 - 1).mid())) < 1e-30
P0 = [s2 - 1, s2 - 1, 2 * s2 - 2, 2 * s2 - 2, 4 * s2 - 6]
XS = [v for v in itertools.product((-1, 0, 1), repeat=3) if v > (0, 0, 0) and v != (1, 0, 0)]
from math import gcd
YS = [v for v in itertools.product((-2, -1, 0, 1, 2), repeat=3) if v > (0, 0, 0) and gcd(gcd(v[0], v[1]), v[2]) == 1 and sum(abs(k) for k in v) <= 4]
AMAX, BMAX = 0.871, 1.011
table = {}
for line in open(fn):
    w = line.split(); table[tuple(float.fromhex(x) for x in w[:10])] = int(w[10])
def ball(l, h): return arb(l).union(arb(h))
def sq_nonneg(x):
    """enclosure of {u^2 : u in x} intersected with [0, inf): returns (lower, upper) as arb numbers"""
    return x * x
def test(code, lo, hi):
    t2, t3, a, b, c = [ball(l, h) for l, h in zip(lo, hi)]
    if code == 3:
        return all((arb(lo[i]) - (P0[i] - r_loc)) >= 0 and ((P0[i] + r_loc) - arb(hi[i])) >= 0 for i in range(5))
    if code == 2:
        return bool((a - b) > 0) or bool((abs(c) - a / 2) > 0)
    D = a * b - c * c
    if code == 1: return bool((D - Dmax) > 0)
    if 10 <= code < 100:
        x1, x2, x3 = XS[code - 10]; l = x1 + t2 * x2 + t3 * x3
        return bool((l * l + a * (x2 * x2) + c * (2 * x2 * x3) + b * (x3 * x3) - 1) < 0)
    if code >= 100:
        y1, y2, y3 = YS[code - 100]; z2 = y2 - t2 * y1; z3 = y3 - t3 * y1
        R = D * (y1 * y1) + b * z2 * z2 - 2 * c * z2 * z3 + a * z3 * z3
        return bool((R * R * R - m03 * D * D) < 0)
    return False
ALL = [1, 2, 3] + [10 + i for i in range(len(XS))] + [100 + j for j in range(len(YS))]
stack = [((0.0, 0.0, 0.75, 0.75, -AMAX / 2), (0.5, 0.5, AMAX, BMAX, AMAX / 2), False)]
stat = dict(leaves=0, hinted_ok=0, hint_failed=0, extra_splits=0, by_code={}); t0 = time.time(); maxdepth_w = 1.0
while stack:
    lo, hi, free = stack.pop()      # free = descendant of a float leaf whose hint failed in Arb: try every test
    key = lo + hi; code = table.get(key); done = False
    if free:
        for cd in ALL:
            if test(cd, lo, hi): code = cd; done = True; break
    elif code is not None:
        if test(code, lo, hi): done = True; stat['hinted_ok'] += 1
        else:
            stat['hint_failed'] += 1
            for cd in ALL:
                if test(cd, lo, hi): code = cd; done = True; break
            if not done: stat['extra_splits'] += 1; free = True
    if done:
        stat['leaves'] += 1; stat['by_code'][code] = stat['by_code'].get(code, 0) + 1; continue
    w = [h - l for l, h in zip(lo, hi)]; k = w.index(max(w)); mid = (lo[k] + hi[k]) / 2
    if not (lo[k] < mid < hi[k]): print('FAILED box', lo, hi, code, stat); raise SystemExit(1)
    maxdepth_w = min(maxdepth_w, w[k])
    stack.append((lo, hi[:k] + (mid,) + hi[k + 1:], free)); stack.append((lo[:k] + (mid,) + lo[k + 1:], hi, free))
stat['time_s'] = round(time.time() - t0, 1); stat['smallest_split_edge'] = maxdepth_w; stat['r_local'] = r_str
stat['by_code'] = {str(k): v for k, v in sorted(stat['by_code'].items())}
stat['conclusion'] = 'CERTIFIED: every point of the root box outside B(P0, r) violates a necessary condition'
print(json.dumps(stat, indent=1))
