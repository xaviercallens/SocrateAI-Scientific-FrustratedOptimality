#!/usr/bin/env python3
"""Verifier's independent recomputation (F18d/F18e), written from PREREG d.1 only; no producer function reused.

R(sigma, phi) = sum_{p inert} h_p + h_5,
  h_p = max_theta Re(e^{-i phi} [log(1 - z) - log(1 + z)]),   z = p^-sigma e^{i theta}
  h_5 = max_theta Re(e^{-i phi} [log(1 - w) - log(1 + 3 w)]), w = 5^-sigma e^{i theta}
D(sigma, phi) = pi sin(phi) - R(sigma, phi).

Method (mpmath, 40 digits; numpy only to locate the argmax):
  * each maximum: float scan of theta (NSCAN points) -> argmax -> mpmath Newton on f'(theta) = 0 with
    analytic f', f''; checks: f'' < 0 at the root, refined value >= float scan max - 1e-12.
  * primes p <= M treated exactly; tail p > M:  h_p in [2 rho - c_p, 2 rho + c_p], c_p = (2/3) rho^3/(1 - rho^2),
    sum c_p <= (2/3) M^(1-3 sigma)/((3 sigma - 1)(1 - M^(-2 sigma)));  sum_{p > M inert} rho = Pin(sigma) - partial.
  * Pin(sigma) = (P(sigma) - 5^-sigma - Pchi(sigma))/2, P from mpmath.primezeta, Pchi from own Moebius
    inversion with mpmath.dirichlet (character list [0, 1, -1, -1, 1]); cross-check of own Moebius P vs primezeta.
Output: value D (float, error bar = tail term + 1e-25), not a certificate.
Usage: python3 -I indep_D.py out.json
"""
import json
import sys
import time

import mpmath as mp
import numpy as np

mp.mp.dps = 40
PI = mp.pi
CHI5 = [0, 1, -1, -1, 1]
NSCAN = 1440


def sieve(n: int) -> list[int]:
    s = np.ones(n + 1, dtype=bool)
    s[:2] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = False
    return [int(x) for x in np.nonzero(s)[0]]


def moebius(n: int) -> int:
    res, d = 1, 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0:
                return 0
            res = -res
        d += 1
    return -res if n > 1 else res


def Pchi(s: mp.mpf, K: int = 160) -> mp.mpf:
    tot = mp.mpf(0)
    for k in range(1, K + 1):
        mu = moebius(k)
        if mu == 0:
            continue
        if k % 2:
            v = mp.dirichlet(k * s, CHI5)
        else:
            v = mp.zeta(k * s) * (1 - mp.power(5, -k * s))
        tot += mu * mp.log(v) / k
    return tot


def Pown(s: mp.mpf, K: int = 160) -> mp.mpf:
    return mp.fsum(moebius(k) * mp.log(mp.zeta(k * s)) / k for k in range(1, K + 1) if moebius(k))


def Pin(s: mp.mpf) -> mp.mpf:
    return (mp.primezeta(s) - mp.power(5, -s) - Pchi(s)) / 2


def hmax(rho: mp.mpf, c: int, phi: mp.mpf) -> mp.mpf:
    rot = mp.expj(-phi)
    rf, pf = float(rho), float(phi)
    th = np.linspace(0, 2 * np.pi, NSCAN, endpoint=False)
    z = rf * np.exp(1j * th)
    vals = (np.exp(-1j * pf) * (np.log(1 - z) - np.log(1 + c * z))).real
    k = int(np.argmax(vals))
    smax = float(vals[k])
    t = mp.mpf(th[k])
    for _ in range(60):
        zz = rho * mp.expj(t)
        G1 = -1 / (1 - zz) - c / (1 + c * zz)               # G'
        G2 = -1 / (1 - zz) ** 2 + c * c / (1 + c * zz) ** 2  # G''
        f1 = mp.re(rot * 1j * zz * G1)
        f2 = mp.re(rot * (-zz * G1 - zz * zz * G2))
        step = f1 / f2
        t -= step
        if abs(step) < mp.mpf(10) ** -35:
            break
    zz = rho * mp.expj(t)
    G1 = -1 / (1 - zz) - c / (1 + c * zz)
    G2 = -1 / (1 - zz) ** 2 + c * c / (1 + c * zz) ** 2
    f2 = mp.re(rot * (-zz * G1 - zz * zz * G2))
    v = mp.re(rot * (mp.log(1 - zz) - mp.log(1 + c * zz)))
    if not (f2 < 0 and v >= smax - 1e-12 and abs(t - th[k]) < 0.05):
        raise RuntimeError("Newton check failed rho=%s c=%d phi=%s" % (rho, c, phi))
    return v


class Model:
    def __init__(self, M: int):
        self.M = M
        self.inert = [p for p in sieve(M) if p % 5 in (2, 3)]
        self.pin = {}

    def R(self, sig: mp.mpf, phi: mp.mpf) -> tuple[mp.mpf, mp.mpf]:
        key = mp.nstr(sig, 30)
        if key not in self.pin:
            self.pin[key] = Pin(sig)
        part = mp.fsum(mp.power(p, -sig) for p in self.inert)
        lead = 2 * (self.pin[key] - part)
        M = mp.mpf(self.M)
        err = mp.mpf(2) / 3 * M ** (1 - 3 * sig) / ((3 * sig - 1) * (1 - M ** (-2 * sig)))
        h = mp.fsum(hmax(mp.power(p, -sig), 1, phi) for p in self.inert) + hmax(mp.power(5, -sig), 3, phi)
        return h + lead, err

    def D(self, sig: mp.mpf, phi: mp.mpf) -> tuple[mp.mpf, mp.mpf]:
        r, e = self.R(sig, phi)
        return PI * mp.sin(phi) - r, e


