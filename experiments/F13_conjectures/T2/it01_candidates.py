"""it01: max-min values min(N, N*) of the known candidates in d = 4 and d = 5 (Tier X here; exact check in it02)."""
import numpy as np
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

cands = {
    4: {"D4": gram_D(4), "A4": gram_A(4), "Z4": np.eye(4)},
    5: {"D5": gram_D(5), "D5*": np.linalg.inv(gram_D(5)), "A5": gram_A(5), "A5*": np.linalg.inv(gram_A(5)),
        "Z5": np.eye(5), "Bavard_Lambda5": gram_bavard_L5(), "Bavard_Lambda5hat": gram_bavard_L5hat(),
        "Bavard_Lambda5c": gram_bavard_L5c(), "Bavard_Lambda5_0(eq52 transcription)": gram_bavard_L50()},
}
for d, cs in cands.items():
    print(f"d = {d}: Hermite constant gamma_d = {[None,1,None,None,np.sqrt(2),8**0.2][d]}")
    for name, G in cs.items():
        det = np.linalg.det(G)
        Q = normalize(G)
        m1, k1 = kissing(Q)
        m2, k2 = kissing(np.linalg.inv(Q))
        print(f"  {name:38s} det(raw)={det:.12g}  N={m1:.15f} (kiss {k1})  N*={m2:.15f} (kiss {k2})  "
              f"min={min(m1,m2):.15f}")
