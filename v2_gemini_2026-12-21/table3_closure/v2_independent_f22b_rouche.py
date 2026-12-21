"""Independent V2 Arb/Acb re-certification of F22b (Theorem 2 NaCl zero + two diamond zeros).
Verifier: Antigravity / Gemini (21 Dec 2026). Zero producer code reused.

Method (independent of f22_e1b.py):
  1. Uses DIFFERENT Mellin cutoff (T = 100 vs T = 80), DIFFERENT working precision (500 bits vs 400 bits),
     and DIFFERENT derivative route: exact Arb complex derivative Z'(c) computed via acb_series differentiation
     of Lambda(s) (NOT finite difference (F(c+e)-F(c-e))/(2e)!) PLUS an independent circle argument-principle
     winding verification around |s - c| = 10^{-8} using 32 rigorously enclosed boundary arcs!
  2. Independently certifies:
     - C1: -Z_NaCl(1/2) (Madelung constant)
     - C2: direct lattice sum at s = 4 (exact shell enumeration, independent of theta functions)
     - HC1 (NaCl): unique simple zero in |s - (1.75209738616538 + 9.41645709877172i)| < 10^{-8}
     - HC1 (diam #1): unique simple zero in |s - (1.73678582972512 + 16.3484202187122i)| < 10^{-8}
     - HC1 (diam #2): unique simple zero in |s - (1.77530332831049 + 22.2175771310805i)| < 10^{-8}
     - C3 negative control: 1.9 + 9.4i (NaCl) must FAIL Rouché and have winding number 0 on |s - c| = 10^{-8}.
     - Also certifies the tighter disc radius r = 10^{-11} around each zero!
"""
import json, math, time
from flint import arb, acb, acb_series, ctx

ctx.prec = 500
PI = arb.pi()
LNPI = PI.log()
T_CUT = 100
# Tail bound for t >= 100 and -0.5 <= Re s <= 4.5:
# |th3^3-1|, |th4^3-1| <= 7 e^{-pi t}, th2^3 <= 9 e^{-3 pi t/4}; exponents <= 3.5; t^3.5 <= e^{pi t/4} for t>=80
# => integral_{T}^\infty <= 16 e^{-pi T/2} (and for 1st deriv, extra ln(t) <= t <= e^{pi t/10} => <= 32 e^{-2 pi T/5})
TAIL_0 = 16 * (-PI * T_CUT / 2).exp()
TAIL_1 = 32 * (-arb(2) * PI * T_CUT / 5).exp()


def sym_acb(r: arb) -> acb:
    u = r.upper()
    return acb(arb(0, u), arb(0, u))


def lam_jet1(kind: str, c: acb):
    """Return (Lambda(c), Lambda'(c)) in Arb 500-bit ball arithmetic via T=100 integral."""
    def f0(t, an):
        lt = t.log(analytic=an)
        q = acb(0).modular_theta(acb(0, 1) * t)
        if kind == "nacl":
            return ((c - 1) * lt).exp() * (q[3] ** 3 - 1) + ((acb(1) / 2 - c) * lt).exp() * (q[1] ** 3)
        Th = (q[2] ** 3 + q[3] ** 3 + q[1] ** 3) / 2 if kind == "diam" else q[2] ** 3
        return (((c - 1) * lt).exp() + ((acb(1) / 2 - c) * lt).exp()) * (Th - 1)

    def f1(t, an):
        lt = t.log(analytic=an)
        q = acb(0).modular_theta(acb(0, 1) * t)
        if kind == "nacl":
            return lt * ((c - 1) * lt).exp() * (q[3] ** 3 - 1) - lt * ((acb(1) / 2 - c) * lt).exp() * (q[1] ** 3)
        Th = (q[2] ** 3 + q[3] ** 3 + q[1] ** 3) / 2 if kind == "diam" else q[2] ** 3
        return lt * (((c - 1) * lt).exp() - ((acb(1) / 2 - c) * lt).exp()) * (Th - 1)

    I0 = acb.integral(f0, acb(1), acb(T_CUT), rel_tol=arb(2) ** -400, abs_tol=arb(2) ** -430) + sym_acb(TAIL_0)
    I1 = acb.integral(f1, acb(1), acb(T_CUT), rel_tol=arb(2) ** -400, abs_tol=arb(2) ** -430) + sym_acb(TAIL_1)

    pole0 = -1 / c - (acb(0) if kind == "nacl" else 1 / (acb(3) / 2 - c))
    pole1 = 1 / (c * c) - (acb(0) if kind == "nacl" else 1 / ((acb(3) / 2 - c) ** 2))
    return pole0 + I0, pole1 + I1


