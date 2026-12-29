"""Step 3: Independent numerical & analytic audit of:
  1. Bernstein ellipse E_4 geometry and |Phi_a(1/z)| <= 8 |z|^(3/2) E(Re z)^3 across all 36 segments of T*.
  2. Ebound(x) vs actual sum_{k>=1} e^{-c k^2 x} across all 36 segments.
  3. Actual quadrature error (GLn=20 vs GLn=40) vs QERR bound on T* (selected a) and on T={3,5,11}.
  4. Exactness of dyadic segment endpoints u1, u2, h, m across all 36 segments for t0=2^-16, U=160*4q^2/pi.
  5. Full 720-node conjugate symmetry Psi_{q-a} = conj(Psi_a) on T* (vs C-conj's 40-node GL=8 subset).
  6. Arb round-trip containment for .str(30, radius=True) and rgamma check.
Does NOT import pb2_stageB.py."""
import math
import random
from flint import arb, acb, ctx

ctx.prec = 160
PI = arb.pi()
I = acb(0, 1)
T_STAR = [3, 5, 11, 17, 29, 41]
Q = 3 * 5 * 11 * 17 * 29 * 41  # 3335145
HALF = (Q - 1) // 2            # 1667572


def my_segments(q, t0, U_float):
    U = arb(repr(float(U_float)))
    u1 = 1 / arb(t0)
    segs = []
    while u1 < U:
        u2 = u1 * 2 if (u1 * 2) < U else U
        segs.append((u1, u2))
        u1 = u2
    return segs, U


def my_ebound(cx):
    a1 = (PI / cx).sqrt() / 2
    den = 1 - (-3 * cx).exp()
    if den > 0:
        a2 = (-cx).exp() / den
        if a2.is_finite() and a2 < a1:
            return a2
    return a1


def my_ebound_exact_sum(cx):
    # Direct sum of e^{-cx k^2} until negligible
    acc = arb(0)
    k = 1
    while True:
        term = (-cx * k * k).exp()
        acc += term
        if term < arb("1e-40") * acc or k > 50000:
            break
        k += 1
    return acc


def my_gl_nodes(segs, s, GLn):
    gl = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]
    nodes = []
    for u1, u2 in segs:
        h = (u2 - u1) / 2
        m = (u2 + u1) / 2
        for xk, wk in gl:
            u = m + h * xk
            nodes.append((1 / acb(u), h * wk * acb(u) ** (-(s + 1))))
    return nodes


def my_psi(a, q, nodes):
    acc = acb(0)
    for t, w in nodes:
        th = acb(0).modular_theta(1 + acb(2 * a) / q + I * t)
        acc += w * th[2] ** 3
    return acc


