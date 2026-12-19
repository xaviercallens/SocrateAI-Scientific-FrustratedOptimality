"""F30 E1: Arb Rouche certification of four zeros of the five-state order 'pent2' on Z^3: c(x,y,z) = cos(2 pi (x+y+2z)/5), Z(s) = sum_{v!=0} c(v) |v|^(-2s).
Producer: Claude (Sonnet 5.5). Tier X claims become B only after a verifier other than the producer. Run: python3 -I f30_e1.py <out.json> [--dry]
Theta(t) = sum_v c(v) e^(-pi t |v|^2) = th_1(t)^2 th_2(t), th_a(t) = sum_n e^(2 pi i a n/5) e^(-pi t n^2) = theta3(z = a/5 | i t) [flint convention e^(2 pi i n z)] (real).
Poisson: th_a(1/u) = u^(1/2) sum_m e^(-pi u (m + a/5)^2) = u^(1/2) e^(-pi u b^2) theta3(z = i u b | i u), b = a/5.  So Theta(1/u) = u^(3/2) Phi(u), Phi = prod_j sum_m e^(-pi u (m + a_j/5)^2).
Lambda(s) = pi^-s Gamma(s) Z(s) = int_1^oo t^(s-1) (Theta - 1) dt + int_1^oo u^(1/2 - s) Phi(u) du - 1/s   (no pole term: sum_v c(v) = 0 over the period, and Phi decays).
Tails beyond T = 100 (PREREG section 2): Theta - 1 <= 7 e^(-pi t) -> 10 T^4 e^(-pi T); Phi <= 1.1 e^(-6 pi u/25) -> 1.5 e^(-6 pi T/25).  Range of s: 1.3 <= Re s <= 4.5.
Rouche as in F22b PREREG section 3, majorant M = Z^3 zeta (abs. convergent) at Re c - R, R = min(0.2, Re c - 1.55)."""
import sys, os, json, time, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, acb, ctx
ctx.prec = 300
t0 = time.time(); OUT = sys.argv[1]; DRY = "--dry" in sys.argv
PI = arb.pi(); T = 100
TAIL = 10 * arb(T) ** 4 * (-PI * T).exp() + arb("1.5") * (-6 * PI * T / 25).exp()
HALF = acb(1) / 2; H32 = acb(3) / 2
A = (1, 1, 2)

def th3(z, tau): return acb(z).modular_theta(tau)[2]
def thA(a, t):                                    # sum_n e^(2 pi i a n/5) e^(-pi t n^2)
    return th3(acb(a) / 5, acb(0, 1) * t)           # flint: theta3(z|tau) = sum q^(n^2) e^(2 pi i n z)
def Theta(kind, t):
    if kind == "pent2": return (thA(1, t) ** 2 * thA(2, t)).real if False else thA(1, t) ** 2 * thA(2, t)
    return acb(0).modular_theta(acb(0, 1) * t)[2] ** 3          # z3
def Phi(u):
    p = acb(1)
    for a in A:
        b = acb(a) / 5
        p *= (-PI * u * b * b).exp() * th3(acb(0, 1) * u * b, acb(0, 1) * u)
    return p
def ThetaInv(t): return t ** H32 * Phi(t)         # Theta(1/t)
def Lam(kind, s):
    s = acb(s)
    assert s.real > arb("1.3") and s.real < arb("4.5")
    if kind == "z3":
        def f(t, an): lt = t.log(analytic=an); return (((s - 1) * lt).exp() + ((HALF - s) * lt).exp()) * (Theta(kind, t) - 1)
    else:
        def f(t, an):
            lt = t.log(analytic=an)
            return ((s - 1) * lt).exp() * (Theta(kind, t) - 1) + ((HALF - s) * lt).exp() * Phi(t)
    I = acb.integral(f, 1, T, rel_tol=arb(2) ** -200, abs_tol=arb(2) ** -260)
    I += acb(arb(0, TAIL.upper()), arb(0, TAIL.upper()))
    lam = I - 1 / s
    if kind == "z3": lam -= 1 / (H32 - s)
    return lam
def F(kind, s):
    s = acb(s); return Lam(kind, s) * (PI ** s) * s.rgamma()

