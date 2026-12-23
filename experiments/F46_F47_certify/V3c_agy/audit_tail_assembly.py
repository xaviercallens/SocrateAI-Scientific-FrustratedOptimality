"""Independent audit of experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py.
Checks:
  1. Why the first tail bound t1 has slack >= 47.7 on the 6 test points (TMAX_SMALL=1.0, j=0..3),
     what the slack is at other valid inputs of lam_coeffs (tmax=0, negative tmax -> Tc1=8, F45 window tmax>=200),
     and what the standalone slack of the second tail bound t2 actually is (~1.05 for CsCl, ~1.075 for ZnS).
  2. Concrete real faults (mutants compiled in-memory, zero file modified) that PASS test_tail_assembly.py
     (all 24 pairs of balls overlap, exit 0) while breaking mathematical soundness of lam_coeffs / F45.

Run with: PYTHON_ARB -I audit_tail_assembly.py
"""
import os
import types
import flint
from flint import arb, acb, ctx

REPO = "CHECKOUT"
F45_DIR = os.path.join(REPO, "experiments", "F45_alignement_cscl_zns", "B")
SRC_F45 = os.path.join(F45_DIR, "f45b_fine.py")
POINTS = [
    ("cscl", "1.51", "3"),
    ("zns", "1.51", "3"),
    ("cscl", "1.55", "3"),
    ("cscl", "2.0", "0.5"),
    ("zns", "1.55", "3"),
    ("zns", "2.0", "0.5"),
]


def load_f45_with_edits(name: str, replacements: list[tuple[str, str]]):
    src = open(SRC_F45).read()
    for old, new in replacements:
        assert src.count(old) == 1, f"anchor {old!r} count={src.count(old)} != 1"
        src = src.replace(old, new)
    m = types.ModuleType(name)
    m.__file__ = SRC_F45
    exec(compile(src, SRC_F45, "exec"), m.__dict__)
    return m


def run_tail_assembly_check(mod) -> tuple[bool, float]:
    """Exact replica of test_tail_assembly.survey(1) against an arbitrary in-memory mutant module."""
    ok = True
    slack = None
    for kind, sr, ti in POINTS:
        ctx.prec = 500
        c = acb(arb(sr), arb(ti))
        small = mod.lam_coeffs(kind, c, 1.0, jmax=3)
        large = mod.lam_coeffs(kind, c, 80.0, jmax=3)
        for j in range(4):
            ov = small[j].overlaps(large[j])
            ok = ok and ov
            d = abs(acb(small[j].real.mid() - large[j].real.mid(), small[j].imag.mid() - large[j].imag.mid()))
            rad = small[j].real.rad()
            assert d > 0, "cut-offs too close"
            r = float((rad / d).mid())
            slack = r if slack is None else min(slack, r)
    return ok, slack


def check_standalone_t2_slack(base_mod) -> None:
    print("=== A. Standalone slack of the second integral tail t2 (unmasked) ===")
    ctx.prec = 600
    PI = arb.pi()
    for kind, c2_str in (("cscl", "8.4"), ("zns", "4.3")):
        Tc2 = 10
        s = acb(arb("1.51"), arb("0"))
        e2 = arb((s.real - 1).upper())
        # True tail_2 for j=0: int_{Tc2}^inf t^(s-1) G2(t) dt, estimated via [Tc2, 60]
        tol = arb(2) ** (-500)
        true_i2 = acb.integral(
            lambda t, an: base_mod.nan() if not (t.real > 0) else ((s - 1) * t.log(analytic=an)).exp() * base_mod.G2(kind, t),
            acb(Tc2),
            acb(60),
            abs_tol=tol,
            rel_tol=tol,
        )
        a2 = 3 * PI
        b2 = e2 / Tc2
        proved_t2 = arb(c2_str) * (arb(Tc2) ** e2) * (-a2 * Tc2).exp() / (a2 - b2)
        ratio = proved_t2 / abs(true_i2)
        print(f"  {kind:4s} at c=1.51+0i, Tc2={Tc2}, j=0: proved t2 = {proved_t2.str(6)}, |true tail2| = {abs(true_i2).str(6)}, ratio t2/|true| = {ratio.str(6)}")