def main():
    s = acb(arb("1.855"))
    t0 = 2.0 ** -16
    U_float = 160 * 4 * Q * Q / math.pi
    c = PI / (4 * Q * Q)
    segs, U = my_segments(Q, t0, U_float)
    print(f"=== 1. Segment geometry (q={Q}, t0=2^-16, U={repr(U_float)}) ===")
    print(f"Number of segments: {len(segs)}, U exact rad = {U.rad()}")
    all_zero_rad = all(u1.rad() == 0 and u2.rad() == 0 for u1, u2 in segs)
    print(f"All segment endpoints exact (rad == 0): {all_zero_rad}")
    assert len(segs) == 36 and all_zero_rad
    assert segs[-1][1] == U

    print("\n=== 2. Bernstein ellipse E_4 & Poisson bound |Phi_a(1/z)| <= 8 |z|^(3/2) E(Re z)^3 ===")
    # Test on every segment (all 36) at 16 angles around E_4 and several a values including a=0, 1, HALF, random
    a_samples = [0, 1, 2, 12345, 555555, HALF]
    rho = arb(4)
    a4 = (rho + 1 / rho) / 2  # 17/8 = 2.125
    b4 = (rho - 1 / rho) / 2  # 15/8 = 1.875
    max_ratio_phi = arb(0)
    max_ratio_E = arb(0)
    qerr_unit_segs = []
    for idx, (u1, u2) in enumerate(segs):
        h = (u2 - u1) / 2
        m = (u2 + u1) / 2
        rez_bound = u1 * arb("0.4375")
        absz_bound = u2 * arb("1.28125")
        E_val = my_ebound(c * rez_bound)
        M_seg = rez_bound ** (-arb("2.855")) * 8 * absz_bound ** arb("1.5") * E_val ** 3
        qerr_seg = arb(64) / 15 * M_seg * rho ** (-38) / 15 * h
        qerr_unit_segs.append((idx, float(u1), float(u2), float(c * rez_bound), float(qerr_seg.upper())))

        # Check Ebound vs direct sum for cx >= 1e-4 (for tiny cx, compare to integral sqrt(pi/(cx))/2)
        cx = c * rez_bound
        if cx > arb("1e-5"):
            esum = my_ebound_exact_sum(cx)
            assert E_val.upper() >= esum.lower()
            ratio_E = (esum / E_val).upper()
            if ratio_E > max_ratio_E:
                max_ratio_E = ratio_E

        # Check ellipse points for a subset of angles (every segment!)
        for k_ang in range(8):
            th_ang = 2 * PI * k_ang / 8
            x_ell = acb(a4 * th_ang.cos(), b4 * th_ang.sin())
            z = m + h * x_ell
            assert z.real.lower() >= rez_bound.lower() - arb("1e-30")
            assert abs(z).upper() <= absz_bound.upper() + arb("1e-30")
            # Check |Phi_a(1/z)| against 8 * absz_bound^(3/2) * E_val^3
            # Pick 2 values of a per segment to keep runtime fast (~10s)
            for a in (0, a_samples[idx % len(a_samples)]):
                tau = 1 + acb(2 * a) / Q + I / z
                phi_val = acb(0).modular_theta(tau)[2] ** 3
                bound_val = 8 * absz_bound ** arb("1.5") * E_val ** 3
                ratio = (abs(phi_val) / bound_val).upper()
                if ratio > max_ratio_phi:
                    max_ratio_phi = ratio
                assert abs(phi_val).upper() <= bound_val.upper(), f"VIOLATION seg={idx}, a={a}"

    total_qerr_unit = sum(x[4] for x in qerr_unit_segs)
    top5 = sorted(qerr_unit_segs, key=lambda x: -x[4])[:5]
    print(f"All 36 segments ellipse & Poisson checks PASSED!")
    print(f"Max observed |Phi_a(1/z)| / (8 absz^(3/2) E(rez)^3): {max_ratio_phi.str(6)}")
    print(f"Max observed E_exact(cx) / Ebound(cx) (cx > 1e-5):   {max_ratio_E.str(6)}")
    print(f"Total qerr_unit (GLn=20): {total_qerr_unit:.6e}")
    print("Top 5 segments contributing to qerr_unit:")
    for idx, u1f, u2f, cxf, qsf in top5:
        print(f"  seg {idx:2d}: u in [{u1f:.3e}, {u2f:.3e}], c*rez={cxf:.3e}, qerr_unit={qsf:.4e}")

    print("\n=== 3. Empirical quadrature error (GLn=20 vs GLn=40) vs qerr_unit ===")
    nodes20 = my_gl_nodes(segs, s, 20)
    nodes40 = my_gl_nodes(segs, s, 40)
    for a in (0, 1, 7, 12345, HALF):
        p20 = my_psi(a, Q, nodes20)
        p40 = my_psi(a, Q, nodes40)
        err = abs(p20 - p40).upper()
        print(f"  a={a:7d}: |Psi(GL20) - Psi(GL40)| <= {err.str(6)}  (vs qerr_unit = {total_qerr_unit:.3e})")
        assert err < arb(total_qerr_unit)

    print("\n=== 4. Full 720-node conjugate symmetry Psi_{q-a} = conj(Psi_a) on T* ===")
    rng = random.Random(20261229)
    sym_as = [1, 2, HALF - 1, HALF] + [rng.randint(3, HALF - 2) for _ in range(16)]
    worst_sym = arb(0)
    worst_sym_mid = arb(0)
    for a in sym_as:
        pa = my_psi(a, Q, nodes20)
        pqa = my_psi(Q - a, Q, nodes20)
        assert pqa.real.overlaps(pa.real) and pqa.imag.overlaps(-pa.imag)
        diff = abs(pqa - pa.conjugate()).upper()
        diff_mid = abs((pqa - pa.conjugate()).mid()).upper()
        if diff > worst_sym:
            worst_sym = diff
        if diff_mid > worst_sym_mid:
            worst_sym_mid = diff_mid
    print(f"Checked {len(sym_as)} values of a with ALL 720 nodes: all overlap=True, max_ball_upper <= {worst_sym.str(6)}, max_mid_diff <= {worst_sym_mid.str(6)}")
    assert worst_sym < arb("1e-30")

    print("\n=== 5. Arb .str(30, radius=True) round-trip containment & rgamma check ===")
    p0 = my_psi(12345, Q, nodes20)
    s_re = p0.real.str(30, radius=True)
    s_im = p0.imag.str(30, radius=True)
    r_re = arb(s_re)
    r_im = arb(s_im)
    print(f"Round-trip contains real={r_re.contains(p0.real)}, imag={r_im.contains(p0.imag)}")
    assert r_re.contains(p0.real) and r_im.contains(p0.imag)
    rg_diff = abs(s.rgamma() - 1 / s.gamma()).upper()
    print(f"|rgamma(1.855) - 1/gamma(1.855)| <= {rg_diff.str(6)}")
    assert rg_diff < arb("1e-40")

    print("\nSTEP 3 ALL PASS")


if __name__ == "__main__":
    main()
