"""VR-23 Second Pass — Step 1: Independent verification of F1 (Trefethen ATAP Thm 19.3 for GLn nodes),
F3 (outward ball endpoints when base < 1 vs > 1), Mbound on E_4 (including last non-dyadic segment),
TAIL_D, TAIL_U, and search for any remaining false inequality in pb_stageB.py / pb_check.py.
"""
import json
import math
from flint import arb, acb, ctx

ctx.prec = 256
PI = arb.pi()
I = acb(0, 1)


def leg(a: int, p: int) -> int:
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)


def test_trefethen_polynomials() -> None:
    print("=== 1. Trefethen ATAP Thm 19.3 check on g(w) = T_{2*GLn}(w), rho = 4 ===")
    rho = arb(4)
    for gln in (1, 2, 4, 10, 28, 40):
        m = gln  # degree 2m = 2*GLn
        # Exact integral of T_{2m}(w) on [-1, 1] is -2 / (4*m^2 - 1)
        i_exact = arb(-2) / arb(4 * m * m - 1)
        nodes = [arb.legendre_p_root(gln, k, weight=True) for k in range(gln)]
        i_gl = arb(0)
        for xk, wk in nodes:
            # T_{2m}(cos theta) = cos(2m * arccos(xk))
            t_val = (arb(2 * m) * xk.acos()).cos()
            i_gl += wk * t_val
        err_true = abs(i_exact - i_gl)
        # On E_rho, T_{2m}(1/2(w + w^-1)) = 1/2(w^{2m} + w^{-2m}), sup modulus at w = rho:
        M = (rho ** (2 * m) + rho ** (-2 * m)) / 2
        bound_new = arb(64) / 15 * M * rho ** (-2 * (gln - 1)) / (rho ** 2 - 1)
        bound_old = arb(64) / 15 * M * rho ** (-2 * gln) / (rho ** 2 - 1)
        ok_new = bool(err_true.upper() <= bound_new.lower())
        ok_old = bool(err_true.upper() <= bound_old.lower())
        print(
            f"  GLn={gln:2d} (n={gln-1:2d}): |I - I_GL| = {float(err_true.mid()):.8f}, "
            f"new_bound = {float(bound_new.mid()):.8f} (valid={ok_new}), "
            f"old_bound = {float(bound_old.mid()):.8f} (valid={ok_old})"
        )
        assert ok_new, f"New Trefethen bound failed at GLn={gln}!"


def test_ebound_and_tail_constants() -> None:
    print("\n=== 2. Ebound(x) and TAIL_D / TAIL_U inequality checks ===")
    # Check k^2 >= 1 + 3*(k-1) for k >= 1 and numerical sum E(y) vs a1(y), a2(y) for y = c*x
    for k in range(1, 50):
        assert k * k >= 1 + 3 * (k - 1)
    old_prec = ctx.prec
    ctx.prec = 2048
    pi_hi = arb.pi()
    for y_flt in (1e-6, 1e-4, 1e-2, 0.1, 0.5, 1.0, 2.0, 10.0, 50.0):
        y = arb(str(y_flt))
        kmax = int(math.sqrt(600.0 / y_flt)) + 20
        e_exact = sum(((-y * (k * k)).exp() for k in range(1, kmax + 1)), arb(0))
        a1 = (pi_hi / y).sqrt() / 2
        a2 = (-y).exp() / (1 - (-3 * y).exp())
        assert e_exact.upper() < a1.lower(), f"a1 failed at y={y_flt}"
        assert e_exact.upper() < a2.lower(), f"a2 failed at y={y_flt}"
        if y_flt >= 1.0:
            assert e_exact.upper() < (2 * (-y).exp()).lower(), f"2*exp(-y) failed at y={y_flt}"
    ctx.prec = old_prec
    print("  PASS: E(x) < a1(x) and E(x) < a2(x) for all tested c*x in [1e-6, 50]; E(u) < 2*exp(-c*u) for c*u >= 1.")

    # Check Gamma(sigma, y) <= 2 y^(sigma-1) e^-y for sigma in [1.51, 5.0] and y >= 2*(sigma-1)
    for sig_flt in (1.5001, 1.79, 1.873, 2.13, 3.0, 5.0):
        sig = arb(str(sig_flt))
        for mult in (1.0, 1.001, 1.5, 3.0, 20.0):
            y = 2 * (sig - 1) * arb(str(mult))
            g_true = acb(y).gamma_upper(acb(sig)).real
            g_bound = 2 * (y ** (sig - 1)) * (-y).exp()
            assert g_true.upper() <= g_bound.lower(), f"Gamma upper bound failed at sig={sig_flt}, y={y}"
    print("  PASS: Gamma(sigma, y) <= 2 y^(sigma-1) e^-y verified across boundary y = 2(sigma - 1).")


