"""F49 E2 (prereg/F49, predictions P2 and P3): zeros of the alternating Z^6 sum certified by the Rouche lemma of the article
(the inequality of experiments/F44_temoins/E12/rouche_closed.py), in Arb on the closed form.

  python3 -I E2/zeros.py known                     the zeros of H83 and H102 (P2), with a control
  python3 -I E2/zeros.py search K0 K1 TOP          P3: the TOP heights k T2 (K0 <= k <= K1) of largest alignment score, a zero
                                                   looked for near each (Newton at 64 bits, tier X), then certified at 300 bits
Alignment: Q = f_2(2^-s) prod_p g_p(-p^-s) reaches its majorant M(sigma) when 2^(-it) = 1 and p^(-it) = -1 for the primes
p = 3 mod 4, i.e. t = k T2 with k log2(p) = 1/2 mod 1. Score(k) = sum_p w_p (1 - cos(2 pi k log2 p)), w_p = 2 p^-1.45.
One line per case; a final line with the largest certified real part. Exit code 1 if a certification that the mode
requires fails, if the control is certified, or if a certified zero has real part 3.47141 or more (above sigma*: that
would contradict step 2 of the proof)."""
import heapq
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flint import acb, arb  # noqa: E402
import z6lib as z  # noqa: E402

z.set_prec(300)
SIGMA_STAR_HI = arb("3.47141")       # an upper bound of sigma*: M(3.47141) < 4 is checked in Arb at start (main)
T2 = 2 * math.pi / math.log(2)
PRIMES = [3, 7, 11, 19, 23, 31, 43, 47]            # primes 3 mod 4 used by the score (frozen)
WEIGHTS = [2 * p ** -1.45 for p in PRIMES]         # size of g_p - 1 near sigma = 3.45 (frozen)
r = arb(10) ** -8
e = arb(10) ** -10


def newton(s: acb, steps: int = 30) -> acb | None:
    """Newton from s. Stage 1 at 128 bits until the step is below 1e-12 (at most `steps` iterations; the stopping rule
    is on the step, not on |F|, whose rounding error grows with the height). Stage 2: five iterations at 300 bits, then
    |F| < 1e-60 is required. None if the iterate leaves 3 < Re s < 3.6 or a stage does not finish."""
    try:
        z.set_prec(128)
        h = acb(arb(10) ** -12)
        small = False
        for _ in range(steps):
            d = (z.F(s + h) - z.F(s - h)) / (2 * h)
            if not bool(abs(d) > 0):
                return None
            step = z.F(s) / d
            s = s - step
            s = acb(s.real.mid(), s.imag.mid())
            if not (bool(s.real > 3) and bool(s.real < arb("3.6"))):
                return None
            if bool(abs(step) < arb(10) ** -12):
                small = True
                break
        if not small:
            return None
        z.set_prec(300)
        h = acb(arb(10) ** -30)
        for _ in range(5):
            d = (z.F(s + h) - z.F(s - h)) / (2 * h)
            if not bool(abs(d) > 0):
                return None
            s = s - z.F(s) / d
            s = acb(s.real.mid(), s.imag.mid())
        return s if bool(abs(z.F(s)) < arb(10) ** -60) else None
    finally:
        z.set_prec(300)


def certify(c: acb) -> tuple[bool, str]:
    """Exactly one simple zero in |s - c| <= 1e-8. R1 is tried from 1e-2 down: a smaller R1 gives a smaller M."""
    for R1 in (arb("0.01"), arb("0.001"), arb("0.0001")):
        box = acb(arb(c.real.mid(), R1.mid()), arb(c.imag.mid(), R1.mid()))
        Mb = abs(z.F(box))
        if not Mb.is_finite():
            continue
        Mb = arb(Mb.upper())
        fc = z.F(c)
        D = (z.F(c + e) - z.F(c - e)) / (2 * e)
        errD = Mb * e ** 2 / (R1 - e) ** 3
        lhs = abs(fc) + Mb * r ** 2 / (R1 * (R1 - r)) + errD * r
        rhs = (abs(D) - errD) * r
        if bool(lhs < rhs):
            return True, "R1=%s M=%s |F(c)|=%s |F'(c)|=%s lhs=%s < rhs=%s" % (R1.str(3), Mb.str(5), abs(fc).str(3), abs(D).str(8), lhs.str(5), rhs.str(5))
    return False, "not certified for R1 = 1e-2, 1e-3, 1e-4"


def report(label: str, c: acb) -> tuple[bool, bool, float]:
    """(certified, certified with real part not below 3.47141, real part)."""
    good, why = certify(c)
    above = good and not bool(c.real + r < SIGMA_STAR_HI)
    print("%s c = %s + %s i  %s  %s%s" % (label, c.real.str(16, radius=False), c.imag.str(16, radius=False),
                                         "CERTIFIED" if good else "NOT CERTIFIED", why,
                                         "  REAL PART >= 3.47141: CONTRADICTS THE PROPOSITION" if above else ""))
    return good, above, float(c.real.mid())


def main(argv: list[str]) -> int:
    ok, best = True, 0.0
    if not bool(z.M(SIGMA_STAR_HI) < 4):
        print("M(3.47141) < 4 not certified: the bound used for sigma* is not available")
        return 1
    if argv[0] == "known":
        for label, seed in (("H83 ", acb(arb("3.3149"), arb("8.9535"))), ("H102", acb(arb("3.38773263"), arb("208.47997696")))):
            c = newton(seed)
            if c is None or not bool(abs(c - seed) < arb("0.001")):
                print(label, "Newton did not converge near the seed"); ok = False; continue
            good, above, re = report(label, c)
            ok &= good and not above
            best = max(best, re if good else 0.0)
        c = acb(arb("3.38773263"), arb("208.97997696"))          # control: 1/2 above H102's zero, not a zero
        good, why = certify(c)
        print("control (not a zero, 1/2 higher): %s" % ("WRONGLY CERTIFIED" if good else "correctly not certified"))
        ok &= not good
    else:
        k0, k1, top = int(argv[1]), int(argv[2]), int(argv[3])
        heap: list[tuple[float, int]] = []
        l2 = [math.log2(p) for p in PRIMES]
        for k in range(k0, k1 + 1):
            sc = sum(w * (1 - math.cos(2 * math.pi * k * l)) for w, l in zip(WEIGHTS, l2))
            if len(heap) < top:
                heapq.heappush(heap, (sc, k))          # min-heap on the score: the root is the weakest of the kept ones
            elif sc > heap[0][0]:
                heapq.heapreplace(heap, (sc, k))
        n_cert = 0
        for sc, k in sorted(heap, reverse=True):
            T = k * T2
            found: acb | None = None
            for sg in ("3.38", "3.45"):
                for dt in ("0", "-0.02", "0.02", "-0.06", "0.06"):
                    c = newton(acb(arb(sg), arb(T) + arb(dt)))
                    if c is not None and bool(abs(c.imag - arb(T)) < arb("0.5")) \
                            and (found is None or bool(c.real > found.real)):
                        found = c
            if found is None:
                print("k=%d score=%.5f T=%.6f  no zero found by Newton within 1/2 of T" % (k, sc, T)); continue
            good, above, re = report("k=%d score=%.5f" % (k, sc), found)
            if above:
                ok = False
            if good:
                n_cert += 1
                best = max(best, re)
        print("maximal possible score: %.5f; certified: %d of %d heights" % (2 * sum(WEIGHTS), n_cert, len(heap)))
    print("largest certified real part: %.10f" % best)
    print("E2 %s:" % argv[0], "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
