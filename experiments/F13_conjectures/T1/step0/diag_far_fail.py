"""Arb re-check (Tier B) of a random sample of the leaves written by rust/far (sample.bin: 10 f64 + code per leaf).
Same criteria as the Rust program, recomputed in ball arithmetic at 200 bits with exact algebraic constants.
usage: audit_far.py sample.txt NSAMPLE          (sample.txt from bin2txt.py)
"""
import sys, os, itertools, random, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb
from arbcommon import *

lines = open(sys.argv[1]).read().split("\n")
hd = lines[0].split(); a0i = int(float(hd[1])); Zt, Zp = float(hd[3]), float(hd[5])
rows = [ln.split() for ln in lines[1:] if ln]
rows = [r for r in rows if r[10] == '2']
if len(sys.argv) > 3: rows = rows[int(sys.argv[3]):int(sys.argv[4])]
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
        if not bool(val > 1 + eps0):
            DIAG.append((l, h, val, Dlo, [q.str(12) for q in qs[:10]]))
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
DIAG = []
ts = time.time(); res = {1: [0, 0], 2: [0, 0], 3: [0, 0]}
for p in rows:
    v = [float.fromhex(x) for x in p[:10]]; cd = int(p[10])
    res[cd][0] += 1; res[cd][1] += 0 if check(v[:5], v[5:], cd) else 1
print(f"a0 = {a0i}: Arb audit of {len(rows)} sampled leaves: " + ", ".join(f"code {k}: {v[0]} checked, {v[1]} failures" for k, v in res.items()) + f", {time.time() - ts:.0f}s")

for l, h, val, Dlo, qs in DIAG:
    print("FAIL lo", [x.hex() for x in l], "hi", [x.hex() for x in h])
    print("   lo", l, "\n   hi", h, "\n   val", val.str(15), "1+eps", (1 + eps0).str(15), "Dlo", Dlo, "\n   q", qs)
