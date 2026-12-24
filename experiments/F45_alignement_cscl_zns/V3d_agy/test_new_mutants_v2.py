"""Task 4: Construct new faults of f45b_fine.lam_coeffs (tail part, cut-offs, assembly),
run unmodified test_tail_assembly.py v2 (controls A, B, and C) on each in memory (never
touching tracked files), and for EVERY survivor determine by Arb computation whether it
causes a real unsoundness in the F45 window (sigma in [1.51, 2.35], t up to 500, j <= 24)
or is a harmless edit.

Run with: taskset -c 4 nice -n 19 PYTHON_ARB -I test_new_mutants_v2.py
"""
import builtins
import io
import os
import types
from flint import arb, acb, ctx

REPO = "CHECKOUT"
B_DIR = os.path.join(REPO, "experiments", "F45_alignement_cscl_zns", "B")
SRC_F45 = os.path.join(B_DIR, "f45b_fine.py")
SRC_TEST_V2 = os.path.join(B_DIR, "test_tail_assembly.py")


class InMemorySrcPatch:
    """Redirect open(SRC_F45) in memory to mutated_src without modifying any file on disk."""

    def __init__(self, mutated_src: str):
        self.mutated_src = mutated_src
        self._orig_open = builtins.open

    def __enter__(self):
        orig_open = self._orig_open
        mut_text = self.mutated_src
        target = os.path.abspath(SRC_F45)

        def patched_open(file, mode="r", *args, **kwargs):
            if isinstance(file, (str, os.PathLike)) and os.path.abspath(file) == target:
                if "b" in mode:
                    return io.BytesIO(mut_text.encode("utf-8"))
                return io.StringIO(mut_text)
            return orig_open(file, mode, *args, **kwargs)

        builtins.open = patched_open
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        builtins.open = self._orig_open


def load_v2():
    code = open(SRC_TEST_V2).read()
    mod = types.ModuleType("test_tail_assembly_v2")
    mod.__file__ = SRC_TEST_V2
    exec(compile(code, SRC_TEST_V2, "exec"), mod.__dict__)
    return mod


def compile_f45(src_text: str, mod_name: str):
    m = types.ModuleType(mod_name)
    m.__file__ = SRC_F45
    exec(compile(src_text, SRC_F45, "exec"), m.__dict__)
    return m


def apply_edits(base_src: str, edits: list[tuple[str, str]]) -> str:
    s = base_src
    for old, new in edits:
        cnt = s.count(old)
        assert cnt == 1, f"Expected anchor once, got {cnt}: {old!r}"
        s = s.replace(old, new)
    return s


