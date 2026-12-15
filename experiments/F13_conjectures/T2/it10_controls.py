"""it10 controls. (a) planted fault in the search: drop the dual constraint (objective N(L) only); the ascent must then
reach the densest lattice D5 at gamma_5 = 8^{1/5} > 7/5, showing the search is not capped below 7/5 by construction.
(b) planted fault in the exact checker: perturb one entry of Lambda_5; the exact pipeline must reject it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from common import *
import exact
rng = np.random.default_rng(101)
vals = []
for s in range(20):
    Q, v, h = lp_ascent(random_gram(5, rng), dual=False)
    vals.append(v)
vals = np.array(vals)
print(f"(a) primal-only ascent, 20 starts: max {vals.max():.12f}, #at gamma_5 (1e-9): {np.sum(np.abs(vals-8**0.2)<1e-9*8**0.2)}; gamma_5 = {8**0.2:.12f}; kissing of best {kissing(Q)[1]}")
L5 = [[7, 2, 2, 2, 6], [2, 7, 2, 2, 6], [2, 2, 7, 2, 6], [2, 2, 2, 7, 6], [6, 6, 6, 6, 13]]
B = [[Fr(x, 5) for x in r] for r in L5]
P = [r[:] for r in L5]; P[0][1] = P[1][0] = 3
A = [[Fr(x, 5) for x in r] for r in P]
print("(b) perturbed Lambda_5 (entry (1,2): 2 -> 3): det", exact.det(A), "min", exact.exact_min(A)[0],
      "dual min", exact.exact_min(exact.inv(A))[0], "isometric to Lambda_5:", bool(exact.isometries(B, A)))
