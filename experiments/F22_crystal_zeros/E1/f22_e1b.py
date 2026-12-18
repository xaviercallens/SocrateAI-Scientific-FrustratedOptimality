"""F22 E1b (addendum 7: two control lines fixed, nothing else): independent Arb re-certification of three "rebel" zeros of crystal zeta functions (charged NaCl, diamond).

Independent route (no shell enumeration, no incomplete gamma function): Jacobi theta constants and a rigorous
integral.  Units of Z^3; q = exp(-pi t); theta2 = sum q^((n+1/2)^2), theta3 = sum q^(n^2), theta4 = sum (-1)^n q^(n^2).
  charged NaCl:  F(s) = sum_{x in Z^3, x != 0} (-1)^(x1+x2+x3) |x|^(-2s);   sum_x (-1)^.. q^|x|^2 = theta4^3
     Lambda(s) := pi^-s Gamma(s) F(s) = -1/s + int_1^oo [ t^(s-1) (theta4^3 - 1) + t^(1/2-s) theta2^3 ] dt
  diamond (D3 u (D3 + (1/2,1/2,1/2)), D3 = even-sum integer vectors): Theta = (theta3^3 + theta4^3 + theta2^3)/2,
     Theta(1/t) = t^(3/2) Theta(t)  =>  Lambda(s) = -1/s - 1/(3/2-s) + int_1^oo (t^(s-1) + t^(1/2-s)) (Theta - 1) dt
  Z^3 (majorant of |F_NaCl|): Theta = theta3^3, same formula as diamond.
The integral over [1, T] is enclosed by acb.integral (Petras); the tail beyond T is bounded by 16 exp(-pi T/2)
(PREREG section 2).  Zero certification: Rouche with a Cauchy bound (PREREG section 3).
Usage: python3 -I f22_e1.py <out.json>
"""
import sys, json, time, itertools
from flint import arb, acb, ctx
ctx.prec = 400
t0 = time.time(); OUT = sys.argv[1]
PI = arb.pi(); T = 80
TAIL = 16 * (-PI * T / 2).exp()
HALF = acb(1) / 2; H32 = acb(3) / 2

def thetas(t):
    th = acb(0).modular_theta(acb(0, 1) * t)          # tau = i t, nome exp(-pi t)
    return th[1], th[2], th[3]

def integrand(kind, s):
    def f(t, analytic):
        lt = t.log(analytic=analytic)
        th2, th3, th4 = thetas(t)
        if kind == "nacl":
            return ((s - 1) * lt).exp() * (th4 ** 3 - 1) + ((HALF - s) * lt).exp() * th2 ** 3
        Th = (th3 ** 3 + th4 ** 3 + th2 ** 3) / 2 if kind == "diam" else th3 ** 3
        return (((s - 1) * lt).exp() + ((HALF - s) * lt).exp()) * (Th - 1)
    return f

def Lam(kind, s):
    s = acb(s)
    assert s.real > arb("-0.9") and s.real < arb("4.5"), "exponent range of the tail bound (addendum 7)"
    I = acb.integral(integrand(kind, s), 1, T, rel_tol=arb(2) ** -330, abs_tol=arb(2) ** -360)
    I += acb(arb(0, TAIL.upper()), arb(0, TAIL.upper()))
    return I - 1 / s - (0 if kind == "nacl" else 1 / (H32 - s))

def F(kind, s):
    s = acb(s)
    return Lam(kind, s) * (PI ** s) * s.rgamma()

res = {"controls": {}, "zeros": []}

# ---- C1: Madelung constant of NaCl (published value, e.g. OEIS A085469): 1.747564594633182190636...
mad = -F("nacl", acb(1) / 2).real
c1 = {"value": mad.str(25), "ok": bool(abs(mad - arb("1.747564594633182190636")) < arb(10) ** -20 and mad.rad() < arb(10) ** -19)}   # addendum 7
print("C1 Madelung NaCl:", c1, f"[{time.time()-t0:.0f}s]", flush=True); res["controls"]["C1"] = c1