def test_f3_ball_endpoints() -> None:
    print("\n=== 3. F3 check: amax / up on ball exponents when base < 1 vs base > 1 ===")
    def amax(a: arb, b: arb) -> arb:
        a, b = a.upper(), b.upper()
        return a if a > b else b

    s_ball = arb("1.85", "0.15")  # [1.70, 2.00]
    sl, su = s_ball.lower(), s_ball.upper()
    for base_str in ("0.4375", "0.875", "1.0", "1.75", "[0.4375 +/- 0.01]", "[2.5 +/- 0.1]"):
        b = arb(base_str)
        # Test b ** (-s - 1) (used in Mbound)
        via_amax = amax(b ** (-sl - 1), b ** (-su - 1))
        via_ball = (b ** (-s_ball - 1)).upper()
        diff1 = float(via_amax - via_ball)
        assert via_amax >= (b ** (-sl - 1)).upper() and via_amax >= (b ** (-su - 1)).upper()
        # Check exact endpoints and midpoints inside b x s_ball
        for bi in (b.lower(), b.mid(), b.upper()):
            for si in (sl, s_ball.mid(), su):
                val = bi ** (-si - 1)
                assert val.lower() <= via_amax, f"F3 Mbound violation at b={bi}, s={si}"
        # Test b ** (s - 1) (used in TAIL_D)
        via_amax_td = amax(b ** (sl - 1), b ** (su - 1))
        for bi in (b.lower(), b.mid(), b.upper()):
            for si in (sl, s_ball.mid(), su):
                val_td = bi ** (si - 1)
                assert val_td.lower() <= via_amax_td, f"F3 TAIL_D violation at b={bi}, s={si}"
        print(f"  base={base_str:18s}: amax(b^(-s-1))={float(via_amax):.10g}, ball.upper()={float(via_ball):.10g} (diff={diff1:.2e})")


def test_bernstein_ellipse_on_B0() -> None:
    print("\n=== 4. Empirical Bernstein ellipse E_4 & GL error check on B0 (CsCl T={11}, s=1.873) ===")
    T = [11]
    q = 11
    s = acb(arb("1.873"))
    sig, sigU = s.real.lower(), s.real.upper()
    p = 11
    x = acb(p) ** (-2 * s)
    D = (1 - x) * (1 - p * x)
    al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
    lp = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
    lh = [sum((lp[r] * (-2 * PI * I * acb(bb * r) / p).exp() for r in range(p)), acb(0)) / p for bb in range(p)]
    SAW = sum((abs(v) for v in lh), arb(0)).upper()
    c = PI / (4 * q * q)

    def f_eval(z: acb) -> acb:
        tot = acb(0)
        t = 1 / z
        for a in range(q):
            th = acb(0).modular_theta(acb(8 * a) / q + 4 * I * t)
            tot += lh[a] * (th[2] ** 3 - th[1] ** 3)
        return (-(s + 1) * z.log()).exp() * tot

    def mbound(u1: arb, u2: arb) -> arb:
        rez = u1 * arb("0.4375")
        absz = u2 * arb("1.28125")
        a1 = (PI / (c * rez)).sqrt() / 2
        a2 = (-c * rez).exp() / (1 - (-3 * c * rez).exp())
        E = a1 if a1 < a2 else a2
        phi = arb(1.5) * absz ** arb(1.5) * E * (1 + 2 * E) ** 2
        r_pow = max((rez ** (-sig - 1)).upper(), (rez ** (-sigU - 1)).upper())
        return r_pow * SAW * phi

    U = arb("24649.917586072752")
    segs = [(arb(1), arb(2)), (arb(16), arb(32)), (arb(256), arb(512)), (arb(16384), U)]
    for u1, u2 in segs:
        m = (u1 + u2) / 2
        h = (u2 - u1) / 2
        mb = mbound(u1, u2)
        sup_emp = arb(0)
        for k in range(128):
            theta = 2 * PI * arb(k) / 128
            w = (arb(4) * (I * acb(theta)).exp() + arb("0.25") * (-I * acb(theta)).exp()) / 2
            z = acb(m) + acb(h) * w
            val = abs(f_eval(z))
            if val.upper() > sup_emp.upper():
                sup_emp = val.upper()
        assert sup_emp <= mb.lower(), f"Mbound violated on [{u1}, {u2}]!"
        # Compare GLn=4 quadrature vs GLn=40 reference
        gl40 = [arb.legendre_p_root(40, k, weight=True) for k in range(40)]
        i_ref = sum((h * wk * f_eval(acb(m + h * xk)) for xk, wk in gl40), acb(0))
        gl4 = [arb.legendre_p_root(4, k, weight=True) for k in range(4)]
        i_4 = sum((h * wk * f_eval(acb(m + h * xk)) for xk, wk in gl4), acb(0))
        true_err4 = abs(i_ref - i_4).upper()
        qerr4 = (arb(64) / 15 * mb * arb(4) ** (-2 * (4 - 1)) / 15 * h).upper()
        assert true_err4 <= qerr4, f"GLn=4 QERR bound violated on [{u1}, {u2}]!"
        print(
            f"  seg [{float(u1.mid()):.1f}, {float(u2.mid()):.1f}]: "
            f"emp_sup_E4 = {float(sup_emp):.4e} <= Mbound = {float(mb.mid()):.4e} | "
            f"GL4 err = {float(true_err4):.4e} <= QERR4 = {float(qerr4):.4e}"
        )


