"""F15-H: Arb re-check (Tier B) of ALL leaves written by far.rs (sample every 1), streamed and resumable.
The criteria and the function check() are copied verbatim from F13-T1 step0/audit_far.py (the H4 audit); only the
input handling changed: binary records of 11 f64 (lo[5], hi[5], code), chunks of 20000 leaves, one JSON line per
chunk in OUT.jsonl with the indices of leaves not confirmed (to be re-audited by audit_far_infsup.py).
usage: audit_far_all.py far_all.bin A0 ZT ZP OUT.jsonl
"""
import sys, os, itertools, random, time, math, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb
from arbcommon import *

a0i = int(float(sys.argv[2])); Zt, Zp = float(sys.argv[3]), float(sys.argv[4])
t0 = arb.pi() * a0i
eps0, _ = shell_constants(a0i)
CM = (6 / arb.pi()) ** 2
def vecs(n):
    out = []
    for z in itertools.product(range(-n, n + 1), repeat=3):
        if z == (0, 0, 0) or [c for c in z if c][0] < 0 or math.gcd(math.gcd(abs(z[0]), abs(z[1])), abs(z[2])) != 1: continue
        out.append(z)
    return out
VP, VD = vecs(1), vecs(2)
def iv(l, h):                      # ball containing [l, h]
    return (arb(l) + arb(h)) / 2 + arb(0, (h - l) / 2 * (1 + 1e-15) + 1e-300)
def det_adj(g):
    g22, g33, g12, g13, g23 = g
    D = g22 * g33 + 2 * g12 * g13 * g23 - g23 ** 2 - g22 * g13 ** 2 - g33 * g12 ** 2
    return D, [g22 * g33 - g23 ** 2, g33 - g13 ** 2, g22 - g12 ** 2, g13 * g23 - g12 * g33, g12 * g23 - g13 * g22, g12 * g13 - g23]
# charts: all unimodular triples of minimal vectors (integer coordinates in the basis B0)
mv = [(s * n1, s * n2, s) for s in (1, -1) for n1 in (0, -1) for n2 in (0, -1)]
B0 = [[A_, arb(0), arb(0)], [arb(0), A_, arb(0)], [A_ / 2, A_ / 2, C_ / 2]]
def inv3(Mx):
    a, b, c = Mx; det = a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    cof = [[(Mx[(r + 1) % 3][(cc + 1) % 3] * Mx[(r + 2) % 3][(cc + 2) % 3] - Mx[(r + 1) % 3][(cc + 2) % 3] * Mx[(r + 2) % 3][(cc + 1) % 3]) for cc in range(3)] for r in range(3)]
    return [[cof[cc][r] / det for cc in range(3)] for r in range(3)]
CH = []
for i, j, k in itertools.permutations(range(8), 3):
    U = [mv[i], mv[j], mv[k]]
    det = U[0][0] * (U[1][1] * U[2][2] - U[1][2] * U[2][1]) - U[0][1] * (U[1][0] * U[2][2] - U[1][2] * U[2][0]) + U[0][2] * (U[1][0] * U[2][1] - U[1][1] * U[2][0])
    if abs(det) != 1: continue
    Bp = [[sum(U[r][m] * B0[m][c] for m in range(3)) for c in range(3)] for r in range(3)]
    CH.append(inv3(Bp))
