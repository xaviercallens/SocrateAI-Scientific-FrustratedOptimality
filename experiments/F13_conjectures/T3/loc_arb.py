"""Localisation certificate in Arb (python-flint, 128 bits): Tier B.
Replays the BFS tree of loc_float.py (codes per level in scratch/loc_tree.npz) from the root box. Box endpoints are the
float64 numbers of the float run, taken as exact rationals; the split point is the float midpoint (l + h)/2 computed
in IEEE double exactly as numpy does, and both children use that same number, so the leaves tile the root box exactly
(coverage holds by construction whatever the hints say). Every leaf is re-tested in rigorous interval arithmetic
(intervals with exact arb endpoints, each operation rounded outward through arb .lower()/.upper()); a float hint is
only a suggestion: when it fails, all tests are tried, then the box is bisected further in Arb (DFS, depth <= 12).
Tests (on the whole box): see loc_float.py; the arc lattice tau' of a domination test is an exact rational with
Darc(tau') <= D_lo checked exactly, and Garc(tau'), Darc(tau') are exact rationals.
Usage: loc_arb.py eta Xmax tau1   (same values as the float run)"""
import sys, time, json, itertools
from fractions import Fraction as Fr
import math
from flint import arb, ctx
ctx.prec = 128
eta, Xmax, tau1 = [Fr(a) for a in sys.argv[1:4]]
sig3 = (2 + tau1) ** 3 / (4 * tau1)
def A(q): q = Fr(q); return arb(q.numerator) / arb(q.denominator)
def E(x):  # exact arb of a python float or Fraction
    q = Fr(x); return arb(q.numerator) / arb(q.denominator) if q.denominator & (q.denominator - 1) else arb(q.numerator) * arb(2) ** (-(q.denominator.bit_length() - 1))
class Iv:
    __slots__ = ('l', 'h')
    def __init__(s, l, h=None): s.l = l; s.h = l if h is None else h
    def __add__(s, o):
        if not isinstance(o, Iv): o = Iv(o)
        return Iv((s.l + o.l).lower(), (s.h + o.h).upper())
    __radd__ = __add__
    def __neg__(s): return Iv(-s.h, -s.l)
    def __sub__(s, o):
        if not isinstance(o, Iv): o = Iv(o)
        return Iv((s.l - o.h).lower(), (s.h - o.l).upper())
    def __rsub__(s, o): return Iv(o) - s
    def __mul__(s, o):
        if not isinstance(o, Iv): o = Iv(o)
        ps = [s.l * o.l, s.l * o.h, s.h * o.l, s.h * o.h]
        lo = ps[0].lower(); hi = ps[0].upper()
        for p in ps[1:]:
            pl = p.lower(); ph = p.upper()
            if pl < lo: lo = pl
            if ph > hi: hi = ph
        return Iv(lo, hi)
    __rmul__ = __mul__
    def sq(s):
        a = (s.l * s.l); b = (s.h * s.h)
        hi = a.upper() if a.upper() > b.upper() else b.upper()
        if s.l <= 0 and s.h >= 0: return Iv(arb(0), hi)
        lo = a.lower() if a.lower() < b.lower() else b.lower()
        return Iv(lo, hi)
    def absmax(s): return s.h if s.h > -s.l else -s.l
s2 = arb(2).sqrt(); Dmcc = 40 * s2 - 56
XS = [v for v in itertools.product((-1, 0, 1), repeat=3) if v > (0, 0, 0) and v != (1, 0, 0)]
YS = [v for v in itertools.product((-2, -1, 0, 1, 2), repeat=3) if v > (0, 0, 0) and math.gcd(*v) == 1 and sum(abs(k) for k in v) <= 4]
def inv3(C):
    det = (C[0][0] * (C[1][1] * C[2][2] - C[1][2] * C[2][1]) - C[0][1] * (C[1][0] * C[2][2] - C[1][2] * C[2][0]) + C[0][2] * (C[1][0] * C[2][1] - C[1][1] * C[2][0]))
    return [[Fr(C[(j + 1) % 3][(i + 1) % 3] * C[(j + 2) % 3][(i + 2) % 3] - C[(j + 1) % 3][(i + 2) % 3] * C[(j + 2) % 3][(i + 1) % 3], det) for j in range(3)] for i in range(3)]
