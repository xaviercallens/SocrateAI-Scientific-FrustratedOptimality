"""F22b VERIFIER, third method (shares no code and no special function with the producer's theta/acb.integral route).

Ewald / Riemann splitting by shells with incomplete gamma functions, mpmath, 50 digits.  Lattice vectors are
enumerated here; the dual side is obtained by Poisson summation with the structure factor computed numerically
(no theta identity, no assumed self-duality).  Split parameter alpha is free: the result must not depend on it.

  Theta(t) = sum_x w(x) exp(-pi t |x|^2)  (w(0) = 1)  = t^(-3/2) sum_y w*(y) exp(-pi |y|^2 / t)
  pi^-s Gamma(s) F(s) = sum_{x!=0} w(x) Gamma(s, pi alpha |x|^2) (pi |x|^2)^-s
                      + sum_{y!=0} w*(y) Gamma(3/2-s, pi |y|^2/alpha) (pi |y|^2)^(s-3/2)
                      - alpha^s / s + w*(0) alpha^(s-3/2) / (s-3/2)
Usage: python3 -I v_third.py <out.json>
"""
import sys, json, time, itertools, math
from collections import defaultdict
import mpmath as mp
mp.mp.dps = 50
t0 = time.time()
XCUT = 135.0            # shells kept while pi*alpha*|x|^2 <= XCUT (exp(-135) ~ 2e-59)
B = 34                  # doubled coordinates |X_i| <= B  (|x_i| <= 17, |x|^2 up to 289 inside the ball)
I_POW = (1, 1j, -1, -1j)

