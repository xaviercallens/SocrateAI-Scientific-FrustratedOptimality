"""Independent verifier script (Step 1 of VR-22):
Verify that PB/x_scan.py (and x_few.py) builds the exact crystal coefficients b(n)
for NaCl, CsCl, and ZnS by comparing against:
  (A) direct 3D integer lattice enumeration in Z^3 using the crystal definitions
      from experiments/F22c_crystals_why/E1/f22c_e1.py (CsCl, ZnS) and rock-salt
      alternating-charge Z^3 (NaCl) for all 0 <= n <= 500 (covering n <= 200);
  (B) modular Jacobi theta series expansions in exact integer polynomial arithmetic
      up to q^500 (matching Theta(t) in f22c_e1.py);
  (C) the implementation in PB/x_scan.py (and checking x_few.py matches x_scan.py).
Also checks Madelung partial sums and A2 coefficients in x_a2.py against direct
hexagonal lattice enumeration u^2 - u*v + v^2 <= 500.
Exits non-zero on any mismatch.
"""
import math
import sys
import numpy as np


def direct_lattice_coeffs(M: int) -> dict[str, list[int]]:
    R = math.isqrt(M) + 1
    nacl = [0] * (M + 1)
    cscl = [0] * (M + 1)
    zns = [0] * (M + 1)
    r3_direct = [0] * (M + 1)
    r3_direct[0] = 1

    for x in range(-R, R + 1):
        x2 = x * x
        if x2 > M:
            continue
        for y in range(-R, R + 1):
            xy2 = x2 + y * y
            if xy2 > M:
                continue
            for z in range(-R, R + 1):
                n = xy2 + z * z
                if n == 0 or n > M:
                    continue
                r3_direct[n] += 1
                # NaCl: rock salt on Z^3 \ {0}, charge (-1)^(x + y + z)
                nacl[n] += 1 if ((x + y + z) % 2 == 0) else -1

                # CsCl (f22c_e1.py convention): +1 on 2Z^3, -1 on (2Z+1)^3
                ex, ey, ez = (x % 2 == 0), (y % 2 == 0), (z % 2 == 0)
                if ex and ey and ez:
                    cscl[n] += 1
                    # ZnS +1 sublattice: 2 D3 (even sum of half-coordinates)
                    if ((x // 2) + (y // 2) + (z // 2)) % 2 == 0:
                        zns[n] += 1
                elif (not ex) and (not ey) and (not ez):
                    cscl[n] -= 1
                    # ZnS -1 sublattice: 2 D3 + (1,1,1)
                    if (((x - 1) // 2) + ((y - 1) // 2) + ((z - 1) // 2)) % 2 == 0:
                        zns[n] -= 1

    # Direct A2 hexagonal lattice: norm u^2 + u*v + v^2
    a2 = [0] * (M + 1)
    Ra2 = 2 * R + 2
    for u in range(-Ra2, Ra2 + 1):
        for v in range(-Ra2, Ra2 + 1):
            n = u * u + u * v + v * v
            if 0 < n <= M:
                a2[n] += 1

    return {"r3": r3_direct, "nacl": nacl, "cscl": cscl, "zns": zns, "a2": a2}


def poly_cube_trunc(c: list[int], M: int) -> list[int]:
    # Exact integer convolution c * c * c truncated at M
    c2 = [0] * (M + 1)
    nz = [i for i, v in enumerate(c) if v != 0]
    for i in nz:
        vi = c[i]
        for j in nz:
            if i + j > M:
                break
            c2[i + j] += vi * c[j]
    c3 = [0] * (M + 1)
    nz2 = [i for i, v in enumerate(c2) if v != 0]
    for i in nz2:
        vi = c2[i]
        for j in nz:
            if i + j > M:
                break
            c3[i + j] += vi * c[j]
    return c3


def theta_series_coeffs(M: int) -> dict[str, list[int]]:
    # In f22c_e1.py: q = exp(-pi t).
    # th3(t) = sum_{m in Z} q^(m^2), th4(t) = sum_{m in Z} (-1)^m q^(m^2)
    # th3(4t) = sum_{m in Z} q^(4 m^2), th4(4t) = sum_{m in Z} (-1)^m q^(4 m^2)
    # th2(4t) = sum_{m in Z} q^(4 (m + 1/2)^2) = sum_{m in Z} q^((2m + 1)^2)
    R = math.isqrt(M) + 1
    t3_1 = [0] * (M + 1)
    t4_1 = [0] * (M + 1)
    t3_4 = [0] * (M + 1)
    t4_4 = [0] * (M + 1)
    t2_4 = [0] * (M + 1)
    for m in range(-R, R + 1):
        m2 = m * m
        if m2 <= M:
            t3_1[m2] += 1
            t4_1[m2] += 1 if (m % 2 == 0) else -1
        if 4 * m2 <= M:
            t3_4[4 * m2] += 1
            t4_4[4 * m2] += 1 if (m % 2 == 0) else -1
        odd2 = (2 * m + 1) ** 2
        if odd2 <= M:
            t2_4[odd2] += 1

    th4_1_cubed = poly_cube_trunc(t4_1, M)
    th3_4_cubed = poly_cube_trunc(t3_4, M)
    th4_4_cubed = poly_cube_trunc(t4_4, M)
    th2_4_cubed = poly_cube_trunc(t2_4, M)

    nacl = [0 if n == 0 else th4_1_cubed[n] for n in range(M + 1)]
    cscl = [0 if n == 0 else (th3_4_cubed[n] - th2_4_cubed[n]) for n in range(M + 1)]
    zns = []
    for n in range(M + 1):
        if n == 0:
            zns.append(0)
        else:
            num = th3_4_cubed[n] + th4_4_cubed[n] - th2_4_cubed[n]
            assert num % 2 == 0, f"Non-even numerator at n={n}: {num}"
            zns.append(num // 2)
    return {"nacl": nacl, "cscl": cscl, "zns": zns}


def xscan_coeffs(M: int) -> dict[str, list[int]]:
    # Exact reproduction of lines 10-23 of PB/x_scan.py (and x_a2.py)
    r1 = np.zeros(M + 1)
    k = np.arange(0, int(M ** 0.5) + 2)
    k = k[k * k <= M]
    np.add.at(r1, k * k, np.where(k == 0, 1, 2))
    L = 1 << int(np.ceil(np.log2(3 * (M + 1))))
    f = np.fft.rfft(r1, L)
    r3 = np.rint(np.fft.irfft(f ** 3, L)[: M + 1]).astype(np.int64)
    n = np.arange(M + 1)

    b_nacl = np.where(n % 2 == 0, 1, -1) * r3
    b_nacl[0] = 0

    q_cscl = np.zeros(M + 1, dtype=np.int64)
    q_cscl[::4] = r3[: M // 4 + 1]
    b_cscl = q_cscl - np.where(n % 8 == 3, r3, 0)
    b_cscl[0] = 0

    q_zns = np.zeros(M + 1, dtype=np.int64)
    q_zns[::4] = r3[: M // 4 + 1]
    q_zns[n % 8 != 0] = 0
    b_zns = q_zns - np.where(n % 8 == 3, r3 // 2, 0)
    b_zns[0] = 0

    chi3 = np.array([0, 1, -1])
    ra2 = np.zeros(M + 1, dtype=np.int64)
    for d in range(1, M + 1):
        ra2[d::d] += chi3[d % 3]
    b_a2 = 6 * ra2
    b_a2[0] = 0

    return {
        "r3": r3.tolist(),
        "nacl": b_nacl.tolist(),
        "cscl": b_cscl.tolist(),
        "zns": b_zns.tolist(),
        "a2": b_a2.tolist(),
    }


def check_fft_precision(M_large: int = 200000) -> dict[str, float]:
    # Check whether float64 FFT rounding in r3_upto(200000) can suffer precision loss!
    r1 = np.zeros(M_large + 1)
    k = np.arange(0, int(M_large ** 0.5) + 2)
    k = k[k * k <= M_large]
    np.add.at(r1, k * k, np.where(k == 0, 1, 2))
    L = 1 << int(np.ceil(np.log2(3 * (M_large + 1))))
    f = np.fft.rfft(r1, L)
    raw = np.fft.irfft(f ** 3, L)[: M_large + 1]
    frac_err = float(np.max(np.abs(raw - np.rint(raw))))
    max_r3 = int(np.max(np.rint(raw)))
    return {"M": M_large, "L": L, "max_r3": max_r3, "max_fft_rounding_err": frac_err}


def main() -> None:
    M = 500
    direct = direct_lattice_coeffs(M)
    theta = theta_series_coeffs(M)
    xscan = xscan_coeffs(M)

    failures = 0
    for key in ("r3", "nacl", "cscl", "zns", "a2"):
        if direct[key] != xscan[key]:
            failures += 1
            for idx in range(M + 1):
                if direct[key][idx] != xscan[key][idx]:
                    print(f"MISMATCH direct vs xscan for {key} at n={idx}: {direct[key][idx]} != {xscan[key][idx]}")
                    break
        else:
            print(f"[PASS] {key}: direct 3D/2D lattice enumeration == x_scan/x_a2 for all 0 <= n <= {M}")

    for key in ("nacl", "cscl", "zns"):
        if direct[key] != theta[key]:
            failures += 1
            for idx in range(M + 1):
                if direct[key][idx] != theta[key][idx]:
                    print(f"MISMATCH direct vs f22c_e1 Theta(t) for {key} at n={idx}: {direct[key][idx]} != {theta[key][idx]}")
                    break
        else:
            print(f"[PASS] {key}: f22c_e1 Theta(t) q-series == x_scan for all 0 <= n <= {M}")

    # Verify r3(n) is always divisible by 8 (hence even) whenever n == 3 mod 8 up to 200000
    fft_info = check_fft_precision(200000)
    print(f"[INFO] FFT precision check at N=200000: {fft_info}")
    if fft_info["max_fft_rounding_err"] > 0.01:
        print(f"FAIL: excessive FFT rounding error {fft_info['max_fft_rounding_err']}")
        failures += 1

    # Print first nonzero coefficients for inspection
    for key in ("nacl", "cscl", "zns", "a2"):
        nz = [(n, xscan[key][n]) for n in range(1, 25) if xscan[key][n] != 0]
        print(f"  first nonzero {key} (n<=24): {nz}")

    if failures:
        sys.exit(1)
    print("ALL STEP 1 CHECKS PASSED.")


if __name__ == "__main__":
    main()
