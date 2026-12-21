"""Independent referee numerical verification script (pure mpmath, zero repository imports).

Checks:
1. Two-shell toy -6 + 12 * 2^(-s) = 0 (Remark 4), T2 = 2*pi/log(2) vs truncated rational
   T2_code = 9.0647202836 used in f37c.py/f40.py, and Table 2 / Figure 1 rounding of t/T2 - k.
2. Exact integer shell enumeration for NaCl, CsCl, ZnS up to N = 20000, non-Euler-product test,
   and dominance thresholds on the exact rational grid (1/2000)Z in 50-digit mpmath (including
   comparison with dom_coef.py's +1e-8 perturbation on |a(n1)|).
3. Independent high-precision mpmath evaluation of Z_NaCl, Z_CsCl, Z_ZnS and Z_{Z^3}
   (cross-checking Mellin-Jacobi-theta quadrature against termwise incomplete-gamma Ewald series):
   - Madelung constants and the sqrt(3) factor at s = 1/2 for CsCl and ZnS in doubled coordinates;
   - Rouche Lemma 11 check directly at the exact 15-digit decimal centres printed in Theorem 2;
   - Evaluation and root polishing of Z_NaCl at Table 2 zeros (k = 1, 14, 20);
   - Verification of genuine zeros of Z_NaCl with 1.52 < sigma < 1.55, 0 < t <= 200 omitted from Table 2;
   - Lower bound check along t = 16.1 * T2_code vs t = 16.1 * T2.
"""
import math
import time
import mpmath as mp


