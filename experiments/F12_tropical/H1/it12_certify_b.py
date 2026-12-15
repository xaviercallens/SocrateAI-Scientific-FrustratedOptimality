"""it12: Arb certificate of the branch and bound it11 for (b), FCC half (Tier B). Same design as it06: the recursion is
redone from the root box; float leaves are only hints (code, tau'); a failed hint triggers every test, then bisection.
Tests on a box X (certain Arb comparisons, 128 bits):
  1: D - Dmax > 0     2: a - b > 0 or |c| - a/2 > 0     10+i: x_i^T G x_i - 1 < 0
  100+j: D - 1/2 >= 0, 1 <= tau' <= 2, D - Darc(tau') >= 0 and 4 tau'^2 R_{y_j}^3 - (tau'+1)^3 D^2 < 0
         (every lattice of the box is strictly dominated by the arc lattice tau')
  3: X inside P(tau_i) + [-r, r]^5 for a float tau_i in [sqrt2, TAUG] (r exact fraction)
  4: X inside Q0 + [-delta, delta]^5 or Q1 + [-delta, delta]^5 (delta exact fraction)
Usage: it12_certify_b.py leavesb.raw r delta"""
import sys, itertools, time, json, struct, array, math
from flint import arb, ctx, fmpq
ctx.prec = 128
raw = array.array('d'); 
with open(sys.argv[1], 'rb') as f:
    f.seek(0, 2); n = f.tell() // 8; f.seek(0); raw.fromfile(f, n)
NL = n // 12; table = {}
pk = struct.Struct('10d')
for i in range(NL):
    table[raw[12 * i:12 * i + 10].tobytes()] = i
print('float leaves read:', NL, flush=True)
s2f = 2 ** .5; H = 0.0005; TAUG = 1.955; IMAX = int((TAUG - s2f) / H)
from fractions import Fraction as Fr
_r = Fr(sys.argv[2]); _d = Fr(sys.argv[3]); r_t = arb(_r.numerator) / _r.denominator; delta = arb(_d.numerator) / _d.denominator
s2 = arb(2).sqrt(); m0 = (1 + s2) / 2; m03 = m0 ** 3; Dmax = 40 * s2 - 56
Q0 = [arb(1) / 2, arb(1) / 2, arb(3) / 4, arb(3) / 4, arb(-1) / 4]; Q1 = Q0[:4] + [arb(1) / 4]
XS = [v for v in itertools.product((-1, 0, 1), repeat=3) if v > (0, 0, 0) and v != (1, 0, 0)]
from math import gcd
YS = [v for v in itertools.product((-2, -1, 0, 1, 2), repeat=3) if v > (0, 0, 0) and gcd(gcd(v[0], v[1]), v[2]) == 1 and sum(abs(k) for k in v) <= 4]
AMAX, BMAX = 0.871, 1.011
def arcP(tau): s = 2 + tau; return [tau / s, tau / s, 4 * (1 + tau) / (s * s), 4 * (1 + tau) / (s * s), -4 / (s * s)]
def tau_of_D_float(D):
    lo, hi = 1.0, 2.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if 16 * mid / (2 + mid) ** 3 > D: lo = mid
        else: hi = mid
    return hi
def inside(lo, hi, C, rad):
    return all((arb(lo[i]) - (C[i] - rad)) >= 0 and ((C[i] + rad) - arb(hi[i])) >= 0 for i in range(5))
