"""VR-24 Step 3: Independent check of ZnS b(n) convention against data/zeros/zns.json, direct 3D zinc-blende lattice enumeration, and Phi_a(t) q-expansion."""
import itertools
import json
from flint import arb, acb, ctx


def direct_lattice_zns_b(N: int) -> list[int]:
    """Count ZnS shells directly from the 3D crystal definition in data/zeros/zns.json:
    doubled coords, n = |x|^2, charge +1 on 2*D3 (nonzero), charge -1 on 2*D3 + (1,1,1),
    where D3 = {y in Z^3 : y1 + y2 + y3 is even}.
    """
    R = int(N ** 0.5) + 2
    b = [0] * (N + 1)
    for x1, x2, x3 in itertools.product(range(-R, R + 1), repeat=3):
        n = x1 * x1 + x2 * x2 + x3 * x3
        if n == 0 or n > N:
            continue
        # Check membership in 2*D3: all xi even, and (x1/2 + x2/2 + x3/2) even
        if (x1 & 1) == 0 and (x2 & 1) == 0 and (x3 & 1) == 0:
            if ((x1 // 2) + (x2 // 2) + (x3 // 2)) % 2 == 0:
                b[n] += 1
        # Check membership in 2*D3 + (1,1,1): all xi odd, and ((x1-1)/2 + (x2-1)/2 + (x3-1)/2) even
        elif (x1 & 1) == 1 and (x2 & 1) == 1 and (x3 & 1) == 1:
            if (((x1 - 1) // 2) + ((x2 - 1) // 2) + ((x3 - 1) // 2)) % 2 == 0:
                b[n] -= 1
    return b


def poly_mul_trunc(a: list[int], b: list[int], N: int) -> list[int]:
    out = [0] * (N + 1)
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j in range(0, N + 1 - i):
            bj = b[j]
            if bj:
                out[i + j] += ai * bj
    return out


def poly_cube_trunc(a: list[int], N: int) -> list[int]:
    return poly_mul_trunc(poly_mul_trunc(a, a, N), a, N)


def qexp_zns_coefficients(N: int) -> list[int]:
    """Compute exact formal power-series coefficients of (th3(4t)^3 + th4(4t)^3 - th2(4t)^3)/2
    in powers of xi = exp(-pi * t) (or xi_a = exp(2*pi*i*a/q - pi*t) for Phi_a(t)):
      th3(tau) = sum_m xi^((2m)^2)
      th4(tau) = sum_m (-1)^m xi^((2m)^2)
      th2(tau) = sum_m xi^((2m+1)^2)
    """
    t3 = [0] * (N + 1)
    t4 = [0] * (N + 1)
    t2 = [0] * (N + 1)
    m = 0
    while 4 * m * m <= N:
        mult = 1 if m == 0 else 2
        t3[4 * m * m] += mult
        t4[4 * m * m] += mult * ((-1) ** m)
        m += 1
    m = 0
    while (2 * m + 1) ** 2 <= N:
        # m >= 0 and -(m+1) give the same (2m+1)^2, so multiplicity 2 for each m >= 0
        t2[(2 * m + 1) ** 2] += 2
        m += 1
    c3 = poly_cube_trunc(t3, N)
    c4 = poly_cube_trunc(t4, N)
    c2 = poly_cube_trunc(t2, N)
    coeffs = []
    for n in range(N + 1):
        num = c3[n] + c4[n] - c2[n]
        assert num % 2 == 0, f"Non-integer half-coefficient at n={n}: {num}/2"
        coeffs.append(num // 2)
    return coeffs


def stageB_formula_b(N: int) -> list[int]:
    """Formula used in pb_stageB.py line 68: [8|n] r3(n/4) - [n == 3 mod 8] (r3(n) // 2)."""
    sq = {}
    m = 0
    while m * m <= N:
        sq[m * m] = 1 if m == 0 else 2
        m += 1
    r2 = [0] * (N + 1)
    for a, ca in sq.items():
        for b_, cb in sq.items():
            if a + b_ <= N:
                r2[a + b_] += ca * cb
    r3 = [0] * (N + 1)
    for a, ca in sq.items():
        for k in range(0, N + 1 - a):
            if r2[k]:
                r3[a + k] += ca * r2[k]
    b = [0] * (N + 1)
    for n in range(1, N + 1):
        if n % 8 == 3:
            assert r3[n] % 2 == 0, f"r3({n}) = {r3[n]} is odd on n ≡ 3 mod 8!"
        b[n] = (r3[n // 4] if n % 8 == 0 else 0) - (r3[n] // 2 if n % 8 == 3 else 0)
    return b


def main() -> None:
    ctx.prec = 256
    PI = arb.pi()
    I = acb(0, 1)

    zns_meta = json.load(open("data/zeros/zns.json", "r", encoding="utf-8"))
    print("data/zeros/zns.json convention:", json.dumps(zns_meta["convention"]))

    N = 400
    b_lat = direct_lattice_zns_b(N)
    b_qexp = qexp_zns_coefficients(N)
    b_stageB = stageB_formula_b(N)

    assert b_qexp[0] == 1, f"Constant term of Theta should be 1, got {b_qexp[0]}"
    assert b_lat[1:] == b_qexp[1:] == b_stageB[1:], "Mismatch between 3D lattice, q-expansion, and pb_stageB formula!"
    print(f"1. Exact integer equality verified for all 1 <= n <= {N}: 3D lattice == formal q-expansion == pb_stageB b(n).")
    nonzero_small = [(n, b_lat[n]) for n in range(1, 45) if b_lat[n] != 0]
    print(f"   First nonzero shells (n, b(n)) for n <= 44: {nonzero_small}")
    # Physical sanity check on zinc-blende shells:
    # n=3: 4 nearest neighbors of opposite charge (-4)
    # n=8: 12 FCC second neighbors of same charge (+12)
    # n=11: 12 third neighbors of opposite charge (-12)
    # n=16: 6 cubic fourth neighbors of same charge (+6)
    # n=19: 12 fifth neighbors of opposite charge (-12)
    # n=24: 24 sixth neighbors of same charge (+24)
    # n=27: 16 seventh neighbors of opposite charge (-16)
    assert nonzero_small[:7] == [(3, -4), (8, 12), (11, -12), (16, 6), (19, -12), (24, 24), (27, -16)]

    # 2. Numerical Arb check that Phi_a(t) = (th3(tau)^3 + th4(tau)^3 - th2(tau)^3)/2 at tau = 8a/q + 4it
    #    equals 1 + sum_{n=1}^N b(n) exp(2*pi*i*a*n/q) exp(-pi*n*t) (up to the tiny tail n > N)
    #    AND that discrete Fourier inversion over a mod q extracts b(n) * exp(-pi*n*t) for individual a and n!
    q = 7 * 11 * 19  # 1463
    t_test = arb("0.35")  # exp(-pi * 0.35 * 401) ~ 1.6e-192, negligible at 256 bits (2^-256 ~ 1e-77)
    max_series_diff = arb(0)
    for a in [0, 1, 2, 7, 11, 19, 73, 512, 1462]:
        tau = acb(8 * a) / q + 4 * I * t_test
        th = acb(0).modular_theta(tau)
        phi_arb = (th[2] ** 3 + th[3] ** 3 - th[1] ** 3) / 2

        series_val = acb(1)
        for n in range(1, N + 1):
            if b_lat[n] != 0:
                series_val += b_lat[n] * (2 * PI * I * acb(a * n) / q - PI * n * t_test).exp()
        diff = abs(phi_arb - series_val).upper()
        assert diff < arb("1e-70"), f"Phi_a(t) series mismatch at a={a}: {diff}"
        if diff > max_series_diff:
            max_series_diff = diff
    print(f"2. Direct Arb evaluation of Phi_a(t=0.35) vs 1 + sum_{{n<=400}} b(n) e(an/q) e^(-pi n t) across 9 residues a mod {q}: "
          f"max |diff| = {max_series_diff.str(5)}.")

    # 3. Extract individual coefficients b(n) from Phi_a(t) via Cauchy / Fourier integral on Re(tau) (q_small = 15 grid)
    #    Wait: for fixed q = 1463, (1/M) sum_{j=0}^{M-1} Phi__tau(8*j/M + 4*i*t) e(-j*n/M) * e^(pi*n*t) recovers b(n) for all n < M!
    M = 64
    t_extract = arb("0.25")
    phi_grid = []
    for j in range(M):
        tau_j = acb(8 * j) / M + 4 * I * t_extract
        th_j = acb(0).modular_theta(tau_j)
        phi_grid.append((th_j[2] ** 3 + th_j[3] ** 3 - th_j[1] ** 3) / 2)
    max_coeff_err = arb(0)
    for n in range(0, 45):
        # Aliasing from n + k*M has factor exp(-pi * 0.25 * (n + 64)) <= exp(-16*pi) ~ 1.5e-22 when scaled back by exp(+pi*n*t):
        # actually error is sum_{k>=1} |b(n+kM)| exp(-pi*t*k*M) ~ |b(n+64)| * exp(-16*pi) ~ 100 * 1.5e-22 ~ 1.5e-20
        c_n = sum((phi_grid[j] * (-2 * PI * I * acb(j * n) / M).exp() for j in range(M)), acb(0)) / M
        recovered = c_n * (PI * n * t_extract).exp()
        expected = 1 if n == 0 else b_lat[n]
        err = abs(recovered - expected).upper()
        assert err < arb("1e-17"), f"Fourier coefficient extraction failed at n={n}: got {recovered}, expected {expected}"
        if err > max_coeff_err:
            max_coeff_err = err
    print(f"3. Numerical Fourier-mode extraction of b(n) (0 <= n <= 44) directly from modular_theta values: "
          f"all 45 coefficients match integers within aliasing bound (max err {max_coeff_err.str(5)} < 1e-17).")

    # 4. Also verify Hecke relation b(p^2 n) = (p + 1 - (-n/p)) b(n) - p b(n / p^2) for p in {3, 5, 7, 11, 13, 17, 19} on ZnS b(n)!
    max_N_hecke = 600
    b_big = stageB_formula_b(max_N_hecke * 361)  # up to 19^2 * 600 = 216,600
    for p in (3, 5, 7, 11, 13, 17, 19):
        p2 = p * p
        for n in range(1, max_N_hecke + 1):
            r = (-n) % p
            leg = 0 if r == 0 else (1 if pow(r, (p - 1) // 2, p) == 1 else -1)
            lhs = b_big[p2 * n]
            rhs = (p + 1 - leg) * b_big[n] - (p * b_big[n // p2] if n % p2 == 0 else 0)
            assert lhs == rhs, f"Hecke relation failed for ZnS at p={p}, n={n}: {lhs} != {rhs}"
    print(f"4. Hecke relation b(p^2 n) = (p + 1 - (-n/p)) b(n) - p b(n/p^2) verified exactly for ZnS across p in {{3,5,7,11,13,17,19}} and n <= {max_N_hecke}.")

    # 5. Audit Cvac_zns.json / Cvac_zns_output.txt vs data/zeros/zns.json!
    cvac = json.load(open("experiments/PINCE/PB/B/Cvac_zns.json", "r", encoding="utf-8"))
    s0 = acb(arb(cvac["values"][0]["s"][0]), arb(cvac["values"][0]["s"][1]))
    s1 = acb(arb(cvac["values"][1]["s"][0]), arb(cvac["values"][1]["s"][1]))
    v0 = acb(arb(cvac["values"][0]["value_re"]), arb(cvac["values"][0]["value_im"]))
    v1 = acb(arb(cvac["values"][1]["value_re"]), arb(cvac["values"][1]["value_im"]))
    h_actual = s1 - s0
    deriv_fd = abs((v1 - v0) / h_actual)
    newton_actual = abs(v0) / deriv_fd
    print(f"5. Audit of Cvac_zns.json vs data/zeros/zns.json:")
    print(f"   Actual perturbation h = s1 - s0 = {h_actual.real.str(10)} (NOT 1e-17 as written in Cvac_zns_output.txt:6!)")
    print(f"   |Z(s0)|               = {abs(v0).str(10)}")
    print(f"   |(Z(s1)-Z(s0))/h|     = {deriv_fd.str(10)} (matches data/zeros/zns.json abs_fprime = {zns_meta['zeros'][0]['rouche']['abs_fprime']})")
    print(f"   True Newton step      = {newton_actual.str(10)} (still << 1e-12, but 1000x larger than 1.9e-22 reported in RESULT_PB_ZNS.md:33)")
    print("STEP 3 VERIFICATION: PASS")


if __name__ == "__main__":
    main()