# Seven new mutants across assembly, cut-offs, and tail formulas
NEW_MUTANTS = [
    (
        "N1",
        "assembly",
        "Real-only tail ball `+ sym(tail)` instead of `+ acb(sym(tail), sym(tail))` (zero imaginary tail radius)",
        [
            (
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2) / fac + acb(sym(tail), sym(tail)))\n",
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2) / fac + sym(tail))\n",
            )
        ],
    ),
    (
        "N2",
        "assembly",
        "Sign error `(I1 - I2) / fac` instead of `(I1 + I2) / fac` in coefficient assembly",
        [
            (
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2) / fac + acb(sym(tail), sym(tail)))\n",
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 - I2) / fac + acb(sym(tail), sym(tail)))\n",
            )
        ],
    ),
    (
        "N3",
        "cut-offs",
        "Cutoff mismatch: `I1` integrated on `[1/4, Tc2]` instead of `[1/4, Tc1]` (omitting `[Tc2, Tc1]`)",
        [
            (
                "        I1 = acb.integral(f1, acb(1) / 4, acb(Tc1), abs_tol=tol, rel_tol=tol)\n",
                "        I1 = acb.integral(f1, acb(1) / 4, acb(Tc2), abs_tol=tol, rel_tol=tol)\n",
            )
        ],
    ),
    (
        "N4",
        "tail part",
        "Complex modulus `arb(4) ** abs(c)` instead of `8` (`4^(3/2)`) in `t1` (`|4^-c| != 4^-|c|` when `Im c != 0`)",
        [
            (
                "        t1 = c1b * L4 ** j / fac * (-a1 * Tc1).exp() / (8 * (a1 - b))\n",
                "        t1 = c1b * L4 ** j / fac * (-a1 * Tc1).exp() / (arb(4) ** abs(c) * (a1 - b))\n",
            )
        ],
    ),
    (
        "N5",
        "tail part",
        "Over-sharpened `t1` dividing by `Tc1 ** 1.06` (passes at Tc1=38 where 38^1.06=47.26 < 47.68, fails at large Tc1, sigma=1.51)",
        [
            (
                "        t1 = c1b * L4 ** j / fac * (-a1 * Tc1).exp() / (8 * (a1 - b))\n",
                "        t1 = c1b * L4 ** j / fac * (-a1 * Tc1).exp() / (8 * arb(Tc1) ** arb('1.06') * (a1 - b))\n",
            )
        ],
    ),
    (
        "N6a",
        "tail part",
        "Omitting `** e2` on `arb(Tc2)` in `t2` (tested only at sigma <= 2.0 where e2 <= 1; F45 uses sigma up to 2.35 where e2 = 1.35)",
        [
            (
                "        t2 = c2b * arb(Tc2) ** e2 * LT ** j / fac * (-a2 * Tc2).exp() / (a2 - b2)\n",
                "        t2 = c2b * arb(Tc2) * LT ** j / fac * (-a2 * Tc2).exp() / (a2 - b2)\n",
            )
        ],
    ),
    (
        "N6b",
        "tail part + cut-offs",
        "Omitting `** e2` on `arb(Tc2)` in `t2` + setting `Tc2 = max(8, ceil(need / (3*pi)))` (removing redundant `floor_tc` on `Tc2`)",
        [
            (
                "    Tc1 = max(8, floor_tc, math.ceil(need / (float(A1[kind]) * math.pi))); Tc2 = max(8, floor_tc, math.ceil(need / (3 * math.pi)))\n",
                "    Tc1 = max(8, floor_tc, math.ceil(need / (float(A1[kind]) * math.pi))); Tc2 = max(8, math.ceil(need / (3 * math.pi)))\n",
            ),
            (
                "        t2 = c2b * arb(Tc2) ** e2 * LT ** j / fac * (-a2 * Tc2).exp() / (a2 - b2)\n",
                "        t2 = c2b * arb(Tc2) * LT ** j / fac * (-a2 * Tc2).exp() / (a2 - b2)\n",
            ),
        ],
    ),
    (
        "N7",
        "assembly",
        "Bypassing Control C anchor on the next line: `acb(sym(t1), sym(t1))` instead of `acb(sym(tail), sym(tail))`",
        [
            (
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2) / fac + acb(sym(tail), sym(tail)))\n",
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2) / fac + acb(sym(t1), sym(t1)))\n",
            )
        ],
    ),
]


def ball_gap_ratio(mut_ball: acb, ref_ball: acb):
    """Check whether mut_ball overlaps ref_ball, and return max(|d_re|/rad_re, |d_im|/rad_im)
    where > 1 proves mut_ball fails to enclose ref_ball."""
    ov = mut_ball.overlaps(ref_ball)
    dre = abs(mut_ball.real.mid() - ref_ball.real.mid())
    dim = abs(mut_ball.imag.mid() - ref_ball.imag.mid())
    rre = mut_ball.real.rad() + ref_ball.real.rad()
    rim = mut_ball.imag.rad() + ref_ball.imag.rad()
    rat_re = float((dre / rre).mid()) if rre > 0 else (float("inf") if dre > 0 else 0.0)
    rat_im = float((dim / rim).mid()) if rim > 0 else (float("inf") if dim > 0 else 0.0)
    return ov, max(rat_re, rat_im), rat_re, rat_im, dre, dim, mut_ball.real.rad(), mut_ball.imag.rad()