def main() -> None:
    t0 = time.time()
    out = {}
    # cross-checks of the prime zeta pieces
    s3 = mp.mpf(3)
    out["check_P_own_vs_primezeta_at_1.1323"] = mp.nstr(Pown(mp.mpf("1.1323")) - mp.primezeta(mp.mpf("1.1323")), 5)
    direct3 = mp.fsum(mp.power(p, -3) for p in sieve(10 ** 6) if p % 5 in (2, 3))
    out["Pin(3)"] = mp.nstr(Pin(s3), 25)
    out["Pin(3)-direct(p<=1e6)"] = mp.nstr(Pin(s3) - direct3, 5)
    out["Lchi(1)-2log(golden)/sqrt5"] = mp.nstr(mp.dirichlet(1, CHI5) - 2 * mp.log((1 + mp.sqrt(5)) / 2) / mp.sqrt(5), 5)
    small = Model(2000)
    big = Model(100000)
    # producer's C5 reference points and C6 value, recomputed
    out["R_p<=2000(1.5,pi/2)"] = mp.nstr(mp.fsum(hmax(mp.power(p, -1.5), 1, PI / 2) for p in small.inert) + hmax(mp.power(5, -1.5), 3, PI / 2), 20)
    out["R_p<=2000(1.5,1.2)"] = mp.nstr(mp.fsum(hmax(mp.power(p, -1.5), 1, mp.mpf("1.2")) for p in small.inert) + hmax(mp.power(5, -1.5), 3, mp.mpf("1.2")), 20)
    r3, e3 = small.R(mp.mpf(3), PI / 2)
    out["R_full(3,pi/2) (cf A'(3)=0.3621878911449593537)"] = [mp.nstr(r3, 20), mp.nstr(e3, 3)]
    print(json.dumps(out, indent=1), flush=True)
    # headline values with p <= 1e5 exact
    head = {}
    for s, j in (("1.1323", 35), ("1.1322", 35), ("1.1323", 0), ("1.1322", 0)):
        d, e = big.D(mp.mpf(s), PI / 2 + mp.mpf(j) / 1000)
        head["D(%s, pi/2+%d/1000)" % (s, j)] = [mp.nstr(d, 15), mp.nstr(e, 3)]
        print(s, j, head["D(%s, pi/2+%d/1000)" % (s, j)], "[%.0fs]" % (time.time() - t0), flush=True)
    out["headline_M=1e5"] = head
    # phi scans with p <= 2000 exact (tail error bar about 3e-9)
    scans = {}
    for s in ("1.1322", "1.1323"):
        sig = mp.mpf(s)
        coarse = [(j, small.D(sig, PI / 2 + mp.mpf(j) / 1000)[0]) for j in range(0, 81, 2)]
        jb = max(coarse, key=lambda t: t[1])[0]
        fine = [(k, small.D(sig, PI / 2 + mp.mpf(k) / 10000)[0]) for k in range(10 * jb - 60, 10 * jb + 61)]
        kb, db = max(fine, key=lambda t: t[1])
        # golden-section refinement of the optimum
        a, b = PI / 2 + mp.mpf(kb - 1) / 10000, PI / 2 + mp.mpf(kb + 1) / 10000
        gr = (mp.sqrt(5) - 1) / 2
        for _ in range(25):
            c1, c2 = b - gr * (b - a), a + gr * (b - a)
            if small.D(sig, c1)[0] > small.D(sig, c2)[0]:
                b = c2
            else:
                a = c1
        phis = (a + b) / 2
        dstar, _ = small.D(sig, phis)
        _, e = small.D(sig, PI / 2)
        scans[s] = {"coarse_best_j/1000": jb, "fine_best_k/10000": kb, "D_fine_best": mp.nstr(db, 12),
                    "n_fine_positive": sum(1 for _, d in fine if d > 0), "phi_opt-pi/2": mp.nstr(phis - PI / 2, 8),
                    "D_opt": mp.nstr(dstar, 12), "tail_err": mp.nstr(e, 3),
                    "D_at_pi/2+35/1000": mp.nstr(dict(fine).get(350, mp.nan), 12)}
        print(s, scans[s], "[%.0fs]" % (time.time() - t0), flush=True)
    out["phi_scans_M=2000"] = scans
    # threshold sigma* of the criterion: max_phi D(sigma, phi) = 0 (bisection, phi optimised by golden section)

    def Dopt(sig: mp.mpf) -> mp.mpf:
        a, b = PI / 2 + mp.mpf("0.02"), PI / 2 + mp.mpf("0.05")
        gr = (mp.sqrt(5) - 1) / 2
        for _ in range(22):
            c1, c2 = b - gr * (b - a), a + gr * (b - a)
            if small.D(sig, c1)[0] > small.D(sig, c2)[0]:
                b = c2
            else:
                a = c1
        return small.D(sig, (a + b) / 2)[0]
    lo_s, hi_s = mp.mpf("1.1322"), mp.mpf("1.1323")
    for _ in range(14):
        mid = (lo_s + hi_s) / 2
        if Dopt(mid) > 0:
            hi_s = mid
        else:
            lo_s = mid
    out["sigma_star_support_criterion"] = [mp.nstr(lo_s, 10), mp.nstr(hi_s, 10)]
    out["elapsed_s"] = round(time.time() - t0, 1)
    print("sigma* in", out["sigma_star_support_criterion"], "elapsed", out["elapsed_s"], flush=True)
    json.dump(out, open(sys.argv[1], "w"), indent=1)


if __name__ == "__main__":
    main()