tau_used = [9.0, 0.0]
def test(code, lo, hi, taup=None):
    if code == 3:
        tc = min(max((lo[0] + hi[0]) / 2, 0.3), 0.4999); idx = round((2 * tc / (1 - tc) - s2f) / H)
        for sh in (0, -1, 1):
            ti = s2f + min(max(idx + sh, 0), IMAX) * H
            if inside(lo, hi, arcP(arb(ti)), r_t):
                tau_used[0] = min(tau_used[0], ti); tau_used[1] = max(tau_used[1], ti); return True
        return False
    if code == 4: return inside(lo, hi, Q0, delta) or inside(lo, hi, Q1, delta)
    t2, t3, a, b, c = [arb(l).union(arb(h)) for l, h in zip(lo, hi)]
    if code == 2: return bool((a - b) > 0) or bool((abs(c) - a / 2) > 0)
    D = a * b - c * c
    if code == 1: return bool((D - Dmax) > 0)
    if 10 <= code < 100:
        x1, x2, x3 = XS[code - 10]; l = x1 + t2 * x2 + t3 * x3
        return bool((l * l + a * (x2 * x2) + c * (2 * x2 * x3) + b * (x3 * x3) - 1) < 0)
    if code >= 100:
        if not ((D - 0.5) >= 0): return False
        if taup is None:
            taup = min(tau_of_D_float(float((D.mid() - D.rad()).mid())) + 1e-9, 2.0)
        if not (1.0 <= taup <= 2.0): return False
        tp = arb(taup)
        if not ((D - 16 * tp / (2 + tp) ** 3) >= 0): return False
        y1, y2, y3 = YS[code - 100]; z2 = y2 - t2 * y1; z3 = y3 - t3 * y1
        R = D * (y1 * y1) + b * z2 * z2 - 2 * c * z2 * z3 + a * z3 * z3
        return bool((4 * tp * tp * R * R * R - (tp + 1) ** 3 * D * D) < 0)
    return False
ALL = [1, 2, 3, 4] + [10 + i for i in range(len(XS))] + [100 + j for j in range(len(YS))]
stack = [((0.0, 0.0, 0.75, 0.75, -AMAX / 2), (0.5, 0.5, AMAX, BMAX, AMAX / 2), False)]
stat = dict(leaves=0, hinted_ok=0, hint_failed=0, extra_splits=0); by = {}; t0 = time.time(); minw = 1.0; nn = 0
while stack:
    lo, hi, free = stack.pop(); nn += 1
    if nn % 2000000 == 0: print('nodes', nn, 'leaves', stat['leaves'], 'stack', len(stack), 't', round(time.time() - t0), flush=True)
    done = False; code = None
    if free:
        for cd in ALL:
            if test(cd, lo, hi): code = cd; done = True; break
    else:
        i = table.get(pk.pack(*lo, *hi))
        if i is not None:
            code = int(raw[12 * i + 10]); taup = raw[12 * i + 11]
            if test(code, lo, hi, taup if code >= 100 else None): done = True; stat['hinted_ok'] += 1
            else:
                stat['hint_failed'] += 1
                for cd in ALL:
                    if test(cd, lo, hi): code = cd; done = True; break
                if not done: stat['extra_splits'] += 1; free = True
    if done:
        stat['leaves'] += 1; by[code] = by.get(code, 0) + 1; continue
    w = [h - l for l, h in zip(lo, hi)]; k = w.index(max(w)); mid = (lo[k] + hi[k]) / 2
    if not (lo[k] < mid < hi[k]) or w[k] < 1e-9: print('CERTIFICATE FAILED at box', lo, hi, stat); raise SystemExit(1)
    minw = min(minw, w[k])
    stack.append((lo, hi[:k] + (mid,) + hi[k + 1:], free)); stack.append((lo[:k] + (mid,) + lo[k + 1:], hi, free))
stat.update(time_s=round(time.time() - t0, 1), smallest_split_edge=minw, nodes=nn, r_tube=sys.argv[2], delta=sys.argv[3],
            tube_tau_range=tau_used, by_code={str(k): v for k, v in sorted(by.items())},
            conclusion='CERTIFIED: every point of the root box violates a necessary condition for being a Pareto-optimal '
                       'lattice with N >= N*, or lies in the tube (code 3) or in the two FCC boxes (code 4)')
print(json.dumps(stat, indent=1))
