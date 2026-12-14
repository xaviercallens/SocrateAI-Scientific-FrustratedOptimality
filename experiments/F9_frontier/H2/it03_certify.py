"""it3-it4: Arb certificates for D(a) = theta_FCC(a) + theta_BCC(a) - 2 theta_mcc(a).
 C1  D(a_1) > 0 at a_1 = 12, 16, 30 (positive side) and D(1.327) < 0, D(3) < 0, D(6) < 0 (sign must flip).
 C2  bisection bracket [lo, hi] of a zero a_c (signs certified at both ends), width <= 1e-40.
 C3  D < 0 on [1, lo'] and D > 0 on [hi', 30] by interval evaluation on a subdivision (lo' = a_c - 1e-6, hi' = a_c + 1e-6),
     and D' > 0 on [lo', hi'] (so the zero is unique in [1, 30]).
 C4  a >= 30: D(a) >= exp(-pi a m_B) * g(a), g increasing, g(30) > 0 (see RESULT.md) => D > 0 on [30, inf).
 Controls: PC  Poisson: theta_FCC(1) = theta_BCC(1) and theta_mcc(s) = s^{-3/2} theta_mcc(1/s) (known identities).
           NC  the same certificate run with a wrong lattice (c/a = 1.25 instead of 2^{1/4}, not isodual) must FAIL the
               Poisson self-duality check; and D(1.327) > 0 must not be certifiable.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, fmpq, ctx
import arbtheta as T
out = {}
def enc(x): return [x.mid().str(40, radius=False), x.rad().str(5, radius=False)]

# ---- controls first
one = arb(1)
pc1 = T.theta_m1(one, *T.LAT["FCC"]) - T.theta_m1(one, *T.LAT["BCC"])
print("PC1 theta_FCC(1) - theta_BCC(1) =", pc1.str(10), " contains 0:", pc1.contains(0))
assert pc1.contains(0) and pc1.rad() < arb(10) ** -60
for s in ("1.7", "0.4", "11"):
    s_ = arb(s)
    lhs = 1 + T.theta_m1(s_, *T.LAT["mcc"]); rhs = s_ ** arb("-1.5") * (1 + T.theta_m1(1 / s_, *T.LAT["mcc"]))
    d = lhs - rhs
    print(f"PC2 mcc isodual Poisson at s={s}: lhs-rhs =", d.str(10)); assert d.contains(0) and d.rad() < arb(10) ** -60
for s in ("1.7", "11"):
    s_ = arb(s)
    lhs = 1 + T.theta_m1(s_, *T.LAT["FCC"]); rhs = s_ ** arb("-1.5") * (1 + T.theta_m1(1 / s_, *T.LAT["BCC"]))
    d = lhs - rhs
    print(f"PC3 FCC/BCC dual Poisson at s={s}: lhs-rhs =", d.str(10)); assert d.contains(0) and d.rad() < arb(10) ** -60
bad = T.bain(arb("1.25"))
s_ = arb("1.7")
d = 1 + T.theta_m1(s_, *bad) - s_ ** arb("-1.5") * (1 + T.theta_m1(1 / s_, *bad))
print("NC1 wrong lattice c/a=1.25, isodual Poisson residual:", d.str(15), " contains 0:", d.contains(0))
assert not d.contains(0)
nc2 = T.D(arb("1.327")) > 0
print("NC2 'D(1.327) > 0' certifiable:", bool(nc2)); assert not nc2

# ---- C1
for a in ("1.327", "3", "6", "12", "16", "30"):
    a_ = arb(a); Dv = T.D(a_); f = T.theta_m1(a_, *T.LAT["FCC"]); b = T.theta_m1(a_, *T.LAT["BCC"])
    m1 = Dv / f; m2 = Dv / (f + b)
    sign = "+" if Dv > 0 else ("-" if Dv < 0 else "?")
    print(f"C1 a={a}: D = {Dv.str(25)}  sign {sign};  D/(thFCC-1) = {m1.str(25)};  D/(T(FCC)-2) = {m2.str(25)}")
    out["C1_" + a] = {"D": enc(Dv), "sign": sign, "metric_D_over_thFCCm1": enc(m1), "rel_gain_D_over_TFCCm2": enc(m2),
                      "thFCCm1": enc(f), "thBCCm1": enc(b)}
assert T.D(arb("1.327")) < 0 and T.D(arb(3)) < 0 and T.D(arb(6)) < 0
assert T.D(arb(12)) > 0 and T.D(arb(16)) > 0 and T.D(arb(30)) > 0

# ---- C2 bisection with exact rationals
lo, hi = fmpq(107, 10), fmpq(108, 10)
assert T.D(arb(lo)) < 0 and T.D(arb(hi)) > 0
while hi - lo > fmpq(1, 10 ** 40):
    mid = (lo + hi) / 2
    Dm = T.D(arb(mid))
    if Dm < 0: lo = mid
    elif Dm > 0: hi = mid
    else: break
assert T.D(arb(lo)) < 0 and T.D(arb(hi)) > 0
alo, ahi = arb(lo), arb(hi)
print("C2 a_c in [", alo.str(45, radius=False), ",", ahi.str(45, radius=False), "] width", (ahi - alo).str(5, radius=False))
out["C2_bracket"] = {"lo": str(lo), "hi": str(hi), "lo_dec": alo.str(45, radius=False), "hi_dec": ahi.str(45, radius=False)}

# ---- C3 interval sign on [1, lo'] and [hi', 30]; D' > 0 on [lo', hi']
eps = fmpq(1, 10 ** 6)
lop, hip = lo - eps, hi + eps
def cover(x0, x1, want_neg):
    """Certify sign of D on [x0,x1] by adaptive bisection with ball arguments; returns number of pieces."""
    stack = [(x0, x1)]; n = 0
    while stack:
        u, v = stack.pop()
        ball = arb((u + v) / 2, (v - u) / 2 + fmpq(1, 10 ** 60))  # midpoint ball containing [u,v]
        Dv = T.D(ball)
        if (Dv < 0) if want_neg else (Dv > 0):
            n += 1
        else:
            assert v - u > fmpq(1, 10 ** 12), ("cover stalls", u, v)
            m = (u + v) / 2; stack.append((u, m)); stack.append((m, v))
    return n
n1 = cover(fmpq(1), lop, True); n2 = cover(hip, fmpq(30), False)
print(f"C3 D < 0 on [1, a_c - 1e-6] ({n1} pieces); D > 0 on [a_c + 1e-6, 30] ({n2} pieces)")
ball = arb((lop + hip) / 2, (hip - lop) / 2 + fmpq(1, 10 ** 60))
dDv = T.dD(ball)
print("C3 D' on [a_c - 1e-6, a_c + 1e-6]:", dDv.str(15), " > 0:", bool(dDv > 0)); assert dDv > 0
# derivative check against finite difference (control of dD)
h = arb(10) ** -30; a0 = arb(11)
fd = (T.D(a0 + h) - T.D(a0 - h)) / (2 * h); print("   control dD(11) =", T.dD(a0).str(20), " finite diff:", fd.str(20))
assert (T.dD(a0) - fd).abs_upper() < abs(T.dD(a0)).abs_lower() * arb(10) ** -15
out["C3"] = {"pieces_neg": n1, "pieces_pos": n2, "dD_on_bracket": enc(dDv)}

# ---- C4 a >= 30
a30 = arb(30); PI = arb.pi()
mB = arb(3) / 4 * T.T23 * T.T23; mM = (1 + arb(2).sqrt()) / 2; m2 = arb(2).sqrt()   # min BCC, min mcc, 2nd shell mcc
R30 = T.theta_m1(a30, *T.LAT["mcc"]) - 8 * (-PI * a30 * mM).exp()     # sum over |x|^2 >= sqrt2 at a = 30, >= 0
# for a >= 30: theta_mcc(a) - 1 <= 8 e^{-pi a mM} + R30 e^{-pi (a-30) sqrt2};  theta_BCC - 1 >= 8 e^{-pi a mB}; theta_FCC - 1 >= 0
g30 = 8 - 16 * (-PI * a30 * (mM - mB)).exp() - 2 * arb(R30.upper()) * (PI * a30 * mB).exp()
print("C4 R30 =", R30.str(10), " g(30) =", g30.str(20), " > 0:", bool(g30 > 0), "; mM - mB > 0:", bool(mM > mB), " sqrt2 - mB > 0:", bool(m2 > mB))
assert g30 > 0 and mM > mB and m2 > mB and R30 > 0
out["C4"] = {"g30": enc(g30)}
json.dump(out, open("it03_certify.json", "w"), indent=1)
print("ALL CERTIFICATES PASSED")
