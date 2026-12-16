"""F15-H: exact check that the dumped leaves of one run tile the root box (no gap, no overlap).

usage: python -I tiling.py LEAVES.bin RUN_LINE_FILE      (T1 runs: 10 f64 LE + kind byte; root box from the JSON line)
       python -I tiling.py LEAVES.bin far LO0,..,LO4 HI0,..,HI4   (H4 far zone dump: 11 f64 per leaf)
Method: recursive bisection of the root box. At a node B with leaf list S: if S = {B} the node is a leaf. Otherwise
some coordinate j has every leaf of S inside one half of B along j (bisection at the exact midpoint); recurse on both
halves, each with a non-empty list. If no such j exists, or a half is empty, or a leaf is not equal to its node, the
check fails. A successful pass proves: the leaves are the cells of a bisection tree of the root box, hence they
cover it and have disjoint interiors. All comparisons are exact (dyadic floats; midpoints checked exact).
"""
import sys
import json
import struct
from fractions import Fraction
from collections import Counter


def load(path, fmt="<10dB"):
    rec = struct.Struct(fmt)
    data = open(path, "rb").read()
    n = len(data) // rec.size
    assert n * rec.size == len(data), "truncated dump"
    return [rec.unpack_from(data, i * rec.size) for i in range(n)]


def main():
    path = sys.argv[1]
    if sys.argv[2] == "far":
        lo = tuple(float(x) for x in sys.argv[3].split(","))
        hi = tuple(float(x) for x in sys.argv[4].split(","))
        run = None
    else:
        run = json.loads(open(sys.argv[2]).read())
        lo, hi = tuple(run["root"][0]), tuple(run["root"][1])
    L = load(path, "<11d" if run is None else "<10dB")
    kinds = Counter(r[10] for r in L)
    sys.setrecursionlimit(10000)
    stack = [(lo, hi, list(range(len(L))))]
    nleaf = 0
    maxdepth = 0
    while stack:
        blo, bhi, S = stack.pop()
        if len(S) == 1:
            r = L[S[0]]
            if tuple(r[:5]) == blo and tuple(r[5:10]) == bhi:
                nleaf += 1
                continue
        found = False
        for j in range(5):
            m = 0.5 * (blo[j] + bhi[j])
            assert Fraction(m) * 2 == Fraction(blo[j]) + Fraction(bhi[j]), "inexact midpoint"
            left, right = [], []
            ok = True
            for i in S:
                r = L[i]
                if r[5 + j] <= m:
                    left.append(i)
                elif r[j] >= m:
                    right.append(i)
                else:
                    ok = False
                    break
            if ok and left and right:
                h1 = list(bhi)
                h1[j] = m
                l2 = list(blo)
                l2[j] = m
                stack.append((blo, tuple(h1), left))
                stack.append((tuple(l2), bhi, right))
                found = True
                break
        if not found:
            print("TILING FAILED at node", blo, bhi, "with", len(S), "leaves")
            sys.exit(1)
    assert nleaf == len(L)
    msg = f"TILING OK: {nleaf} leaves tile the root box {list(lo)} x {list(hi)} exactly; kinds {dict(sorted(kinds.items()))}"
    if run is not None:
        exp = {1: run["closed"], 2: run["infeasible"], 3: run["local"]}
        same = all(kinds.get(k, 0) == v for k, v in exp.items())
        msg += f"; counts equal to the run line: {same}"
    print(msg)


if __name__ == "__main__":
    main()
