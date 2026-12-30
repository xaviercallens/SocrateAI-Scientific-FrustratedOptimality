#!/usr/bin/env python3
"""
Second-library (mpmath, 50 dps) independent cross-check of:
  1) F32 NaCl dominance at sigma = 2.2900 and C1 tail checks at sigma = 2.2
  2) F33 NaCl fixed_slack = sum_{30<n<=4000} r3(n) n^(-s1) + T(s1, 4000) for s1 in {2.24..2.28}
  3) F32 col dominance at sigma = 2.531 (and 2.530) for the col F33/F32 junction
"""
from __future__ import annotations

import math
import time
import mpmath as mp

mp.mp.dps = 50


def r3_exact(N: int) -> list[int]:
    R = math.isqrt(N)
    r3 = [0] * (N + 1)
    for z in range(0, R + 1):
        z2 = z * z
        ymax = min(z, math.isqrt(N - z2))
        for y in range(0, ymax + 1):
            yz2 = z2 + y * y
            xmax = min(y, math.isqrt(N - yz2))
            for x in range(0, xmax + 1):
                n = yz2 + x * x
                if n == 0:
                    continue
                sm = (1 if x == 0 else 2) * (1 if y == 0 else 2) * (1 if z == 0 else 2)
                pm = 1 if (x == y == z) else (3 if (x == y or y == z) else 6)
                r3[n] += sm * pm
    return r3


def col_exact(N: int) -> list[int]:
    R = math.isqrt(N)
    a = [0] * (N + 1)
    for z in range(0, R + 1):
        z2 = z * z
        mz = 1 if z == 0 else 2
        ymax = math.isqrt(N - z2)
        for y in range(0, ymax + 1):
            yz2 = z2 + y * y
            my = 1 if y == 0 else 2
            xmax = min(y, math.isqrt(N - yz2))
            for x in range(0, xmax + 1):
                n = yz2 + x * x
                if n == 0:
                    continue
                mx = 1 if x == 0 else 2
                sm = 1 if x == y else 2
                sgn = -1 if ((x + y) & 1) else 1
                a[n] += sgn * mx * my * mz * sm
    return a


def tail_mp(sigma: mp.mpf, N: int) -> mp.mpf:
    R = mp.sqrt(N)
    Rm = R - mp.sqrt(3) / 2
    return (R / Rm) ** (2 * sigma) * 4 * mp.pi * Rm ** (3 - 2 * sigma) / (2 * sigma - 3)


def main() -> None:
    t0 = time.time()
    r3 = r3_exact(20000)
    # 1) F32 NaCl dominance at 2.2900
    s229 = mp.mpf("2.29")
    rest = mp.fsum(r3[n] * mp.power(n, -s229) for n in range(2, 20001) if r3[n])
    T20k = tail_mp(s229, 20000)
    margin = mp.mpf(6) - rest - T20k
    print(f"[mpmath 50dps] F32 NaCl @ 2.2900: rest={mp.nstr(rest, 20)} T20k={mp.nstr(T20k, 20)} margin={mp.nstr(margin, 20)}")

    # Also check exact sigma_dom(N=20000) for NaCl
    lo, hi = mp.mpf("2.288"), mp.mpf("2.291")
    for _ in range(80):
        mid = (lo + hi) / 2
        m = mp.mpf(6) - mp.fsum(r3[n] * mp.power(n, -mid) for n in range(2, 20001) if r3[n]) - tail_mp(mid, 20000)
        if m > 0:
            hi = mid
        else:
            lo = mid
    print(f"[mpmath 50dps] F32 NaCl exact sigma_dom(N=20000) = {mp.nstr(hi, 18)}")

    # 2) F33 NaCl fixed_slack for each s1 in [2.24, 2.25, 2.26, 2.27, 2.28]
    for s1_s in ["2.24", "2.25", "2.26", "2.27", "2.28"]:
        s1 = mp.mpf(s1_s)
        ms = mp.fsum(r3[n] * mp.power(n, -s1) for n in range(31, 4001) if r3[n])
        tl = tail_mp(s1, 4000)
        print(f"[mpmath 50dps] F33 NaCl s1={s1_s}: mid_sum={mp.nstr(ms, 18)} tail={mp.nstr(tl, 18)} slack={mp.nstr(ms+tl, 18)}")

    # 3) F32 col dominance check at 2.5300, 2.5305, 2.5310!
    a_col = col_exact(20000)
    print(f"[mpmath 50dps] col first terms: a(1)={a_col[1]}, a(2)={a_col[2]}, a(3)={a_col[3]}, a(4)={a_col[4]}")
    for s_s in ["2.5300", "2.5305", "2.5310", "2.5315"]:
        s = mp.mpf(s_s)
        # Wait: check n1 (smallest n with a_col[n] != 0)!
        n1 = next(n for n in range(1, 20001) if a_col[n] != 0)
        rest_c = mp.fsum(abs(a_col[n]) * mp.power(n, -s) for n in range(n1 + 1, 20001) if a_col[n] != 0)
        tl_c = tail_mp(s, 20000)
        mg_c = abs(a_col[n1]) * mp.power(n1, -s) - rest_c - tl_c
        print(f"[mpmath 50dps] F32 col @ {s_s}: n1={n1} |a(n1)|={abs(a_col[n1])} margin={mp.nstr(mg_c, 16)}")

    print(f"[mpmath 50dps] elapsed={time.time()-t0:.2f}s")


if __name__ == "__main__":
    main()
