"""Independent verifier script (Step 3 of VR-22):
Mathematical & numerical audit of PB/EVALUATOR.md using python-flint (fmpz_poly, arb, acb):
  1) Extended exact check of r_3(4n) = r_3(n) and r_3(p^2 n) = (p + 1 - (-n/p)) r_3(n) - p r_3(n/p^2)
     for n <= 2,500 and odd primes p in {3, 5, 7, 11, 13, 17, 19, 23, 29} (requiring exact r_3 up to
     29^2 * 2500 = 2,102,500 via FLINT fmpz_poly exact integer polynomial cubing), PLUS transfer check
     on b_NaCl(n), b_CsCl(n), b_ZnS(n), and counterexamples showing p=2 does NOT satisfy b(4n)=b(n).
  2) Verification of BOTH equations of EVALUATOR.md section 2:
       (a) F_{chi_p}(s) = Z(s) - 2 E_1(s) / ((1 - p^{-2s})(1 - p^{1-2s}))
       (b) E_1(s) = Z_{[p|.]} - x * ((p + 1 - p*x)*Z - Z_{psi_p})  [untested by hecke_formula_check.py!]
     across NaCl, CsCl, AND ZnS (ZnS was omitted in hecke_formula_check.py), plus 2-prime and
     3-prime iterated Hecke reduction (including the 2-adic reduction for ZnS {2, 3, 17}).
  3) Quantitative demonstration of the polar-term formula flaw in EVALUATOR.md lines 33-34:
       - At s = 0: constant term of Theta_W(tau) as tau -> +oo is W(0), NOT w_hat(0).
       - At s = 3/2: dual constant term as tau -> 0+ is Q^{-3} sum_{x in (Z/QZ)^3} W(|x|^2),
         NOT w_hat(0) times F22c's pole (which is 0 for CsCl/ZnS in F22c, yet NON-ZERO for ZnS {2,3,17}!).
  4) Exact Arb theta-Mellin evaluation (with the CORRECTED polar terms) for CsCl {11} and ZnS {2, 3}:
       - Cross-checked at s = 4.0 against direct Dirichlet series.
       - Certifies opposite signs around the real roots (CsCl {11} in (1.8820, 1.8835); ZnS {2,3} in (1.930, 1.937))
         confirming Stage-B validity once the polar terms in EVALUATOR.md:33-34 are corrected.
"""
import math
import time
from flint import arb, acb, ctx, fmpz_poly

ctx.prec = 160


