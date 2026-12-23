"""Control on the tail balls of f45b_fine.lam_coeffs. f45b_fine.py itself is not modified.

History. Version 1 (23 Dec 2026) compared two calls with different cut-offs. The cross-family review
(experiments/F46_F47_certify/V3c_agy/REPORT.md) showed that it missed four real faults: it stopped at j = 3 while the run uses
j <= 24, it could not see the second tail (75 orders of magnitude below the first), and a fault independent of the cut-off cancelled
between the two calls. This version 2 compares each bound with a DIRECT integral of what is cut.

At a real point c the integrands keep a constant sign, so the integral over [Tc, 6 Tc] is, up to a relative e^(-5 a Tc), the exact
tail. For kind in {cscl, zns}, c in {1.51, 2.0} and EVERY j = 0..J (J = 24 as in the run), with the cut-offs Tc1, Tc2 chosen by the code:
  A (end to end)  radius of the returned coefficient  >=  |direct tail 1 + direct tail 2| / j!
  B (per term)    t1 >= |direct tail 1| / j!   and   t2 >= |direct tail 2| / j!
  C (anchor)      the lines `tail = t1 + t2` and `... + acb(sym(tail), sym(tail)))` are each present exactly once (the values t1, t2,
                  Tc1, Tc2 are recorded by one line inserted after the first)
  D (reference)   version 3, after the second review (experiments/F45_alignement_cscl_zns/V3d_agy/REPORT.md: eight further faults passed
                  A, B, C, because nothing compared the returned coefficient with an independent value at a complex point).
                  At c = sigma + 40 i, sigma in {1.51, 2.35}, tmax = 40, for every j: the returned ball must overlap, on its real AND
                  imaginary parts, the reference  -(-1)^j / c^(j+1) + (1/j!) [ int_{1/4}^{6 Tc1} + int_1^{6 Tc2} ]  computed here with
                  the integrands below (what is beyond 6 Tc is below e^(-5 a Tc) times a polynomial factor, far under every radius).
B is also run at sigma = 2.35 (the exponent of Tc2 in t2 matters only above sigma = 2), and A and the t1 part of B at tmax = 200
(Tc1 = 137 and 183): the slack of t1 grows with the cut-off, so a fault that shrinks t1 by a power of Tc1 only shows at a large one.
There the second tail (e^(-3 pi 131)) is below the working precision and is not compared.
The direct integrands are written here from the formulas of the docstring of f45b_fine.py; only the theta combinations G1, G2 are shared.
"slack" below is bound / direct value: an edit that shrinks a bound by less than its slack leaves a valid bound and is NOT a fault.

Usage (python3 -I): test_tail_assembly.py            controls A, B, C on the unmodified file; exit 0 iff all hold
                    test_tail_assembly.py mutants    the same on edited copies; exit 0 iff the table is as expected"""
import sys, os, types
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "f45b_fine.py")
LINE = "        tail = t1 + t2\n"
REC = "        _REC.append((j, Tc1, Tc2, t1, t2))\n"
POINTS = [("cscl", "1.51", 1.0), ("cscl", "2.0", 1.0), ("cscl", "2.35", 1.0), ("zns", "1.51", 1.0), ("zns", "2.0", 1.0), ("zns", "2.35", 1.0),
          ("cscl", "1.51", 200.0), ("zns", "1.51", 200.0)]      # (kind, sigma, tmax); at tmax = 200 only the first tail is compared