def evaluate_f45_impact(mid_id: str, mut_mod, base_mod):
    """Test each surviving mutant in the F45 window (sigma in [1.51, 2.35], t <= 500, j <= 24)
    against a high-cutoff, high-precision truth calculation from unmodified f45b_fine.py."""
    print(f"  [F45 window soundness audit for survivor {mid_id}]")

    if mid_id == "N1":
        # Check BOTH at f45b_fine.py's exact polyline working precision prec_for(200.04) AND higher prec / valid smaller tmax
        for desc, kind, sg, ti, tm_mut, prec_mut in [
            ("polyline runtime settings (cscl, c=1.55+200i, tmax=200.04, prec=prec_for(200.04)=673)", "cscl", "1.55", "200", 200.04, base_mod.prec_for(200.04)),
            ("polyline runtime settings (zns, c=1.55+200i, tmax=200.04, prec=prec_for(200.04)=673)", "zns", "1.55", "200", 200.04, base_mod.prec_for(200.04)),
            ("higher working prec (cscl, c=1.55+200i, tmax=200.04, prec=900)", "cscl", "1.55", "200", 200.04, 900),
            ("valid smaller tmax per docstring (cscl, c=1.55+200i, tmax=170.0, prec=673)", "cscl", "1.55", "200", 170.0, base_mod.prec_for(200.04)),
        ]:
            ctx.prec = 1050
            c_ref = acb(arb(sg), arb(ti))
            ref_out = base_mod.lam_coeffs(kind, c_ref, 280.0)
            ctx.prec = prec_mut
            c_mut = acb(arb(sg), arb(ti))
            mut_out = mut_mod.lam_coeffs(kind, c_mut, tm_mut)
            worst_j = max(range(25), key=lambda j: ball_gap_ratio(mut_out[j], ref_out[j])[1])
            ov, mx, rre, rim, dre, dim, rad_re, rad_im = ball_gap_ratio(mut_out[worst_j], ref_out[worst_j])
            any_disjoint = any(not mut_out[j].overlaps(ref_out[j]) for j in range(25))
            print(f"    {desc}:")
            print(f"      any_disjoint(j=0..24)={any_disjoint}, worst j={worst_j}: overlaps={ov}, |im_err|/im_rad={rim:.3e}, |im_err|={dim.str(4)}, im_rad={rad_im.str(4)}, re_rad={rad_re.str(4)}")

    elif mid_id in ("N2", "N3"):
        for kind, sg, ti, tm in [("cscl", "1.55", "200", 200.04), ("zns", "1.55", "200", 200.04)]:
            ctx.prec = 1050
            ref_out = base_mod.lam_coeffs(kind, acb(arb(sg), arb(ti)), 280.0)
            ctx.prec = base_mod.prec_for(tm)
            mut_out = mut_mod.lam_coeffs(kind, acb(arb(sg), arb(ti)), tm)
            ov0, mx0, rre0, rim0, dre0, dim0, rad_re0, _ = ball_gap_ratio(mut_out[0], ref_out[0])
            ov24, mx24, *_ = ball_gap_ratio(mut_out[24], ref_out[24])
            any_disjoint = any(not mut_out[j].overlaps(ref_out[j]) for j in range(25))
            print(f"    polyline runtime ({kind}, c={sg}+{ti}i, tmax={tm}, prec={base_mod.prec_for(tm)}): any_disjoint={any_disjoint}")
            print(f"      j=0 : overlaps={ov0}, err/rad={mx0:.3e}, |re_err|={dre0.str(4)}, rad={rad_re0.str(4)}")
            print(f"      j=24: overlaps={ov24}, err/rad={mx24:.3e}")

    elif mid_id == "N4":
        for desc, kind, sg, ti, tm_mut, prec_mut in [
            ("polyline runtime (cscl, c=1.55+200i, tmax=200.04, prec=673)", "cscl", "1.55", "200", 200.04, base_mod.prec_for(200.04)),
            ("polyline runtime (zns, c=1.55+200i, tmax=200.04, prec=673)", "zns", "1.55", "200", 200.04, base_mod.prec_for(200.04)),
            ("higher working prec (cscl, c=1.55+200i, tmax=200.04, prec=900)", "cscl", "1.55", "200", 200.04, 900),
            ("valid smaller tmax per docstring (cscl, c=1.55+200i, tmax=170.0, prec=673)", "cscl", "1.55", "200", 170.0, base_mod.prec_for(200.04)),
        ]:
            ctx.prec = 1050
            ref_out = base_mod.lam_coeffs(kind, acb(arb(sg), arb(ti)), 280.0)
            ctx.prec = prec_mut
            mut_out = mut_mod.lam_coeffs(kind, acb(arb(sg), arb(ti)), tm_mut)
            worst_j = max(range(25), key=lambda j: ball_gap_ratio(mut_out[j], ref_out[j])[1])
            ov, mx, rre, rim, dre, dim, rad_re, rad_im = ball_gap_ratio(mut_out[worst_j], ref_out[worst_j])
            any_disjoint = any(not mut_out[j].overlaps(ref_out[j]) for j in range(25))
            print(f"    {desc}: any_disjoint={any_disjoint}, worst j={worst_j}: overlaps={ov}, err/rad={mx:.3e}, rad={rad_re.str(4)}, |re_err|={dre.str(4)}, |im_err|={dim.str(4)}")

    elif mid_id == "N5":
        # Check at sigma=1.51 across t=0, t=200, t=500 (Tc1=287)
        for desc, sg, ti, tm_mut, tm_ref, prec_mut in [
            ("F45 sigma=1.51, t=0, tmax=500 (Tc1=287, prec=1500)", "1.51", "0", 500.0, 580.0, 1500),
            ("F45 window corner c=1.51+500i, tmax=500.04 (polyline prec=1352)", "1.51", "500", 500.04, 580.0, base_mod.prec_for(500.04)),
            ("F45 window corner c=1.51+500i, tmax=500.04 (prec=1600)", "1.51", "500", 500.04, 580.0, 1600),
            ("F45 window corner c=1.51+200i, tmax=170.0 (prec=673)", "1.51", "200", 170.0, 260.0, base_mod.prec_for(200.04)),
        ]:
            ctx.prec = max(1700, prec_mut + 200)
            ref_out = base_mod.lam_coeffs("cscl", acb(arb(sg), arb(ti)), tm_ref)
            ctx.prec = prec_mut
            mut_out = mut_mod.lam_coeffs("cscl", acb(arb(sg), arb(ti)), tm_mut)
            worst_j = max(range(25), key=lambda j: ball_gap_ratio(mut_out[j], ref_out[j])[1])
            ov, mx, rre, rim, dre, dim, rad_re, _ = ball_gap_ratio(mut_out[worst_j], ref_out[worst_j])
            any_disjoint = any(not mut_out[j].overlaps(ref_out[j]) for j in range(25))
            print(f"    {desc}: any_disjoint={any_disjoint}, worst j={worst_j}: overlaps={ov}, err/rad={mx:.4f}, rad={rad_re.str(4)}, |re_err|={dre.str(4)}")

    elif mid_id in ("N6a", "N6b"):
        # Check per-term t2 soundness at sigma=2.35, t=200..500, AND end-to-end out[j] on F45 CsCl right edge sigma=2.31, t=302.5, tmax=303.04
        ctx.prec = 1400
        PI = arb.pi()
        c_check = acb(arb("2.35"), arb("0"))
        Tc2_f45 = 130  # at t=200 when floor_tc=130
        tol_hi = arb(2) ** (-1300)
        true_d2 = abs(
            acb.integral(
                lambda t, an: ((c_check - 1) * t.log(analytic=an)).exp() * base_mod.G2("cscl", t),
                acb(Tc2_f45),
                acb(4 * Tc2_f45),
                abs_tol=tol_hi,
                rel_tol=tol_hi,
            )
        )
        e2_hi = arb((c_check.real - 1).upper())
        b2_hi = e2_hi / Tc2_f45
        mut_t2_130 = arb("8.4") * arb(Tc2_f45) * (-3 * PI * Tc2_f45).exp() / (3 * PI - b2_hi)
        print(f"    per-term t2 at sigma=2.35 (t=0, Tc2=130, j=0): mut_t2/true_tail2 = {float((mut_t2_130 / true_d2).mid()):.4f} (< 1 => per-term t2 UNSOUND by {float((true_d2 / mut_t2_130).mid()):.2f}x!)")

        for desc, sg, ti, tm_mut, prec_mut in [
            ("F45 segment cscl:right:102 (c=2.31+302.5i, tmax=303.04, polyline prec=906)", "2.31", "302.5", 303.04, base_mod.prec_for(303.04)),
            ("F45 segment cscl:right:102 (c=2.31+302.5i, tmax=303.04, prec=1150)", "2.31", "302.5", 303.04, 1150),
            ("F45 window sigma=2.35, t=0, tmax=303.04 (prec=1150)", "2.35", "0", 303.04, 1150),
        ]:
            ctx.prec = 1350
            ref_out = base_mod.lam_coeffs("cscl", acb(arb(sg), arb(ti)), 380.0)
            ctx.prec = prec_mut
            mut_out = mut_mod.lam_coeffs("cscl", acb(arb(sg), arb(ti)), tm_mut)
            worst_j = max(range(25), key=lambda j: ball_gap_ratio(mut_out[j], ref_out[j])[1])
            ov, mx, rre, rim, dre, dim, rad_re, _ = ball_gap_ratio(mut_out[worst_j], ref_out[worst_j])
            any_disjoint = any(not mut_out[j].overlaps(ref_out[j]) for j in range(25))
            print(f"    {desc}: any_disjoint={any_disjoint}, worst j={worst_j}: overlaps={ov}, err/rad={mx:.4f}, rad={rad_re.str(4)}, |re_err|={dre.str(4)}")

    elif mid_id == "N7":
        # Check across F45 window corners whether dropping t2 (while floor_tc keeps Tc2 >= tmax/2 + 30) ever violates enclosure
        for kind, sg, ti, tm in [("cscl", "2.35", "200", 200.04), ("cscl", "2.31", "500", 500.04), ("zns", "2.20", "360", 360.04)]:
            ctx.prec = base_mod.prec_for(tm) + 250
            ref_out = base_mod.lam_coeffs(kind, acb(arb(sg), arb(ti)), tm + 80.0)
            ctx.prec = base_mod.prec_for(tm) + 150
            mut_out = mut_mod.lam_coeffs(kind, acb(arb(sg), arb(ti)), tm)
            worst_j = max(range(25), key=lambda j: ball_gap_ratio(mut_out[j], ref_out[j])[1])
            ov, mx, *_ = ball_gap_ratio(mut_out[worst_j], ref_out[worst_j])
            any_disjoint = any(not mut_out[j].overlaps(ref_out[j]) for j in range(25))
            print(f"    F45 check ({kind}, c={sg}+{ti}i, tmax={tm}): any_disjoint={any_disjoint}, worst j={worst_j} err/rad={mx:.4e} (<= 1 => valid enclosure due to floor_tc)")


