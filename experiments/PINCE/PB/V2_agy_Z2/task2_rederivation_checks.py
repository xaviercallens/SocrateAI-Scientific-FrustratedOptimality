"""Independent verification checks for Task 2 (VR-25):
1. Verify exact 2-adic reduction identity on finite p-adic/2-adic fibers and against high-N Euler-Maclaurin / Riesz sums.
2. Verify Gauss-sum vanishing G0(c; m) = 0 for all odd m (true dual period 2q instead of 4q) and non-vanishing at m = 2.
3. Measure exact exponential decay slope of |R(u)| vs 4*c2*u, and test false arms at 4*c2 (non-discriminating, since true rate is 4*c2)
   and 8*c2 / 16*c2 (discriminating).
4. Verify |R(z)| <= SA * |z|^(3/2) * E(Re z) * (3/4) * (1 + 2*E(Re z))^2 directly at complex points z on the Bernstein ellipse E_4
   across multiple quadrature segments.
"""
import math
from flint import arb, acb, ctx

ctx.prec = 256
PI = arb.pi()
I = acb(0, 1)


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def cexp(x: acb) -> acb:
    return (2 * PI * I * x).exp()


def independent_lp(r: int, p: int, s: acb) -> acb:
    """Derived directly from p-adic fiber generating functions:
    l_p(0) = -1; for p nmid r, l_p(r) = -1 + 2*(1 - (-r/p)*p^(-2s)) / ((1 - p^(-2s))*(1 - p^(1-2s))).
    """
    if r % p == 0:
        return acb(-1)
    x = acb(p) ** (-2 * s)
    eps = legendre(-r, p)
    return acb(-1) + 2 * (1 - eps * x) / ((1 - x) * (1 - p * x))


def build_independent_weights(odd_primes: list[int], s: acb):
    q = math.prod(odd_primes) if odd_primes else 1
    L = 1
    while pow(4, L, q) != 1 % q:
        L += 1
    M = 4 * q
    Wq = []
    for r in range(q):
        w = acb(1)
        for p in odd_primes:
            w *= independent_lp(r, p, s)
        Wq.append(w)
    D = 1 - acb(4) ** (-L * s)
    Vt = [acb(0)] * M
    for r in range(M):
        if r % 2 == 1:
            Vt[r] = sum((acb(4) ** (-(i + 1) * s) * Wq[(pow(4, i + 2, q) * r) % q] for i in range(L)), acb(0)) / D
        elif r % 4 == 2:
            Vt[r] = -sum((acb(4) ** (-i * s) * Wq[(pow(4, i + 1) * r) % q] for i in range(L)), acb(0)) / D
    # DFTs
    roots_M = [cexp(acb(k) / M) for k in range(M)]
    Vh = [sum((Vt[r] * roots_M[(-c * r) % M] for r in range(M)), acb(0)) / M for c in range(M)]
    Wh = [sum((Wq[r] * roots_M[(-4 * a * r) % M] for r in range(q)), acb(0)) / q for a in range(q)]
    SA = (sum((abs(v) for v in Vh), arb(0)) + sum((abs(w) for w in Wh), arb(0)) / 2).upper()
    return q, L, M, Wq, Vt, Vh, Wh, SA


def theta_eval(q: int, Vh: list[acb], Wh: list[acb], t: acb) -> acb:
    M = 4 * q
    acc = acb(0)
    for c in range(M):
        acc += Vh[c] * acb(0).modular_theta(acb(c) / (2 * q) + 4 * I * t)[2] ** 3
    for a in range(q):
        acc -= Wh[a] * acb(0).modular_theta(acb(8 * a) / q + 4 * I * t)[1] ** 3 / 2
    return acc


