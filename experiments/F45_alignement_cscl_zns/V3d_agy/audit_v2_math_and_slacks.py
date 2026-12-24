"""Task 3: Critical mathematical and implementation audit of test_tail_assembly.py v2.

Independently checks (sharing ZERO code with f45b_fine.py for G1, G2, or quadrature):
  1. Constant-sign property of f1(v) on [Tc1, inf) and f2(t) on [Tc2, inf) at real c.
  2. Truncation of the direct integral at 6*Tc: exact relative remainder int_{6Tc}^{12Tc} / int_{Tc}^{6Tc}
     compared against the docstring claim 'up to a relative e^(-5 a Tc)' across j = 0..24.
  3. Working precision PREC = 800: catastrophic '- 1' cancellation inside f45b_fine.G2(kind, t)
     (actual d2 relative radius ~10^-111 vs requested rel_tol = 2^-760 ~ 1.7e-229, wasted subdivisions,
     and breakdown of assert d2 > 0 as soon as Tc2 >= 57).
  4. Semantics of .lower() and arb >= arb comparisons, plus load(edit) C-bypass & StopIteration defects.
  5. Non-independence of the direct integrand (ref = m when edit is None; shared G1, G2; trusted Tc1, Tc2).
  6. Independent 2000-bit recomputation of all slacks (end-to-end, t1, t2) using direct Jacobi q-series
     (cancellation-free for G2!) and independent composite Gauss-Legendre quadrature (no acb.integral),
     compared against v2's reported 47.7 and 1.05.

Run with: taskset -c 4 nice -n 19 PYTHON_ARB -I audit_v2_math_and_slacks.py
"""
import os
import types
from flint import arb, acb, ctx

REPO = "CHECKOUT"
B_DIR = os.path.join(REPO, "experiments", "F45_alignement_cscl_zns", "B")
SRC_F45 = os.path.join(B_DIR, "f45b_fine.py")
SRC_TEST_V2 = os.path.join(B_DIR, "test_tail_assembly.py")


def g1_qseries(kind: str, v: arb) -> arb:
    """Cancellation-free direct q-series for G1(kind, v) on v >= 8 (q = e^{-pi v} <= 1.2e-11).
    Summing |n| <= 6 gives truncation error < 2 * q^49 < 10^-530 (enclosed explicitly as a ball)."""
    PI = arb.pi()
    q = (-PI * v).exp()
    # th3^3 - th4^3: sum_{(x,y,z) in Z^3, x+y+z odd} 2 * q^{x^2+y^2+z^2}
    # Let's compute th3, th4, th2 directly with rigorous tail bound for n >= 7 (q^49):
    rem = arb(0).union(arb(4) * (q ** 49))
    rem = rem - rem
    th3_m1 = arb(0)
    th4_m1 = arb(0)
    th2 = arb(0)
    q14 = (-PI * v / 4).exp()
    for n in range(1, 7):
        qn2 = q ** (n * n)
        th3_m1 += 2 * qn2
        th4_m1 += (2 if (n % 2 == 0) else -2) * qn2
    for n in range(0, 7):
        # (n + 1/2)^2 = 1/4 + n(n+1)
        th2 += 2 * q14 * (q ** (n * (n + 1)))
    th3_m1 += rem
    th4_m1 += rem
    th2 += rem
    # th3^3 - th4^3 = (th3 - th4) * ((1 + th3_m1)^2 + (1 + th3_m1)(1 + th4_m1) + (1 + th4_m1)^2)
    diff34 = th3_m1 - th4_m1
    th3 = 1 + th3_m1
    th4 = 1 + th4_m1
    cube_diff = diff34 * (th3 * th3 + th3 * th4 + th4 * th4)
    if kind == "cscl":
        return cube_diff
    elif kind == "zns":
        return (cube_diff + th2 ** 3) / 2
    raise ValueError(kind)