def check_domain_slacks(base_mod) -> None:
    print("\n=== B. True slack of (t1 + t2) across valid inputs of lam_coeffs ===")
    cases = [
        ("test min point (cscl, 1.51+3i, tmax=1.0, j=0)", "cscl", "1.51", "3", 1.0, 80.0, 0, 500),
        ("tau=0, tmax=0 (cscl, 1.5001+0i, tmax=0.0, j=0)", "cscl", "1.5001", "0", 0.0, 80.0, 0, 500),
        ("negative tmax -> Tc1=8 floor (cscl, 1.5001+0i, tmax=-50.0, j=0)", "cscl", "1.5001", "0", -50.0, 80.0, 0, 500),
        ("F45 window bottom (cscl, 1.55+200i, tmax=200.0, j=0)", "cscl", "1.55", "200", 200.0, 260.0, 0, 900),
        ("F45 window bottom J=24 (cscl, 1.55+200i, tmax=200.0, j=24)", "cscl", "1.55", "200", 200.0, 260.0, 24, 900),
    ]
    for label, kind, sr, ti, tm_s, tm_l, j, prec in cases:
        ctx.prec = prec
        c = acb(arb(sr), arb(ti))
        sm = base_mod.lam_coeffs(kind, c, tm_s, jmax=j)[j]
        lg = base_mod.lam_coeffs(kind, c, tm_l, jmax=j)[j]
        d = abs(acb(sm.real.mid() - lg.real.mid(), sm.imag.mid() - lg.imag.mid()))
        rad = sm.real.rad()
        print(f"  {label}: overlap={sm.overlaps(lg)}, rad/|diff| = {float((rad / d).mid()):.3f}")