DPOINTS = [("cscl", "1.51"), ("cscl", "2.35"), ("zns", "1.51"), ("zns", "2.35")]; DT = 40
OUTLINE = "+ acb(sym(tail), sym(tail)))"
PREC = 800
MUTANTS = [  # (name, [(old, new), ...], expected to be caught)
    ("sum of tails / 10 (valid: below the slack of t1)", [(LINE, "        tail = (t1 + t2) / 10\n")], False),
    ("sum of tails / 10^4", [(LINE, "        tail = (t1 + t2) / 10000\n")], True),
    ("tail ball divided by j! twice", [("(I1 + I2) / fac + acb(sym(tail), sym(tail))", "(I1 + I2 + acb(sym(tail), sym(tail))) / fac")], True),
    ("log(Tc1) instead of log(4 Tc1)", [("L4 = (arb(4) * Tc1).log()", "L4 = arb(Tc1).log()")], True),
    ("t2 set to 0", [("        t2 = c2b * ", "        t2 = 0 * c2b * ")], True),
    ("t2 / 10", [("        t2 = c2b * ", "        t2 = c2b / 10 * ")], True),
    ("t1 / 100", [("        t1 = c1b * ", "        t1 = c1b / 100 * ")], True),
    ("N1 tail ball on the real part only", [("+ acb(sym(tail), sym(tail)))", "+ sym(tail))")], True),
    ("N2 I1 - I2", [("(I1 + I2) / fac", "(I1 - I2) / fac")], True),
    ("N3 first integral cut at Tc2", [("I1 = acb.integral(f1, acb(1) / 4, acb(Tc1),", "I1 = acb.integral(f1, acb(1) / 4, acb(Tc2),")], True),
    ("N4 4^|c| instead of 8 in t1", [("/ (8 * (a1 - b))", "/ (arb(4) ** abs(c) * (a1 - b))")], True),
    ("N5 t1 / Tc1^1.06", [("        t1 = c1b * ", "        t1 = c1b / arb(Tc1) ** arb('1.06') * ")], True),
    ("N6a Tc2 without its exponent in t2", [("arb(Tc2) ** e2 * LT", "arb(Tc2) * LT")], True),
    ("N6b N6a and no floor on Tc2", [("arb(Tc2) ** e2 * LT", "arb(Tc2) * LT"), ("Tc2 = max(8, floor_tc, math.ceil(need / (3 * math.pi)))", "Tc2 = max(8, math.ceil(need / (3 * math.pi)))")], True),
    ("N7 ball built from t1 only (harmless while Tc2 has its floor: t2 is 75 orders below t1)", [("acb(sym(tail), sym(tail))", "acb(sym(t1), sym(t1))")], False),
]


def load(edit=None):
    src = open(SRC).read()
    if src.count(LINE) != 1 or src.count(OUTLINE) != 1: raise SystemExit("control C (anchor): FAIL, an assembly line is not present exactly once")
    for old, new in (edit or []):
        assert src.count(old) == 1, "mutant anchor not found exactly once: " + old.strip()
        src = src.replace(old, new)
    lines = src.split("\n"); ks = [i for i, l in enumerate(lines) if l.startswith("        tail = ")]
    if len(ks) != 1: raise SystemExit("control C (anchor): FAIL, no single assignment of `tail`")
    k = ks[0]
    lines.insert(k + 1, REC.rstrip("\n")); src = "\n".join(lines)
    m = types.ModuleType("f45b_fine_under_test"); m.__file__ = SRC; m._REC = []
    exec(compile(src, SRC, "exec"), m.__dict__)
    return m


