"""Task 2: Apply the exact four mutants M1..M4 from V3c_agy/audit_tail_assembly.py to
version 2 of experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py (in memory / temp
copy in OUT, never touching any tracked file) and report for each:
  - caught or not in normal control execution, and by which control (A, B, or C);
  - for mutants blocked at C (which halts before A and B run), also what A and B evaluate
    to when the edit is applied post-anchor (as test_tail_assembly.load(edit) does).

Run with: taskset -c 4 nice -n 19 PYTHON_ARB -I replay_m1_m4_on_v2.py
"""
import builtins
import io
import os
import sys
import types

REPO = "CHECKOUT"
B_DIR = os.path.join(REPO, "experiments", "F45_alignement_cscl_zns", "B")
SRC_F45 = os.path.join(B_DIR, "f45b_fine.py")
SRC_TEST_V2 = os.path.join(B_DIR, "test_tail_assembly.py")

# Exact verbatim replacements from experiments/F46_F47_certify/V3c_agy/audit_tail_assembly.py (lines 111-180)
ORIGINAL_MUTANTS = [
    (
        "M1 (mutant_double_fac: extra /fac on tail ball)",
        [
            (
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2) / fac + acb(sym(tail), sym(tail)))\n",
                "        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2 + acb(sym(tail), sym(tail))) / fac)\n",
            )
        ],
    ),
    (
        "M2 (mutant_L4_no_4: L4 = arb(Tc1).log() missing factor 4)",
        [
            (
                "    out = []; fac = arb(1); L4 = (arb(4) * Tc1).log(); LT = arb(Tc2).log(); c1b = arb(C1[kind]); c2b = arb(C2[kind])\n",
                "    out = []; fac = arb(1); L4 = arb(Tc1).log(); LT = arb(Tc2).log(); c1b = arb(C1[kind]); c2b = arb(C2[kind])\n",
            )
        ],
    ),
    (
        "M3 (mutant_const_tc2_no_t2: Tc2 = 8 and tail = t1)",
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
    ),
    (
        "M4 (mutant_drop_t2: tail = t1, dropping t2)",
        [
            (
                "        tail = t1 + t2\n",
                "        tail = t1\n",
            )
        ],
    ),
]


def load_test_v2_module():
    """Load test_tail_assembly.py v2 completely unmodified."""
    code = open(SRC_TEST_V2).read()
    mod = types.ModuleType("test_tail_assembly_v2")
    mod.__file__ = SRC_TEST_V2
    exec(compile(code, SRC_TEST_V2, "exec"), mod.__dict__)
    return mod


class InMemorySrcPatch:
    """Redirect open(SRC_F45) in memory to mutated_src without touching any file on disk."""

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


def apply_replacements(base_src: str, replacements: list[tuple[str, str]]) -> str:
    src = base_src
    for old, new in replacements:
        cnt = src.count(old)
        assert cnt == 1, f"Expected anchor exactly once, got {cnt}: {old!r}"
        src = src.replace(old, new)
    return src


def evaluate_ab_bypassing_c(v2_mod, mutated_src: str, base_src: str):
    """Run v2's exact survey() logic when the mutant is injected AFTER C's anchor check,
    recording the first (kind, c, j) where A or B fails."""
    from flint import arb, acb, ctx

    def compile_instrumented(src_text: str, name: str):
        lines = src_text.split("\n")
        k = next(i for i, l in enumerate(lines) if l.startswith("        tail = "))
        lines.insert(k + 1, v2_mod.REC.rstrip("\n"))
        m = types.ModuleType(name)
        m.__file__ = SRC_F45
        m._REC = []
        exec(compile("\n".join(lines), SRC_F45, "exec"), m.__dict__)
        return m

    m = compile_instrumented(mutated_src, "f45_mut_bypass_c")
    ref = compile_instrumented(base_src, "f45_ref")
    okA = True
    okB = True
    okB1 = True
    okB2 = True
    first_fail_A = None
    first_fail_B = None
    sA = s1 = s2 = None

    for kind, sr in v2_mod.POINTS:
        ctx.prec = v2_mod.PREC
        c = acb(arb(sr))
        m._REC.clear()
        out = m.lam_coeffs(kind, c, v2_mod.TMAX)
        rec = list(m._REC)
        assert len(rec) == m.J + 1
        LN4 = arb(4).log()
        tol = arb(2) ** (-(v2_mod.PREC - 40))
        fac = arb(1)
        for j, Tc1, Tc2, t1, t2 in rec:
            if j > 1:
                fac *= j
            f1 = lambda v, an: (-(LN4 + v.log(analytic=an))) ** j * ((v.log(analytic=an) / 2) - c * (LN4 + v.log(analytic=an))).exp() * ref.G1(kind, v)
            f2 = lambda t, an: t.log(analytic=an) ** j * ((c - 1) * t.log(analytic=an)).exp() * ref.G2(kind, t)
            d1 = abs(acb.integral(f1, acb(Tc1), acb(6 * Tc1), abs_tol=tol * arb(-400).exp(), rel_tol=tol)) / fac
            d2 = abs(acb.integral(f2, acb(Tc2), acb(6 * Tc2), abs_tol=tol * arb(-400).exp(), rel_tol=tol)) / fac
            assert d1 > 0 and d2 > 0
            rad = out[j].real.rad()
            a = bool(rad >= d1.lower() + d2.lower())
            b1 = bool(t1 >= d1.lower())
            b2 = bool(t2 >= d2.lower())
            b = b1 and b2
            if not a and first_fail_A is None:
                first_fail_A = (kind, sr, j, float((rad / (d1 + d2)).mid()))
            if not b and first_fail_B is None:
                first_fail_B = (kind, sr, j, b1, b2, float((arb(t1) / d1).mid()), float((arb(t2) / d2).mid()))
            okA = okA and a
            okB = okB and b
            okB1 = okB1 and b1
            okB2 = okB2 and b2
            ra = float((rad / (d1 + d2)).mid())
            r1 = float((arb(t1) / d1).mid())
            r2 = float((arb(t2) / d2).mid())
            sA = ra if sA is None else min(sA, ra)
            s1 = r1 if s1 is None else min(s1, r1)
            s2 = r2 if s2 is None else min(s2, r2)
    return {
        "A": okA,
        "B": okB,
        "B_t1": okB1,
        "B_t2": okB2,
        "sA": sA,
        "s1": s1,
        "s2": s2,
        "first_fail_A": first_fail_A,
        "first_fail_B": first_fail_B,
    }


