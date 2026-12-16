"""F13-T1 step 0: second Arb audit of far-zone leaves (code 2, Lemma 7) with EXACT inf-sup interval arithmetic
(fmpq endpoints) in the same expression forms as rust/far.rs, then Arb (300 bits) for cube root and exp.
Reason: audit_far.py evaluates the box polynomials in ball arithmetic (midpoint-radius), which is looser than the
inf-sup intervals of far.rs on wide boxes, so a ball audit can fail on a box that far.rs certifies correctly.
usage: audit_far_infsup.py leaves.txt   (lines: 10 hex floats lo..., hi... [code])  or  --diag file(s) with FAIL lines"""
import sys, os, itertools, math, ast
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, fmpq, ctx
from arbcommon import *
ctx.prec = 300
class I:
    __slots__ = ("lo", "hi")
    def __init__(s, lo, hi=None): s.lo = fmpq(lo) if not isinstance(lo, fmpq) else lo; s.hi = s.lo if hi is None else (fmpq(hi) if not isinstance(hi, fmpq) else hi)
    def __add__(s, o): o = o if isinstance(o, I) else I(o); return I(s.lo + o.lo, s.hi + o.hi)
    def __sub__(s, o): o = o if isinstance(o, I) else I(o); return I(s.lo - o.hi, s.hi - o.lo)
    def __mul__(s, o):
        o = o if isinstance(o, I) else I(o); p = [s.lo * o.lo, s.lo * o.hi, s.hi * o.lo, s.hi * o.hi]; return I(min(p), max(p))
    def sq(s): return s * s                      # far.rs: sq = self * self
    def amax(s): return max(abs(s.lo), abs(s.hi))
def F(x): return fmpq(*float(x).as_integer_ratio())
def det_adj(g):
    g22, g33, g12, g13, g23 = g
    d = g22 * g33 + (g12 * g13 * g23) * 2 - g23.sq() - g22 * g13.sq() - g33 * g12.sq()
    a = [g22 * g33 - g23.sq(), g33 - g13.sq(), g22 - g12.sq(), g13 * g23 - g12 * g33, g12 * g23 - g13 * g22, g12 * g13 - g23]
    return d, a
def vecs(n):
    out = []
    for z in itertools.product(range(-n, n + 1), repeat=3):
        if z == (0, 0, 0) or [c for c in z if c][0] < 0 or math.gcd(math.gcd(abs(z[0]), abs(z[1])), abs(z[2])) != 1: continue
        out.append(z)
    return out
VP, VD = vecs(1), vecs(2)
t0 = arb.pi() * 24
eps0, _ = shell_constants(24)
def check(lo, hi):
    g = [I(F(lo[i]), F(hi[i])) for i in range(5)]; g22, g33, g12, g13, g23 = g
    d, a = det_adj(g)
    c = [(F(lo[i]) + F(hi[i])) / 2 for i in range(5)]
    dl = [max(F(hi[i]) - c[i], c[i] - F(lo[i])) for i in range(5)]
    gc = [I(x) for x in c]; dc, ac = det_adj(gc)
    slack = a[1].amax() * dl[0] + a[2].amax() * dl[1] + 2 * a[3].amax() * dl[2] + 2 * a[4].amax() * dl[3] + 2 * a[5].amax() * dl[4]
    dlo = max(d.lo, dc.lo - slack)
    if not dlo > 0: return False, None
    cb = arb(dlo).root(3)                         # exact cube root ball; use its lower end below via ub(q)
    qs = []
    for v in VP:
        num = I(v[0] * v[0]) + g22 * (v[1] * v[1]) + g33 * (v[2] * v[2]) + g12 * (2 * v[0] * v[1]) + g13 * (2 * v[0] * v[2]) + g23 * (2 * v[1] * v[2])
        qs.append(ub(arb(num.hi) / cb))
    for w in VD:
        w1, w2, w3 = w
        pc = ac[0] * (w1 * w1) + ac[1] * (w2 * w2) + ac[2] * (w3 * w3) + ac[3] * (2 * w1 * w2) + ac[4] * (2 * w1 * w3) + ac[5] * (2 * w2 * w3)
        gr = [g33 * (w1 * w1) + I(w3 * w3) - g13 * (2 * w1 * w3),
              g22 * (w1 * w1) + I(w2 * w2) - g12 * (2 * w1 * w2),
              g12 * (-2 * w3 * w3) - g33 * (2 * w1 * w2) + g23 * (2 * w1 * w3) + g13 * (2 * w2 * w3),
              g13 * (-2 * w2 * w2) + g23 * (2 * w1 * w2) - g22 * (2 * w1 * w3) + g12 * (2 * w2 * w3),
              g23 * (-2 * w1 * w1) + g13 * (2 * w1 * w2) + g12 * (2 * w1 * w3) - I(2 * w2 * w3)]
        nh = pc.hi + sum((gr[i].amax() * dl[i] for i in range(5)), fmpq(0))
        qs.append(ub(arb(nh) / (cb * cb)))
    qs.sort(key=lambda x: float(x.mid()))
    val = sum(((t0 * (N0 - q)).exp() for q in qs[:8]), arb(0)) / 8
    return bool(val > 1 + eps0), val
boxes = []
if sys.argv[1] == "--diag":
    for fn in sys.argv[2:]:
        for ln in open(fn):
            if ln.startswith("FAIL lo"):
                parts = ln.split("hi")
                lo = [float.fromhex(x) for x in ast.literal_eval(parts[0].split("lo", 1)[1].strip())]
                hi = [float.fromhex(x) for x in ast.literal_eval(parts[1].strip())]
                boxes.append((lo, hi))
else:
    for ln in open(sys.argv[1]).read().split("\n")[1:]:
        if not ln: continue
        p = ln.split()
        if len(p) > 10 and p[10] != "2": continue
        v = [float.fromhex(x) for x in p[:10]]; boxes.append((v[:5], v[5:]))
bad = 0
for lo, hi in boxes:
    ok, val = check(lo, hi)
    if not ok: bad += 1; print("NOT CONFIRMED", lo, hi, val)
    elif len(boxes) <= 50: print("confirmed", lo, hi, "val", val.str(10))
print(f"inf-sup Arb audit: {len(boxes)} code-2 leaves, {bad} not confirmed")
