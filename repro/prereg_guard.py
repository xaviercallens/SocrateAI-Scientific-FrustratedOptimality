"""Guard for preregistered scripts (LL-18, LL-19, verifier notes of F18b/F18c, 18 Dec 2026).

Use:   G = Guard(); G.pi_check(PI); G.control("C1", ok, detail); ...; G.require()   # before any verdict is computed
- require(): if any control failed, print "NO VERDICT" and exit with code 2. A script must call it before it prints or
  stores a verdict, so that "any control failure: no verdict" is enforced by the code and visible in the exit code.
- pi_check(): the constant used as pi is tested against two independent values (4*atan(1) and a decimal literal).
  Needs a working precision of at least 160 bits.
- grid_label(m, scale): the label of a grid point is derived from the same integer as its value, never typed twice.
- second_hand(name, enclosure_lo, enclosure_hi, reference, tol): compare an enclosure produced by the frozen script
  with a value computed beforehand by a different author from the definition only.
Self-test: python3 -I repro/prereg_guard.py   (prints 'guard self-test: 6/6' and exits 0)."""
import sys


class Guard:
    def __init__(self):
        self.results = {}

    def control(self, name, ok, detail=None):
        self.results[name] = {"ok": bool(ok), "detail": detail}
        print(("control %s: " % name) + ("pass" if ok else "FAIL"), "" if detail is None else detail, flush=True)
        return bool(ok)

    def pi_check(self, pi_ball):
        from flint import arb
        a = 4 * arb(1).atan()
        lit = arb("3.14159265358979323846264338327950288419716939937510")
        ok = bool(pi_ball.overlaps(a)) and bool(abs(pi_ball - lit) < arb(10) ** -45) and bool(pi_ball.rad() < arb(10) ** -40)
        return self.control("PI", ok, pi_ball.str(30))

    @staticmethod
    def grid_label(m, scale):
        digits = len(str(scale)) - 1
        assert scale == 10 ** digits and isinstance(m, int)
        return ("%d.%0*d" % (m // scale, digits, m % scale)), (m, scale)

    def second_hand(self, name, lo, hi, reference, tol):
        from flint import arb
        ref = arb(reference)
        ok = bool(lo - tol <= ref) and bool(ref <= hi + tol) and bool(hi - lo < tol)
        return self.control(name, ok, {"lo": lo.str(18), "hi": hi.str(18), "reference": str(reference)})

    def all_ok(self):
        return all(v["ok"] for v in self.results.values())

    def require(self):
        if not self.all_ok():
            bad = [k for k, v in self.results.items() if not v["ok"]]
            print("NO VERDICT: control failure in", ", ".join(bad), flush=True)
            sys.exit(2)


if __name__ == "__main__":
    from flint import arb, ctx
    ctx.prec = 200
    n = 0
    g = Guard(); n += g.pi_check(arb.pi()) is True
    g2 = Guard(); n += g2.pi_check(arb("3.15")) is False
    n += Guard.grid_label(11323, 10000)[0] == "1.1323"
    g3 = Guard(); n += g3.second_hand("S", arb("0.4999999999"), arb("0.5000000001"), "0.5", arb("1e-8")) is True
    g4 = Guard(); n += g4.second_hand("S", arb("0.51"), arb("0.52"), "0.5", arb("1e-8")) is False
    try:
        g4.require(); code = 0
    except SystemExit as e:
        code = e.code
    n += code == 2
    print("guard self-test: %d/6" % n); sys.exit(0 if n == 6 else 1)