def direct(kind, s, R=60):
    tot = 0.0
    for x, y, z in itertools.product(range(-R, R + 1), repeat=3):
        n = x * x + y * y + z * z
        if n == 0: continue
        import math
        c = math.cos(2 * math.pi * ((x + y + 2 * z) % 5) / 5) if kind == "pent2" else 1.0
        tot += c * n ** -s
    return tot

G = Guard(); res = {}
G.pi_check(PI)
for tt in ("2.3", "7.1"):                          # C1: transformation vs definition
    d = abs(ThetaInv(acb(tt)) - Theta("pent2", 1 / acb(tt)))
    G.control(f"C1_transform_{tt}", d < arb(10) ** -50, d.str(5))
for s_ in (4, 3):                                   # C2: direct lattice sum (no theta functions)
    v = F("pent2", acb(s_)).real; d = direct("pent2", s_)
    tol = arb("3e-8") if s_ == 4 else arb("2e-5")
    G.control(f"C2_direct_s{s_}", abs(v - arb(d)) < tol, {"direct": d, "theta": v.str(15)})
z3v = F("z3", acb(4)).real                           # C3: Z^3 majorant sanity
G.control("C3_Z3_direct_s4", abs(z3v - arb(direct("z3", 4))) < arb("3e-8"), z3v.str(15))
G.control("C3b_Z3_majorates_pent2_s4", z3v > abs(F("pent2", acb(4)).real), None)
print(f"controls done [{time.time()-t0:.0f}s]", flush=True)
G.require(); res["controls"] = G.results
if DRY: print("dry run: controls only"); sys.exit(0)

r, e = arb(10) ** -8, arb(10) ** -10
def newton(c, steps=3):
    for _ in range(steps):
        d = (F("pent2", c + e) - F("pent2", c - e)) / (2 * e)
        c = c - F("pent2", c) / d; c = acb(arb(c.real.mid()), arb(c.imag.mid()))
    return c
def certify(re, im, shift=None):
    c = newton(acb(arb(re), arb(im)))
    if shift is not None: c = c + shift
    Rb = arb(min(0.2, float(re) - 1.55)) if float(re) - 1.55 < 0.2 else arb("0.2")
    sig = c.real - Rb; assert sig > arb("1.5")
    M = arb(F("z3", acb(sig)).real.upper())
    fc = F("pent2", c); D = (F("pent2", c + e) - F("pent2", c - e)) / (2 * e)
    errD = M * e ** 2 / (Rb - e) ** 3; rem = M * r ** 2 / (Rb * (Rb - r))
    lhs = abs(fc) + rem + errD * r; rhs = (abs(D) - errD) * r
    return {"claimed": [re, im], "centre": [c.real.str(20), c.imag.str(20)], "R": Rb.str(4), "M": M.str(6), "abs_f_c": abs(fc).str(6),
            "abs_fprime": abs(D).str(8), "lhs": lhs.str(6), "rhs": rhs.str(6), "certified_one_zero_in_disc_1e-8": bool(lhs < rhs)}
CLAIMS = (("2.3609", "3.890"), ("1.807", "13.236"), ("1.974", "14.974"), ("1.8844", "21.257"))
res["zeros"] = []
for re_, im_ in CLAIMS:
    z = certify(re_, im_); res["zeros"].append(z); print("HZ:", z, f"[{time.time()-t0:.0f}s]", flush=True)
    G.control(f"C4_newton_close_{im_}", abs(float(z["centre"][0].strip("[]").split()[0]) - float(re_)) < 2e-3 and abs(float(z["centre"][1].strip("[]").split()[0]) - float(im_)) < 2e-3, z["centre"])
neg = certify("2.3609", "3.890", shift=arb("1e-6"))
G.control("C5_shifted_not_certified", not neg["certified_one_zero_in_disc_1e-8"], neg)
G.require(); res["controls"] = G.results
res["verdicts"] = {"HP1_four_zeros_certified": all(z["certified_one_zero_in_disc_1e-8"] for z in res["zeros"])}
print("VERDICTS:", json.dumps(res["verdicts"])); print(f"total elapsed {time.time()-t0:.1f}s")
json.dump(res, open(OUT, "w"), indent=1)
