#!/usr/bin/env python3
"""Step 6 independent verification of h115.py (perovskite) and three rows of h123.py
(kagome q=0, uncharged D4, CuO2 from Cu) (Gemini 4 Carbon).

Does NOT import round5_lib, round6_lib, round10_lib, or any script under review.
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

from flint import fmpz_poly

VDIR = Path(__file__).resolve().parent


def verify_perovskite(nmax: int = 400) -> dict:
    """Direct 3D site enumeration of ideal cubic ABO3 perovskite in doubled coordinates for 1 <= n <= nmax.
    A (+2) at (0,0,0) mod 2; B (+4) at (1,1,1) mod 2; O (-2) at (1,1,0), (1,0,1), (0,1,1) mod 2.
    """
    r = math.isqrt(nmax)

    def q_perov(x: int, y: int, z: int) -> int:
        odd_cnt = (x & 1) + (y & 1) + (z & 1)
        if odd_cnt == 0:
            return 2
        if odd_cnt == 3:
            return 4
        if odd_cnt == 2:
            return -2
        return 0

    sites = {
        "A_000": (0, 0, 0),
        "B_111": (1, 1, 1),
        "O_110": (1, 1, 0),
        "O_101": (1, 0, 1),
        "O_011": (0, 1, 1),
    }
    b = {name: [0] * (nmax + 1) for name in sites}
    a_col = [0] * (nmax + 1)
    a_nacl = [0] * (nmax + 1)

    for dx in range(-r, r + 1):
        dx2 = dx * dx
        for dy in range(-r, r + 1):
            xy = dx2 + dy * dy
            if xy > nmax:
                continue
            mz = math.isqrt(nmax - xy)
            for dz in range(-mz, mz + 1):
                n = xy + dz * dz
                if n == 0:
                    continue
                a_col[n] += -1 if ((dx + dy) & 1) else 1
                a_nacl[n] += -1 if ((dx + dy + dz) & 1) else 1
                for name, (x0, y0, z0) in sites.items():
                    b[name][n] += q_perov(x0, y0, z0) * q_perov(x0 + dx, y0 + dy, z0 + dz)

    ok_100 = all(
        b["A_000"][n] == 6 * a_col[n] - 2 * a_nacl[n]
        and b["B_111"][n] == 12 * a_col[n] + 4 * a_nacl[n]
        and b["O_110"][n] == 2 * a_col[n] + 2 * a_nacl[n]
        for n in range(1, 101)
    )
    ok_400 = all(
        b["A_000"][n] == 6 * a_col[n] - 2 * a_nacl[n]
        and b["B_111"][n] == 12 * a_col[n] + 4 * a_nacl[n]
        and b["O_110"][n] == 2 * a_col[n] + 2 * a_nacl[n]
        for n in range(1, nmax + 1)
    )
    all_three_O_equal = b["O_110"] == b["O_101"] == b["O_011"]

    # Independent check of generating function 4 * theta_4(q)^2 * theta_3(q^4) - 4 via fmpz_poly
    t4 = [0] * (nmax + 1)
    t3_q4 = [0] * (nmax + 1)
    for k in range(-r, r + 1):
        if k * k <= nmax:
            t4[k * k] += -1 if (k & 1) else 1
        if 4 * k * k <= nmax:
            t3_q4[4 * k * k] += 1
    gen_poly = 4 * (fmpz_poly(t4) * fmpz_poly(t4) * fmpz_poly(t3_q4))
    gen_ok = all(int(gen_poly[n]) == b["O_110"][n] for n in range(1, nmax + 1))

    return {
        "range_checked": nmax,
        "identities_hold_1_to_100": ok_100,
        "identities_hold_1_to_400": ok_400,
        "all_three_oxygen_sites_equal": all_three_O_equal,
        "theta_identity_for_b_O_holds_1_to_400": gen_ok,
        "b_A_1_to_8": b["A_000"][1:9],
        "b_B_1_to_8": b["B_111"][1:9],
        "b_O_1_to_8": b["O_110"][1:9],
    }


def verify_three_solvable_rows(nmax: int = 200) -> dict:
    """Direct lattice enumeration of the first 200 coefficients and Dirichlet factor check for:
      1. kagome q = 0 (n <= 200 on A_2 minus 2*A_2 coset),
      2. uncharged D4 (m <= 200, norm 2m, by direct 4D enumeration over Z^4!),
      3. CuO2 from Cu (n <= 200 on Lieb lattice in Z^2).
    """
    # Base Euler-product arithmetic sequences e3, e4, sigma_1
    e3 = [0] * (nmax + 1)  # sum_{d|n} chi_-3(d)
    e4 = [0] * (nmax + 1)  # sum_{d|n} chi_-4(d)
    s1 = [0] * (nmax + 1)  # sum_{d|n} d
    for d in range(1, nmax + 1):
        c3 = (0, 1, -1)[d % 3]
        c4 = (0, 1, 0, -1)[d % 4]
        for k in range(d, nmax + 1, d):
            e3[k] += c3
            e4[k] += c4
            s1[k] += d

    # 1. Kagome q = 0 from site c1 = (1, 0) on A2 (norm u^2 + u*v + v^2)
    # Sites present in A2: (x, y) mod 2 in {(1,0), (0,1), (1,1)}; (0,0) mod 2 is vacant hexagon center.
    # Displacements (du, dv) from c1 = (1, 0) land on site (1 + du, dv) mod 2:
    #   - if (1+du, dv) == (0, 0) mod 2: vacant (weight 0)
    #   - if (1+du, dv) == (1, 0) mod 2: same sublattice c1 (120-deg dot product = +1)
    #   - if (1+du, dv) in {(0,1), (1,1)} mod 2: other two sublattices (cos 120 deg = -1/2)
    kag = [Fraction(0)] * (nmax + 1)
    lim_a2 = math.isqrt(4 * nmax // 3) + 2
    for du in range(-lim_a2, lim_a2 + 1):
        for dv in range(-lim_a2, lim_a2 + 1):
            n = du * du + du * dv + dv * dv
            if 0 < n <= nmax:
                site = ((1 + du) & 1, dv & 1)
                if site == (0, 0):
                    continue
                kag[n] += Fraction(1) if site == (1, 0) else Fraction(-1, 2)

    # Factor N_kag(X) = -2 + 8 X^2 at prime p = 2 over Euler product sum e3(n) n^(-s)
    kag_factor_ok = all(
        kag[n] == -2 * e3[n] + (8 * e3[n // 4] if n % 4 == 0 else 0)
        for n in range(1, nmax + 1)
    )
    kag_nz = [(n, str(kag[n])) for n in range(1, nmax + 1) if kag[n] != 0][:4]

    # 2. Uncharged D4 (variable m, norm 2m) by literal 4D enumeration over Z^4!
    # D4 = {(x1, x2, x3, x4) in Z^4 : (x1 + x2 + x3 + x4) % 2 == 0}, norm = x1^2+x2^2+x3^2+x4^2 = 2m <= 2*nmax
    d4 = [0] * (nmax + 1)
    lim_d4 = math.isqrt(2 * nmax)
    rng = range(-lim_d4, lim_d4 + 1)
    for x1 in rng:
        s_1 = x1 * x1
        for x2 in rng:
            s_12 = s_1 + x2 * x2
            if s_12 > 2 * nmax:
                continue
            for x3 in rng:
                s_123 = s_12 + x3 * x3
                if s_123 > 2 * nmax:
                    continue
                rem = 2 * nmax - s_123
                mx4 = math.isqrt(rem)
                for x4 in range(-mx4, mx4 + 1):
                    if ((x1 + x2 + x3 + x4) & 1) == 0:
                        norm = s_123 + x4 * x4
                        if norm > 0:
                            assert norm % 2 == 0
                            d4[norm // 2] += 1

    # Factor N_D4(X) = 24 - 48 X at prime p = 2 over Euler product sum sigma_1(m) m^(-s)
    d4_factor_ok = all(
        d4[m] == 24 * s1[m] - (48 * s1[m // 2] if m % 2 == 0 else 0)
        for m in range(1, nmax + 1)
    )
    d4_nz = [(m, str(d4[m])) for m in range(1, nmax + 1) if d4[m] != 0][:4]

    # 3. CuO2 from Cu (Lieb lattice in doubled coordinates on Z^2):
    # Cu (+2) at (even, even), O (-1) at (even, odd) and (odd, even), vacant (0) at (odd, odd).
    # From Cu at (0, 0), pair product q_Cu * q(x, y) is +4 on (even, even), -2 on mixed parity, 0 on (odd, odd).
    cuo2 = [0] * (nmax + 1)
    lim_z2 = math.isqrt(nmax)
    for x in range(-lim_z2, lim_z2 + 1):
        for y in range(-lim_z2, lim_z2 + 1):
            n = x * x + y * y
            if 0 < n <= nmax:
                px, py = x & 1, y & 1
                if px == 0 and py == 0:
                    cuo2[n] += 4
                elif px != py:
                    cuo2[n] += -2

    # Factor N_CuO2(X) = -8 + 8 X + 16 X^2 at prime p = 2 over Euler product sum e4(n) n^(-s)
    cuo2_factor_ok = all(
        cuo2[n]
        == -8 * e4[n]
        + (8 * e4[n // 2] if n % 2 == 0 else 0)
        + (16 * e4[n // 4] if n % 4 == 0 else 0)
        for n in range(1, nmax + 1)
    )
    cuo2_nz = [(n, str(cuo2[n])) for n in range(1, nmax + 1) if cuo2[n] != 0][:4]

    return {
        "range_checked": nmax,
        "kagome_q0": {
            "factor_p": 2,
            "factor_N_X": "-2 + 8 X^2",
            "roots": ["1/2", "-1/2"],
            "identity_holds_1_to_200": kag_factor_ok,
            "first_nonzero_shells": kag_nz,
            "two_layer_agrees": False,
            "reason": "n1=1, n2=3 => n2/n1 = 3 is not a power of p=2 (irrational period ratio ln 2 / ln 3)",
        },
        "uncharged_D4": {
            "factor_p": 2,
            "factor_N_X": "24 - 48 X",
            "roots": ["1/2"],
            "identity_holds_1_to_200": d4_factor_ok,
            "first_nonzero_shells": d4_nz,
            "two_layer_agrees": False,
            "reason": "n1=1, n2=2 (p=2), but a(1)=24 and a(2)=24 have the same sign, so two-layer rule shifts to odd multiples of pi/ln 2 while root 1/2 > 0 gives even multiples",
        },
        "CuO2_from_Cu": {
            "factor_p": 2,
            "factor_N_X": "-8 + 8 X + 16 X^2 = 16 (X - 1/2)(X + 1)",
            "roots": ["1/2", "-1"],
            "identity_holds_1_to_200": cuo2_factor_ok,
            "first_nonzero_shells": cuo2_nz,
            "two_layer_agrees": True,
            "reason": "n1=1, n2=4 = 2^2 with opposite signs (-8, +16) => two-layer rule gives multiples of 2*pi/ln 4 = pi/ln 2 (classes 0 and 1 mod 2), matching union of roots +1/2 (class 0) and -1 (class 1)",
        },
    }


def main() -> None:
    perov = verify_perovskite(400)
    h123_three = verify_three_solvable_rows(200)
    out = {"perovskite_h115": perov, "solvable_three_rows_h123": h123_three}
    print(json.dumps(out, indent=2))
    assert perov["identities_hold_1_to_100"] and perov["identities_hold_1_to_400"]
    assert perov["all_three_oxygen_sites_equal"] and perov["theta_identity_for_b_O_holds_1_to_400"]
    assert h123_three["kagome_q0"]["identity_holds_1_to_200"]
    assert h123_three["uncharged_D4"]["identity_holds_1_to_200"]
    assert h123_three["CuO2_from_Cu"]["identity_holds_1_to_200"]
    (VDIR / "step6_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
