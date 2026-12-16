"""Verifier (F15-H): independent tiling check by bottom-up merging (different algorithm from tiling.py).
Two boxes are merged only if they are the two halves of an aligned dyadic parent cell of the root box along one axis
(identical in the other 4 axes). If repeated merging ends with exactly {root} and the leaves are distinct, the leaves
tile the root box (each merge is a disjoint union of two closed boxes sharing a face). Also checks the exact volume sum.
usage: v_tile_merge.py LEAVES.bin t1|far LO HI    (LO, HI comma separated)
"""
import sys, struct
from fractions import Fraction as F
from collections import Counter
path, fmt = sys.argv[1], ("<10dB" if sys.argv[2] == "t1" else "<11d")
LO = tuple(float(x) for x in sys.argv[3].split(",")); HI = tuple(float(x) for x in sys.argv[4].split(","))
rec = struct.Struct(fmt); data = open(path, "rb").read(); n = len(data) // rec.size
assert n * rec.size == len(data)
boxes = []; kinds = Counter()
for i in range(n):
    v = rec.unpack_from(data, i * rec.size); boxes.append(tuple(v[:10])); kinds[int(v[10])] += 1
del data
assert len(set(boxes)) == n, "duplicate leaves"
W = [F(HI[j]) - F(LO[j]) for j in range(5)]
vol = sum((lambda b: __import__('math').prod(F(b[5 + j]) - F(b[j]) for j in range(5)))(b) for b in boxes)
volroot = 1
for w in W: volroot *= w
print("volume sum == root volume:", vol == volroot, flush=True)
def sib(b, j):
    lo, hi = F(b[j]), F(b[5 + j]); w = hi - lo
    r = W[j] / w
    if r.denominator != 1 or (r.numerator & (r.numerator - 1)) or w <= 0: return None   # width = W/2^k
    k = (lo - F(LO[j])) / w
    if k.denominator != 1 or k < 0: return None
    k = k.numerator
    if w == W[j]: return None
    s = list(b)
    if k % 2 == 0: s[j], s[5 + j] = b[5 + j], float(hi + w)
    else: s[j], s[5 + j] = float(lo - w), b[j]
    assert F(s[j]) == (hi if k % 2 == 0 else lo - w) and F(s[5 + j]) == (hi + w if k % 2 == 0 else lo)
    return tuple(s), (k % 2 == 0)
def depth(b):
    t = 0
    for j in range(5):
        r = W[j] / (F(b[5 + j]) - F(b[j])); t += r.numerator.bit_length() - 1
    return t
cur = set(boxes); del boxes
from collections import defaultdict
bylev = defaultdict(set)
for b in cur: bylev[depth(b)].add(b)
merges = 0; stuck = False
while True:
    D = max(k for k in bylev if bylev[k])
    if D == 0: break
    lev = bylev[D]
    while lev:
        b = lev.pop(); done = False
        for j in range(5):
            r = sib(b, j)
            if r is None: continue
            s, first = r
            if s in lev:
                lev.discard(s); cur.discard(b); cur.discard(s)
                p = list(b)
                if first: p[5 + j] = s[5 + j]
                else: p[j] = s[j]
                p = tuple(p); assert p not in cur
                cur.add(p); bylev[D - 1].add(p); merges += 1; done = True
                break
        if not done:
            stuck = True; print("stuck at depth", D, b); break
    if stuck: break
root = tuple(LO) + tuple(HI)
ok = (cur == {root})
if not ok and len(sys.argv) > 5:
    import random; random.seed(0)
    for b in random.sample(sorted(cur), 6): print("left", b)
print(f"{path.split('/')[-1]}: {n} leaves, {merges} merges, remaining boxes {len(cur)}, MERGE TILING OK: {ok}; kinds {dict(sorted(kinds.items()))}")
