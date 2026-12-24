"""Supplemental precision & per-term F45 window checks for Tasks 3 and 4:
  1. Geometric-panel 32-pt Gauss-Legendre verification of d1 and d2 at PREC = 2000 down to 10^-107
     (full resolution of PREC = 800), plus exact 10-digit slack table at j in {0, 12, 24}.
  2. Exact mid / rad / lower breakdown of d2 at PREC = 800 for Tc2 in {57, 58, 59, 60}.
  3. Exact per-term t2 / |true_tail2| ratio for N6a (missing `** e2` on Tc2) across F45 right-edge
     points sigma in {2.05, 2.20, 2.31, 2.35}, t in {0, 200, 360, 500}, Tc2 in {130, 210, 280}
     using cancellation-free g2_qseries at 2000-bit precision (explaining why 1400-bit G2 gave 0-ball
     at Tc2 = 130 where 3*pi*130/ln(2) = 1768 bits).

Run with: taskset -c 4 nice -n 19 PYTHON_ARB -I supplemental_checks.py
"""
import os
import sys
import types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, acb, ctx
from audit_v2_math_and_slacks import g1_qseries, g2_qseries, gl_nodes_weights, composite_gl

REPO = "CHECKOUT"
B_DIR = os.path.join(REPO, "experiments", "F45_alignement_cscl_zns", "B")
SRC_TEST_V2 = os.path.join(B_DIR, "test_tail_assembly.py")


def geom_gl_arb(func, tc: int, mult: int, nw) -> arb:
    """Integrate real integrand on [tc, mult*tc] using logarithmically refined panels near tc."""
    cuts = [arb(tc), arb(tc) + arb(1), arb(tc) + arb(3), arb(tc) + arb(8), arb(tc) + arb(20), arb(2 * tc), arb(4 * tc), arb(mult * tc)]
    tot = arb(0)
    for a, b in zip(cuts, cuts[1:]):
        if b > a:
            tot += composite_gl(func, a, b, 6, nw)
    return tot


def geom_gl_acb(func, tc: int, mult: int, nw) -> acb:
    """Integrate complex integrand on [tc, mult*tc] using dense panels for oscillatory exp(i*tau*log t)."""
    cuts = [arb(tc), arb(tc) + arb("0.5"), arb(tc) + arb("1.5"), arb(tc) + arb(4), arb(tc) + arb(10), arb(tc) + arb(25), arb(mult * tc)]
    tot = acb(0)
    for a, b in zip(cuts, cuts[1:]):
        if b > a:
            panels = 40
            h = (b - a) / panels
            for p in range(panels):
                lo = a + p * h
                hi = lo + h
                mid = (lo + hi) / 2
                half = (hi - lo) / 2
                s = acb(0)
                for x, w in nw:
                    s += w * func(mid + half * x)
                tot += half * s
    return tot