def main() -> None:
    base_src = open(SRC_F45).read()
    base_mod = compile_f45(base_src, "f45b_fine_orig")

    print("=== Task 4: Evaluation of New Mutants N1..N7 against test_tail_assembly.py v2 ===")
    for mid_id, category, desc, edits in NEW_MUTANTS:
        mut_src = apply_edits(base_src, edits)
        v2 = load_v2()
        c_ok = True
        c_err = None
        okA = okB = sA = s1 = s2 = None
        with InMemorySrcPatch(mut_src):
            try:
                okA, okB, sA, s1, s2 = v2.survey(verbose=False)
            except SystemExit as exc:
                c_ok = False
                c_err = str(exc)

        caught = (not c_ok) or (not (okA and okB))
        print(f"\n--- {mid_id} [{category}]: {desc} ---")
        if not c_ok:
            print(f"  v2 verdict: CAUGHT=True by Control C ({c_err})")
        else:
            print(f"  v2 verdict: CAUGHT={caught} (SURVIVED={not caught}) | A={okA}, B={okB}, C=pass | min slacks: A={sA:.4g}, t1={s1:.4g}, t2={s2:.4g}")
        if not caught:
            mut_mod = compile_f45(mut_src, f"f45b_fine_{mid_id}")
            evaluate_f45_impact(mid_id, mut_mod, base_mod)


if __name__ == "__main__":
    main()
