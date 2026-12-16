"""It08 (tier X): systematic decorated structures. For k = 2, 3: every index-g sublattice Lambda of Z^3 (HNF list),
g = k+1..2k, and every k-subset T of Z^3/Lambda containing 0 (all of them, no symmetry reduction). The points are
exact rationals; the cell (shape of the fine lattice) is optimised at a = 16 and a = 40 (search2.polish with fixed
points), from 2 random initial cells. Lattices (T a coset of a subgroup) are flagged and skipped in the minimum.
Usage: python it08_decorated.py k out.jsonl   (resumable)"""
import sys, json, os, itertools
import numpy as np
from nlib import *
from search2 import polish, descriptor
from classify import is_lattice
k, out = int(sys.argv[1]), sys.argv[2]
done = set()
if os.path.exists(out):
    done = {json.loads(l)["id"] for l in open(out)}
mm = {a: m_norm(LAT["mcc"], np.zeros((1, 3)), a) for a in (16.0, 40.0)}
cid = 0
for g in range(k + 1, 2 * k + 1):
    for hi, Hm in enumerate(hnf_list(g)):
        _, sall = supercell(np.eye(3), Hm)
        for T in itertools.combinations(range(1, g), k - 1):
            cid += 1
            if cid in done:
                continue
            s = sall[[0] + list(T)]
            rec = dict(id=cid, g=g, hnf=hi, T=list(T))
            if is_lattice(s, 1e-9):
                rec["lattice"] = True
            else:
                rec["lattice"] = False
                rng = np.random.default_rng([k, cid])
                for a in (16.0, 40.0):
                    best = None
                    for rep in range(2):
                        B0 = Hm @ (np.eye(3) + 0.2 * rng.standard_normal((3, 3)))
                        try:
                            B, P, q, d, val = polish(B0, s, a, fix_d=True)
                        except Exception as e:
                            continue
                        gap = float(np.exp(val) / mm[a] - 1)
                        if best is None or gap < best[0]:
                            best = (gap, B, P, q)
                    if best:
                        gap, B, P, q = best
                        rec[str(a)] = dict(gap_rel=gap, B=B.tolist(), P=P.tolist(), q=int(q), **descriptor(B, P / q, a))
            with open(out, "a") as f:
                f.write(json.dumps(rec) + "\n")