def enumerate_shells(N: int):
    r = math.isqrt(N)
    r3 = [0] * (N + 1)
    odd3 = [0] * (N + 1)
    a_nacl = [0] * (N + 1)
    a_cscl = [0] * (N + 1)
    a_zns = [0] * (N + 1)
    for x in range(-r, r + 1):
        x2 = x * x
        for y in range(-r, r + 1):
            xy2 = x2 + y * y
            if xy2 > N:
                continue
            zmax = math.isqrt(N - xy2)
            for z in range(-zmax, zmax + 1):
                n = xy2 + z * z
                if n == 0:
                    continue
                r3[n] += 1
                s = x + y + z
                a_nacl[n] += 1 if (s & 1) == 0 else -1
                if (x & 1) == 0 and (y & 1) == 0 and (z & 1) == 0:
                    a_cscl[n] += 1
                    if ((s // 2) & 1) == 0:
                        a_zns[n] += 1
                elif (x & 1) == 1 and (y & 1) == 1 and (z & 1) == 1:
                    odd3[n] += 1
                    a_cscl[n] -= 1
                    if (((s - 3) // 2) & 1) == 0:
                        a_zns[n] -= 1
    return r3, odd3, {"nacl": a_nacl, "cscl": a_cscl, "zns": a_zns}


def tau_bound(sigma, N: int):
    R = mp.sqrt(mp.mpf(N))
    h = mp.sqrt(mp.mpf(3)) / 2
    return (R / (R - h)) ** (2 * sigma) * 4 * mp.pi * (R - h) ** (3 - 2 * sigma) / (2 * sigma - 3)


def dominance_margin(a_list, sigma, N: int, eps_inflation: float = 0.0):
    nz = [(n, abs(a_list[n])) for n in range(1, N + 1) if a_list[n] != 0]
    n1, a1 = nz[0]
    eps = mp.mpf(str(eps_inflation)) if eps_inflation else mp.mpf(0)
    lead = (mp.mpf(a1) + eps) * mp.power(n1, -sigma)
    rest = mp.fsum((mp.mpf(an) + eps) * mp.power(n, -sigma) for n, an in nz[1:]) + tau_bound(sigma, N)
    return lead - rest


def jacobi_thetas_imag(u):
    q = mp.exp(-mp.pi * u)
    s3 = mp.mpf(1)
    s4 = mp.mpf(1)
    s2 = mp.mpf(0)
    tol = mp.mpf(2) ** (-mp.mp.prec - 20)
    m = 1
    while True:
        term = q ** (m * m)
        s3 += 2 * term
        s4 += -2 * term if (m & 1) else 2 * term
        if abs(term) < tol:
            break
        m += 1
    m = 0
    while True:
        term = 2 * (q ** ((mp.mpf(m) + mp.mpf("0.5")) ** 2))
        s2 += term
        if abs(term) < tol:
            break
        m += 1
    return s2, s3, s4


def Z_mellin_quad(kind: str, s):
    """Direct Mellin-Jacobi-theta quadrature (independent of Ewald incomplete gamma)."""
    s = mp.mpc(s)
    if kind == "nacl":
        def integrand(t):
            th2, _, th4 = jacobi_thetas_imag(t)
            return mp.power(t, s - 1) * (th4 ** 3 - 1) + mp.power(t, mp.mpf("0.5") - s) * (th2 ** 3)
        I = mp.quad(integrand, [1, 10, 70])
        lam = I - 1 / s
    elif kind == "z3":
        def integrand(t):
            _, th3, _ = jacobi_thetas_imag(t)
            return (mp.power(t, s - 1) + mp.power(t, mp.mpf("0.5") - s)) * (th3 ** 3 - 1)
        I = mp.quad(integrand, [1, 10, 70])
        lam = I - 1 / s - 1 / (mp.mpf("1.5") - s)
    elif kind == "cscl":
        def integrand(t):
            th2_4, th3_4, _ = jacobi_thetas_imag(4 * t)
            _, th3_q, th4_q = jacobi_thetas_imag(t / 4)
            direct_part = th3_4 ** 3 - th2_4 ** 3 - 1
            dual_part = mp.power(t / 4, mp.mpf("1.5")) * (th3_q ** 3 - th4_q ** 3)
            return mp.power(t, s - 1) * direct_part + mp.power(t, -s - 1) * dual_part
        I = mp.quad(integrand, [1, 12, 120])
        lam = I - 1 / s
    elif kind == "zns":
        def integrand(t):
            th2_4, th3_4, th4_4 = jacobi_thetas_imag(4 * t)
            th2_q, th3_q, th4_q = jacobi_thetas_imag(t / 4)
            direct_part = (th3_4 ** 3 + th4_4 ** 3 - th2_4 ** 3) / 2 - 1
            dual_part = mp.power(t / 4, mp.mpf("1.5")) * (th3_q ** 3 + th2_q ** 3 - th4_q ** 3) / 2
            return mp.power(t, s - 1) * direct_part + mp.power(t, -s - 1) * dual_part
        I = mp.quad(integrand, [1, 12, 150])
        lam = I - 1 / s
    else:
        raise ValueError(kind)
    return lam * mp.power(mp.pi, s) / mp.gamma(s)


def make_ewald_evaluators(r3, odd3, coefs):
    """Fast incomplete-gamma analytic continuation for NaCl, CsCl, ZnS, Z^3.
    For NaCl up to t=190 (|1/Gamma| ~ 4e129), cutoff n=135 gives exp(-135*pi) ~ 2.6e-184 -> error < 1e-53."""
    nacl_dir = [(n, coefs["nacl"][n]) for n in range(1, 136) if coefs["nacl"][n] != 0]
    nacl_dual = [(k, odd3[k]) for k in range(1, 541) if odd3[k] != 0]
    z3_dir = [(n, r3[n]) for n in range(1, 45) if r3[n] != 0]
    cscl_dir = [(n, coefs["cscl"][n]) for n in range(1, 45) if coefs["cscl"][n] != 0]
    cscl_dual = [(n, 2 * r3[n]) for n in range(1, 181, 2) if r3[n] != 0]
    zns_dir = [(n, coefs["zns"][n]) for n in range(1, 45) if coefs["zns"][n] != 0]
    zns_dual_16 = {}
    for n in range(1, 181, 2):
        if r3[n]:
            zns_dual_16[4 * n] = zns_dual_16.get(4 * n, 0) + r3[n]
    for k in range(1, 721):
        if odd3[k]:
            zns_dual_16[k] = zns_dual_16.get(k, 0) + mp.mpf(odd3[k]) / 2
    zns_dual = sorted(zns_dual_16.items())

    def eval_ewald(kind: str, s):
        s = mp.mpc(s)
        pi = mp.pi
        half3 = mp.mpf("1.5")
        if kind == "nacl":
            lam = -1 / s
            lam += mp.fsum(c * mp.power(pi * n, -s) * mp.gammainc(s, pi * n) for n, c in nacl_dir)
            lam += mp.fsum(c * mp.power(pi * k / 4, s - half3) * mp.gammainc(half3 - s, pi * k / 4) for k, c in nacl_dual)
        elif kind == "z3":
            lam = -1 / s - 1 / (half3 - s)
            lam += mp.fsum(
                c * (mp.power(pi * n, -s) * mp.gammainc(s, pi * n)
                     + mp.power(pi * n, s - half3) * mp.gammainc(half3 - s, pi * n))
                for n, c in z3_dir
            )
        elif kind == "cscl":
            lam = -1 / s
            lam += mp.fsum(c * mp.power(pi * n, -s) * mp.gammainc(s, pi * n) for n, c in cscl_dir)
            lam += mp.mpf("0.125") * mp.fsum(
                c * mp.power(pi * n / 4, s - half3) * mp.gammainc(half3 - s, pi * n / 4) for n, c in cscl_dual
            )
        elif kind == "zns":
            lam = -1 / s
            lam += mp.fsum(c * mp.power(pi * n, -s) * mp.gammainc(s, pi * n) for n, c in zns_dir)
            lam += mp.mpf("0.125") * mp.fsum(
                c * mp.power(pi * m / 16, s - half3) * mp.gammainc(half3 - s, pi * m / 16) for m, c in zns_dual
            )
        else:
            raise ValueError(kind)
        return lam * mp.power(pi, s) / mp.gamma(s)

    return eval_ewald


def main():
    t0 = time.time()
    mp.mp.dps = 60
    print("=== 1. TWO-SHELL TOY, T2 VS T2_CODE, AND TABLE 2 / FIGURE 1 OFFSETS ===")
    T2 = 2 * mp.pi / mp.log(2)
    T2_code = mp.mpf("90647202836") / mp.mpf("10000000000")
    print(f"T2 = 2*pi/log(2) = {mp.nstr(T2, 30)}")
    print(f"T2_code (f37c/f40)= {mp.nstr(T2_code, 30)}")
    print(f"T2 - T2_code      = {mp.nstr(T2 - T2_code, 12)}")
    print(f"16.1*(T2-T2_code) = {mp.nstr(mp.mpf('16.1') * (T2 - T2_code), 12)}")
    for k in (-1, 0, 1, 5, 14):
        s_toy = 1 + 1j * k * T2
        val = -6 + 12 * mp.power(2, -s_toy)
        print(f"  toy k={k:2d}: s = 1 + {k}*i*T2 -> |-6 + 12*2^(-s)| = {mp.nstr(abs(val), 6)}")

    scan_nacl_rows = [
        (1, "1.7520974460", "9.4164571198", "+0.039", "1.039"),
        (4, "1.6376605357", "36.2357704597", "-0.003", "3.997"),
        (5, "1.7018105985", "45.2832554638", "-0.004", "4.996"),
        (8, "1.6310704274", "72.0795373881", "-0.048", "7.952"),
        (10, "1.6538795876", "90.6637761244", "+0.002", "10.002"),
        (11, "1.6384179495", "99.8366072889", "+0.014", "11.014"),
        (14, "1.6498411415", "126.8904437554", "-0.002", "13.998"),
        (17, "1.6473574309", "154.1457170189", "+0.005", "17.005"),
        (20, "1.7502653595", "181.3262791857", "+0.003", "20.003"),
        (21, "1.6771769412", "190.1612531624", "-0.022", "20.978"),
    ]
    print("\nTable 2 & Figure 1 offset audit:")
    for k, sig_s, t_s, paper_off, fig_x in scan_nacl_rows:
        ratio = mp.mpf(t_s) / T2
        off = ratio - k
        off_round = f"{float(off):+.3f}"
        fig_round = f"{float(ratio):.3f}"
        flag = " <-- MISMATCH!" if (off_round != paper_off or fig_round != fig_x) else ""
        print(f"  k={k:2d}: exact t/T2-k = {mp.nstr(off, 10):>13s} -> {off_round} (paper {paper_off}), fig {fig_round} (paper {fig_x}){flag}")

    print("\n=== 2. SHELL COEFFICIENTS AND DOMINANCE THRESHOLDS (N = 20000, 50 dps) ===")
    mp.mp.dps = 50
    N = 20000
    r3, odd3, coefs = enumerate_shells(N)
    for name, arr in coefs.items():
        nz = [(n, arr[n]) for n in range(1, 20) if arr[n] != 0]
        max_violation = max(abs(arr[n]) - r3[n] for n in range(1, N + 1))
        print(f"  {name}: a(1)={arr[1]}, first nonzero shells (n<20)={nz[:5]}, max(|a(n)|-r3(n))={max_violation}")
    a_norm = lambda n: mp.mpf(coefs["nacl"][n]) / mp.mpf(coefs["nacl"][1])
    print(f"  NaCl normalized tilde_a(2)*tilde_a(3) = {a_norm(2)*a_norm(3)} vs tilde_a(6) = {a_norm(6)} (non-multiplicative)")

    grid_claims = [("nacl", 4580), ("cscl", 4726), ("zns", 4413)]
    for name, k_claim in grid_claims:
        s_prev = mp.mpf(k_claim - 1) / 2000
        s_curr = mp.mpf(k_claim) / 2000
        m_prev_exact = dominance_margin(coefs[name], s_prev, N, 0.0)
        m_curr_exact = dominance_margin(coefs[name], s_curr, N, 0.0)
        m_curr_infl = dominance_margin(coefs[name], s_curr, N, 1e-8)
        print(f"  {name}:")
        print(f"    at (k-1)/2000 = {float(s_prev):.4f}: exact margin = {mp.nstr(m_prev_exact, 10)}")
        print(f"    at     k/2000 = {float(s_curr):.4f}: exact margin = {mp.nstr(m_curr_exact, 10)} (with +1e-8 inflation: {mp.nstr(m_curr_infl, 10)})")

    print("\n=== 3. MELLIN-THETA VS EWALD CROSS-CHECK, MADELUNG, THEOREM 2 ROUCHE ===")
    Z_ewald = make_ewald_evaluators(r3, odd3, coefs)
    mp.mp.dps = 28
    for kind in ("nacl", "cscl", "zns", "z3"):
        s_test = mp.mpc("1.8", "3.5")
        diff = abs(Z_ewald(kind, s_test) - Z_mellin_quad(kind, s_test))
        print(f"  cross-check {kind:4s} at 1.8+3.5i: |Ewald - MellinQuad| = {mp.nstr(diff, 5)}")

    mp.mp.dps = 40
    z_nacl_half = Z_ewald("nacl", mp.mpf("0.5"))
    z_cscl_half = Z_ewald("cscl", mp.mpf("0.5"))
    z_zns_half = Z_ewald("zns", mp.mpf("0.5"))
    print(f"  Z_NaCl(1/2) = {mp.nstr(z_nacl_half.real, 22)}  (-Z = {mp.nstr(-z_nacl_half.real, 22)})")
    print(f"  Z_CsCl(1/2) = {mp.nstr(z_cscl_half.real, 22)}  (-sqrt(3)*Z = {mp.nstr(-mp.sqrt(3)*z_cscl_half.real, 22)})")
    print(f"  Z_ZnS(1/2)  = {mp.nstr(z_zns_half.real, 22)}  (-sqrt(3)*Z = {mp.nstr(-mp.sqrt(3)*z_zns_half.real, 22)})")

    print("\nRouche Lemma 11 evaluated directly at the EXACT 15-digit decimal centres printed in Theorem 2:")
    mp.mp.dps = 55
    R_b = mp.mpf("0.2")
    r_d = mp.mpf("1e-8")
    e_d = mp.mpf("1e-10")
    thm2_centres = [
        ("nacl", "1.75209738616538", "9.41645709877172"),
        ("zns", "1.76173161316177", "12.3044394673752"),
        ("cscl", "1.85488414074901", "45.3097119638443"),
    ]
    for kind, re_s, im_s in thm2_centres:
        c = mp.mpc(mp.mpf(re_s), mp.mpf(im_s))
        M_val = Z_ewald("z3", c.real - R_b).real
        zc = Z_ewald(kind, c)
        D_val = (Z_ewald(kind, c + e_d) - Z_ewald(kind, c - e_d)) / (2 * e_d)
        delta = (e_d ** 2) * M_val / ((R_b - e_d) ** 3)
        lhs = abs(zc) + M_val * (r_d ** 2) / (R_b * (R_b - r_d)) + r_d * delta
        rhs = (abs(D_val) - delta) * r_d
        root_exact = mp.findroot(lambda z: Z_ewald(kind, z), c)
        print(f"  {kind:4s} at {re_s} + {im_s}i:")
        print(f"    |Z(c_printed)| = {mp.nstr(abs(zc), 8)}, |root - c_printed| = {mp.nstr(abs(root_exact - c), 6)}, |D| = {mp.nstr(abs(D_val), 10)}, M = {mp.nstr(M_val, 8)}")
        print(f"    Lemma 11 at c_printed: lhs = {mp.nstr(lhs, 8)} < rhs = {mp.nstr(rhs, 8)} -> {lhs < rhs}")

    def secant_polish(f, z0, steps=6):
        z_prev = z0 + mp.mpc("1e-7", "1e-7")
        f_prev = f(z_prev)
        z_cur = z0
        for _ in range(steps):
            f_cur = f(z_cur)
            if abs(f_cur) < mp.mpf("1e-35") or f_cur == f_prev:
                return z_cur, f_cur
            z_next = z_cur - f_cur * (z_cur - z_prev) / (f_cur - f_prev)
            z_prev, f_prev, z_cur = z_cur, f_cur, z_next
        return z_cur, f(z_cur)

    print("\n=== 4. TABLE 2 UNCERTIFIED ZEROS AND OMITTED ZEROS IN 1.52 < sigma < 1.55 (165 dps) ===")
    mp.mp.dps = 165
    for label, re_s, im_s in [
        ("k=14 (in R, out-of-sample)", "1.6498411415", "126.8904437554"),
        ("k=20 (above R, uncertified)", "1.7502653595", "181.3262791857"),
    ]:
        c0 = mp.mpc(mp.mpf(re_s), mp.mpf(im_s))
        v0 = Z_ewald("nacl", c0)
        root, vr = secant_polish(lambda z: Z_ewald("nacl", z), c0, steps=5)
        off = root.imag / T2 - (14 if "14" in label else 20)
        print(f"  {label}: |Z(scan_pt)| = {mp.nstr(abs(v0), 6)}; true root = {mp.nstr(root.real, 18)} + {mp.nstr(root.imag, 18)}i, t/T2-k = {mp.nstr(off, 8)}, |Z|={mp.nstr(abs(vr), 4)}")

    print("\nGenuine zeros of Z_NaCl with 1.52 < sigma < 1.55 and 0 < t <= 200 omitted from Table 2:")
    omitted_candidates = [
        (9, "1.5397460978626727", "81.26235791890308"),
        (16, "1.5357849028678725", "145.0871429259197"),
        (19, "1.539114026591127", "172.1293821250958"),
    ]
    for k, re_s, im_s in omitted_candidates:
        c0 = mp.mpc(mp.mpf(re_s), mp.mpf(im_s))
        root, vr = secant_polish(lambda z: Z_ewald("nacl", z), c0, steps=7)
        off = root.imag / T2 - k
        print(f"  k={k:2d}: TRUE ZERO at sigma = {mp.nstr(root.real, 16)}, t = {mp.nstr(root.imag, 16)}, t/T2-{k} = {mp.nstr(off, 6)}, |Z| = {mp.nstr(abs(vr), 4)}")

    print("\n=== 5. TOP EDGE COLLAR CHECK AT t = 16.1 * T2_code (sigma in [1.55, 2.30]) ===")
    t_edge = mp.mpf("16.1") * T2_code
    min_abs = min(abs(Z_ewald("nacl", mp.mpc(mp.mpf(i) / 100, t_edge))) for i in range(155, 231, 5))
    M_151 = float(Z_ewald("z3", mp.mpf("1.51")).real)
    max_drift = (M_151 / 0.04) * float(mp.mpf("16.1") * (T2 - T2_code))
    print(f"  min |Z_NaCl(sigma + i*16.1*T2_code)| on 0.05 grid = {mp.nstr(min_abs, 8)} vs Cauchy drift bound <= {max_drift:.4e}")
    print(f"\nElapsed: {time.time() - t0:.2f} s")


if __name__ == "__main__":
    main()