# ---- C2: direct lattice sums at s = 4 (independent of theta functions), cube |x_i| <= 40 (doubled coordinates)
def direct(kind, Rmax=40):
    tot = 0.0
    rng = range(-2 * Rmax, 2 * Rmax + 1)                # doubled coordinates: X = 2x
    for X in itertools.product(rng, repeat=3):
        n4 = X[0] * X[0] + X[1] * X[1] + X[2] * X[2]    # 4 |x|^2
        if n4 == 0: continue
        ev = (X[0] % 2 == 0, X[1] % 2 == 0, X[2] % 2 == 0)
        if all(ev):
            sm = (X[0] + X[1] + X[2]) // 2
            if kind == "nacl": tot += (1 if sm % 2 == 0 else -1) * (n4 / 4) ** -4
            elif sm % 2 == 0: tot += (n4 / 4) ** -4     # diamond: D3 part
        elif kind == "diam" and not any(ev):
            if ((X[0] + X[1] + X[2] - 3) // 2) % 2 == 0: tot += (n4 / 4) ** -4   # D3 + (1/2,1/2,1/2)
    return tot
c2 = {}
for kind in ("nacl", "diam"):
    d = direct(kind); v = F(kind, acb(4)).real
    # points outside the cube have |x| > 40; at most 8 points of (1/2)Z^3 per unit volume: |tail| <= 8 * 4 pi * 39^-5 / 5
    c2[kind] = {"direct": d, "theta": v.str(15), "ok": bool(abs(v - arb(d)) < arb("3e-7"))}
print("C2 direct sums at s = 4:", c2, f"[{time.time()-t0:.0f}s]", flush=True); res["controls"]["C2"] = c2

# ---- Rouche certification
Rb, r, e = arb("0.2"), arb(10) ** -8, arb(10) ** -10
def certify(kind, re, im):
    c = acb(arb(re), arb(im))
    sig = arb(re) - Rb
    assert sig > arb("1.5")
    M = arb(F("z3" if kind == "nacl" else "diam", acb(sig)).real.upper())      # |F| <= M on |s - c| <= R
    fc = F(kind, c)
    D = (F(kind, c + e) - F(kind, c - e)) / (2 * e)
    errD = M * e ** 2 / (Rb - e) ** 3                   # |f'(c) - D| <= e^2/6 * sup|f'''| <= e^2 M/(R-e)^3
    rem = M * r ** 2 / (Rb * (Rb - r))                  # |f(s) - f(c) - f'(c)(s-c)| on |s-c| = r
    lhs = abs(fc) + rem + errD * r
    rhs = (abs(D) - errD) * r
    return {"kind": kind, "re": re, "im": im, "M": M.str(6), "abs_f_c": abs(fc).str(6), "abs_fprime": abs(D).str(8),
            "lhs": lhs.str(6), "rhs": rhs.str(6), "certified_one_zero_in_disc_1e-8": bool(lhs < rhs)}
for kind, re, im in (("nacl", "1.75209738616538", "9.41645709877172"), ("diam", "1.73678582972512", "16.3484202187122"),
                     ("diam", "1.77530332831049", "22.2175771310805")):
    z = certify(kind, re, im); res["zeros"].append(z)
    print("HC1:", z, f"[{time.time()-t0:.0f}s]", flush=True)
neg = certify("nacl", "1.9", "9.4")
c3 = {"certified": neg["certified_one_zero_in_disc_1e-8"], "ok": not neg["certified_one_zero_in_disc_1e-8"], "detail": neg}
print("C3 negative control (1.9 + 9.4 i, NaCl):", c3, flush=True); res["controls"]["C3"] = c3

res["verdicts"] = {"HC1_three_zeros_certified": all(z["certified_one_zero_in_disc_1e-8"] for z in res["zeros"]),
                   "controls_ok": bool(c1["ok"] and all(v["ok"] for v in c2.values()) and c3["ok"])}
print("VERDICTS:", json.dumps(res["verdicts"]), flush=True)
print(f"total elapsed {time.time()-t0:.1f}s", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