def main() -> None:
    base_src = open(SRC_F45).read()

    print("=== Task 2: Replay of V3c_agy mutants M1..M4 against test_tail_assembly.py v2 ===")
    for label, replacements in ORIGINAL_MUTANTS:
        mut_src = apply_replacements(base_src, replacements)
        v2 = load_test_v2_module()
        c_passed = True
        c_msg = "pass"
        okA = okB = sA = s1 = s2 = None
        with InMemorySrcPatch(mut_src):
            try:
                okA, okB, sA, s1, s2 = v2.survey(verbose=False)
            except SystemExit as exc:
                c_passed = False
                c_msg = str(exc)

        print(f"\n--- {label} ---")
        if not c_passed:
            print(f"  Full v2 (in-memory SRC) : CAUGHT by Control C before A/B run -> {c_msg!r}")
            ab = evaluate_ab_bypassing_c(v2, mut_src, base_src)
            print(
                f"  If C were bypassed      : A={'pass' if ab['A'] else 'FAIL'}, "
                f"B={'pass' if ab['B'] else 'FAIL'} (B_t1={ab['B_t1']}, B_t2={ab['B_t2']}), "
                f"min slacks A={ab['sA']:.4g}, t1={ab['s1']:.4g}, t2={ab['s2']:.4g}"
            )
            if ab["first_fail_A"]:
                print(f"    first A failure       : kind={ab['first_fail_A'][0]} c={ab['first_fail_A'][1]} j={ab['first_fail_A'][2]} (ratio={ab['first_fail_A'][3]:.4g})")
            if ab["first_fail_B"]:
                print(f"    first B failure       : {ab['first_fail_B']}")
            controls_catching = ["C"] + ([] if ab["A"] else ["A (if C bypassed)"]) + ([] if ab["B"] else ["B (if C bypassed)"])
            print(f"  Summary                 : CAUGHT=True | Controls: {', '.join(controls_catching)}")
        else:
            caught = not (okA and okB)
            ab = evaluate_ab_bypassing_c(v2, mut_src, base_src)
            controls = []
            if not okA:
                controls.append("A")
            if not okB:
                controls.append("B")
            print(
                f"  Full v2 (in-memory SRC) : CAUGHT={caught} | "
                f"A={'pass' if okA else 'FAIL'}, B={'pass' if okB else 'FAIL'} "
                f"(B_t1={ab['B_t1']}, B_t2={ab['B_t2']}), C=pass"
            )
            print(f"  Min slacks              : A={sA:.4g}, t1={s1:.4g}, t2={s2:.4g}")
            if ab["first_fail_A"]:
                print(f"    first A failure       : kind={ab['first_fail_A'][0]} c={ab['first_fail_A'][1]} j={ab['first_fail_A'][2]} (ratio={ab['first_fail_A'][3]:.4g})")
            if ab["first_fail_B"]:
                print(f"    first B failure       : kind={ab['first_fail_B'][0]} c={ab['first_fail_B'][1]} j={ab['first_fail_B'][2]} (b1={ab['first_fail_B'][3]}, b2={ab['first_fail_B'][4]}, r1={ab['first_fail_B'][5]:.4g}, r2={ab['first_fail_B'][6]:.4g})")
            print(f"  Summary                 : CAUGHT={caught} | Controls: {', '.join(controls) if controls else 'NONE'}")


if __name__ == "__main__":
    main()