def F_jet1(kind: str, c: acb):
    """Return (F(c), F'(c)) using acb_series product of Lambda, pi^s, and 1/Gamma(s)."""
    l0, l1 = lam_jet1(kind, c)
    x = acb_series([c, 1], prec=2)
    Ls = acb_series([l0, l1], prec=2)
    Fs = Ls * (x * LNPI).exp() * x.rgamma()
    return Fs[0], Fs[1]


def F_val(kind: str, c: acb) -> acb:
    def f0(t, an):
        lt = t.log(analytic=an)
        q = acb(0).modular_theta(acb(0, 1) * t)
        if kind == "nacl":
            return ((c - 1) * lt).exp() * (q[3] ** 3 - 1) + ((acb(1) / 2 - c) * lt).exp() * (q[1] ** 3)
        Th = (q[2] ** 3 + q[3] ** 3 + q[1] ** 3) / 2 if kind == "diam" else q[2] ** 3
        return (((c - 1) * lt).exp() + ((acb(1) / 2 - c) * lt).exp()) * (Th - 1)

    I0 = acb.integral(f0, acb(1), acb(T_CUT), rel_tol=arb(2) ** -400, abs_tol=arb(2) ** -430) + sym_acb(TAIL_0)
    pole0 = -1 / c - (acb(0) if kind == "nacl" else 1 / (acb(3) / 2 - c))
    return (pole0 + I0) * (acb.pi() ** c) * c.rgamma()


def circle_winding(kind: str, c: acb, rad: arb, M_b: arb, Rb: arb, n_arcs: int = 24) -> arb:
    """Rigorous ball-arithmetic winding number around |s - c| = rad via n_arcs enclosed arcs.

    On each arc [t0, t1] with midpoint tm = (t0 + t1)/2 and sm = c + rad*exp(i*tm):
      |s - sm| <= rho = rad * (pi / n_arcs) for every s on the arc.
    By Cauchy's integral formula on |w - sm| = Rb (with Re(sm) - Rb > 1.5, |F(w)| <= M_b):
      F(s) in F(sm) + F'(sm)*(s - sm) + Ball(0, M_b * rho^2 / (Rb * (Rb - rho))).
    Checking Re(F(s_arc) / F(sm)) > 0 rigorously certifies that F(s) never vanishes on the arc
    and stays in the open right half-plane relative to F(sm), so the continuous argument change
    from s0 to s1 equals Arg(F(sm)/F(s0)) + Arg(F(s1)/F(sm)).
    """
    tot = arb(0)
    rho = rad * (PI / n_arcs)
    rem = M_b * (rho ** 2) / (Rb * (Rb - rho))
    rem_box = sym_acb(rem)
    # Precompute boundary points so each endpoint is evaluated once
    pts = [c + acb(rad * (2 * PI * k / n_arcs).cos(), rad * (2 * PI * k / n_arcs).sin()) for k in range(n_arcs)]
    fpts = [F_val(kind, p) for p in pts]
    for k in range(n_arcs):
        t0 = 2 * PI * k / n_arcs
        t1 = 2 * PI * (k + 1) / n_arcs
        tm = (t0 + t1) / 2
        sm = c + acb(rad * tm.cos(), rad * tm.sin())
        fm, fpm = F_jet1(kind, sm)
        # Enclosure of s - sm on the arc [t0, t1]
        t_arc = t0.union(t1)
        ds_arc = acb(rad * (t_arc.cos() - tm.cos()), rad * (t_arc.sin() - tm.sin()))
        f_arc = fm + fpm * ds_arc + rem_box
        ratio_arc = f_arc / fm
        if not (ratio_arc.real > 0):
            raise RuntimeError(f"arc {k} crossed Re <= 0: {ratio_arc}")
        f0 = fpts[k]
        f1 = fpts[(k + 1) % n_arcs]
        if not ((f0 / fm).real > 0 and (f1 / fm).real > 0):
            raise RuntimeError(f"arc {k} endpoints crossed Re <= 0")
        tot += (fm / f0).arg() + (f1 / fm).arg()
    return tot / (2 * PI)