def check(l, h, cd):
    g = [iv(l[i], h[i]) for i in range(5)]; g22, g33, g12, g13, g23 = g
    D, A = det_adj(g)
    if cd == 1:
        if g33 < g22: return True
        if abs(g23).lower() > g22 / 2: return True
        if g22 * g33 > CM * D: return True
        return any((1 + g22 + 2 * s1 * g13 + 2 * s2 * g23 + 2 * s1 * s2 * g12) < 0 for s1 in (1, -1) for s2 in (1, -1))
    c = [(arb(l[i]) + arb(h[i])) / 2 for i in range(5)]; dl = [(arb(h[i]) - arb(l[i])) / 2 for i in range(5)]
    if cd == 2:
        Dc, Ac = det_adj(c)
        Dlo = Dc - (absub(A[1]) * dl[0] + absub(A[2]) * dl[1] + 2 * absub(A[3]) * dl[2] + 2 * absub(A[4]) * dl[3] + 2 * absub(A[5]) * dl[4])
        Dlo = max(Dlo.lower(), D.lower())
        if not Dlo > 0: return False
        cb = Dlo.root(3); qs = []
        for v in VP:
            num = v[0] ** 2 + g22 * v[1] ** 2 + g33 * v[2] ** 2 + 2 * v[0] * v[1] * g12 + 2 * v[0] * v[2] * g13 + 2 * v[1] * v[2] * g23
            qs.append(ub(num) / cb)
        for w in VD:
            w1, w2, w3 = w
            Pc = Ac[0] * w1 * w1 + Ac[1] * w2 * w2 + Ac[2] * w3 * w3 + 2 * w1 * w2 * Ac[3] + 2 * w1 * w3 * Ac[4] + 2 * w2 * w3 * Ac[5]
            gr = [g33 * w1 * w1 + w3 * w3 - 2 * w1 * w3 * g13, g22 * w1 * w1 + w2 * w2 - 2 * w1 * w2 * g12,
                  -2 * w3 * w3 * g12 - 2 * w1 * w2 * g33 + 2 * w1 * w3 * g23 + 2 * w2 * w3 * g13,
                  -2 * w2 * w2 * g13 + 2 * w1 * w2 * g23 - 2 * w1 * w3 * g22 + 2 * w2 * w3 * g12,
                  -2 * w1 * w1 * g23 + 2 * w1 * w2 * g13 + 2 * w1 * w3 * g12 - 2 * w2 * w3]
            qs.append((Pc + sum((absub(gr[i]) * dl[i] for i in range(5)), arb(0))) / cb ** 2)
        qs.sort(key=lambda x: float(x.mid()))
        val = sum(((t0 * (N0 - ub(q))).exp() for q in qs[:8]), arb(0)) / 8
        return bool(val > 1 + eps0)
    if cd == 3:
        G = [[arb(1), g12, g13], [g12, g22, g23], [g13, g23, g33]]
        Gc = [[arb(1), c[2], c[3]], [c[2], c[0], c[4]], [c[3], c[4], c[1]]]
        Gr = [[arb(0), dl[2], dl[3]], [dl[2], dl[0], dl[4]], [dl[3], dl[4], dl[1]]]
        for C in CH:
            # K = N0 C G C^T - I: centre and radius (K is affine in G)
            Kc = [[N0 * sum(C[i][a] * Gc[a][b] * C[j][b] for a in range(3) for b in range(3)) - (1 if i == j else 0) for j in range(3)] for i in range(3)]
            Kr = [[N0 * sum(abs(C[i][a] * C[j][b]) * Gr[a][b] for a in range(3) for b in range(3)) for j in range(3)] for i in range(3)]
            Ka = [[abs(Kc[i][j]) + Kr[i][j] for j in range(3)] for i in range(3)]
            k = sum((Ka[i][j] ** 2 for i in range(3) for j in range(3)), arb(0)).sqrt()
            if not k < 0.5: continue
            rem = k * k / (2 * (1 - k))
            Tm = abs(2 * Kc[2][2] - Kc[0][0] - Kc[1][1]) / 3 + (2 * Kr[2][2] + Kr[0][0] + Kr[1][1]) / 3 + rem
            Dm = abs(Kc[0][0] - Kc[1][1]) + Kr[0][0] + Kr[1][1] + 2 * rem
            cm = [Tm, Dm, Ka[0][1] + rem, Ka[0][2] + rem, Ka[1][2] + rem]
            if all(t0 * SCALE[i] * cm[i] <= (Zt if i == 0 else Zp) for i in range(5)): return True
        return False
data = open(sys.argv[1], "rb").read()
REC = struct.Struct("<11d")
n = len(data) // REC.size
assert n * REC.size == len(data)
out = sys.argv[5]
done = set()
if os.path.exists(out):
    for l in open(out): done.add(json.loads(l)["chunk"])
CHUNK = 20000
for c0 in range(0, n, CHUNK):
    if c0 in done: continue
    ts = time.time(); res = {1: [0, 0], 2: [0, 0], 3: [0, 0]}; bad = []
    for i in range(c0, min(n, c0 + CHUNK)):
        v = REC.unpack_from(data, i * REC.size); cd = int(v[10])
        res[cd][0] += 1
        if not check(v[:5], v[5:10], cd):
            res[cd][1] += 1; bad.append(i)
    with open(out, "a") as f:
        f.write(json.dumps({"chunk": c0, "n": min(n, c0 + CHUNK) - c0, "res": res, "bad": bad, "seconds": round(time.time() - ts, 1)}) + "\n")
print("done", n)
