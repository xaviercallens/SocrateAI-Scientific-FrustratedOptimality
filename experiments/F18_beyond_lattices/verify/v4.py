"""F18 verifier, E4 (q = 5 function F(s) = 1/2(1 + 3*5^-s) zeta(s) + 1/2 L(s, (./5))).

Part A: independent evaluation with mpmath (no python-flint) at the producer's reported line minima, compared with
python-flint/Arb at 128 bits (own code, not the producer's F).

Part B: an elementary zero-free half-plane, from the Euler product (valid for Re s > 1):
  L(s)/zeta(s) = (1 - 5^-s) * prod_{p = +-2 mod 5} (1 - p^-s)/(1 + p^-s)        (split primes cancel)
  F(s) = 0  <=>  G(s) * (1 - w)/(1 + 3w) = -1,   G = prod_{p inert}(1 - z_p)/(1 + z_p),  z_p = p^-s, w = 5^-s.
  Each factor has positive real part (|z| < 1, and 3|w| < 1), so with principal logs the total argument
  Theta = sum_p arg((1-z_p)/(1+z_p)) + arg(1 - w) - arg(1 + 3w) is a continuous determination and F = 0 forces
  |Theta| >= pi.  For |z| = r the largest |arg (1-z)/(1+z)| is arcsin(2r/(1+r^2)); |arg(1 - w)| <= arcsin(|w|),
  |arg(1 + 3w)| <= arcsin(3|w|).  Hence F has no zero with Re s >= sigma (any t) if
    A(sigma) = sum_{p inert} arcsin(2 p^-sigma/(1 + p^-2sigma)) + arcsin(5^-sigma) + arcsin(3*5^-sigma) < pi.
  The sum is done exactly-in-floats up to P = 10^7 (sieve) and the tail p > P is bounded by all integers
  n > P with n = 2, 3 mod 5 :  sum <= 2 * 1.0001 * 2 * (P^-sigma + P^(1-sigma) / (5 (sigma - 1))),
  using arcsin(x) <= 1.0001 x for x <= 1e-3.  A is increasing as sigma decreases, so one sigma* suffices.
  (Necessary condition only: A(sigma) >= pi does NOT imply a zero.)
"""
import sys, math, time
import mpmath
import flint
from flint import acb, arb, ctx

CHI = flint.dirichlet_char(5, 4)


def F_arb(s, prec=128):
    ctx.prec = prec
    return (1 + 3 * acb(5) ** (-s)) * s.zeta() / 2 + s.dirichlet_l(CHI) / 2


def F_mp(s):
    return (1 + 3 * mpmath.power(5, -s)) * mpmath.zeta(s) / 2 + mpmath.dirichlet(s, [0, 1, -1, -1, 1]) / 2


def partA():
    mpmath.mp.dps = 30
    # chi is the Legendre symbol mod 5: compare L(2) both ways, and the character table
    print("chi table (flint, as exponent of i):", [CHI.chi_exponent(n) for n in range(5)])
    print("L(2,chi): flint", F_arb(acb(2)) * 0 + acb(2).dirichlet_l(CHI), " mpmath", mpmath.dirichlet(2, [0, 1, -1, -1, 1]))
    pts = [(1.01, 822.5, 0.09747176022461776), (1.05, 1379.6, 0.16277812087802507),
           (1.15, 1379.6, 0.273623672999753), (1.3, 1379.7, 0.4213759934227311)]
    for sg, t, prod in pts:
        vm = abs(F_mp(mpmath.mpc(sg, t)))
        va = F_arb(acb(sg, t)).abs_upper()
        print(f"sigma={sg} t={t}: |F| mpmath {mpmath.nstr(vm, 15)}  arb {va}  producer(53-bit) {prod}  "
              f"rel.diff mpmath-producer {float(abs(vm - prod) / prod):.2e}")
    # neighbourhood check of the reported minimum on sigma = 1.01 (step 0.01 around t = 822.5)
    best = min((abs(F_mp(mpmath.mpc(1.01, 822.5 + k / 100))), 822.5 + k / 100) for k in range(-10, 11))
    print("min |F| (mpmath) on sigma=1.01, t in [822.4, 822.6] step 0.01:", mpmath.nstr(best[0], 10), "at", best[1])


def inert_primes(P):
    sv = bytearray([1]) * (P + 1)
    sv[0] = sv[1] = 0
    for i in range(2, int(P ** 0.5) + 1):
        if sv[i]:
            sv[i * i::i] = bytearray(len(sv[i * i::i]))
    return [p for p in range(2, P + 1) if sv[p] and p % 5 in (2, 3)]


def A_bound(sigma, ps, P):
    s = math.fsum(math.asin(2 * p ** -sigma / (1 + p ** (-2 * sigma))) for p in ps)
    w = 5 ** -sigma
    s += math.asin(w) + math.asin(3 * w)
    tail = 2 * 1.0001 * 2 * (P ** -sigma + P ** (1 - sigma) / (5 * (sigma - 1)))
    return s, tail


def partB():
    P = 10 ** 7
    t0 = time.time()
    ps = inert_primes(P)
    print(f"inert primes <= {P}: {len(ps)} ({time.time() - t0:.1f}s)")
    for sg in (1.01, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.5):
        s, tail = A_bound(sg, ps, P)
        print(f"sigma={sg}: A_partial={s:.6f}  tail<= {tail:.6f}  A<= {s + tail + 1e-9:.6f}  "
              f"{'ZERO-FREE (A < pi)' if s + tail + 1e-9 < math.pi else 'not excluded'}")
    lo, hi = 1.05, 1.5
    for _ in range(30):
        mid = (lo + hi) / 2
        s, tail = A_bound(mid, ps, P)
        if s + tail + 1e-9 < math.pi:
            hi = mid
        else:
            lo = mid
    print(f"zero-free for Re s >= {hi:.6f} (arg bound with this tail estimate); bound not decisive below {lo:.6f}")


if __name__ == "__main__":
    partA()
    partB()
