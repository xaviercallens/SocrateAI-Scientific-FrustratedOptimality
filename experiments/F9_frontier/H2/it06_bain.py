"""it6b: profile of T_a - 2 along the Bain path u = c/a (Arb at grid points, Tier B pointwise), normalised by T_a(mcc)-2.
Shows the three wells BCC (u=1), mcc (u=2^(1/4)), FCC (u=sqrt2) around a_c. Duality maps u -> sqrt2/u."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb
import arbtheta as T
def Tm2(a, u):
    A, C = T.bain(u); return T.theta_m1(arb(a), A, C) + T.theta_m1(arb(a), 2 / A, 4 / C)
out = {}
for a in ("6", "10", "10.744520942759142", "12", "20"):
    ref = Tm2(a, arb(2).root(4)); row = []
    for k in range(0, 61):
        u = arb(90 + k) / 100          # u from 0.90 to 1.50
        row.append((float(u.mid()), float((Tm2(a, u) / ref).mid())))
    out[a] = row
    mins = [row[i] for i in range(1, 60) if row[i][1] < row[i-1][1] and row[i][1] < row[i+1][1]]
    maxs = [row[i] for i in range(1, 60) if row[i][1] > row[i-1][1] and row[i][1] > row[i+1][1]]
    print(f"a={a}: grid local minima (u, T/Tmcc): {mins}; grid local maxima: {maxs}")
    print("   ", " ".join(f"{v:.4f}" for _, v in row[::3]))
    # symmetry control u -> sqrt2/u
    d = Tm2(a, arb("1.07")) - Tm2(a, arb(2).sqrt() / arb("1.07")); assert d.contains(0)
json.dump(out, open("it06_bain.json", "w"))