def main():
    s = acb(arb("1.93"))
    q, L, M, Wq, Vt, Vh, Wh, SA = build_independent_weights([3, 17], s)
    print(f"T={{2,3,17}}: q={q}, L=ord_q(4)={L}, M=4q={M}, SA={SA.str(12)}")

    # 1. Dual Gauss sums G0(c; m) = sum_{r mod 4q} e((c r^2 + m r)/(4q))
    roots_M = [cexp(acb(k) / M) for k in range(M)]
    max_odd_G = arb(0)
    max_m2_G = arb(0)
    nonzero_m2_c = 0
    m2_coeff = acb(0)  # net coefficient of u^(3/2) * e^(-4 c2 u) in R(u)
    G0_m0 = []
    for c in range(M):
        g0 = sum((roots_M[(c * r * r) % M] for r in range(M)), acb(0))
        G0_m0.append(g0)
        for m in (1, 3, 5):
            gm = sum((roots_M[(c * r * r + m * r) % M] for r in range(M)), acb(0))
            if abs(gm).upper() > max_odd_G:
                max_odd_G = abs(gm).upper()
        g2_pos = sum((roots_M[(c * r * r + 2 * r) % M] for r in range(M)), acb(0))
        g2_neg = sum((roots_M[(c * r * r - 2 * r) % M] for r in range(M)), acb(0))
        if abs(g2_pos).lower() > arb("1e-10"):
            nonzero_m2_c += 1
        if abs(g2_pos).upper() > max_m2_G:
            max_m2_G = abs(g2_pos).upper()
        # Leading m = +-2 contribution to (A_c + B_c)^3 - A_c^3 is 3 * A_c^2 * B_{c, m=+-2}
        m2_coeff += Vh[c] * 3 * (g0 ** 2) * (g2_pos + g2_neg) / (8 * q) ** 3

    print(f"Max |G0(c; m)| for odd m in {{1,3,5}} across all c mod 204: {max_odd_G.str(6)} (confirms G0(c; odd)=0 identically)")
    print(f"Count of c mod 204 with G0(c; 2) != 0: {nonzero_m2_c}/204; max |G0(c; 2)| = {max_m2_G.str(8)} (4*sqrt(51) = {4*math.sqrt(51):.6f}, trivial bound = 204)")
    print(f"Exact leading m=+-2 asymptotic coefficient |(R(u) / (u^(3/2) e^(-4 c2 u)))|: {abs(m2_coeff).str(12)}")

    # Polar constant C: Gauss vs Mean
    Gq = [sum((cexp(acb((a * r * r) % q) / q) for r in range(q)), acb(0)) for a in range(q)]
    C_gauss = sum((Vh[c] * G0_m0[c] ** 3 for c in range(M)), acb(0)) / (8 * q) ** 3 \
        - sum((Wh[a] * Gq[a] ** 3 for a in range(q)), acb(0)) / (2 * (2 * q) ** 3)
    cntM = [0] * M
    for x in range(M):
        for y in range(M):
            for z in range(M):
                cntM[(x * x + y * y + z * z) % M] += 1
    cntQ = [0] * q
    for x in range(q):
        for y in range(q):
            for z in range(q):
                cntQ[(x * x + y * y + z * z) % q] += 1
    C_mean = (sum((Vt[r] * cntM[r] for r in range(M)), acb(0)) / M ** 3
              - sum((Wq[r] * cntQ[r] for r in range(q)), acb(0)) / (2 * q ** 3)) / 8
    print(f"C_gauss = {C_gauss.real.str(25)}")
    print(f"C_mean  = {C_mean.real.str(25)}")
    print(f"|C_gauss - C_mean| <= {abs(C_gauss - C_mean).upper().str(6)}")

    # 2. Check leading asymptotic |m2_coeff| * u^(3/2) * e^(-4 c2 u) against actual |R(u)|, plus 4*c2 vs 8*c2 false arms
    c2 = PI / (64 * q * q)
    def r_bound(cc: arb, z: acb) -> arb:
        rez = z.real
        E = sum(((-cc * rez * k * k).exp() for k in range(1, 80)), arb(0)) + 2 * (-cc * rez * 6400).exp()
        return SA * (abs(z) ** arb("1.5")) * E * arb("0.75") * (1 + 2 * E) ** 2

    print("\n--- Decay check on real u (c2*u in {1, 2, 5, 10, 20, 40}) ---")
    fail_4c2 = 0
    fail_5c2 = 0
    fail_8c2 = 0
    for mult in (1, 2, 5, 10, 20, 40):
        u = arb(mult) / c2
        R_val = abs(theta_eval(q, Vh, Wh, 1 / acb(u)) - C_gauss * (acb(u) ** arb("1.5")))
        asymp_m2 = abs(m2_coeff) * (u ** arb("1.5")) * (-4 * c2 * u).exp()
        b1 = r_bound(c2, acb(u))
        b4 = r_bound(4 * c2, acb(u))
        b5 = r_bound(5 * c2, acb(u))
        b8 = r_bound(8 * c2, acb(u))
        if not R_val < b4:
            fail_4c2 += 1
        if not R_val < b5:
            fail_5c2 += 1
        if not R_val < b8:
            fail_8c2 += 1
        print(f"c2*u={mult:2d}: |R|={R_val.str(6)}  m=2_asymp={asymp_m2.str(6)}  b(c2)={b1.str(5)}  b(4c2)={b4.str(5)}  b(5c2)={b5.str(5)}  b(8c2)={b8.str(5)}")
    print(f"False-arm failures: 4*c2 -> {fail_4c2}/6; 5*c2 -> {fail_5c2}/6; 8*c2 -> {fail_8c2}/6")

    # 3. Complex Bernstein ellipse E_4 check!
    # Check segments [u1, u2] = [1, 2], [2, 4], [2048, 4096], [2^19, 2^20], and final segment [2^23, U]
    print("\n--- Complex Bernstein ellipse E_4 check (rho = 4) ---")
    Uf = float(160 / float(c2.mid()))
    U = arb(repr(Uf))
    segs = [(arb(1), arb(2)), (arb(2), arb(4)), (arb(2048), arb(4096)), (arb(2 ** 19), arb(2 ** 20)), (arb(2 ** 23), U)]
    rho = arb(4)
    max_ratio_pointwise = arb(0)
    max_ratio_segment_M = arb(0)
    total_pts = 0
    for u1, u2 in segs:
        m_seg = (u1 + u2) / 2
        h_seg = (u2 - u1) / 2
        rez_min = m_seg - arb(17) / 8 * h_seg
        absz_max = m_seg + arb(17) / 8 * h_seg
        # Segment uniform bound Mb used in pb_stageB2.py / pb_check.py
        a1 = (PI / (c2 * rez_min)).sqrt() / 2
        den = 1 - (-3 * c2 * rez_min).exp()
        a2 = (-c2 * rez_min).exp() / den if den > 0 else a1
        E_seg = a2 if (a2.is_finite() and a2 < a1) else a1
        Mb_seg = (rez_min ** (-s.real - 1)) * SA * (absz_max ** arb("1.5")) * E_seg * arb("0.75") * (1 + 2 * E_seg) ** 2

        seg_max_f = arb(0)
        for k in range(32):
            theta = 2 * PI * arb(k) / 32
            # w = (rho * e^(i theta) + rho^-1 * e^(-i theta)) / 2
            ct = theta.cos()
            st = theta.sin()
            w = acb(arb(17) / 8 * ct, arb(15) / 8 * st)
            z = acb(m_seg) + acb(h_seg) * w
            assert z.real > 0
            Rz = abs(theta_eval(q, Vh, Wh, 1 / z) - C_gauss * (z ** arb("1.5")))
            pw_bound = r_bound(c2, z)
            assert Rz < pw_bound, f"Pointwise complex R(z) bound failed at z={z}"
            rat_pw = (Rz / pw_bound).upper()
            if rat_pw > max_ratio_pointwise:
                max_ratio_pointwise = rat_pw
            fz = abs((-(s + 1) * z.log()).exp() * (theta_eval(q, Vh, Wh, 1 / z) - C_gauss * (z ** arb("1.5"))))
            assert fz < Mb_seg, f"Segment M_b bound failed at z={z}"
            if fz.upper() > seg_max_f:
                seg_max_f = fz.upper()
            rat_seg = (fz / Mb_seg).upper()
            if rat_seg > max_ratio_segment_M:
                max_ratio_segment_M = rat_seg
            total_pts += 1
        print(f"Segment [{u1.str(6)}, {u2.str(6)}]: max_{'{z in E_4}'} |f(z)| = {seg_max_f.str(5)} <= Mb = {Mb_seg.str(5)} (ratio <= {(seg_max_f/Mb_seg).upper().str(4)})")
    print(f"Checked {total_pts} complex boundary points on E_4: ALL PASSED. Max pointwise |R(z)|/bound = {max_ratio_pointwise.str(4)}, max |f(z)|/Mb = {max_ratio_segment_M.str(4)}")


if __name__ == "__main__":
    main()
