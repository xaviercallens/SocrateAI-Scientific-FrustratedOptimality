#!/usr/bin/env python3
"""Second-hand reference computation of R(sigma, phi), written only from the definition.

  h_p(s, phi) = max_theta Re(e^{-i phi} Log((1 - z)/(1 + z))),   z = p^{-s} e^{i theta}
  h_5(s, phi) = max_theta Re(e^{-i phi} Log((1 - w)/(1 + 3w))),  w = 5^{-s} e^{i theta}
  R(s, phi)   = h_5 + sum_{p <= 2000, p = 2,3 mod 5} h_p

Method: mpmath, 40 digits. Each maximum: uniform scan of theta (4000 points), then
mpmath.findroot on the analytic theta-derivative started at the scan argmax; the root
must stay within one grid step of the argmax, have negative second difference, and its
value must be >= every scan value (global maximum by the scan).

Usage: python3 -I second_hand_control.py out.json
"""
import json
import sys

import mpmath as mp

mp.mp.dps = 40
N_SCAN = 4000
N_SCAN_CHECK = 20000
P_MAX = 2000
TWO_PI = 2 * mp.pi


def primes_upto(n: int) -> list[int]:
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = bytearray(len(sieve[i * i :: i]))
    return [i for i in range(n + 1) if sieve[i]]


def f_val(r: mp.mpf, c: int, phi: mp.mpf, theta: mp.mpf) -> mp.mpf:
    """Re(e^{-i phi} Log((1 - z)/(1 + c z))), z = r e^{i theta}; principal Log of the quotient."""
    z = r * mp.expj(theta)
    return mp.re(mp.expj(-phi) * mp.log((1 - z) / (1 + c * z)))


def f_der(r: mp.mpf, c: int, phi: mp.mpf, theta: mp.mpf) -> mp.mpf:
    """d/dtheta of f_val: Re(e^{-i phi} * i z * (-1/(1 - z) - c/(1 + c z)))."""
    z = r * mp.expj(theta)
    return mp.re(mp.expj(-phi) * mp.mpc(0, 1) * z * (-1 / (1 - z) - c / (1 + c * z)))


def scan_max(r: mp.mpf, c: int, phi: mp.mpf, n: int) -> tuple[mp.mpf, int]:
    best, kbest = None, -1
    for k in range(n):
        v = f_val(r, c, phi, TWO_PI * k / n)
        if best is None or v > best:
            best, kbest = v, k
    return best, kbest


def h_max(r: mp.mpf, c: int, phi: mp.mpf) -> mp.mpf:
    sbest, k = scan_max(r, c, phi, N_SCAN)
    step = TWO_PI / N_SCAN
    t0 = step * k
    t = mp.findroot(lambda th: f_der(r, c, phi, th), t0, tol=mp.mpf(10) ** (-36))
    if abs(t - t0) > step:
        raise RuntimeError(f"root left the scan cell: r={r} c={c} phi={phi}")
    if abs(f_der(r, c, phi, t)) > mp.mpf(10) ** (-34):
        raise RuntimeError("derivative not zero at the root")
    v = f_val(r, c, phi, t)
    if not (f_val(r, c, phi, t + step) < v and f_val(r, c, phi, t - step) < v):
        raise RuntimeError("root is not a local maximum")
    if v < sbest:
        raise RuntimeError("refined value below the scan maximum (not global)")
    return v


def s20(x: mp.mpf) -> str:
    return mp.nstr(x, 20, strip_zeros=False)


def main() -> None:
    out_path = sys.argv[1]
    primes = [p for p in primes_upto(P_MAX) if p % 5 in (2, 3)]
    pts = [("1.5", "pi/2"), ("1.5", "1.2"), ("2.0", "0.9")]
    points, checks = [], {}
    for s_str, phi_str in pts:
        sigma = mp.mpf(s_str)
        phi = mp.pi / 2 if phi_str == "pi/2" else mp.mpf(phi_str)
        hp = {p: h_max(mp.mpf(p) ** (-sigma), 1, phi) for p in primes}
        h5 = h_max(mp.mpf(5) ** (-sigma), 3, phi)
        R = h5 + mp.fsum(hp[p] for p in primes)
        points.append({"sigma": s_str, "phi": phi_str, "R": s20(R), "h2": s20(hp[2]),
                       "h3": s20(hp[3]), "h7": s20(hp[7]), "h5": s20(h5)})
        if phi_str == "pi/2":
            # (a) closed forms at phi = pi/2
            dev_p = max(abs(hp[p] - 2 * mp.atan(mp.mpf(p) ** (-sigma))) for p in primes)
            r5 = mp.mpf(5) ** (-sigma)
            dev_5 = abs(h5 - mp.asin(4 * r5 / (1 + 3 * r5 ** 2)))
            R_closed = mp.asin(4 * r5 / (1 + 3 * r5 ** 2)) + mp.fsum(
                2 * mp.atan(mp.mpf(p) ** (-sigma)) for p in primes)
            checks["a_closed_form_phi_pi_over_2"] = {
                "sigma": s_str,
                "max_abs_dev_hp_vs_2atan": mp.nstr(dev_p, 5),
                "abs_dev_h5_vs_asin": mp.nstr(dev_5, 5),
                "R_closed_form": s20(R_closed),
                "abs_dev_R": mp.nstr(abs(R - R_closed), 5),
                "pass": bool(dev_p < mp.mpf(10) ** (-30) and dev_5 < mp.mpf(10) ** (-30)),
            }
        if (s_str, phi_str) == ("1.5", "1.2"):
            # (c) scan-only recomputation, 20000 points, no root finding
            R_scan = scan_max(mp.mpf(5) ** (-sigma), 3, phi, N_SCAN_CHECK)[0] + mp.fsum(
                scan_max(mp.mpf(p) ** (-sigma), 1, phi, N_SCAN_CHECK)[0] for p in primes)
            d = abs(R - R_scan)
            checks["c_scan_only_20000"] = {
                "sigma": s_str, "phi": phi_str, "R_scan_only": s20(R_scan),
                "abs_diff": mp.nstr(d, 5), "tolerance": "1e-7",
                "scan_below_or_equal_refined": bool(R_scan <= R),
                "pass": bool(d < mp.mpf(10) ** (-7)),
            }
    checks["b_n_primes"] = {"n_primes": len(primes), "first": primes[:5], "last": primes[-3:]}
    print("n_primes =", len(primes))
    result = {"points": points, "n_primes": len(primes), "self_checks": checks,
              "method": {"mp_dps": mp.mp.dps, "n_scan": N_SCAN, "refine": "mpmath.findroot on d/dtheta",
                         "p_max": P_MAX}}
    with open(out_path, "w") as fh:
        json.dump(result, fh, indent=2)
        fh.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
