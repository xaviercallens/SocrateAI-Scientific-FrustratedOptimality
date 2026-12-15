"""it04: all representatives of mcc in the reduced parameter domain
  Omega = { t2, t3 in [0, 1/2], a <= b, |c| <= a/2 }  with v1 a minimal vector scaled to |v1|^2 = 1,
exact in Q(sqrt2). Output: mccreps.json."""
import itertools, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from q2 import *
# mcc = BCT with c/a = 2^(1/4): points (x, y, z*t), t^2 = sqrt2, (x, y, z) in Z^3 + {0, (1/2,1/2,1/2)}
def dot(u, v): return Q2(u[0] * v[0] + u[1] * v[1], u[2] * v[2])
h = Fr(1, 2)
pts = []
for x, y, z in itertools.product(range(-3, 4), repeat=3):
    for off in (0, h):
        p = (x + off, y + off, z + off)
        if p != (0, 0, 0) and float(dot(p, p)) <= 3.01: pts.append(p)
N0 = min(dot(p, p) for p in pts)
mins = [p for p in pts if dot(p, p) == N0]
print('N0 =', N0, float(N0), 'minimal vectors', len(mins), 'candidates', len(pts))
def det3(u, v, w):
    return (u[0] * (v[1] * w[2] - v[2] * w[1]) - u[1] * (v[0] * w[2] - v[2] * w[0]) + u[2] * (v[0] * w[1] - v[1] * w[0]))
reps = {}
for v1 in mins:
    n1 = dot(v1, v1)
    for v2 in pts:
        t2 = dot(v1, v2) / n1
        if not (Q2(0) <= t2 <= Q2(h)): continue
        a = dot(v2, v2) / n1 - t2 * t2
        for v3 in pts:
            if abs(det3(v1, v2, v3)) != h: continue        # basis of the lattice (cell volume 1/2 in these coordinates)
            t3 = dot(v1, v3) / n1
            if not (Q2(0) <= t3 <= Q2(h)): continue
            b = dot(v3, v3) / n1 - t3 * t3
            c = dot(v2, v3) / n1 - t2 * t3
            if b < a or c > a * h or c < -(a * h): continue
            reps.setdefault((t2, t3, a, b, c), (v1, v2, v3))
out = []
for P, vs in sorted(reps.items(), key=lambda kv: [float(e) for e in kv[0]]):
    print([round(float(e), 9) for e in P], [repr(e) for e in P])
    out.append(dict(float=[float(e) for e in P], exact=[[str(e.p), str(e.q)] for e in P],
                    basis=[[str(e) for e in v] for v in vs]))
json.dump(out, open('mccreps.json', 'w'), indent=1)
print(len(out), 'representatives')
