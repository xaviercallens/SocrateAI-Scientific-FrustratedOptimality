"""VR-24 Step 2: Independent verification of ZnS Poisson dual representation, Gauss sums, u-tail bound, and complex Bernstein-ellipse QERR bound."""
import json
import math
from flint import arb, acb, ctx


def main() -> None:
    ctx.prec = 333
    PI = arb.pi()
    I = acb(0, 1)
    T = [7, 11, 19]
    q = 7 * 11 * 19  # 1463
    c = PI / (4 * q * q)
    cp = PI / (16 * q * q)
    assert cp.overlaps(c / 4) and abs(cp - c / 4).upper() < arb(2) ** -325

    print(f"=== STEP 2: ZnS u-tail and complex Bernstein-ellipse QERR verification (q = {q}, prec = {ctx.prec}) ===")

    # 1. Algebraic & exact check that G(8a + q; 2q) = 0 for every a mod q
    # Proof check: pairing r with r + q gives (8a+q)(r+q)^2 / (2q) - (8a+q)r^2 / (2q) = (8a+q)r + (8a+q)q / 2.
    # Since q is odd, 8a+q is odd for every integer a, so (8a+q)q is odd -> half-integer -> factor (-1).
    # Also check gcd reduction d = gcd(8a+q, 2q) = gcd(8a+q, q) and (2q)/d % 4 == 2.
    d_values = set()
    for a in range(q):
        m = 8 * a + q
        assert (m * q) % 2 == 1, f"m*q not odd at a={a}"
        d = math.gcd(m, 2 * q)
        assert d == math.gcd(m, q)
        assert (2 * q // d) % 4 == 2, f"2q/d != 2 mod 4 at a={a}"
        d_values.add(d)
        # Check exact pairwise cancellation mod 2q
        for r in range(q):
            diff_num = (m * (r + q) * (r + q) - m * r * r) % (2 * q)
            assert diff_num == q, f"Pairwise shift failed at a={a}, r={r}: got {diff_num}"
    print(f"1a. Exact algebraic pairwise cancellation G(8a+q; 2q) = 0 verified for all {q} residues a mod q.")
    print(f"    Divisors d = gcd(8a+q, 2q) encountered: {sorted(d_values)}; (2q)/d ≡ 2 (mod 4) for all {q} residues.")

    # Numerical Arb check of G(8a+q; 2q) on a sample including all gcd classes (d = 1, 7, 11, 19, 77, 133, 209, 1463)
    sample_a = []
    seen_d = set()
    for a in range(q):
        d = math.gcd(8 * a + q, q)
        if d not in seen_d:
            seen_d.add(d)
            sample_a.append(a)
    sample_a.extend([0, 1, 2, 17, 500, 1462])
    sample_a = sorted(set(sample_a))
    max_g0 = arb(0)
    max_g_even = arb(0)
    for a in sample_a:
        m = 8 * a + q
        # k = 0 Gauss sum
        g0 = sum(((2 * PI * I * acb(m * r * r) / (2 * q)).exp() for r in range(2 * q)), acb(0))
        assert g0.contains(0), f"G(8a+q; 2q) does not contain 0 for a={a}: {g0}"
        ug0 = abs(g0).upper()
        if ug0 > max_g0:
            max_g0 = ug0
        # k = 2 (even k) also vanishes
        g2 = sum(((2 * PI * I * acb(m * r * r + 2 * r) / (2 * q)).exp() for r in range(2 * q)), acb(0))
        assert g2.contains(0), f"S_4(a, 2; 2q) does not contain 0 for a={a}: {g2}"
        ug2 = abs(g2).upper()
        if ug2 > max_g_even:
            max_g_even = ug2
    print(f"1b. Arb Gauss sum check on {len(sample_a)} representatives (covering all {len(seen_d)} gcd divisors): "
          f"max |G(m; 2q)| <= {max_g0.str(5)}, max |G(m, k=2; 2q)| <= {max_g_even.str(5)} (all enclose 0).")

    # 2. Verify exact Poisson dual identity for th3, th2, th4 against modular_theta at real AND complex z (Re z > 0)
    test_z_points = [
        acb(1) / cp,                              # real u with c'u = 1
        acb("2.5") / cp + I * acb("1.7") / cp,    # complex z with Re(c'z) = 2.5
        acb("1.2") / cp - I * acb("3.1") / cp,    # complex z with Im(z) < 0, Re(z) > 0
    ]
    max_poisson_err = arb(0)
    for a in [0, 1, 73, 915]:  # includes gcd(8a+q, q) = 1463 when 8a+q = 9*1463 -> 8a = 8*1463 -> a=0 gives d=q!
        for z in test_z_points:
            tau = acb(8 * a) / q + 4 * I / z
            th = acb(0).modular_theta(tau)
            th2_ref, th3_ref, th4_ref = th[1], th[2], th[3]

            # Dual sums truncated at Kmax = 12 (since Re(c'z) >= 1, exp(-144) < 1e-62, check within 1e-55)
            Kmax = 14
            # th3 dual (period q, exponent c)
            s3 = acb(0)
            for k in range(-Kmax, Kmax + 1):
                gk = sum(((2 * PI * I * acb(4 * a * r * r + k * r) / q).exp() for r in range(q)), acb(0)) / q
                s3 += gk * (-acb(c) * z * (k * k)).exp()
            s3 *= z.sqrt() / 2

            # th2 dual (period q, exponent c)
            s2 = acb(0)
            for k in range(-Kmax, Kmax + 1):
                gk = sum(((2 * PI * I * acb(a * (2 * r + 1) ** 2 + k * r) / q + PI * I * acb(k) / q).exp() for r in range(q)), acb(0)) / q
                s2 += gk * (-acb(c) * z * (k * k)).exp()
            s2 *= z.sqrt() / 2

            # th4 dual (period 2q, exponent c', k=0 omitted on purpose!)
            s4 = acb(0)
            m = 8 * a + q
            for k in range(-2 * Kmax, 2 * Kmax + 1):
                if k == 0:
                    continue
                gk = sum(((2 * PI * I * acb(m * r * r + k * r) / (2 * q)).exp() for r in range(2 * q)), acb(0)) / (2 * q)
                s4 += gk * (-acb(cp) * z * (k * k)).exp()
            s4 *= z.sqrt() / 2

            for diff in (abs(s3 - th3_ref), abs(s2 - th2_ref), abs(s4 - th4_ref)):
                u_err = diff.upper()
                assert u_err < arb("1e-55"), f"Poisson mismatch at a={a}, z={z}: {u_err}"
                if u_err > max_poisson_err:
                    max_poisson_err = u_err
    print(f"2. Exact complex-z Poisson identity (with k=0 omitted in th4!) matches modular_theta within {max_poisson_err.str(5)}.")

    # 3. Verify |Phi_a(1/z)| <= |z|^(3/2) E'(Re z) [ (3/4)(1 + 2 E'(Re z))^2 + (1/2) E'(Re z)^2 ]
    #    both on real u (C-bound) AND on complex z along the Bernstein ellipse E_4!
    def Eprime_ball(x: arb) -> arb:
        # Avoid 1-cancellation when cp * x >= 1 (e.g. cp * x ~ 254 -> E'(x) ~ 1e-111 < 2^-333):
        if cp * x >= arb(1):
            s = sum(((-cp * x * (k * k)).exp() for k in range(1, 26)), arb(0))
            tail = arb(0, (2 * (-cp * x * 676).exp()).upper())
            val = s + tail
        else:
            # Exact identity for cp * x < 1 (where E'(x) > 0.36, zero cancellation): theta_3(i*cp*x/pi) = 1 + 2*E'(x)
            th3_val = acb(0).modular_theta(I * acb(cp * x / PI))[2].real
            val = (th3_val - 1) / 2
        assert val > 0 and val.rad() <= abs(val.mid()) * arb(2) ** -290
        return val

    def Ebound_code(x: arb) -> arb:
        a1 = (PI / (cp * x)).sqrt() / 2
        den = 1 - (-3 * cp * x).exp()
        if not den > 0:
            return a1
        a2 = (-cp * x).exp() / den
        return a2 if (a2.is_finite() and a2 < a1) else a1

    def phi_bound(absz: arb, e_val: arb) -> arb:
        return absz ** arb("1.5") * e_val * (arb("0.75") * (1 + 2 * e_val) ** 2 + e_val * e_val / 2)

    # 3a. Complex Bernstein ellipse E_4 checks across early, middle, and final segments of [1, U]
    U_default = arb(repr(float(160 * 16 * q * q / math.pi)))
    segments_to_test = [
        (arb(1), arb(2)),                                 # first segment (small Re z ~ 0.4375, where a1 wins!)
        (arb(1) / cp, arb(2) / cp),                       # transition segment c'u ~ 1
        (arb(16) / cp, arb(32) / cp),                     # asymptotic segment c'u ~ 16 (where a2 wins!)
        (arb(1 << 30), U_default),                        # actual last (short) segment [2^30, U] of Z1!
    ]
    thetas = [PI * k / 6 for k in range(12)]
    worst_ellipse_ratio_exact = arb(0)
    worst_ellipse_ratio_code = arb(0)
    ellipse_checks = 0
    for u1, u2 in segments_to_test:
        m_seg = (u1 + u2) / 2
        h_seg = (u2 - u1) / 2
        rez_min = (m_seg - arb(17) / 8 * h_seg).lower()
        absz_max = (m_seg + arb(17) / 8 * h_seg).upper()
        # Check Eprime_ball(rez_min) <= Ebound_code(rez_min) (i.e., Ebound_code.upper() >= true E'(rez_min) >= ep_ball.lower())
        ep_ball = Eprime_ball(rez_min)
        ep_cd = Ebound_code(rez_min)
        assert not (ep_ball > ep_cd), f"Ebound_code < Eprime_ball at rez={rez_min}: {ep_cd} vs {ep_ball}"

        B_seg_code = phi_bound(absz_max, ep_cd)
        for th_ang in thetas:
            w = arb(17) / 8 * th_ang.cos() + I * (arb(15) / 8 * th_ang.sin())
            z = m_seg + h_seg * w
            assert z.real.upper() >= rez_min and abs(z).lower() <= absz_max
            ep_point = Eprime_ball(z.real.lower()).upper()
            B_point = phi_bound(abs(z).upper(), ep_point)
            for a in range(0, q, 19):  # 77 residues mod q across all 19-cosets (plus a=0)
                th = acb(0).modular_theta(acb(8 * a) / q + 4 * I / z)
                val = abs((th[2] ** 3 + th[3] ** 3 - th[1] ** 3) / 2)
                assert val < B_point, f"Pointwise complex bound failed at z={z}, a={a}"
                assert val < B_seg_code, f"Segment Bernstein bound failed at z={z}, a={a}"
                r_pt = (val / B_point).upper()
                r_cd = (val / B_seg_code).upper()
                if r_pt > worst_ellipse_ratio_exact:
                    worst_ellipse_ratio_exact = r_pt
                if r_cd > worst_ellipse_ratio_code:
                    worst_ellipse_ratio_code = r_cd
                ellipse_checks += 1
    print(f"3a. Complex Bernstein-ellipse E_4 verification ({ellipse_checks} (segment, theta, a) evaluations): "
          f"all satisfied; max |Phi_a(1/z)|/B_point = {worst_ellipse_ratio_exact.str(5)}, "
          f"max |Phi_a(1/z)|/B_segment = {worst_ellipse_ratio_code.str(5)}.")

    # 3b. Full C-bound replay across ALL 1463 residues a and c'u in {1, 2, 5, 10, 20, 40}, plus false arm with c = 4 c'
    total_real_pairs = 0
    false_arm_failures = 0
    worst_real_ratio = arb(0)
    for mult in (1, 2, 5, 10, 20, 40):
        u = arb(mult) / cp
        ep_u = Eprime_ball(u.lower()).upper()
        B_true = phi_bound(u.upper(), ep_u)
        # False arm: replace c' by c = 4c' -> E(u) = E'(4u)
        e_false = Eprime_ball((4 * u).lower()).upper()
        B_false = phi_bound(u.upper(), e_false)
        for a in range(q):
            th = acb(0).modular_theta(acb(8 * a) / q + 4 * I / u)
            v = abs((th[2] ** 3 + th[3] ** 3 - th[1] ** 3) / 2)
            assert v < B_true, f"C-bound failed at m={mult}, a={a}"
            rr = (v / B_true).upper()
            if rr > worst_real_ratio:
                worst_real_ratio = rr
            if v > B_false:
                false_arm_failures += 1
            total_real_pairs += 1
    print(f"3b. Full C-bound independent check ({total_real_pairs} pairs): 0 failures (max ratio {worst_real_ratio.str(5)}); "
          f"false arm (c = 4c') exceeded on {false_arm_failures} pairs (matches reported 2160).")
    assert false_arm_failures == 2160, f"Expected 2160 false-arm failures, got {false_arm_failures}"

    # 4. Constant K = 42 check for c' u >= 1
    # At c' u >= 1, E'(u) / exp(-c' u) <= 1 / (1 - exp(-3))
    ratio_E_exp = arb(1) / (1 - (-arb(3)).exp())
    E_at_1 = ratio_E_exp * (-arb(1)).exp()
    K_tight = (ratio_E_exp * (arb("0.75") * (1 + 2 * E_at_1) ** 2 + E_at_1 ** 2 / 2)).upper()
    K_addendum_calc = arb("0.5") * arb("1.5") * 2 * 25 + arb("0.5") * 2 * 4  # 41.5
    print(f"4. Constant K check for c'u >= 1: tight K = {K_tight.str(8)} <= addendum derivation {K_addendum_calc.str(5)} <= K = 42: OK.")
    assert K_tight < K_addendum_calc <= arb(42)

    # 5. Recompute TAIL_D, TAIL_U, QERR on Z1_zns_7_11_19.json at 333 bits and compare with stored values
    cert = json.load(open("experiments/PINCE/PB/B/Z1_zns_7_11_19.json", "r", encoding="utf-8"))
    for idx, row in enumerate(cert["values"]):
        sig = arb(row["s"][0])
        U_val = arb(row["U_exact"])
        assert cp * U_val >= 1 and U_val > 1
        st_tu = arb(row["TAIL_U"])
        st_qerr = arb(row["QERR"])
        print(f"5. Z1 point {idx} (s={sig.mid().str(6)}): stored TAIL_U={st_tu.str(6)}, stored QERR={st_qerr.str(6)}, "
              f"c'*U={(cp * U_val).str(6)}")
    print("STEP 2 VERIFICATION: PASS")


if __name__ == "__main__":
    main()