def check_missed_faults(base_mod) -> None:
    print("\n=== C. Real faults missed by test_tail_assembly.py (in-memory mutants) ===")

    # Mutant 1: dividing tail by fac a second time: (I1 + I2 + acb(sym(tail), sym(tail))) / fac
    m1 = load_f45_with_edits(
        "mutant_double_fac",
        [
            (
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2) / fac + acb(sym(tail), sym(tail)))\n",
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2 + acb(sym(tail), sym(tail))) / fac)\n",
            )
        ],
    )
    ok1, sl1 = run_tail_assembly_check(m1)
    ctx.prec = 900
    c_win = acb(arb("1.55"), arb("200"))
    m1_sm24 = m1.lam_coeffs("cscl", c_win, 200.0, jmax=24)[24]
    m1_lg24 = base_mod.lam_coeffs("cscl", c_win, 260.0, jmax=24)[24]
    d1_24 = abs(acb(m1_sm24.real.mid() - m1_lg24.real.mid(), m1_sm24.imag.mid() - m1_lg24.imag.mid()))
    print(f"  Mutant M1 (extra /fac on tail ball):")
    print(f"    test_tail_assembly.py verdict : PASS={ok1} (min slack on j=0..3 is {sl1:.2f} > 1)")
    print(f"    actual F45 j=24 (c=1.55+200i) : overlap_with_truth={m1_sm24.overlaps(m1_lg24)}, rad={m1_sm24.real.rad().str(4)}, |true_err|={d1_24.str(4)} -> UNSOUND!")

    # Mutant 2: forgetting '4 *' inside L4 = log(4 * Tc1) -> L4 = log(Tc1)
    m2 = load_f45_with_edits(
        "mutant_L4_no_4",
        [
            (
                "    out = []; fac = arb(1); L4 = (arb(4) * Tc1).log(); LT = arb(Tc2).log(); c1b = arb(C1[kind]); c2b = arb(C2[kind])\n",
                "    out = []; fac = arb(1); L4 = arb(Tc1).log(); LT = arb(Tc2).log(); c1b = arb(C1[kind]); c2b = arb(C2[kind])\n",
            )
        ],
    )
    ok2, sl2 = run_tail_assembly_check(m2)
    ctx.prec = 900
    m2_sm24 = m2.lam_coeffs("cscl", c_win, 200.0, jmax=24)[24]
    d2_24 = abs(acb(m2_sm24.real.mid() - m1_lg24.real.mid(), m2_sm24.imag.mid() - m1_lg24.imag.mid()))
    # Check at tau=0 where oscillation doesn't give extra margin:
    ctx.prec = 500
    c_real = acb(arb("1.51"), arb("0"))
    m2_sm24_r = m2.lam_coeffs("cscl", c_real, 1.0, jmax=24)[24]
    m2_lg24_r = base_mod.lam_coeffs("cscl", c_real, 80.0, jmax=24)[24]
    d2_24_r = abs(m2_sm24_r.real.mid() - m2_lg24_r.real.mid())
    print(f"  Mutant M2 (L4 = log(Tc1) missing factor 4):")
    print(f"    test_tail_assembly.py verdict : PASS={ok2} (min slack on j=0..3 is {sl2:.2f} > 1)")
    print(f"    at j=24 (c=1.51+0i, tmax=1)   : overlap_with_truth={m2_sm24_r.overlaps(m2_lg24_r)}, rad={m2_sm24_r.real.rad().str(4)}, |true_err|={d2_24_r.str(4)}")
    print(f"    at j=24 (c=1.55+200i, tmax=200): overlap_with_truth={m2_sm24.overlaps(m1_lg24)}, rad={m2_sm24.real.rad().str(4)}, |true_err|={d2_24.str(4)}")

    # Mutant 3: constant Tc2 = 8 AND dropped t2 (tail = t1)
    m3 = load_f45_with_edits(
        "mutant_const_tc2_no_t2",
        [
            (
                "    Tc1 = max(8, floor_tc, math.ceil(need / (float(A1[kind]) * math.pi))); Tc2 = max(8, floor_tc, math.ceil(need / (3 * math.pi)))\n",
                "    Tc1 = max(8, floor_tc, math.ceil(need / (float(A1[kind]) * math.pi))); Tc2 = 8\n",
            ),
            (
                "        tail = t1 + t2\n",
                "        tail = t1\n",
            ),
        ],
    )
    ok3, sl3 = run_tail_assembly_check(m3)
    ctx.prec = 500
    c_test = acb(arb("2.0"), arb("0.5"))
    m3_val = m3.lam_coeffs("cscl", c_test, 1.0, jmax=0)[0]
    true_val = base_mod.lam_coeffs("cscl", c_test, 80.0, jmax=0)[0]
    d3 = abs(acb(m3_val.real.mid() - true_val.real.mid(), m3_val.imag.mid() - true_val.imag.mid()))
    print(f"  Mutant M3 (Tc2 stuck at 8 + dropped t2):")
    print(f"    test_tail_assembly.py verdict : PASS={ok3} (min slack={sl3:.2f})")
    print(f"    actual ball vs truth (2+0.5i) : overlap_with_truth={m3_val.overlaps(true_val)}, rad={m3_val.real.rad().str(4)}, |true_err|={d3.str(4)} -> UNSOUND by 10^19!")

    # Mutant 4: completely dropping t2 (tail = t1)
    m4 = load_f45_with_edits(
        "mutant_drop_t2",
        [("        tail = t1 + t2\n", "        tail = t1\n")],
    )
    ok4, sl4 = run_tail_assembly_check(m4)
    print(f"  Mutant M4 (tail = t1, dropping t2 completely):")
    print(f"    test_tail_assembly.py verdict : PASS={ok4} (min slack={sl4:.2f}, identical to unmodified)")


def main() -> None:
    base_mod = load_f45_with_edits("f45b_fine_base", [])
    check_standalone_t2_slack(base_mod)
    check_domain_slacks(base_mod)
    check_missed_faults(base_mod)


if __name__ == "__main__":
    main()