def cols_to_K(cols): return inv3([[cols[j][i] for j in range(3)] for i in range(3)])
FRAMES = [cols_to_K([(1, 0, 1), (0, 1, 1), (0, -1, 1)]), cols_to_K([(-1, -1, 0), (-1, 0, -1), (0, -1, -1)])]
FCOEF = []
for K in FRAMES:
    d = {}
    for k in range(3):
        for l in range(k, 3):
            terms = []
            for (p, q) in [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]:
                coef = K[p][k] * K[q][l] + (K[q][k] * K[p][l] if p != q else 0)
                if coef != 0: terms.append(((p, q), A(coef)))
            d[(k, l)] = terms
    FCOEF.append(d)
EtaA, XmaxA, Sig3A = A(eta), A(Xmax), A(sig3)
Darc = lambda t: 16 * t / (2 + t) ** 3
Garc = lambda t: (t + 1) ** 3 / (4 * t * t)
FAULT = __name__ == '__main__' and len(sys.argv) > 5 and sys.argv[5] == 'FAULT'   # planted fault: frame C1 removed
REPAIR_DEPTH = 4 if FAULT else 12
def tau_float(D):
    lo, hi = 1.0, 2.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if 16 * mid / (2 + mid) ** 3 > D: lo = mid
        else: hi = mid
    return hi
class Box:
    def __init__(s, lo, hi):
        s.lo, s.hi = lo, hi
        s.v = [Iv(E(l), E(h)) for l, h in zip(lo, hi)]
        t2, t3, a, b, c = s.v
        s.D = a * b - c.sq()
def t_D_big(B): return B.D.l > Dmcc
def t_gauss(B): return B.D.h < A(Fr(1, 2))
def t_red(B):
    t2, t3, a, b, c = B.v
    if a.l > b.h: return True
    cabs_lo = arb(0) if (c.l <= 0 and c.h >= 0) else (c.l if c.l > 0 else -c.h)
    return cabs_lo > a.h / 2
def t_A(B, x):
    t2, t3, a, b, c = B.v; x1, x2, x3 = x
    L = Iv(arb(x1)) + t2 * x2 + t3 * x3
    q = L.sq() + a * (x2 * x2) + c * (2 * x2 * x3) + b * (x3 * x3)
    return q.h < 1
def tau_prime(B):
    if not (B.D.l >= A(Fr(1, 2))): return None
    tp = Fr(min(tau_float(float(B.D.l)) * (1 + 1e-12), 2.0))
    if not (1 <= tp <= 2 and A(Darc(tp)) <= B.D.l): return None
    return tp
def t_dom(B, y, tp):
    t2, t3, a, b, c = B.v; y1, y2, y3 = y
    z2 = Iv(arb(y2)) - t2 * y1; z3 = Iv(arb(y3)) - t3 * y1
    R = B.D * (y1 * y1) + b * z2.sq() - c * (z2 * z3) * 2 + a * z3.sq()
    if not (R.h > 0): return False
    return (R.h * R.h * R.h) < A(Garc(tp)) * B.D.l * B.D.l
def gram(B):
    t2, t3, a, b, c = B.v; one = Iv(arb(1))
    return {(0, 0): one, (0, 1): t2, (0, 2): t3, (1, 1): a + t2.sq(), (2, 2): b + t3.sq(), (1, 2): c + t2 * t3}
def t_R(B, f):
    G = gram(B); M = {}
    for kl, terms in FCOEF[f].items():
        acc = Iv(arb(0))
        for pq, coef in terms: acc = acc + G[pq] * coef
        M[kl] = acc
    dl = [M[(k, k)].l for k in range(3)]; dh = [M[(k, k)].h for k in range(3)]
    dmin = min(dl, key=lambda x: float(x)); 
    for x in dl:
        if x < dmin: dmin = x
    if not (dmin > 0): return False
    dmax = dh[0]
    for x in dh[1:]:
        if x > dmax: dmax = x
    if not (dmax <= XmaxA * dmin): return False
    srt = sorted(dl, key=lambda x: float(x))
    # two smallest lower ends, exactly: sum of all three minus the largest
    big = dl[0]
    for x in dl[1:]:
        if x > big: big = x
    two = (dl[0] + dl[1] + dl[2] - big)
    if not (two ** 3 >= Sig3A * dh[0] * dh[1] * dh[2]): return False
    for kl in [(0, 1), (0, 2), (1, 2)]:
        if not (M[kl].absmax() <= EtaA * dmin): return False
    return True