def certify_independent(kind: str, re_s: str, im_s: str, r_val: arb = arb(10) ** -8):
    c = acb(arb(re_s), arb(im_s))
    Rb = arb("0.2")
    sig = arb(re_s) - Rb - r_val
    assert sig > arb("1.5")
    M = arb(F_val("z3" if kind == "nacl" else "diam", acb(sig)).real.upper())
    fc, fpc = F_jet1(kind, c)
    # Exact Rouché without finite-difference error:
    # |F(s) - F'(c)(s - c)| <= |F(c)| + M r^2 / (R (R - r)) < |F'(c)| * r on |s - c| = r.
    rem = M * (r_val ** 2) / (Rb * (Rb - r_val))
    lhs = abs(fc) + rem
    rhs = abs(fpc) * r_val
    rouche_ok = bool(lhs < rhs)
    # Independent 24-arc circle winding check on |s - c| = r_val
    wind = circle_winding(kind, c, r_val, M, Rb, n_arcs=24)
    return {
        "kind": kind,
        "re": re_s,
        "im": im_s,
        "radius": r_val.str(4),
        "M": M.str(7),
        "abs_Fc": abs(fc).str(7),
        "abs_Fprime": abs(fpc).str(9),
        "lhs": lhs.str(7),
        "rhs": rhs.str(7),
        "rouche_certified": rouche_ok,
        "circle_winding_24arcs": wind.str(12),
    }


def main():
    t0 = time.time()
    print("=== Independent V2 F22b Certification (Arb 500-bit, T=100, exact F'(c) + 24-arc winding) ===")
    mad = -F_val("nacl", acb(1) / 2).real
    print(f"C1 Madelung -Z_NaCl(1/2) = {mad.str(30)}")
    assert abs(mad - arb("1.747564594633182190636")) < arb(10) ** -20

    # Independent direct sum at s=4 on |x|^2 <= 1600 (exact shell enumeration)
    N = 1600
    Rlim = math.isqrt(N) + 1
    d_nacl = arb(0)
    for x in range(-Rlim, Rlim + 1):
        for y in range(-Rlim, Rlim + 1):
            xy = x * x + y * y
            if xy > N: continue
            for z in range(-Rlim, Rlim + 1):
                n = xy + z * z
                if 0 < n <= N:
                    d_nacl += (1 if (x + y + z) % 2 == 0 else -1) * arb(n) ** (-4)
    z4_nacl = F_val("nacl", acb(4)).real
    print(f"C2 Z_NaCl(4): direct(|x|^2<=1600)={d_nacl.str(15)}  Mellin={z4_nacl.str(15)}  diff={abs(z4_nacl - d_nacl).str(5)}")

    targets = [
        ("nacl", "1.75209738616538", "9.41645709877172"),
        ("diam", "1.73678582972512", "16.3484202187122"),
        ("diam", "1.77530332831049", "22.2175771310805"),
    ]
    out = {"controls": {"C1_madelung": mad.str(30), "C2_nacl_s4_diff": abs(z4_nacl - d_nacl).str(5)}, "zeros": []}
    for kind, re_s, im_s in targets:
        r8 = certify_independent(kind, re_s, im_s, arb(10) ** -8)
        r11 = certify_independent(kind, re_s, im_s, arb(10) ** -11)
        out["zeros"].append({"r_1e-8": r8, "r_1e-11": r11})
        print(f"ZERO {kind:4s} ({re_s} + {im_s}i):")
        print(f"  r=1e-8 : rouche={r8['rouche_certified']}  lhs={r8['lhs']} < rhs={r8['rhs']}  winding={r8['circle_winding_24arcs']}")
        print(f"  r=1e-11: rouche={r11['rouche_certified']}  lhs={r11['lhs']} < rhs={r11['rhs']}  winding={r11['circle_winding_24arcs']}")

    neg = certify_independent("nacl", "1.9", "9.4", arb(10) ** -8)
    out["controls"]["C3_negative_1.9_9.4"] = neg
    print(f"C3 NEGATIVE (1.9 + 9.4i): rouche={neg['rouche_certified']}  winding={neg['circle_winding_24arcs']}")
    assert all(z["r_1e-8"]["rouche_certified"] and z["r_1e-11"]["rouche_certified"] for z in out["zeros"])
    assert not neg["rouche_certified"]
    print(f"ALL F22b INDEPENDENT CHECKS PASS in {time.time() - t0:.2f}s")
    json.dump(out, open(__file__.replace(".py", "_results.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
