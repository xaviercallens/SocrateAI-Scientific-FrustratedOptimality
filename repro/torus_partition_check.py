"""Exact partition check for Bohr-torus box-tree certificates (F33, F34, F42).

A leaf path is a list of symbols 2*axis + side (side 0 = lower half, 1 = upper half of the current box along `axis`).
Prefix-freeness plus Kraft sum 1 does NOT prove a cover over this alphabet: [[0], [2]] passes both and leaves a
quarter of the torus uncovered (found by a cross-family verifier, 2026-12-20, LL-33). This check proves that the
leaves are exactly the leaves of a binary splitting tree: at every internal node the children are exactly the two
halves {2j, 2j+1} of ONE axis j, each subtree is again such a tree, and no leaf is repeated. Then the leaf boxes
partition the root box [0, 2pi]^d up to boundaries (closed boxes cover it).
Usage: python3 -I torus_partition_check.py cert.json [...]   or   --selftest.  Exit 1 on any failure.
"""
import json, sys
sys.setrecursionlimit(100000)


def is_partition(paths, d):
    if type(d) is not int or d < 1 or not isinstance(paths, list) or not all(isinstance(p, (list, tuple)) for p in paths):
        return False
    if any(type(e) is not int for p in paths for e in p):
        return False
    paths = sorted(tuple(p) for p in paths)
    if any(type(e) is not int or not 0 <= e < 2 * d for p in paths for e in p):
        return False

    def rec(lo, hi, depth):            # paths[lo:hi] share the prefix of length `depth`
        if hi - lo == 1 and len(paths[lo]) == depth:
            return True                # a single leaf ends here
        if any(len(paths[i]) == depth for i in range(lo, hi)):
            return False               # a leaf here together with deeper paths, or a repeated leaf
        first = paths[lo][depth]; j = first // 2
        mid = lo
        while mid < hi and paths[mid][depth] == 2 * j: mid += 1
        if mid == lo or mid == hi: return False                      # both halves must be present
        if any(paths[i][depth] != 2 * j + 1 for i in range(mid, hi)): return False   # same axis, other half only
        return rec(lo, mid, depth + 1) and rec(mid, hi, depth + 1)
    return len(paths) > 0 and rec(0, len(paths), 0)


def selftest():
    good = [[[]], [[0], [1]], [[0, 2], [0, 3], [1]], [[2, 0], [2, 1], [3, 4], [3, 5]]]
    assert not is_partition([[]], 0) and not is_partition([[]], True) and not is_partition([[]], 1.5)
    bad = [[[0], [2]],                 # two axes at the root: Kraft 1, prefix-free, not a cover
           [[0], [0], [1]],            # repeated leaf
           [[0]],                      # half missing
           [[0, 2], [0, 4], [1]],      # mixed axes under one node
           [[0, 0], [0, 1], [1], [1]], # duplicate
           [[], [0]],                  # root leaf plus a child
           [[6], [7]]]                 # axis out of range for d = 3
    assert all(is_partition(p, 3) for p in good), "a valid tree was rejected"
    assert not any(is_partition(p, 3) for p in bad), "an invalid tree was accepted"
    print(f"selftest: {len(good)} valid trees accepted, {len(bad)} invalid trees rejected")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    bad = 0
    for f in sys.argv[1:]:
        c = json.load(open(f)); ok = is_partition(c["leaves"], c["dim"])
        print(f"{f}: leaves={len(c['leaves'])} dim={c['dim']} exact_partition={ok}")
        bad += not ok
    sys.exit(1 if bad else 0)