def test_recomputed_bounds_on_stored_jsons() -> None:
    print("\n=== 5. Independent bound recomputation vs stored JSONs (at 256-bit prec) ===")
    for path in (
        "experiments/PINCE/PB/B/B0_cscl_11.json",
        "experiments/PINCE/PB/B/B2_cscl_7_11_19.json",
        "experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json",
        "experiments/PINCE/PB/B/B1_nacl_bracket.json",
    ):
        d = json.load(open(path))
        X, T, q = d["crystal"], d["T"], d["q"]
        c = PI / (4 * q * q)
        print(f"  File: {path} (prec={d['prec']}, q={q})")
        for row in d["values"]:
            sig = arb(row["s"][0])
            sl, su = sig.lower(), sig.upper()
            SAW, Wm = arb(1), arb(1)
            for p in T:
                x = arb(p) ** (-2 * sig)
                D = (1 - x) * (1 - p * x)
                al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
                vals = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
                tot = sum(
                    (abs(sum((acb(vals[r]) * acb(0, -2 * PI * k * r / p).exp() for r in range(p)), acb(0)) / p) for k in range(p)),
                    arb(0),
                )
                SAW *= tot.upper()
                Wm *= max(abs(v).upper() for v in vals)
            t0 = arb(row["t0"])
            N = int(row["N"])
            GLn = int(row["GLn"])
            U = arb(row["U_exact"])
            ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
            td = Wm * 108 / PI * max((t0 ** (sl - 1)).upper(), (t0 ** (su - 1)).upper()) * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)
            tu = SAW * (64 if X == "nacl" else 75) / c * (-c * U).exp()
            qerr = arb(0)
            u1 = 1 / t0
            while u1 < U:
                u2 = u1 * 2 if u1 * 2 < U else U
                h = (u2 - u1) / 2
                rez = u1 * arb("0.4375")
                absz = u2 * arb("1.28125")
                a1 = (PI / (c * rez)).sqrt() / 2
                a2 = (-c * rez).exp() / (1 - (-3 * c * rez).exp())
                E = a1 if a1 < a2 else a2
                phi = 8 * absz ** arb(1.5) * E ** 3 if X == "nacl" else arb(1.5) * absz ** arb(1.5) * E * (1 + 2 * E) ** 2
                r_pow = max((rez ** (-sl - 1)).upper(), (rez ** (-su - 1)).upper())
                qerr += arb(64) / 15 * r_pow * SAW * phi * arb(4) ** (-2 * (GLn - 1)) / 15 * h
                u1 = u2
            scale = (PI ** sig * acb(sig).rgamma().real).upper()
            req_rad = ((td + tu + qerr) * scale).upper()
            v = arb(row["value_re"])
            v_rad = v.rad()
            print(
                f"    s={float(sig.mid()):6.3f}: QERR_stored={float(arb(row['QERR']).mid()):.4e} vs rec={float(qerr.upper()):.4e} | "
                f"scaled_req_rad={float(req_rad):.4e} <= stored_v.rad={float(v_rad):.4e} (ok={bool(v_rad >= req_rad)})"
            )


if __name__ == "__main__":
    test_trefethen_polynomials()
    test_ebound_and_tail_constants()
    test_f3_ball_endpoints()
    test_bernstein_ellipse_on_B0()
    test_recomputed_bounds_on_stored_jsons()
