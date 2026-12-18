"""F22c E1: Arb Rouche certification of the first rebel zero of the charged crystals CsCl and zinc blende (ZnS).
Producer of this script: Claude (Sonnet 5.5); the claimed centres come from the handoff of 2026-12-18 (RESULT.md).

Units: integer vectors X in Z^3 (|X|^2 = quarter-norm N'), Z(s) = sum_{X != 0} c(X) |X|^(-2s); q = exp(-pi t).
  CsCl : c = +1 on 2Z^3 (Cs), -1 on (2Z+1)^3 (Cl).      Theta(t) = th3(4t)^3 - th2(4t)^3.
  ZnS  : c = +1 on 2 D3 (Zn), -1 on 2 D3 + (1,1,1) (S).   Theta(t) = (th3(4t)^3 + th4(4t)^3 - th2(4t)^3)/2.
        (D3 = integer vectors with even coordinate sum; sum over D3 + (1/2,1/2,1/2) of q^|.|^2 = th2^3/2 since
         sum_m (-1)^m q^((m+1/2)^2) = 0.)
Modular transformation (th3(4/t) = sqrt(t/4) th3(t/4), th4(4/t) = sqrt(t/4) th2(t/4), th2(4/t) = sqrt(t/4) th4(t/4)):
  CsCl : Theta(1/t) = (t/4)^(3/2) (th3(t/4)^3 - th4(t/4)^3)
  ZnS  : Theta(1/t) = (t/4)^(3/2) (th3(t/4)^3 + th2(t/4)^3 - th4(t/4)^3)/2
Lambda(s) := pi^-s Gamma(s) Z(s) = int_1^oo [ t^(s-1) (Theta(t) - 1) + t^(-s-1) Theta(1/t) ] dt - 1/s .
Tail beyond T = 200: |integrand| <= 40 t^4 exp(-pi t/4) for Re s in [-0.9, 4.5] (PREREG F22c section 2), so the tail is
<= 40 T^4 exp(-pi T/4) * 2.  Rouche as in F22b PREREG section 3, majorant M = Z^3 zeta at Re c - R.
Usage: python3 -I f22c_e1.py <out.json> [--dry]    (--dry: controls only, no zero evaluated)
Exit 2 and no verdict if a control fails (repro/prereg_guard.py).
"""
import sys, os, json, time, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, acb, ctx
ctx.prec = 300
t0 = time.time(); OUT = sys.argv[1]; DRY = "--dry" in sys.argv
PI = arb.pi(); T = 200
TAIL = 100 * arb(T) ** 3 * (-3 * PI * T / 16).exp()   # addendum 1(a)
HALF = acb(1) / 2; H32 = acb(3) / 2

def th(tau_t):
    v = acb(0).modular_theta(acb(0, 1) * tau_t)      # nome exp(-pi * tau_t)
    return v[1], v[2], v[3]                           # th2, th3, th4

def Theta(kind, t):
    th2, th3, th4 = th(4 * t)
    if kind == "cscl": return th3 ** 3 - th2 ** 3
    if kind == "zns": return (th3 ** 3 + th4 ** 3 - th2 ** 3) / 2
    return th(t)[1] ** 3                              # z3: true Z^3 (addendum 1(b))

def ThetaInv(kind, t):                                # Theta(1/t), by the transformation
    th2, th3, th4 = th(t / 4); f = (t / 4) ** acb(H32)
    if kind == "cscl": return f * (th3 ** 3 - th4 ** 3)
    if kind == "zns": return f * (th3 ** 3 + th2 ** 3 - th4 ** 3) / 2
    return None

def ThetaInv_direct(kind, t):                         # Theta(1/t) from the definition (assembly control)
    return Theta(kind, 1 / t)

def Lam(kind, s):
    s = acb(s)
    assert s.real > arb("-0.9") and s.real < arb("4.5")
    def f(t, analytic):
        lt = t.log(analytic=analytic)
        if kind == "z3":
            return (((s - 1) * lt).exp() + ((HALF - s) * lt).exp()) * (Theta(kind, t) - 1)
        return ((s - 1) * lt).exp() * (Theta(kind, t) - 1) + ((-s - 1) * lt).exp() * ThetaInv(kind, t)
    I = acb.integral(f, 1, T, rel_tol=arb(2) ** -200, abs_tol=arb(2) ** -260)
    I += acb(arb(0, TAIL.upper()), arb(0, TAIL.upper()))
    lam = I - 1 / s
    if kind == "z3": lam -= 1 / (H32 - s)
    return lam

def F(kind, s):
    s = acb(s); return Lam(kind, s) * (PI ** s) * s.rgamma()