def main() -> None:
    code = open(SRC_TEST_V2).read()
    v2 = types.ModuleType("v2")
    v2.__file__ = SRC_TEST_V2
    exec(compile(code, SRC_TEST_V2, "exec"), v2.__dict__)
    f45 = v2.load()

    ctx.prec = 2000
    nw32 = gl_nodes_weights(32)

    print("=== 1. Refined 2000-bit geometric-panel GL slack table vs v2 (PREC=800) ===")
    max_rel1 = arb(0)
    max_rel2 = arb(0)
    for kind, sr in v2.POINTS:
        ctx.prec = 800
        c800 = acb(arb(sr))
        f45._REC.clear()
        out800 = f45.lam_coeffs(kind, c800, v2.TMAX)
        rec800 = list(f45._REC)
        LN4_800 = arb(4).log()
        tol_v2 = arb(2) ** (-(800 - 40))
        fac800 = arb(1)
        for j, Tc1, Tc2, t1_800, t2_800 in rec800:
            if j > 1:
                fac800 *= j
            if j not in (0, 12, 24):
                continue
            ctx.prec = 800
            f1_v2 = lambda v, an: (-(LN4_800 + v.log(analytic=an))) ** j * ((v.log(analytic=an) / 2) - c800 * (LN4_800 + v.log(analytic=an))).exp() * f45.G1(kind, v)
            f2_v2 = lambda t, an: t.log(analytic=an) ** j * ((c800 - 1) * t.log(analytic=an)).exp() * f45.G2(kind, t)
            d1_v2 = abs(acb.integral(f1_v2, acb(Tc1), acb(6 * Tc1), abs_tol=tol_v2 * arb(-400).exp(), rel_tol=tol_v2)) / fac800
            d2_v2 = abs(acb.integral(f2_v2, acb(Tc2), acb(6 * Tc2), abs_tol=tol_v2 * arb(-400).exp(), rel_tol=tol_v2)) / fac800
            rad800 = out800[j].real.rad()

            ctx.prec = 2000
            LN4_2k = arb(4).log()
            c2k = arb(sr)
            fac2k = arb(1)
            for k_i in range(2, j + 1):
                fac2k *= k_i
            f1_ind = lambda v: (-(LN4_2k + v.log())) ** j * ((v.log() / 2) - c2k * (LN4_2k + v.log())).exp() * g1_qseries(kind, v)
            f2_ind = lambda t: (t.log() ** j) * ((c2k - 1) * t.log()).exp() * g2_qseries(kind, t)
            d1_true = abs(geom_gl_arb(f1_ind, Tc1, 8, nw32)) / fac2k
            d2_true = abs(geom_gl_arb(f2_ind, Tc2, 8, nw32)) / fac2k

            r1_diff = abs(arb(d1_v2.mid()) - d1_true) / d1_true
            r2_diff = abs(arb(d2_v2.mid()) - d2_true) / d2_true
            if r1_diff.upper() > max_rel1.upper():
                max_rel1 = r1_diff
            if r2_diff.upper() > max_rel2.upper():
                max_rel2 = r2_diff

            sA = float((arb(rad800) / (d1_true + d2_true)).mid())
            s1 = float((arb(t1_800.mid()) / d1_true).mid())
            s2 = float((arb(t2_800.mid()) / d2_true).mid())
            print(f"  {kind:4s} c={sr:4s} j={j:2d} (Tc1={Tc1}, Tc2={Tc2}): slack_A={sA:.10f}  slack_t1={s1:.10f}  slack_t2={s2:.10f}")
    print(f"  Refined max |d1_v2 - d1_true|/d1_true = {max_rel1.str(4)}")
    print(f"  Refined max |d2_v2 - d2_true|/d2_true = {max_rel2.str(4)}")

    print("\n=== 2. Exact PREC=800 breakdown of d2 around Tc2 = 57..60 ===")
    ctx.prec = 800
    tol800 = arb(2) ** (-(800 - 40))
    for tc_p in (57, 58, 59, 60):
        f2_p = lambda t, an: ((acb(arb("2.0")) - 1) * t.log(analytic=an)).exp() * f45.G2("cscl", t)
        dp = abs(acb.integral(f2_p, acb(tc_p), acb(6 * tc_p), abs_tol=tol800 * arb(-400).exp(), rel_tol=tol800))
        print(
            f"  Tc2={tc_p}: mid={dp.mid().str(6, radius=False)}, rad={dp.rad().str(6, radius=False)}, "
            f"lower={dp.lower().str(6, radius=False)}, (d2 > 0)={bool(dp > 0)}"
        )

    print("\n=== 3. Exact per-term t2 soundness of N6a (missing `** e2`) on F45 right strip ===")
    ctx.prec = 2000
    PI = arb.pi()
    for kind, c2_str in [("cscl", "8.4"), ("zns", "4.3")]:
        for sg_str, ti_str, Tc2 in [
            ("2.05", "200", 131),
            ("2.20", "200", 131),
            ("2.20", "360", 211),
            ("2.31", "200", 131),
            ("2.31", "500", 281),
            ("2.35", "0", 130),
            ("2.35", "200", 131),
            ("2.35", "500", 281),
        ]:
            if kind == "zns" and float(sg_str) > 2.25:
                continue
            c = acb(arb(sg_str), arb(ti_str))
            e2 = arb((c.real - 1).upper())
            b2 = e2 / Tc2
            mut_t2 = arb(c2_str) * arb(Tc2) * (-3 * PI * Tc2).exp() / (3 * PI - b2)
            f2_c = lambda t: ((c - 1) * acb(t).log()).exp() * acb(g2_qseries(kind, t))
            true_i2 = abs(geom_gl_acb(f2_c, Tc2, 2, nw32))
            ratio = float((mut_t2 / true_i2).mid())
            print(f"  {kind:4s} c={sg_str}+{ti_str:3s}i Tc2={Tc2} (j=0): mut_t2 / |true_tail2| = {ratio:.6f}  ({'UNSOUND' if ratio < 1.0 else 'ok'})")


if __name__ == "__main__":
    main()
