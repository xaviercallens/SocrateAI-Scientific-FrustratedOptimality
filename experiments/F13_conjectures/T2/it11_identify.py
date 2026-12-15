"""it11 (Tier X): rule O3 of LOG.md. For each physics run (d, a), take the polished minimiser with the best F_a
(= lowest V_a) and compare it with M_d (D4 for d=4, Bavard Lambda_5 for d=5) through the invariant
'first 6 distinct shell norms and counts of L and of L*', relative tolerance 1e-3. Also report the max-min deficit
M_d value - min(N, N*) of the minimiser, and the best F_a of each competing local minimum class."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
from physics import F_a
here = os.path.dirname(os.path.abspath(__file__))
REF = {4: ("D4", normalize(gram_D(4)), np.sqrt(2.0)), 5: ("Lambda5", normalize(gram_bavard_L5()), 1.4)}
for d, tags in ((4, ("it05_phys_d4_a40", "it05_phys_d4_a80")), (5, ("it06_phys_d5_a40", "it06_phys_d5_a80"))):
    name, M, mval = REF[d]
    sM, sMd = shells(M, 6), shells(np.linalg.inv(M), 6)
    for tag in tags:
        rows = [l.split() for l in open(f"{here}/runs/{tag}.txt") if not l.startswith("#")]
        G = np.load(f"{here}/scratch/{tag}.npy")[:len(rows)]
        F = np.array([float(r[2]) for r in rows]); i = int(np.argmax(F)); Q = G[i]
        a = float(tag.split("_a")[-1])
        s, sd = shells(Q, 6), shells(np.linalg.inv(Q), 6)
        ok = True; dev = 0.0
        for (n1, c1), (n2, c2) in ((s, sM), (sd, sMd)):
            if len(n1) != len(n2) or np.any(np.array(c1) != np.array(c2)):
                ok = False
            else:
                dev = max(dev, float(np.max(np.abs(np.array(n1) / np.array(n2) - 1))))
        ok = ok and dev <= 1e-3
        FM = F_a(M, a)
        print(f"d={d} a={a:3.0f} {tag}: {len(rows)} starts; best start {i} ({rows[i][1]}) F_a={F[i]:.13f}; "
              f"F_a({name} exact Gram)={FM:.13f}; F_best - F_M = {F[i]-FM:+.2e}")
        print(f"   shells L {np.round(s[0],6).tolist()} {list(s[1])} | L* {np.round(sd[0],6).tolist()} {list(sd[1])}")
        print(f"   counts match {name}: {ok and True}; max rel shell-norm deviation {dev:.2e}; "
              f"maxmin deficit {mval - maxmin_value(Q):.2e}; #starts within 1e-10 of best F: {int(np.sum(F > F[i]-1e-10))}")
        # competing classes: distinct F values
        vals = sorted(set(np.round(F, 9)), reverse=True)[:5]
        print("   top distinct F_a values:", vals)