def g2_qseries(kind: str, t: arb) -> arb:
    """Cancellation-free direct q-series for G2(kind, t) on t >= 8 (w = 4t >= 32, q_w = e^{-4 pi t} <= 3.8e-44).
    Evaluates (th3(4t)^3 - 1) and (th4(4t)^3 - 1) WITHOUT adding and subtracting 1!"""
    PI = arb.pi()
    qw = (-4 * PI * t).exp()
    q_quarter = (-PI * t).exp()  # qw^(1/4) = e^{-pi t}
    rem = arb(0).union(arb(4) * (qw ** 25))
    rem = rem - rem
    d3 = arb(0)
    d4 = arb(0)
    th2 = arb(0)
    for n in range(1, 5):
        qwn2 = qw ** (n * n)
        d3 += 2 * qwn2
        d4 += (2 if (n % 2 == 0) else -2) * qwn2
    for n in range(0, 5):
        th2 += 2 * q_quarter * (qw ** (n * (n + 1)))
    d3 += rem
    d4 += rem
    th2 += rem
    # (1 + d)^3 - 1 = d * (3 + 3*d + d^2) -- ZERO catastrophic cancellation!
    c3_m1 = d3 * (3 + 3 * d3 + d3 * d3)
    c4_m1 = d4 * (3 + 3 * d4 + d4 * d4)
    if kind == "cscl":
        return c3_m1 - th2 ** 3
    elif kind == "zns":
        return (c3_m1 + c4_m1 - th2 ** 3) / 2
    raise ValueError(kind)


def gl_nodes_weights(n: int) -> list[tuple[arb, arb]]:
    """Independent n-point Gauss-Legendre nodes and weights on [-1, 1] in current arb ctx.prec."""
    PI = arb.pi()
    out = []
    for k in range(1, n + 1):
        # Initial Newton seed from asymptotic approximation, refined by 12 exact arb Newton iterations
        x = ((arb(4 * k - 1) / arb(4 * n + 2)) * PI).cos()
        for _ in range(14):
            p0, p1 = arb(1), x
            for m in range(2, n + 1):
                p0, p1 = p1, ((2 * m - 1) * x * p1 - (m - 1) * p0) / m
            dp = n * (x * p1 - p0) / (x * x - 1)
            x = x - p1 / dp
        # Final P_n'(x) and weight
        p0, p1 = arb(1), x
        for m in range(2, n + 1):
            p0, p1 = p1, ((2 * m - 1) * x * p1 - (m - 1) * p0) / m
        dp = n * (x * p1 - p0) / (x * x - 1)
        w = arb(2) / ((1 - x * x) * dp * dp)
        out.append((x, w))
    return out


def composite_gl(func, a: arb, b: arb, panels: int, nw: list[tuple[arb, arb]]) -> arb:
    total = arb(0)
    h = (b - a) / panels
    for p in range(panels):
        lo = a + p * h
        hi = lo + h
        mid = (lo + hi) / 2
        half = (hi - lo) / 2
        s = arb(0)
        for x, w in nw:
            s += w * func(mid + half * x)
        total += half * s
    return total


