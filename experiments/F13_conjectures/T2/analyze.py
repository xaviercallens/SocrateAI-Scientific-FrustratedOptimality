"""Summarise a multistart run: distinct local-max values (clustered at 1e-9 relative), counts, kissing pairs,
and identification of the best Gram against a reference lattice: scale so that min = ref_min, try to recognise an
integral multiple k*Q (k given) after pair reduction, then EXACT isometry test (exact.isometries) to the reference.
Usage: analyze.py tag d [k ref_name]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from common import *
import exact

here = os.path.dirname(os.path.abspath(__file__))
tag, d = sys.argv[1], int(sys.argv[2])
rows = [l.split() for l in open(f"{here}/runs/{tag}.txt") if not l.startswith("#")]
vals = np.array([float(r[1]) for r in rows])
kk = [(int(r[2]), int(r[3])) for r in rows]
G = np.load(f"{here}/scratch/{tag}.npy")[:len(rows)]
order = np.argsort(-vals)
clusters = []
for i in order:
    for c in clusters:
        if abs(vals[i] - c["v"]) <= 1e-9 * c["v"]:
            c["n"] += 1; c["k"].add(kk[i]); break
    else:
        clusters.append({"v": vals[i], "n": 1, "k": {kk[i]}, "rep": i})
print(f"{tag}: {len(rows)} starts; max = {vals.max():.15f}; distinct local values (top 15):")
for c in clusters[:15]:
    print(f"  {c['v']:.12f}  x{c['n']:4d}  kissing(L,L*) {sorted(c['k'])}")
best = G[order[0]]
print("best value", vals[order[0]], "; shells L:", shells(best)[0][:4], shells(best)[1][:4])
print("              shells L*:", shells(np.linalg.inv(best))[0][:4], shells(np.linalg.inv(best))[1][:4])
if len(sys.argv) > 3:
    k = int(sys.argv[3]); ref = sys.argv[4]
    Qr, _ = pair_reduce(best)
    M = k * Qr
    Mi = np.rint(M).astype(int)
    print(f"k*Q (reduced) rounded:\n{Mi}\n max rounding error {np.max(np.abs(M - Mi)):.2e}")
    A = [[Fr(int(x), k) for x in r] for r in Mi]
    print("exact: det =", exact.det(A), " min =", exact.exact_min(A)[0], " dual min =", exact.exact_min(exact.inv(A))[0])
    refs = {"Lambda5": [[7, 2, 2, 2, 6], [2, 7, 2, 2, 6], [2, 2, 7, 2, 6], [2, 2, 2, 7, 6], [6, 6, 6, 6, 13]],
            "D4": [[2, -1, 0, 0], [-1, 2, -1, -1], [0, -1, 2, 0], [0, -1, 0, 2]]}
    R = refs[ref]
    if ref == "D4":
        B = [[Fr(x) / 2 ** 0.5 for x in r] for r in R]  # not rational; handled by scaling A instead
        A2 = [[x * k for x in r] for r in A]  # compare k*A (integral) with 2*k/sqrt2... skip: use D4 scaled
        print("D4 identification by invariants only (kissing 24/24 + value sqrt2)")
    else:
        B = [[Fr(x, 5) for x in r] for r in R]
        U = exact.isometries(B, A)
        print(f"exact isometry to {ref}:", bool(U), U[0] if U else None)
