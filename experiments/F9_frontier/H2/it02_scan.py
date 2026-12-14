"""it2: scan of D(a) on [1,30], step 0.05. Float column (Tier X, math.exp, direct sums) and Arb column (Tier B at
grid points). Kill test: D(a) <= 0 on the whole grid."""
import math, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb
import arbtheta as T

def th_m1_float(s, A, C, N=12):
    def t(x, h, skip0=False):
        tot = 0.0
        for n in range(-N, N + 1):
            v = n + h / 2
            if skip0 and v == 0: continue
            tot += math.exp(-math.pi * x * v * v)
        return tot
    eA, eC = t(s*A, 0, True), t(s*C, 0, True)
    return (2*eA + eA*eA) * (1 + eC) + eC + t(s*A, 1) ** 2 * t(s*C, 1)
t = 2 ** (1/3)
FL = {"BCC": (t*t, t*t), "FCC": (t, 2*t), "mcc": (math.sqrt(2), 2.0)}
rows = []; first_pos = None; best = None
for k in range(0, 581):
    a = 1 + k * 0.05
    Df = th_m1_float(a, *FL["FCC"]) + th_m1_float(a, *FL["BCC"]) - 2 * th_m1_float(a, *FL["mcc"])
    aa = arb(1) + arb(k) / 20
    Db = T.D(aa); fcc = T.theta_m1(aa, *T.LAT["FCC"]); bcc = T.theta_m1(aa, *T.LAT["BCC"])
    ratio = Db / fcc; rel = Db / (fcc + bcc)
    rows.append((a, Df, float(Db.mid()), float(Db.rad()), float(ratio.lower()), float(rel.mid())))
    sign_f = Df > 0; sign_b = (Db > 0)
    assert (Db > 0) or (Db < 0), ("Arb sign undecided", a)
    assert sign_f == bool(sign_b) or abs(Df) < 1e-13 * th_m1_float(a, *FL["BCC"]) * 1e3, ("float/Arb sign differ", a)
    if sign_b and first_pos is None: first_pos = a
    if best is None or float(ratio.lower()) > best[1]: best = (a, float(ratio.lower()))
print("a      D_float        D_arb_mid      D/(thFCC-1) lower   D/(T(FCC)-2)")
for r in rows:
    if abs(r[0]*20 - round(r[0]*20)) < 1e-9 and (round(r[0]*20) % 20 == 0 or 10.5 <= r[0] <= 11.5 and round(r[0]*20) % 2 == 0):
        print(f"{r[0]:6.2f} {r[1]: .6e} {r[2]: .6e} {r[4]: .6e} {r[5]: .6e}")
npos = sum(1 for r in rows if r[2] > 0)
print("grid points:", len(rows), " with D > 0 (Arb):", npos, " first positive grid point:", first_pos)
print("sign changes on grid:", sum(1 for i in range(1, len(rows)) if (rows[i][2] > 0) != (rows[i-1][2] > 0)))
print("grid maximum of metric D/(theta_FCC-1) lower bound: a =", best[0], " value", best[1])
print("KILL (D <= 0 on the whole grid):", npos == 0)
json.dump(rows, open("it02_scan.json", "w"))
