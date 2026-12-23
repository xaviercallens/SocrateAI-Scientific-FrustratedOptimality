"""Control on the ASSEMBLY of the tail balls in f45b_fine.lam_coeffs (added 23 Dec 2026 after the V3 cross-check found that the edit
`tail = (t1 + t2) / 10` passes `selftest`). f45b_fine.py itself is not modified.

Principle. lam_coeffs cuts both integrals at cut-offs that grow with its argument tmax, and adds a ball for what is cut. Two calls at the
same point c with different tmax must therefore enclose the same number: the two balls must overlap. With the smaller cut-off the ball is
essentially the tail ball, and the distance between the two midpoints is essentially the true tail, so
    slack = radius(small cut-off) / |mid(small) - mid(large)|
measures by how much the proved tail bound exceeds the truth. An edit that divides the tail by K is caught exactly when K > slack.
The check is dominated by the first tail (e^(-a1 Tc)); the second (e^(-3 pi Tc)) is far below it and is not resolved here.

Usage (python3 -I): test_tail_assembly.py            control on the unmodified file, exit 0 iff every pair of balls overlaps
                    test_tail_assembly.py mutants    same control on copies with the tail divided by 10, 100, 1000, 10^4, 10^6;
                                                     exit 0 iff every K above the measured slack is caught and no K below it is."""
import sys, os, types
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "f45b_fine.py")
LINE = "        tail = t1 + t2\n"
POINTS = [("cscl", "1.51", "3"), ("zns", "1.51", "3"), ("cscl", "1.55", "3"), ("cscl", "2.0", "0.5"), ("zns", "1.55", "3"), ("zns", "2.0", "0.5")]
TMAX_SMALL, TMAX_LARGE, JMAX, PREC = 1.0, 80.0, 3, 500


def load(k):
    src = open(SRC).read(); assert src.count(LINE) == 1, "anchor line not found exactly once"
    if k != 1: src = src.replace(LINE, f"        tail = (t1 + t2) / {k}\n")
    m = types.ModuleType(f"f45b_fine_div{k}"); m.__file__ = SRC
    exec(compile(src, SRC, "exec"), m.__dict__)
    return m


def survey(k):
    """Returns (all_overlap, smallest slack over the points and orders)."""
    m = load(k); from flint import arb, acb, ctx
    ok = True; slack = None
    for kind, sr, ti in POINTS:
        ctx.prec = PREC; c = acb(arb(sr), arb(ti))
        small = m.lam_coeffs(kind, c, TMAX_SMALL, jmax=JMAX); large = m.lam_coeffs(kind, c, TMAX_LARGE, jmax=JMAX)
        for j in range(JMAX + 1):
            ov = small[j].overlaps(large[j]); ok = ok and ov
            d = abs(acb(small[j].real.mid() - large[j].real.mid(), small[j].imag.mid() - large[j].imag.mid()))
            rad = small[j].real.rad()                       # the tail ball is the same on both parts
            assert d > 0, "cut-offs too close: the tail is not resolved at this precision"
            r = float((rad / d).mid()) * k                  # slack of the UNMODIFIED bound
            slack = r if slack is None else min(slack, r)
            print(f"  /{k:<7} {kind:4s} c={sr}+{ti}i j={j}: overlap={ov}  |mid diff|={d.str(5, radius=False)}  radius={rad.str(5, radius=False)}")
    return ok, slack


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "mutants":
        ok0, slack = survey(1); good = ok0
        print(f"unmodified: all overlap = {ok0}; smallest slack of the tail bound = {slack:.1f}")
        for k in (10, 100, 1000, 10 ** 4, 10 ** 6):
            ok, _ = survey(k); caught = not ok; expect = k > slack
            print(f"tail / {k}: caught = {caught} (expected {expect}: K {'>' if expect else '<='} slack)")
            good = good and (caught == expect)
        print("MUTANT TABLE AS EXPECTED" if good else "MUTANT TABLE NOT AS EXPECTED"); sys.exit(0 if good else 1)
    ok, slack = survey(1)
    print(f"all pairs of balls overlap = {ok}; smallest slack of the tail bound = {slack:.1f}")
    print("control tail_assembly: pass" if ok else "control tail_assembly: FAIL"); sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