def main() -> None:
    code = open(SRC_TEST_V2).read()
    v2 = types.ModuleType("v2")
    v2.__file__ = SRC_TEST_V2
    exec(compile(code, SRC_TEST_V2, "exec"), v2.__dict__)
    f45 = v2.load()

    print("=== 1. Constant-sign check on [Tc, 6*Tc] for G1 and G2 ===")
    ctx.prec = 2000
    for kind in ("cscl", "zns"):
        for v_val in (1, 8, 38, 50, 300):
            v = arb(v_val)
            g1 = g1_qseries(kind, v)
            g2 = g2_qseries(kind, v)
            assert g1 > 0, f"G1 not positive at {kind}, v={v_val}"
            assert g2 < 0, f"G2 not negative at {kind}, t={v_val}"
        # Cross-check our q-series against f45.G1 / f45.G2 at v=10 (where 2000 bits has zero cancellation issue)
        d_g1 = abs(acb(g1_qseries(kind, arb(10))) - f45.G1(kind, acb(10)))
        d_g2 = abs(acb(g2_qseries(kind, arb(10))) - f45.G2(kind, acb(10)))
        print(f"  {kind:4s}: G1(v) > 0 and G2(t) < 0 confirmed on v,t in {{1,8,38,50,300}}; |qseries - modular_theta| at 10: G1={d_g1.str(3)}, G2={d_g2.str(3)}")

    print("\n=== 2. Check truncation at 6*Tc vs docstring claim 'relative e^(-5 a Tc)' ===")
    ctx.prec = 2500
    nw32 = gl_nodes_weights(32)
    PI = arb.pi()
    LN4 = arb(4).log()
    for kind, Tc1, a1_mult in (("cscl", 38, arb(1)), ("zns", 50, arb(3) / 4)):
        a1 = a1_mult * PI
        c = arb("1.51")
        for j in (0, 24):
            f1 = lambda v: (-(LN4 + v.log())) ** j * ((v.log() / 2) - c * (LN4 + v.log())).exp() * g1_qseries(kind, v)
            main_i1 = abs(composite_gl(f1, arb(Tc1), arb(6 * Tc1), 20, nw32))
            rem_i1 = abs(composite_gl(f1, arb(6 * Tc1), arb(12 * Tc1), 20, nw32))
            rel_rem1 = rem_i1 / main_i1
            claimed1 = (-5 * a1 * Tc1).exp()
            ratio1 = rel_rem1 / claimed1
            print(f"  d1 {kind:4s} c=1.51 Tc1={Tc1} j={j:2d}: rel_rem={rel_rem1.str(5)}, e^(-5 a1 Tc1)={claimed1.str(5)}, ratio(actual / e^-5aTc)={ratio1.str(6)}")

    for kind in ("cscl", "zns"):
        Tc2 = 31
        a2 = 3 * PI
        c = arb("2.0")
        for j in (0, 24):
            f2 = lambda t: (t.log() ** j) * ((c - 1) * t.log()).exp() * g2_qseries(kind, t)
            main_i2 = abs(composite_gl(f2, arb(Tc2), arb(6 * Tc2), 20, nw32))
            rem_i2 = abs(composite_gl(f2, arb(6 * Tc2), arb(12 * Tc2), 20, nw32))
            rel_rem2 = rem_i2 / main_i2
            claimed2 = (-5 * a2 * Tc2).exp()
            ratio2 = rel_rem2 / claimed2
            print(f"  d2 {kind:4s} c=2.00 Tc2={Tc2} j={j:2d}: rel_rem={rel_rem2.str(5)}, e^(-5 a2 Tc2)={claimed2.str(5)}, ratio(actual / e^-5aTc)={ratio2.str(6)}")

    print("\n=== 3. Audit PREC = 800 cancellation in ref.G2(kind, t) & Tc2 breakdown threshold ===")
    ctx.prec = 800
    tol800 = arb(2) ** (-(800 - 40))
    eval_counter = [0]
    def counted_f2(t, an):
        eval_counter[0] += 1
        return (t.log(analytic=an) ** 24) * ((acb(arb("2.0")) - 1) * t.log(analytic=an)).exp() * f45.G2("cscl", t)
    d2_800 = abs(acb.integral(counted_f2, acb(31), acb(6 * 31), abs_tol=tol800 * arb(-400).exp(), rel_tol=tol800))
    print(f"  At PREC=800, Tc2=31, j=24: acb.integral evals={eval_counter[0]}, d2*24! = {d2_800.str(8)}")
    print(f"    relative radius d2.rad()/d2.mid() = {(d2_800.rad() / d2_800.mid()).str(5)}  (vs requested rel_tol = {tol800.str(5)})")
    for tc_probe in (50, 55, 56, 57, 58, 60):
        f2_probe = lambda t, an: (t.log(analytic=an) ** 0) * ((acb(arb("2.0")) - 1) * t.log(analytic=an)).exp() * f45.G2("cscl", t)
        dp = abs(acb.integral(f2_probe, acb(tc_probe), acb(6 * tc_probe), abs_tol=tol800 * arb(-400).exp(), rel_tol=tol800))
        print(f"  PREC=800 breakdown probe Tc2={tc_probe}: d2={dp.str(5)}, (d2 > 0) = {bool(dp > 0)}")

    print("\n=== 4. Independent 2000-bit recomputation of slacks vs v2's (47.7, 47.7, 1.05) ===")
    # First get exactrecorded (Tc1, Tc2, t1, t2, rad) from f45 at PREC=800 (what v2 tests),
    # AND compare against our independent 2000-bit q-series + 24-panel 32-pt Gauss-Legendre integrals!
    min_sA_ind = None
    min_s1_ind = None
    min_s2_ind = None
    max_rel_diff_d1 = arb(0)
    max_rel_diff_d2 = arb(0)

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
            ctx.prec = 800
            f1_v2 = lambda v, an: (-(LN4_800 + v.log(analytic=an))) ** j * ((v.log(analytic=an) / 2) - c800 * (LN4_800 + v.log(analytic=an))).exp() * f45.G1(kind, v)
            f2_v2 = lambda t, an: t.log(analytic=an) ** j * ((c800 - 1) * t.log(analytic=an)).exp() * f45.G2(kind, t)
            d1_v2 = abs(acb.integral(f1_v2, acb(Tc1), acb(6 * Tc1), abs_tol=tol_v2 * arb(-400).exp(), rel_tol=tol_v2)) / fac800
            d2_v2 = abs(acb.integral(f2_v2, acb(Tc2), acb(6 * Tc2), abs_tol=tol_v2 * arb(-400).exp(), rel_tol=tol_v2)) / fac800
            rad800 = out800[j].real.rad()

            # Independent 2000-bit q-series + composite 32-pt Gauss-Legendre on [Tc, 8*Tc] (10 panels)
            ctx.prec = 2000
            LN4_2k = arb(4).log()
            c2k = arb(sr)
            fac2k = arb(1)
            for k_i in range(2, j + 1):
                fac2k *= k_i
            f1_ind = lambda v: (-(LN4_2k + v.log())) ** j * ((v.log() / 2) - c2k * (LN4_2k + v.log())).exp() * g1_qseries(kind, v)
            f2_ind = lambda t: (t.log() ** j) * ((c2k - 1) * t.log()).exp() * g2_qseries(kind, t)
            d1_true = abs(composite_gl(f1_ind, arb(Tc1), arb(8 * Tc1), 10, nw32)) / fac2k
            d2_true = abs(composite_gl(f2_ind, arb(Tc2), arb(8 * Tc2), 10, nw32)) / fac2k
            if kind == "cscl" and sr == "1.51" and j in (0, 24):
                d1_chk = abs(composite_gl(f1_ind, arb(Tc1), arb(8 * Tc1), 20, nw32)) / fac2k
                d2_chk = abs(composite_gl(f2_ind, arb(Tc2), arb(8 * Tc2), 20, nw32)) / fac2k
                print(f"  [GL convergence check cscl 1.51 j={j:2d}] |10p-20p|/20p: d1={(abs(d1_true-d1_chk)/d1_chk).str(3)}, d2={(abs(d2_true-d2_chk)/d2_chk).str(3)}")

            rel1 = abs(arb(d1_v2.mid()) - d1_true) / d1_true
            rel2 = abs(arb(d2_v2.mid()) - d2_true) / d2_true
            if rel1.upper() > max_rel_diff_d1.upper():
                max_rel_diff_d1 = rel1
            if rel2.upper() > max_rel_diff_d2.upper():
                max_rel_diff_d2 = rel2

            ra = float((arb(rad800) / (d1_true + d2_true)).mid())
            r1 = float((arb(t1_800.mid()) / d1_true).mid())
            r2 = float((arb(t2_800.mid()) / d2_true).mid())
            if min_sA_ind is None or ra < min_sA_ind[0]:
                min_sA_ind = (ra, kind, sr, j)
            if min_s1_ind is None or r1 < min_s1_ind[0]:
                min_s1_ind = (r1, kind, sr, j)
            if min_s2_ind is None or r2 < min_s2_ind[0]:
                min_s2_ind = (r2, kind, sr, j)

    print(f"  Max relative difference |d1_v2 - d1_true_2000bit| / d1_true = {max_rel_diff_d1.str(5)}")
    print(f"  Max relative difference |d2_v2 - d2_true_2000bit| / d2_true = {max_rel_diff_d2.str(5)}")
    print(f"  Independent min slack end-to-end (A): {min_sA_ind[0]:.12f}  at (kind={min_sA_ind[1]}, c={min_sA_ind[2]}, j={min_sA_ind[3]})  [v2 prints 47.7]")
    print(f"  Independent min slack t1            : {min_s1_ind[0]:.12f}  at (kind={min_s1_ind[1]}, c={min_s1_ind[2]}, j={min_s1_ind[3]})  [v2 prints 47.7]")
    print(f"  Independent min slack t2            : {min_s2_ind[0]:.12f}  at (kind={min_s2_ind[1]}, c={min_s2_ind[2]}, j={min_s2_ind[3]})  [v2 prints 1.05]")

    print("\n=== 5. Check load(edit) C-bypass and StopIteration behavior ===")
    # Demonstrate that load(edit) skips Control C on edits replacing LINE, and raises StopIteration if replacement lacks '        tail = '
    m_bypass = v2.load(("        tail = t1 + t2\n", "        tail = t1\n"))
    print(f"  v2.load(('        tail = t1 + t2\\n', '        tail = t1\\n')) succeeded without C failure: module={m_bypass.__name__}")
    try:
        v2.load(("        tail = t1 + t2\n", "        tail_sum = t1 + t2\n"))
    except StopIteration:
        print("  v2.load(('        tail = t1 + t2\\n', '        tail_sum = t1 + t2\\n')) raised unhandled StopIteration (not caught=True)")


if __name__ == "__main__":
    main()