def run_test(B, code):
    if code == 1: return t_D_big(B)
    if code == 5: return t_gauss(B)
    if code == 2: return t_red(B)
    if 10 <= code < 10 + len(XS): return t_A(B, XS[code - 10])
    if 100 <= code < 100 + len(YS):
        tp = tau_prime(B); return tp is not None and t_dom(B, YS[code - 100], tp)
    if code == 4 and FAULT: return False   # planted fault: the second FCC representative Q1 is no longer handled
    if code in (3, 4): return t_R(B, code - 3)
    return False
ALL = [1, 5, 2] + [10 + i for i in range(len(XS))] + [3, 4] + [100 + j for j in range(len(YS))]
def split(lo, hi):
    w = [h - l for l, h in zip(lo, hi)]; k = w.index(max(w)); mid = (lo[k] + hi[k]) / 2
    lo2 = list(lo); hi1 = list(hi); lo2[k] = mid; hi1[k] = mid
    return (lo, hi1), (lo2, hi)
stats = dict(leaves=0, hint_ok=0, hint_failed_other_ok=0, repaired_by_split=0, extra_leaves=0, failed=0)
codecount = {}
def certify_leaf(lo, hi, hint, depth=0):
    B = Box(lo, hi)
    if hint and run_test(B, hint):
        if depth == 0: stats['hint_ok'] += 1
        codecount[hint] = codecount.get(hint, 0) + 1; return True
    for c in ALL:
        if c != hint and run_test(B, c):
            if depth == 0: stats['hint_failed_other_ok'] += 1
            codecount[c] = codecount.get(c, 0) + 1; return True
    if depth >= REPAIR_DEPTH: return False
    (l1, h1), (l2, h2) = split(lo, hi)
    ok = certify_leaf(l1, h1, 0, depth + 1) and certify_leaf(l2, h2, 0, depth + 1)
    if ok:
        if depth == 0: stats['repaired_by_split'] += 1
        stats['extra_leaves'] += 1
    return ok
def read_tree(path):
    from array import array
    levels = []
    with open(path, 'rb') as fh:
        nlev = array('q'); nlev.fromfile(fh, 1)
        for _ in range(nlev[0]):
            n = array('q'); n.fromfile(fh, 1); a = array('i'); a.fromfile(fh, n[0]); levels.append(a)
    return levels
if __name__ == '__main__':
    t0 = time.time()
    # root box (same float64 numbers as loc_float.py) contains the domain of Lemmas 1-2 of F12-H1 with D <= Dmcc
    root_lo = [0.0, 0.0, 0.75, 0.75, -0.4355]; root_hi = [0.5, 0.5, 0.871, 1.011, 0.4355]
    amax = (4 * Dmcc / 3).sqrt()
    assert amax < E(root_hi[2]) and 16 * Dmcc / 9 < E(root_hi[3]) and amax / 2 < E(root_hi[4]) and -amax / 2 > E(root_lo[4])
    levels = read_tree(sys.argv[4] if len(sys.argv) > 4 else 'scratch/loc_tree.bin')
    boxes = [(root_lo, root_hi)]; fails = []
    for li, codes in enumerate(levels):
        assert len(codes) == len(boxes), (li, len(codes), len(boxes))
        keep = []
        for (lo, hi), code in zip(boxes, codes):
            if code == 0: keep.append((lo, hi)); continue
            stats['leaves'] += 1
            if not certify_leaf(lo, hi, int(code)):
                stats['failed'] += 1; fails.append((lo, hi, int(code)))
                if len(fails) <= 5: print('FAILED leaf', lo, hi, int(code), flush=True)
                if len(sys.argv) > 5 and len(fails) >= 20: print('planted-fault run: stop after 20 failed leaves'); break
        lows = []; ups = []
        for lo, hi in keep:
            (l1, h1), (l2, h2) = split(lo, hi); lows.append((l1, h1)); ups.append((l2, h2))
        boxes = lows + ups
        if li % 5 == 0: print(f'level {li} leaves so far {stats["leaves"]} t {time.time()-t0:.0f}s', flush=True)
        if len(sys.argv) > 5 and len(fails) >= 20: break
    assert fails or not boxes, 'tree has open boxes at the end'
    res = dict(eta=str(eta), Xmax=str(Xmax), tau1=str(tau1), levels=len(levels), **stats,
               tests_used=dict(sorted(codecount.items())), time_s=round(time.time() - t0, 1),
               status='CERTIFIED' if stats['failed'] == 0 else 'FAILED')
    print(json.dumps(res))
