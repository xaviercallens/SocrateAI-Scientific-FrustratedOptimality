"""Dry run of the M2d certificate (no Lean): error budget next to the margin.

Run:  taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I lean/leech_m2d_budget.py

Statement targeted (lean/FrustratedOptimality/LeechM2d.lean): for sigma0 = 3353/250 and Re s >= sigma0,
LSeries leechCoeff s != 0.  Route (LEECH_TOOLS.md 6c): a(n) >= 0, so for sigma = Re s >= sigma0
  ||Z(s)|| >= 2^{-sigma} (a(2) - sum_{n != 2} a(n) (2/n)^sigma)
           >= 2^{-sigma} (2 a(2) - 2^{sigma0} Z(sigma0)),
since (2/n)^sigma <= (2/n)^sigma0 for n >= 2.  The certificate needed is the single real inequality
  2^{sigma0} Z(sigma0) < 2 a(2) = 393120.
Lean evaluation of Z(sigma0) (as in LeechZero1.zBall, w = sigma0 - 11 = 603/250):
  Z = (65520/691) (zeta(s) zeta(w) - sum_{n<=30} tau(n) n^{-s} - tail),
  zeta by Euler-Maclaurin N = 30, order 10 (emMain w 30 10) with the rational remainder emNum M / emDen,
  tail of L(Delta, s) <= 6/(25 * 30^5) (norm_tau_le, |tau n| <= 6/5 n^6).
"""
from flint import arb, acb, ctx
from fractions import Fraction
from math import factorial, prod

ctx.prec = 200


def sigma(k: int, n: int) -> int:
    return sum(d ** k for d in range(1, n + 1) if n % d == 0)


def a3(n: int) -> int:
    return 260 * (sigma(11, n) - sigma(5, n)) + 65520 * sum(sigma(5, k) * sigma(5, n - k) for k in range(1, n))


def tau_list(N: int) -> list[int]:
    # q prod (1-q^n)^24, coefficients 1..N
    c = [0] * (N + 1)
    c[0] = 1
    for n in range(1, N + 1):
        for _ in range(24):
            for k in range(N, n - 1, -1):
                c[k] -= c[k - n]
    return [0] + c[:N]  # tau(n) = coeff of q^{n-1} in prod


def em_main(w: arb, N: int = 30) -> arb:
    """emMain w 30 10 of LeechEM / LeechZero1.emMain_eq."""
    def poch(k: int) -> arb:
        r = arb(1)
        for i in range(k):
            r *= (w + i)
        return r
    corr = (poch(1) / 360 - poch(3) / 19440000 + poch(5) / 734832000000
            - poch(7) / 26453952000000000 + poch(9) / 942818849280000000000)
    p = arb(N) ** (-w)
    return sum((arb(n) ** (-w) for n in range(1, N)), arb(0)) + N * p / (w - 1) + p / 2 + p * corr


def em_num(M: int) -> int:
    return prod(M + i for i in range(10)) * 5


EM_DEN = 66 * factorial(10) * 30 ** 10 * 10


def run(sig0: Fraction) -> dict:
    s = arb(sig0.numerator) / sig0.denominator
    w = s - 11
    a2 = Fraction(a3(2), 3)
    # reference value of Z(sigma0): Arb zeta and tau computed independently
    tau = tau_list(400)
    LD_head = sum((arb(tau[n]) * arb(n) ** (-s) for n in range(1, 401)), arb(0))
    LD_tail = arb(6) / (25 * arb(400) ** 5)  # norm_tau_le tail after n = 400
    LD = LD_head + arb(0, LD_tail.upper())
    zs, zw = acb(s).zeta().real, acb(w).zeta().real
    Zref = arb(65520) / 691 * (zs * zw - LD)
    # direct sum cross-check: sum a(n) n^{-s}, n <= 300, tail <= 259 * sum_{n>300} n^{11-s}
    head = sum((arb(a3(n)) / 3 * arb(n) ** (-s) for n in range(1, 301)), arb(0))
    tail_bd = 259 * arb(300) ** (12 - s) / (s - 12)  # integral bound of sum_{n>300} n^{11-s}
    Zdirect = head + arb(0, tail_bd.upper())
    target = arb(393120) * arb(2) ** (-s)
    margin = target - Zref
    # Lean route budget
    eA = arb(em_num(27)) / EM_DEN   # remainder of zeta(s), as in zBall (bound with |s| <= 27)
    eB = arb(em_num(24)) / EM_DEN   # remainder of zeta(w), |w| <= 24
    eT = arb(6) / (25 * arb(30) ** 5)
    A, B = em_main(s), em_main(w)
    T30 = sum((arb(tau[n]) * arb(n) ** (-s) for n in range(1, 31)), arb(0))
    Zlean = arb(65520) / 691 * (A * B - T30)
    err = arb(65520) / 691 * (abs(A) * eB + abs(B) * eA + eA * eB + eT)
    # rounding of the 100-bit ball arithmetic: ~ 1e3 operations, each <= a few ulps of 2^-100
    rnd = arb(10) ** 4 * arb(2) ** (-100) * 100
    # 2^{sigma0} factor: the certificate checks 2^11 * Zupper < 393120 * (2^{-w})_lower
    return dict(sig0=sig0, s=s, a2=a2, Zref=Zref, Zdirect=Zdirect, target=target, margin=margin,
                Zlean=Zlean, eA=eA, eB=eB, eT=eT, err=err, rnd=rnd, zs=zs, zw=zw,
                rel=margin / target, ratio=margin / (err + rnd),
                sum_ge3=(arb(2) ** s) * Zref - arb(196560))


def fmt(x: arb, n: int = 12) -> str:
    return x.str(n, radius=True)


if __name__ == "__main__":
    for sig0 in (Fraction(3353, 250), Fraction(671, 50)):
        r = run(sig0)
        print(f"sigma0 = {sig0} = {float(sig0)}")
        print(f"  a(2) = {r['a2']}")
        print(f"  zeta(s)  = {fmt(r['zs'])}   zeta(w) = {fmt(r['zw'])}")
        print(f"  Z(sigma0) ref (Arb zeta, tau to 400)   = {fmt(r['Zref'], 15)}")
        print(f"  Z(sigma0) direct (a(n) to 300 + tail)  = {fmt(r['Zdirect'], 15)}")
        print(f"  Z(sigma0) Lean formula (EM 30/10, tau to 30), centre = {fmt(r['Zlean'], 15)}")
        print(f"  393120 * 2^-sigma0                      = {fmt(r['target'], 15)}")
        print(f"  sum_(n>=3) a(n)(2/n)^sigma0             = {fmt(r['sum_ge3'], 12)}  (vs a(2) = 196560)")
        print(f"  margin = 393120*2^-s - Z                = {fmt(r['margin'], 10)}  (relative {fmt(r['rel'], 4)})")
        print(f"  EM remainder zeta(s) (emNum 27/emDen)   = {fmt(r['eA'], 4)}")
        print(f"  EM remainder zeta(w) (emNum 24/emDen)   = {fmt(r['eB'], 4)}")
        print(f"  tau tail 6/(25*30^5)                    = {fmt(r['eT'], 4)}")
        print(f"  propagated error (x 65520/691)          = {fmt(r['err'], 4)}")
        print(f"  ball rounding (generous estimate)       = {fmt(r['rnd'], 4)}")
        print(f"  |Zlean - Zref|                          = {fmt(abs(r['Zlean'] - r['Zref']), 4)}")
        print(f"  margin / (error + rounding)             = {fmt(r['ratio'], 4)}")