def survey(edit=None, verbose=False):
    """Returns (A holds, B holds, D holds, smallest slack of A, of t1, of t2)."""
    m = load(edit); from flint import arb, acb, ctx
    okA = okB = okD = True; sA = s1 = s2 = None; ref = load() if edit is not None else m      # G1, G2 always from the unmodified file
    for kind, sr, tmax in POINTS:
        ctx.prec = PREC; c = acb(arb(sr)); m._REC.clear(); both = tmax < 10
        out = m.lam_coeffs(kind, c, tmax); rec = list(m._REC); assert len(rec) == m.J + 1
        LN4 = arb(4).log(); tol = arb(2) ** (-(PREC - 40)); fac = arb(1)
        for j, Tc1, Tc2, t1, t2 in rec:
            if j > 1: fac *= j
            f1 = lambda v, an: (-(LN4 + v.log(analytic=an))) ** j * ((v.log(analytic=an) / 2) - c * (LN4 + v.log(analytic=an))).exp() * ref.G1(kind, v)
            f2 = lambda t, an: t.log(analytic=an) ** j * ((c - 1) * t.log(analytic=an)).exp() * ref.G2(kind, t)
            d1 = abs(acb.integral(f1, acb(Tc1), acb(6 * Tc1), abs_tol=tol * arb(-400).exp(), rel_tol=tol)) / fac
            d2 = abs(acb.integral(f2, acb(Tc2), acb(6 * Tc2), abs_tol=tol * arb(-400).exp(), rel_tol=tol)) / fac if both else arb(0)
            assert d1 > 0 and (d2 > 0 or not both), "direct tails not resolved: raise PREC"
            rad = out[j].real.rad(); a = rad >= d1.lower() + d2.lower(); b = (t1 >= d1.lower()) and (t2 >= d2.lower())
            okA = okA and bool(a); okB = okB and bool(b)
            ra, r1, r2 = float((rad / (d1 + d2)).mid()), float((arb(t1) / d1).mid()), (float((arb(t2) / d2).mid()) if both else float("inf"))
            sA = ra if sA is None else min(sA, ra); s1 = r1 if s1 is None else min(s1, r1); s2 = r2 if s2 is None else min(s2, r2)
            if verbose and j in (0, 12, 24):
                print(f"  {kind:4s} c={sr} tmax={tmax:g} j={j:2d} Tc1={Tc1} Tc2={Tc2}: A={bool(a)} B={bool(b)}  slack A={ra:.3g}  t1={r1:.3g}  t2={r2:.4g}")
    for kind, sr in DPOINTS:                                                              # control D
        ctx.prec = PREC; c = acb(arb(sr), arb(DT)); m._REC.clear()
        out = m.lam_coeffs(kind, c, float(DT)); rec = list(m._REC); assert len(rec) == m.J + 1
        LN4 = arb(4).log(); tol = arb(2) ** (-(PREC - 40)); fac = arb(1); bad = []
        for j, Tc1, Tc2, t1, t2 in rec:
            if j > 1: fac *= j
            f1 = lambda v, an: (-(LN4 + v.log(analytic=an))) ** j * ((v.log(analytic=an) / 2) - c * (LN4 + v.log(analytic=an))).exp() * ref.G1(kind, v)
            f2 = lambda t, an: t.log(analytic=an) ** j * ((c - 1) * t.log(analytic=an)).exp() * ref.G2(kind, t)
            R = -((-1) ** j) / c ** (j + 1) + (acb.integral(f1, acb(1) / 4, acb(6 * Tc1), abs_tol=tol, rel_tol=tol) + acb.integral(f2, acb(1), acb(6 * Tc2), abs_tol=tol, rel_tol=tol)) / fac
            assert R.real.rad() < out[j].real.rad() / 1000 or not (out[j].real.rad() > 0), "reference not sharp enough: raise PREC"
            if not out[j].overlaps(R): bad.append(j)
        okD = okD and not bad
        if verbose: print(f"  D {kind:4s} c={sr}+{DT}i Tc1={rec[0][1]} Tc2={rec[0][2]}: " + ("all 25 coefficients overlap the reference" if not bad else f"NO overlap at j={bad}"))
    return okA, okB, okD, sA, s1, s2


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "mutants":
        okA, okB, okD, sA, s1, s2 = survey(); good = okA and okB and okD
        print(f"unmodified: A={okA} B={okB} D={okD}  smallest slack: end to end {sA:.3g}, t1 {s1:.3g}, t2 {s2:.4g}")
        only = sys.argv[2] if len(sys.argv) > 2 else ""
        for name, edits, expect in MUTANTS:
            if only not in name: continue
            a, b, d, *_ = survey(edits); caught = not (a and b and d)
            print(f"mutant [{name}]: caught={caught} (A={a}, B={b}, D={d}), expected caught={expect}", flush=True)
            good = good and (caught == expect)
        print("MUTANT TABLE AS EXPECTED" if good else "MUTANT TABLE NOT AS EXPECTED"); sys.exit(0 if good else 1)
    okA, okB, okD, sA, s1, s2 = survey(verbose=True)
    print(f"smallest slack over all points and j = 0..24: end to end {sA:.3g}, t1 {s1:.3g}, t2 {s2:.4g}")
    print("control tail_end_to_end (A): " + ("pass" if okA else "FAIL")); print("control tail_per_term (B): " + ("pass" if okB else "FAIL"))
    print("control tail_anchor (C): pass"); print("control reference_complex_point (D): " + ("pass" if okD else "FAIL")); sys.exit(0 if (okA and okB and okD) else 2)


if __name__ == "__main__":
    main()