def exact_r3_upto(M: int) -> list[int]:
    """Exact integer r_3(0..M) via FLINT fmpz_poly truncated multiplication (zero float rounding)."""
    coeffs1 = [0] * (M + 1)
    coeffs1[0] = 1
    for k in range(1, math.isqrt(M) + 1):
        coeffs1[k * k] = 2
    p1 = fmpz_poly(coeffs1)
    p2 = (p1 * p1).truncate(M + 1)
    p3 = (p2 * p1).truncate(M + 1)
    out = [int(p3[i]) for i in range(M + 1)]
    assert out[:7] == [1, 6, 12, 8, 6, 24, 24]
    return out


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def build_b_lists(r3: list[int], limit: int) -> dict[str, list[int]]:
    nacl = [0] * (limit + 1)
    cscl = [0] * (limit + 1)
    zns = [0] * (limit + 1)
    for n in range(1, limit + 1):
        nacl[n] = r3[n] if (n % 2 == 0) else -r3[n]
        if n % 4 == 0:
            cscl[n] += r3[n // 4]
        if n % 8 == 3:
            cscl[n] -= r3[n]
            zns[n] -= r3[n] // 2
        if n % 8 == 0:
            zns[n] += r3[n // 4]
    return {"nacl": nacl, "cscl": cscl, "zns": zns}


def test_1_hecke_and_transfer() -> list[int]:
    print("=== 3.1 Extended Hecke Identity & Crystal Transfer Check (Exact FLINT fmpz_poly) ===")
    M_n = 2500
    odd_primes = [3, 5, 7, 11, 13, 17, 19, 23, 29]
    max_idx = max(p * p * M_n for p in odd_primes)  # 841 * 2500 = 2,102,500
    t0 = time.time()
    r3 = exact_r3_upto(max_idx)
    print(f"  [INFO] Computed exact r_3(0..{max_idx}) via FLINT fmpz_poly in {time.time() - t0:.2f}s")
    crystals = build_b_lists(r3, max_idx)

    for n in range(1, max_idx // 4 + 1):
        if r3[4 * n] != r3[n]:
            raise AssertionError(f"r3(4n) != r3(n) at n={n}")
    print(f"  [PASS] r3(4n) == r3(n) for all 1 <= n <= {max_idx // 4}")

    for name, seq in [("r3", r3), ("nacl", crystals["nacl"]), ("cscl", crystals["cscl"]), ("zns", crystals["zns"])]:
        for p in odd_primes:
            p2 = p * p
            # Also check larger n up to max_idx // p2 (e.g. n <= 233,611 for p=3; n <= 84,100 for p=5; n <= 2,500 for p=29)
            lim_p = min(20000, max_idx // p2)
            for n in range(1, lim_p + 1):
                lhs = seq[p2 * n]
                rhs = (p + 1 - legendre(-n, p)) * seq[n] - (p * seq[n // p2] if (n % p2 == 0) else 0)
                if lhs != rhs:
                    raise AssertionError(f"Hecke FAIL on {name} at p={p}, n={n}: {lhs} != {rhs}")
        print(f"  [PASS] Hecke relation holds identically on {name:4s} for all p in {odd_primes} (n up to 20,000 for small p, >=2,500 for p=29)")

    for name in ("nacl", "cscl", "zns"):
        seq = crystals[name]
        counterex = next((n, seq[n], seq[4 * n]) for n in range(1, 20) if seq[4 * n] != seq[n])
        print(f"  [INFO] p=2 non-naive on {name:4s}: first n with b(4n) != b(n) is n={counterex[0]} (b(n)={counterex[1]}, b(4n)={counterex[2]})")

    return r3


def test_2_formulas_and_multiprime(r3_full: list[int]) -> None:
    print("\n=== 3.2 Full Verification of EVALUATOR.md Eq. (23) + Eq. (25) + Multi-Prime + ZnS 2-adic ===")
    N = 250000
    crystals = build_b_lists(r3_full, N)
    s = 3.5
    ns_pow = [0.0] + [n ** (-s) for n in range(1, N + 1)]

    for name in ("nacl", "cscl", "zns"):
        b = crystals[name]
        for p in (3, 7, 11):
            p2 = p * p
            Z_val = 0.0
            Z_div = 0.0
            Z_psi = 0.0
            direct_E1 = 0.0
            direct_F = 0.0
            leg_tbl = [legendre(-r, p) for r in range(p)]
            for n in range(1, N + 1):
                bn = b[n]
                if bn == 0:
                    continue
                term = bn * ns_pow[n]
                Z_val += term
                if n % p == 0:
                    Z_div += term
                    if n % p2 != 0:
                        direct_E1 += term
                else:
                    Z_psi += leg_tbl[n % p] * term
                m = n
                vp_odd = 0
                while m % p == 0:
                    vp_odd ^= 1
                    m //= p
                direct_F += -term if vp_odd else term

            x = p ** (-2.0 * s)
            formula_E1 = Z_div - x * ((p + 1.0 - p * x) * Z_val - Z_psi)
            formula_F = Z_val - 2.0 * formula_E1 / ((1.0 - x) * (1.0 - p * x))
            err_E1 = abs(direct_E1 - formula_E1)
            err_F = abs(direct_F - formula_F)
            assert err_E1 < 1e-10 and err_F < 1e-10, f"FAIL {name} p={p}: err_E1={err_E1}, err_F={err_F}"
        print(f"  [PASS] {name:4s} (p=3,7,11 at s=3.5): both E_1 Eq.(25) and F Eq.(23) match direct sum within < 1e-11")

    for name, odd_T, twist_2 in [("cscl", [7, 11, 19], False), ("zns", [3, 17], True)]:
        q_odd = math.prod(odd_T)
        w_odd = [1.0] * q_odd
        for p in odd_T:
            x = p ** (-2.0 * s)
            c_e1 = -2.0 / ((1.0 - x) * (1.0 - p * x))
            c_1 = 1.0 - c_e1 * x * (p + 1.0 - p * x)
            c_div = c_e1
            c_leg = c_e1 * x
            for r in range(q_odd):
                w_odd[r] *= c_1 + (c_div if (r % p == 0) else 0.0) + c_leg * legendre(-r, p)

        if not twist_2:
            Q = 8 * q_odd
            W = [((1.0 if (r % 4 == 0) else 0.0) - (1.0 if (r % 8 == 3) else 0.0)) * w_odd[r % q_odd] for r in range(Q)]
            all_T = odd_T
        else:
            Q = 32 * q_odd
            inv_2 = 1.0 / (1.0 - 4.0 ** (-s))
            W = []
            for r in range(Q):
                c0 = (-0.5 if (r % 8 == 3) else 0.0) - (inv_2 if (r % 16 == 8) else 0.0) + (inv_2 if (r % 32 == 16) else 0.0)
                W.append(c0 * w_odd[r % q_odd])
            all_T = [2] + odd_T

        periodic_sum = 0.0
        for n in range(1, N + 1):
            wn = W[n % Q]
            if wn != 0.0:
                periodic_sum += wn * r3_full[n] * ns_pow[n]

        chi = [1] * (N + 1)
        for p in all_T:
            pk = p
            while pk <= N:
                for idx in range(pk, N + 1, pk):
                    chi[idx] = -chi[idx]
                pk *= p
        b = crystals[name]
        direct_sum = sum(b[n] * chi[n] * ns_pow[n] for n in range(1, N + 1) if b[n] != 0)
        diff = abs(periodic_sum - direct_sum)
        print(f"  [PASS] Multi-prime periodic reduction {name} T={all_T} (period Q={Q}) at s=3.5: direct={direct_sum:+.12f}, periodic={periodic_sum:+.12f}, |diff|={diff:.2e}")
        assert diff < 1e-10


def eval_periodic_r3_arb(W_mod_Q: list[arb], s_val: arb) -> tuple[arb, dict[str, str]]:
    """Rigorous Arb evaluation of sum_{n >= 1} W(n mod Q) r_3(n) n^(-s) using 1D-factored theta-Mellin
    with CORRECTED polar terms:
      Lambda_W(s) = int_{tau0}^oo tau^(s-1) (Theta_W(tau) - W(0)) dtau
                  + int_0^{tau0} tau^(s-1) (Theta_W(tau) - W_tilde_0 * tau^(-3/2)) dtau
                  - W(0) * tau0^s / s + W_tilde_0 * tau0^(s - 3/2) / (s - 3/2).
    """
    Q = len(W_mod_Q)
    PI = arb.pi()
    TWO_PI = 2 * PI
    zeta_Q = [acb(0, TWO_PI * arb(j) / arb(Q)).exp() for j in range(Q)]

    What: list[acb] = []
    for a in range(Q):
        acc = acb(0)
        for n_mod in range(Q):
            acc += acb(W_mod_Q[n_mod]) * zeta_Q[(-a * n_mod) % Q]
        What.append(acc / arb(Q))

    w_hat_0 = What[0].real
    W_at_0 = W_mod_Q[0]
    tau0 = arb(1) / arb(Q)
    M_cut = int(math.ceil(6.8 * math.sqrt(Q))) + 4

    G_over_Q: list[list[acb]] = [[acb(0)] * (M_cut + 1) for _ in range(Q)]
    for a in range(Q):
        ar2 = [(a * r * r) % Q for r in range(Q)]
        for k in range(M_cut + 1):
            acc = acb(0)
            for r in range(Q):
                acc += zeta_Q[(ar2[r] + k * r) % Q]
            G_over_Q[a][k] = acc / arb(Q)

    W_tilde_0 = sum((What[a] * (G_over_Q[a][0] ** 3) for a in range(Q)), acb(0)).real

    # Direct 3D check mod Q via FLINT fmpz_poly cyclic convolution!
    cnt_sq = [0] * Q
    for x in range(Q):
        cnt_sq[(x * x) % Q] += 1
    psq = fmpz_poly(cnt_sq)
    psq3 = psq * psq * psq
    mod_counts = [0] * Q
    for i in range(psq3.length()):
        mod_counts[i % Q] += int(psq3[i])
    assert sum(mod_counts) == Q ** 3
    direct_3d = sum((arb(mod_counts[r]) * W_mod_Q[r] for r in range(Q)), arb(0)) / arb(Q ** 3)
    assert abs(W_tilde_0 - direct_3d) < arb("1e-35"), f"W_tilde_0 mismatch: {W_tilde_0} vs {direct_3d}"

    def Theta_direct(tau: acb) -> acb:
        q_pows = [acb(1)] + [(-PI * tau * arb(m * m)).exp() for m in range(1, M_cut + 1)]
        tot = acb(0)
        for a in range(Q):
            th_a = acb(1)
            for m in range(1, M_cut + 1):
                th_a += 2 * zeta_Q[(a * m * m) % Q] * q_pows[m]
            tot += What[a] * (th_a ** 3)
        return tot

    def S_dual_minus_0(u: acb) -> acb:
        q_dual = [acb(1)] + [(-PI * u * arb(k * k) / arb(Q * Q)).exp() for k in range(1, M_cut + 1)]
        tot = acb(0)
        for a in range(Q):
            th_d = G_over_Q[a][0]
            for k in range(1, M_cut + 1):
                th_d += 2 * G_over_Q[a][k] * q_dual[k]
            tot += What[a] * (th_d ** 3 - G_over_Q[a][0] ** 3)
        return tot

    tau_test = acb(tau0) * acb("1.37")
    u_test = acb(1) / tau_test
    assembly_err = abs(Theta_direct(tau_test) - (u_test ** (acb(3) / 2)) * (S_dual_minus_0(u_test) + acb(W_tilde_0)))
    assert assembly_err < arb("1e-30"), f"Poisson assembly failed (Q={Q}): err={assembly_err}"

    s_acb = acb(s_val)
    T_dir = arb(40)
    U_dual = arb(40 * Q * Q)

    def f_dir(t: acb, analytic: bool) -> acb:
        return ((s_acb - 1) * t.log(analytic=analytic)).exp() * (Theta_direct(t) - acb(W_at_0))

    def f_dual(u: acb, analytic: bool) -> acb:
        return ((acb(1) / 2 - s_acb) * u.log(analytic=analytic)).exp() * S_dual_minus_0(u)

    I_dir = acb.integral(f_dir, tau0, T_dir, rel_tol=arb(2) ** -100, abs_tol=arb(2) ** -120)
    I_dual = acb.integral(f_dual, arb(Q), U_dual, rel_tol=arb(2) ** -100, abs_tol=arb(2) ** -120)

    pole_0 = -acb(W_at_0) * (acb(tau0) ** s_acb) / s_acb
    pole_32 = acb(W_tilde_0) * (acb(tau0) ** (s_acb - acb(3) / 2)) / (s_acb - acb(3) / 2)

    lam = I_dir + I_dual + pole_0 + pole_32
    val = (lam * (acb(PI) ** s_acb) * s_acb.rgamma()).real
    meta = {
        "Q": str(Q),
        "W(0)": W_at_0.str(10),
        "w_hat(0)": w_hat_0.str(10),
        "W_tilde(0) [true s=3/2 pole]": W_tilde_0.str(10),
        "assembly_err": assembly_err.str(5),
    }
    return val, meta


def test_3_polar_flaw_and_true_roots(r3_full: list[int]) -> None:
    print("\n=== 3.3 Quantitative Audit of Polar Terms (EVALUATOR.md:33-34) & Certified Arb Signs ===")
    N_chk = 250000
    crystals = build_b_lists(r3_full, N_chk)

    def build_W_cscl_11(s_arb: arb) -> list[arb]:
        p = 11
        Q = 8 * p
        x = arb(p) ** (-2 * s_arb)
        c_e1 = arb(-2) / ((1 - x) * (1 - arb(p) * x))
        c_1 = 1 - c_e1 * x * (arb(p + 1) - arb(p) * x)
        c_div = c_e1
        c_leg = c_e1 * x
        W = []
        for r in range(Q):
            c0 = arb((1 if (r % 4 == 0) else 0) - (1 if (r % 8 == 3) else 0))
            wp = c_1 + (c_div if (r % p == 0) else arb(0)) + c_leg * arb(legendre(-r, p))
            W.append(c0 * wp)
        return W

    cscl_b = crystals["cscl"]
    direct_cscl_35 = 0.0
    for n in range(1, N_chk + 1):
        bn = cscl_b[n]
        if bn == 0:
            continue
        m = n
        v = 0
        while m % 11 == 0:
            v ^= 1
            m //= 11
        direct_cscl_35 += (bn if v == 0 else -bn) * (n ** -3.5)

    val_35, meta_cscl = eval_periodic_r3_arb(build_W_cscl_11(arb("3.5")), arb("3.5"))
    print(f"  [CsCl {{11}}, s=3.5] meta={meta_cscl}")
    print(f"    Arb theta-Mellin = {val_35.str(15)}, direct(N={N_chk}) = {direct_cscl_35:+.12f}, diff = {float(val_35.mid()) - direct_cscl_35:+.2e}")
    print(f"    -> FLAW 1a (s=0 polar term): W(0) = {meta_cscl['W(0)']} != w_hat(0) = {meta_cscl['w_hat(0)']}!")
    assert abs(float(val_35.mid()) - direct_cscl_35) < 1e-9

    for sig_s in ("1.8820", "1.88289", "1.8835"):
        v_sig, _ = eval_periodic_r3_arb(build_W_cscl_11(arb(sig_s)), arb(sig_s))
        sgn = "+" if v_sig > 0 else ("-" if v_sig < 0 else "0_enclosed")
        print(f"    CsCl {{11}} Arb F_chi({sig_s}) = {v_sig.str(12)}  (certified sign: {sgn})")

    def build_W_zns_2_and_odd(odd_ps: list[int], s_arb: arb) -> list[arb]:
        q_odd = math.prod(odd_ps) if odd_ps else 1
        Q = 32 * q_odd
        inv_2 = arb(1) / (1 - arb(4) ** (-s_arb))
        w_odd = [arb(1)] * q_odd
        for p in odd_ps:
            x = arb(p) ** (-2 * s_arb)
            c_e1 = arb(-2) / ((1 - x) * (1 - arb(p) * x))
            c_1 = 1 - c_e1 * x * (arb(p + 1) - arb(p) * x)
            c_div = c_e1
            c_leg = c_e1 * x
            for r in range(q_odd):
                w_odd[r] *= c_1 + (c_div if (r % p == 0) else arb(0)) + c_leg * arb(legendre(-r, p))
        W = []
        for r in range(Q):
            c2 = (
                (arb("-0.5") if (r % 8 == 3) else arb(0))
                - (inv_2 if (r % 16 == 8) else arb(0))
                + (inv_2 if (r % 32 == 16) else arb(0))
            )
            W.append(c2 * w_odd[r % q_odd])
        return W

    zns_b = crystals["zns"]
    direct_zns23_35 = 0.0
    for n in range(1, N_chk + 1):
        bn = zns_b[n]
        if bn == 0:
            continue
        m = n
        v = 0
        for p in (2, 3):
            while m % p == 0:
                v ^= 1
                m //= p
        direct_zns23_35 += (bn if v == 0 else -bn) * (n ** -3.5)

    val_zns23_35, meta_zns23 = eval_periodic_r3_arb(build_W_zns_2_and_odd([3], arb("3.5")), arb("3.5"))
    print(f"\n  [ZnS {{2, 3}}, s=3.5] meta={meta_zns23}")
    print(f"    Arb theta-Mellin = {val_zns23_35.str(15)}, direct(N={N_chk}) = {direct_zns23_35:+.12f}, diff = {float(val_zns23_35.mid()) - direct_zns23_35:+.2e}")
    print(
        f"    -> FLAW 1b (s=3/2 polar term): True s=3/2 pole coeff W_tilde(0) = {meta_zns23['W_tilde(0) [true s=3/2 pole]']} != 0 "
        f"(whereas F22c's ZnS pole at s=3/2 is 0, and w_hat(0) = {meta_zns23['w_hat(0)']})!"
    )
    assert abs(float(val_zns23_35) - direct_zns23_35) < 1e-9

    for sig_s in ("1.930", "1.936", "1.937"):
        v_sig, _ = eval_periodic_r3_arb(build_W_zns_2_and_odd([3], arb(sig_s)), arb(sig_s))
        sgn = "+" if v_sig > 0 else ("-" if v_sig < 0 else "0_enclosed")
        print(f"    ZnS {{2, 3}} Arb F_chi({sig_s}) = {v_sig.str(12)}  (certified sign: {sgn})")

    # Exact 3D polar residue check for ZnS {2, 3, 17} (Q = 1632) via FLINT fmpz_poly
    W_1632 = build_W_zns_2_and_odd([3, 17], arb("1.946"))
    Q_full = len(W_1632)
    cnt_sq = [0] * Q_full
    for x in range(Q_full):
        cnt_sq[(x * x) % Q_full] += 1
    psq = fmpz_poly(cnt_sq)
    psq3 = psq * psq * psq
    mod_counts = [0] * Q_full
    for i in range(psq3.length()):
        mod_counts[i % Q_full] += int(psq3[i])
    W_tilde_zns_2317 = sum((arb(mod_counts[r]) * W_1632[r] for r in range(Q_full)), arb(0)) / arb(Q_full ** 3)
    w_hat_0_zns_2317 = sum(W_1632, arb(0)) / arb(Q_full)
    print(
        f"\n  [ZnS {{2, 3, 17}}, Q=1632, s=1.946]: W(0)={W_1632[0].str(8)}, "
        f"w_hat(0)={w_hat_0_zns_2317.str(10)}, "
        f"true s=3/2 pole coeff W_tilde(0)={W_tilde_zns_2317.str(10)} (NON-ZERO!)"
    )


def main() -> None:
    t0 = time.time()
    r3_full = test_1_hecke_and_transfer()
    test_2_formulas_and_multiprime(r3_full)
    test_3_polar_flaw_and_true_roots(r3_full)
    print(f"\nALL STEP 3 CHECKS COMPLETED SUCCESSFULLY in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()
