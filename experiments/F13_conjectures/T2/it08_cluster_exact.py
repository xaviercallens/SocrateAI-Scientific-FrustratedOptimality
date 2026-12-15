"""it08 (Tier B for each identification): every d=5 search end-point with value 7/5 (to 1e-9) is checked EXACTLY to be
isometric to Bavard's Lambda_5 (round 5Q, exact det/min, exact isometry)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from common import *
import exact
rows = [l.split() for l in open("runs/it04_d5.txt") if not l.startswith("#")]
G = np.load("scratch/it04_d5.npy"); v = np.array([float(r[1]) for r in rows])
B = [[Fr(x, 5) for x in r] for r in [[7, 2, 2, 2, 6], [2, 7, 2, 2, 6], [2, 2, 7, 2, 6], [2, 2, 2, 7, 6], [6, 6, 6, 6, 13]]]
idx = np.where(np.abs(v - 1.4) < 1.4e-9)[0]
ok = 0; bad = []
for i in idx:
    Qr, _ = pair_reduce(G[i]); M = 5 * Qr; Mi = np.rint(M).astype(int)
    if np.max(np.abs(M - Mi)) > 1e-6:
        bad.append((i, "not integral")); continue
    A = [[Fr(int(x), 5) for x in r] for r in Mi]
    if exact.det(A) != 1 or exact.exact_min(A)[0] != Fr(7, 5):
        bad.append((i, "det/min")); continue
    if exact.isometries(B, A):
        ok += 1
    else:
        bad.append((i, "no isometry"))
print(f"end-points at 7/5: {len(idx)}; exactly isometric to Lambda_5: {ok}; failures: {bad}")