G = Guard(); res = {}
G.pi_check(PI)
# C1/C2: Madelung constants (nearest-neighbour distance sqrt 3 in these units): CsCl 1.762674773..., ZnS 1.638055053...
mad = {k: -(F(k, acb(1) / 2).real) * arb(3).sqrt() for k in ("cscl", "zns")}
G.control("C1_Madelung_CsCl", abs(mad["cscl"] - arb("1.76267477307")) < arb(10) ** -9, mad["cscl"].str(15))
G.control("C2_Madelung_ZnS", abs(mad["zns"] - arb("1.63805505338")) < arb(10) ** -9, mad["zns"].str(15))
# C3: assembly check: Theta(1/t) by the transformation equals the definition, at t = 2.3 and 7.1
for kind in ("cscl", "zns"):
    for tt in ("2.3", "7.1"):
        d = abs(ThetaInv(kind, acb(tt)) - ThetaInv_direct(kind, acb(tt)))
        G.control(f"C3_transform_{kind}_{tt}", d < arb(10) ** -50, d.str(5))
# C4: direct lattice sums at s = 4 (no theta functions), cube |X_i| <= 60
def direct(kind, R=60):
    tot = 0.0
    for X in itertools.product(range(-R, R + 1), repeat=3):
        n = X[0] * X[0] + X[1] * X[1] + X[2] * X[2]
        if n == 0: continue
        ev = [x % 2 == 0 for x in X]
        if kind == "cscl":
            c = 1 if all(ev) else (-1 if not any(ev) else 0)
        else:
            half = [x // 2 for x in X]
            if all(ev): c = 1 if sum(half) % 2 == 0 else 0
            elif not any(ev): c = -1 if sum((x - 1) // 2 for x in X) % 2 == 0 else 0
            else: c = 0
        tot += c * n ** -4.0
    return tot
def direct_z3(R=60):
    return sum((a*a+b*b+c*c) ** -4.0 for a in range(-R,R+1) for b in range(-R,R+1) for c in range(-R,R+1) if a or b or c)
z3v = F("z3", acb(4)).real
G.control("C6_Z3_direct_s4", abs(z3v - arb(direct_z3())) < arb("3e-8"), z3v.str(15))
for kind in ("cscl", "zns"):
    G.control(f"C6_Z3_majorates_{kind}_s4", z3v > abs(F(kind, acb(4)).real), None)
for kind in ("cscl", "zns"):
    d = direct(kind); v = F(kind, acb(4)).real
    G.control(f"C4_direct_s4_{kind}", abs(v - arb(d)) < arb("3e-8"), {"direct": d, "theta": v.str(15)})
print(f"controls done [{time.time()-t0:.0f}s]", flush=True)
G.require()
res["controls"] = G.results
if DRY:
    print("dry run: controls only"); sys.exit(0)

Rb, r, e = arb("0.2"), arb(10) ** -8, arb(10) ** -10
def newton(kind, c, steps=3):
    for _ in range(steps):
        d = (F(kind, c + e) - F(kind, c - e)) / (2 * e)
        c = c - F(kind, c) / d
        c = acb(arb(c.real.mid()), arb(c.imag.mid()))
    return c
def certify(kind, re, im, shift=None):
    c = newton(kind, acb(arb(re), arb(im)))
    if shift is not None: c = c + shift
    sig = c.real - Rb
    assert sig > arb("1.5")
    M = arb(F("z3", acb(sig)).real.upper())
    fc = F(kind, c); D = (F(kind, c + e) - F(kind, c - e)) / (2 * e)
    errD = M * e ** 2 / (Rb - e) ** 3
    rem = M * r ** 2 / (Rb * (Rb - r))
    lhs = abs(fc) + rem + errD * r; rhs = (abs(D) - errD) * r
    return {"kind": kind, "claimed": [re, im], "centre": [c.real.str(20), c.imag.str(20)], "M": M.str(6), "abs_f_c": abs(fc).str(6),
            "abs_fprime": abs(D).str(8), "lhs": lhs.str(6), "rhs": rhs.str(6), "certified_one_zero_in_disc_1e-8": bool(lhs < rhs)}
res["zeros"] = []
for kind, re, im in (("zns", "1.7617316271", "12.3044394712"), ("cscl", "1.8548841229", "45.3097119727")):
    z = certify(kind, re, im); res["zeros"].append(z); print("HZ:", z, f"[{time.time()-t0:.0f}s]", flush=True)
neg = certify("zns", "1.7617316131617681", "12.3044394673752", shift=arb("1e-6"))
G.control("C5_negative_not_certified", not neg["certified_one_zero_in_disc_1e-8"], neg)
G.require()
res["controls"] = G.results
res["verdicts"] = {"HZ1_both_certified": all(z["certified_one_zero_in_disc_1e-8"] for z in res["zeros"])}
print("VERDICTS:", json.dumps(res["verdicts"])); print(f"total elapsed {time.time()-t0:.1f}s")
json.dump(res, open(OUT, "w"), indent=1)