def build():
    """shell tables: n4 = 4|x|^2 (integer) -> total weight.  Doubled coordinates X = 2x."""
    d = {k: defaultdict(complex) for k in ("nacl", "diam", "z3", "nacl*", "diam*", "z3*")}
    for X in itertools.product(range(-B, B + 1), repeat=3):
        n4 = X[0] ** 2 + X[1] ** 2 + X[2] ** 2
        if n4 > B * B: continue                      # full ball only
        par = (X[0] & 1, X[1] & 1, X[2] & 1)
        S = X[0] + X[1] + X[2]
        if par == (0, 0, 0):                         # x in Z^3
            h = S // 2                               # x1+x2+x3
            d["z3"][n4] += 1; d["z3*"][n4] += 1      # Z^3 is its own dual, weights 1
            d["nacl"][n4] += -1 if h & 1 else 1      # charge (-1)^(x1+x2+x3)
            if h % 2 == 0: d["diam"][n4] += 1        # D3
            # diamond dual: y in D3* (here y in Z^3), weight (1/vol)(1 + exp(2 pi i y.v)), vol = 2, v = (1/2,1/2,1/2)
            d["diam*"][n4] += (1 + I_POW[S % 4]) / 2   # exp(2 pi i y.v) = exp(i pi S/2) = i^S
        elif par == (1, 1, 1):                       # x in Z^3 + (1/2,1/2,1/2)
            # NaCl dual: charge = exp(2 pi i x.k0), k0 = (1/2,1/2,1/2)  =>  dual support Z^3 + k0, weight 1
            d["nacl*"][n4] += 1
            xi = ((X[0] - 1) // 2, (X[1] - 1) // 2, (X[2] - 1) // 2)   # x = xi + v
            if sum(xi) % 2 == 0: d["diam"][n4] += 1  # D3 + v
            d["diam*"][n4] += (1 + I_POW[S % 4]) / 2   # y in Z^3 + v also belongs to D3*
    out = {}
    for k, tab in d.items():
        for n4, w in tab.items():
            assert abs(w.imag) < 1e-9, (k, n4, w)    # y <-> -y cancels the imaginary parts
        out[k] = {n4: int(round(w.real)) for n4, w in tab.items() if abs(w.real) > 1e-9}
        for n4, w in tab.items(): assert abs(w.real - round(w.real)) < 1e-9
    return out
TAB = build()
W0 = {k: TAB[k + "*"].pop(0, 0) for k in ("nacl", "diam", "z3")}     # w*(0)
for k in ("nacl", "diam", "z3"): assert TAB[k].pop(0) == 1

def F(kind, s, alpha=1):
    s = mp.mpmathify(s); alpha = mp.mpf(alpha); pi = mp.pi
    tot = mp.mpc(0)
    for n4, w in TAB[kind].items():
        a = pi * n4 / 4
        if a * alpha > XCUT: continue
        tot += w * mp.gammainc(s, a * alpha) * a ** (-s)
    s2 = mp.mpf(3) / 2 - s
    for n4, w in TAB[kind + "*"].items():
        a = pi * n4 / 4
        if a / alpha > XCUT: continue
        tot += w * mp.gammainc(s2, a / alpha) * a ** (-s2)
    tot += -alpha ** s / s + W0[kind] * alpha ** (s - mp.mpf(3) / 2) / (s - mp.mpf(3) / 2)
    return tot * pi ** s / mp.gamma(s)

def Lam(kind, s, alpha=1):
    s = mp.mpmathify(s)
    return F(kind, s, alpha) * mp.gamma(s) / mp.pi ** s

def dF(kind, s, alpha=1, h=mp.mpf(10) ** -15):
    return (F(kind, s + h, alpha) - F(kind, s - h, alpha)) / (2 * h)

def newton(kind, s, alpha=1):
    s = mp.mpmathify(s); hist = []
    for it in range(12):
        f = F(kind, s, alpha); d = dF(kind, s, alpha)
        hist.append((mp.nstr(s, 20), mp.nstr(abs(f), 5)))
        step = f / d; s = s - step
        if abs(step) < mp.mpf(10) ** -38: break
    return s, hist

def theta_brute(tab, t, w0):
    return w0 + sum(w * mp.exp(-mp.pi * t * n4 / 4) for n4, w in tab.items())

if __name__ == "__main__":
    OUT = sys.argv[1]; res = {}
    def P(*a): print(*a, f"[{time.time()-t0:.0f}s]", flush=True)
    # ---- 0. tables: first shells, and the Poisson / self-duality identities by brute sums (no theta function)
    res["first_shells"] = {k: sorted(v.items())[:6] for k, v in TAB.items()}
    res["w_star_0"] = W0
    P("first shells (4|x|^2, weight):", res["first_shells"], "w*(0):", W0)
    res["diamond_dual_table_equals_direct_table"] = (
        {n: w for n, w in TAB["diam"].items() if n <= 400} == {n: w for n, w in TAB["diam*"].items() if n <= 400})
    P("diamond: dual shell table (structure factor) == direct shell table, 4|x|^2 <= 400:",
      res["diamond_dual_table_equals_direct_table"])
    po = {}
    for k in ("nacl", "diam", "z3"):
        for t in (mp.mpf("0.37"), mp.mpf("1.9")):
            lhs = theta_brute(TAB[k], t, 1); rhs = t ** (-mp.mpf(3) / 2) * theta_brute(TAB[k + "*"], 1 / t, W0[k])
            po[f"{k}@t={t}"] = mp.nstr(abs(lhs - rhs), 5)
    res["poisson_brute_abs_diff"] = po; P("Poisson check |Theta(t) - t^-3/2 Theta*(1/t)|:", po)
    # ---- 1. alpha-independence (code self-check) at a generic point
    ai = {}
    for k, s in (("nacl", mp.mpc("1.7", "9.3")), ("diam", mp.mpc("1.8", "16.1")), ("z3", mp.mpc("1.6", "0"))):
        v = [F(k, s, a) for a in (1, mp.mpf("0.7"), mp.mpf("1.45"))]
        ai[k] = {"F(alpha=1)": mp.nstr(v[0], 30), "max_abs_diff_over_alpha": mp.nstr(max(abs(v[0] - v[1]), abs(v[0] - v[2])), 5)}
    res["alpha_independence"] = ai; P("alpha independence:", ai)
    # ---- 2. Madelung, F(4)
    mad = -F("nacl", mp.mpf("0.5"), mp.mpf("0.8"))
    res["madelung_nacl"] = mp.nstr(mad.real, 42); res["madelung_imag"] = mp.nstr(mad.imag, 3)
    P("Madelung NaCl = -F(1/2):", res["madelung_nacl"])
    res["F4"] = {k: mp.nstr(F(k, 4, mp.mpf("1.2")).real, 30) for k in ("nacl", "diam")}
    P("F(4):", res["F4"])
    # ---- 3. zeros: Newton from rounded starting points (2 decimals), alpha = 1; re-evaluated with alpha = 0.8
    claimed = {"nacl_1": ("nacl", "1.75209738616538", "9.41645709877172", "1.75", "9.42"),
               "diam_1": ("diam", "1.73678582972512", "16.3484202187122", "1.74", "16.35"),
               "diam_2": ("diam", "1.77530332831049", "22.2175771310805", "1.78", "22.22")}
    res["zeros"] = {}
    for name, (k, cre, cim, sre, sim) in claimed.items():
        c = mp.mpc(cre, cim)
        rho, hist = newton(k, mp.mpc(sre, sim))
        d1 = dF(k, rho); f_c = F(k, c); f_c2 = F(k, c, mp.mpf("0.8"))
        res["zeros"][name] = {"kind": k, "claimed_centre": [cre, cim], "newton_start": [sre, sim], "newton_history": hist,
            "rho_re": mp.nstr(rho.real, 32), "rho_im": mp.nstr(rho.imag, 32),
            "abs_rho_minus_centre": mp.nstr(abs(rho - c), 6), "within_1e-8": bool(abs(rho - c) < mp.mpf(10) ** -8),
            "abs_F_at_rho_alpha0.8": mp.nstr(abs(F(k, rho, mp.mpf("0.8"))), 5),
            "abs_Fprime_at_rho": mp.nstr(abs(d1), 12),
            "abs_F_at_claimed_centre": mp.nstr(abs(f_c), 8), "abs_F_at_claimed_centre_alpha0.8": mp.nstr(abs(f_c2), 8),
            "Fprime_times_offset": mp.nstr(abs(d1 * (c - rho)), 8)}
        P("ZERO", name, json.dumps(res["zeros"][name]))
    # ---- 4. the producer's majorants M (left end) and the right end of the interval [Re c - R, Re c + R]
    maj = {}
    for name, (k, cre, cim, _, _) in claimed.items():
        ka = "z3" if k == "nacl" else "diam"
        lo = mp.mpf(cre) - mp.mpf("0.2"); hi = mp.mpf(cre) + mp.mpf("0.2")
        maj[name] = {"abs_series": ka, "F_abs(Re c - R)": mp.nstr(F(ka, lo).real, 12), "F_abs(Re c + R)": mp.nstr(F(ka, hi).real, 12)}
    res["majorants"] = maj; P("majorants:", maj)
    # ---- 5. C3 point
    s3 = mp.mpc("1.9", "9.4")
    res["C3_point"] = {"abs_F": mp.nstr(abs(F("nacl", s3)), 10), "abs_Fprime": mp.nstr(abs(dF("nacl", s3)), 10)}
    P("C3 point 1.9+9.4i:", res["C3_point"])
    # ---- 6. functional equation of diamond: Lambda(s) = Lambda(3/2 - s), different alpha on each side
    fe = {}
    for s in (mp.mpc("0.31", "2.7"), mp.mpc("1.13", "-5.3"), mp.mpc("2.2", "11.9")):
        a = Lam("diam", s, mp.mpf("0.75")); b = Lam("diam", mp.mpf(3) / 2 - s, mp.mpf("1.3"))
        fe[mp.nstr(s, 5)] = {"Lambda(s)": mp.nstr(a, 25), "abs_diff": mp.nstr(abs(a - b), 5), "rel_diff": mp.nstr(abs(a - b) / abs(a), 5)}
    # negative control: NaCl has no such symmetry
    s = mp.mpc("0.31", "2.7"); a = Lam("nacl", s, mp.mpf("0.75")); b = Lam("nacl", mp.mpf(3) / 2 - s, mp.mpf("1.3"))
    fe["NEGATIVE CONTROL nacl 0.31+2.7i"] = {"rel_diff": mp.nstr(abs(a - b) / abs(a), 5)}
    res["diamond_functional_equation"] = fe; P("functional equation:", fe)
    # ---- 7. reference values for the mutant test
    res["ref_points"] = {}
    for k, pts in (("nacl", [("0.5", "0"), ("4", "0"), ("1.75209738616538", "9.41645709877172"), ("1.2", "3.3")]),
                   ("diam", [("4", "0"), ("1.73678582972512", "16.3484202187122"), ("1.77530332831049", "22.2175771310805"), ("1.2", "3.3")])):
        for re_, im_ in pts:
            v = F(k, mp.mpc(re_, im_), mp.mpf("0.9"))
            res["ref_points"][f"{k}|{re_}|{im_}"] = [mp.nstr(v.real, 30), mp.nstr(v.imag, 30)]
    P("reference points done")
    res["elapsed_s"] = round(time.time() - t0, 1)
    json.dump(res, open(OUT, "w"), indent=1)
    P("total")
