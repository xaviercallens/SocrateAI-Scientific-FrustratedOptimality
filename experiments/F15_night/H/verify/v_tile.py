"""Verifier (F15-H): own exact tiling check of a leaf dump (written independently of tiling.py).
Checks (all in exact rationals, Fraction):
  (a) no duplicate leaves; every leaf inside the root box with lo < hi;
  (b) sum of leaf volumes == root volume;
  (c) top-down partition: at each node, find an axis (searched in REVERSED order 4..0) whose exact midpoint separates
      the node's leaves (every leaf in one closed half); recurse; a node with one leaf must equal it.
(c) alone proves the tiling; (b) is an independent consistency check (with disjoint interiors it is equivalent to cover).
usage: v_tile.py LEAVES.bin t1|far LO HI
"""
import sys, struct, math
from fractions import Fraction as F
from collections import Counter
path, fmt = sys.argv[1], ("<10dB" if sys.argv[2] == "t1" else "<11d")
LO = [float(x) for x in sys.argv[3].split(",")]; HI = [float(x) for x in sys.argv[4].split(",")]
rec = struct.Struct(fmt); data = open(path, "rb").read(); n = len(data) // rec.size
assert n * rec.size == len(data)
raw = [rec.unpack_from(data, i * rec.size) for i in range(n)]; del data
kinds = Counter(int(v[10]) for v in raw)
assert len(set(v[:10] for v in raw)) == n, "duplicate leaves"
lo = [tuple(v[:5]) for v in raw]; hi = [tuple(v[5:10]) for v in raw]   # floats are exact dyadics; comparisons exact
del raw
for i in range(n):
    for j in range(5):
        assert LO[j] <= lo[i][j] < hi[i][j] <= HI[j], ("outside root or empty", i)
vol = sum(math.prod(F(hi[i][j]) - F(lo[i][j]) for j in range(5)) for i in range(n))
vroot = math.prod(F(HI[j]) - F(LO[j]) for j in range(5))
print("(b) volume sum == root volume:", vol == vroot, flush=True)
stack = [(LO, HI, list(range(n)))]; nodes = 0; leaves_ok = 0
while stack:
    blo, bhi, S = stack.pop(); nodes += 1
    if len(S) == 1:
        i = S[0]
        assert tuple(lo[i]) == tuple(blo) and tuple(hi[i]) == tuple(bhi), ("leaf != node", i)
        leaves_ok += 1; continue
    for j in (4, 3, 2, 1, 0):
        m = (blo[j] + bhi[j]) / 2
        assert 2 * F(m) == F(blo[j]) + F(bhi[j]), "inexact midpoint"
        A = [i for i in S if hi[i][j] <= m]
        if len(A) == 0 or len(A) == len(S): continue
        B = [i for i in S if lo[i][j] >= m]
        if len(A) + len(B) != len(S): continue
        h1 = list(bhi); h1[j] = m; l2 = list(blo); l2[j] = m
        stack.append((blo, h1, A)); stack.append((l2, bhi, B)); break
    else:
        raise SystemExit(f"TILING FAILED at node {blo} {bhi} with {len(S)} leaves")
assert leaves_ok == n
print(f"{path.split('/')[-1]}: {n} leaves, {nodes} tree nodes, (c) EXACT PARTITION OF THE ROOT BOX: True; kinds {dict(sorted(kinds.items()))}")
