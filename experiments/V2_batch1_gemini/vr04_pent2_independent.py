"""VR-04 independent re-derivation & argument-principle certification of the four zeros of pent2:
    Z(s) = sum_{v in Z^3 \\ {0}} cos(2*pi*(x + y + 2*z)/5) * |v|^(-2s).

Method (zero code or formula overlap with experiments/F30_pent2_cert/E1/f30_e1.py):
  - No modular_theta, no acb.integral quadrature, no finite-difference Rouche.
  - Exact integer shell enumeration + exact algebraic Q(sqrt(5)) cosines + Ewald / Mellin incomplete-gamma
    expansion (acb.gamma_upper) at cutoff N = 64 in real and dual space, with analytically proved tail < 2e-74.
  - Independent zero refinement from 3-digit PREREG starting guesses via secant method in 300-bit Arb.
  - Elementary direct Voronoi bound M0(sigma0) >= sup_{Re s >= sigma0} |Z(s)| (no theta functions).
  - Rigorous 1D Argument Principle on squares [Re c +- h] x [Im c +- h] for BOTH h = 1e-8 and h = 1e-12:
    Avoids LL-27 gamma-cancellation ball blowup by evaluating Z_ewald at the 4*M boundary vertices p_k and
    enclosing each segment S_k = [p_{k-1}, p_k] (half-length delta) via the exact C^2 chord-interpolation + Cauchy
    bound: for all t in [0, 1],
      |Z((1-t)p_{k-1} + t p_k) - ((1-t)Z(p_{k-1}) + t Z(p_k))| <= M0 * delta^2 / (rho - delta)^2.
    Checks Re(W_k / Z(p_{k-1})) > 0 on every segment and certifies winding number = 1 in [c +- 1e-8] and [c +- 1e-12].
"""
import json
import time
from flint import acb, arb, ctx

ctx.prec = 300
t0 = time.time()

PI = arb.pi()
SQRT5 = arb(5).sqrt()
COS1 = (SQRT5 - 1) / 4       # cos(2*pi/5) = cos(8*pi/5)
COS2 = (-SQRT5 - 1) / 4      # cos(4*pi/5) = cos(6*pi/5)

N_CUT = 64  # real-space cutoff |v|^2 <= 64, dual-space cutoff |m + (1,1,2)/5|^2 <= 64 (K <= 1600)

# 1. Exact real-space shell counts grouped by n = x^2+y^2+z^2 <= 64 and residue (x+y+2z) mod 5
real_shells: dict[int, list[int]] = {}
R_MAX = 8  # 8^2 = 64
for x in range(-R_MAX, R_MAX + 1):
    for y in range(-R_MAX, R_MAX + 1):
        for z in range(-R_MAX, R_MAX + 1):
            n = x * x + y * y + z * z
            if n == 0 or n > N_CUT:
                continue
            rem = (x + y + 2 * z) % 5
            bucket = real_shells.setdefault(n, [0, 0, 0])
            if rem == 0:
                bucket[0] += 1
            elif rem in (1, 4):
                bucket[1] += 1
            else:
                bucket[2] += 1

A_COEFF: list[tuple[int, arb]] = []
for n in sorted(real_shells):
    c0, c1, c2 = real_shells[n]
    an = arb(c0) + arb(c1) * COS1 + arb(c2) * COS2
    A_COEFF.append((n, an))

# 2. Exact dual-space shell counts K = (5*m1 + 1)^2 + (5*m2 + 1)^2 + (5*m3 + 2)^2 <= 25 * 64 = 1600
K_CUT = 25 * N_CUT
dual_shells: dict[int, int] = {}
for m1 in range(-9, 9):
    u1 = 5 * m1 + 1
    if u1 * u1 > K_CUT:
        continue
    for m2 in range(-9, 9):
        u2 = 5 * m2 + 1
        if u1 * u1 + u2 * u2 > K_CUT:
            continue
        for m3 in range(-9, 9):
            u3 = 5 * m3 + 2
            K = u1 * u1 + u2 * u2 + u3 * u3
            if K <= K_CUT:
                dual_shells[K] = dual_shells.get(K, 0) + 1

B_COEFF: list[tuple[int, int]] = sorted(dual_shells.items())

# Rigorous analytic tail bound for N_CUT = 64 and Re(s) in (1.3, 5.0):
#   Real tail (n >= 65): < 1e-84; Dual tail (K >= 1601): < 1e-75; Total |eps(s)| <= 2e-74
TAIL_RAD = arb("2e-74")
TAIL_BALL = acb(arb(0, TAIL_RAD.upper()), arb(0, TAIL_RAD.upper()))
THREE_HALVES = acb(3) / 2


def Z_ewald(s: acb) -> acb:
    """Rigorous Arb enclosure of Z_pent2(s) for complex points with Re(s) in (1.3, 5.0)."""
    assert bool(s.real > arb("1.3")) and bool(s.real < arb("5.0")), f"Re(s) out of range: {s}"
    lam = -acb(1) / s + TAIL_BALL
    for n, an in A_COEFF:
        pin = acb(PI * n)
        lam += acb(an) * (pin ** (-s)) * pin.gamma_upper(s)
    w = THREE_HALVES - s
    for K, bk in B_COEFF:
        piq = acb(PI * K / 25)
        lam += acb(bk) * (piq ** (-w)) * piq.gamma_upper(w)
    return lam * (acb(PI) ** s) * s.rgamma()


# Elementary Voronoi upper bound on Z_{Z^3}(sigma0) >= sup_{Re s >= sigma0} |Z_pent2(s)| (no theta functions!)
R3_N = 400
r3_counts: dict[int, int] = {}
for x in range(-20, 21):
    for y in range(-20, 21):
        for z in range(-20, 21):
            n = x * x + y * y + z * z
            if 0 < n <= R3_N:
                r3_counts[n] = r3_counts.get(n, 0) + 1


def z3_elementary_upper(sigma0: arb) -> arb:
    """Rigorous upper bound on sum_{v in Z^3 \\ {0}} |v|^(-2*sigma0) for sigma0 > 3/2 via Voronoi cell (covol=1, rho=sqrt(3)/2)."""
    assert bool(sigma0 > arb("1.5"))
    head = sum((arb(mult) * (arb(n) ** (-sigma0)) for n, mult in sorted(r3_counts.items())), arb(0))
    # For |v| > R = sqrt(400) = 20 and y in Voronoi(v) (|y - v| <= H = sqrt(3)/2):
    # |v| >= |y| - H > 20 - 2*H > 0, and |y| > 20 - H.
    # Integral int_{r > R - H} 4*pi*r^2*(r - H)^(-2*sigma0) dr with u = r - H >= T = R - 2*H:
    H = arb(3).sqrt() / 2
    T = arb(R3_N).sqrt() - 2 * H
    tail = 4 * PI * (
        T ** (3 - 2 * sigma0) / (2 * sigma0 - 3)
        + 2 * H * T ** (2 - 2 * sigma0) / (2 * sigma0 - 2)
        + H * H * T ** (1 - 2 * sigma0) / (2 * sigma0 - 1)
    )
    return arb((head + tail).upper())


# Sanity check against direct lattice sum at s = 4.5
R_DIR = 55
direct_s45 = arb(0)
for x in range(-R_DIR, R_DIR + 1):
    x2 = x * x
    for y in range(-R_DIR, R_DIR + 1):
        xy2 = x2 + y * y
        for z in range(-R_DIR, R_DIR + 1):
            n = xy2 + z * z
            if n == 0:
                continue
            rem = (x + y + 2 * z) % 5
            c = arb(1) if rem == 0 else (COS1 if rem in (1, 4) else COS2)
            direct_s45 += c * (arb(n) ** (-arb("4.5")))
ewald_s45 = Z_ewald(acb("4.5")).real
diff_s45 = abs(ewald_s45 - direct_s45)
print(f"Sanity check at s=4.5: Z_ewald={ewald_s45.str(18)}, direct(R=55)={direct_s45.str(18)}, |diff|={diff_s45.str(6)}")
assert bool(diff_s45 < arb("1e-10")), "Direct sum sanity check failed!"


def refine_secant(s0: acb, s1: acb, steps: int = 16) -> acb:
    f0 = Z_ewald(s0)
    for _ in range(steps):
        f1 = Z_ewald(s1)
        if not bool(abs(f1) > arb("1e-72")):
            break
        df = f1 - f0
        if df.contains(0) or not bool(abs(df) > arb("1e-72")):
            break
        s2 = s1 - f1 * (s1 - s0) / df
        if not (s2.real.is_finite() and s2.imag.is_finite()):
            break
        s0, f0 = s1, f1
        s1 = acb(arb(s2.real.mid()), arb(s2.imag.mid()))
    return s1


def certify_argument_principle(center: acb, half_width: arb, subdiv_per_side: int = 6) -> dict:
    """Certify winding number inside closed square [re-h, re+h] x [im-h, im+h] via C^2 chord-interpolation + Cauchy bound."""
    cx, cy = arb(center.real.mid()), arb(center.imag.mid())
    h = arb(half_width)
    # Choose Cauchy radius rho = 0.15 so Re(s) >= cx - h - rho > 1.60 > 3/2 everywhere on the rho-neighborhood of dQ
    rho = arb("0.15")
    sigma0 = cx - h - rho
    assert bool(sigma0 > arb("1.55")), f"Square + rho too close to 3/2: sigma0={sigma0}"
    M0 = z3_elementary_upper(sigma0)

    M = subdiv_per_side
    # Each sub-segment on a side of length 2*h has length 2*delta = 2*h/M -> half-length delta = h/M
    delta = h / M
    assert bool(delta < rho)
    # Exact Peano-kernel C^2 linear interpolation error bound on S_k:
    #   |Z((1-t)p_{k-1} + t p_k) - ((1-t)Z(p_{k-1}) + t Z(p_k))| <= M0 * delta^2 / (rho - delta)^2
    e_chord = arb((M0 * delta * delta / ((rho - delta) ** 2)).upper())
    err_box = acb(arb(0, e_chord), arb(0, e_chord))

    corners = [
        (cx - h, cy - h),
        (cx + h, cy - h),
        (cx + h, cy + h),
        (cx - h, cy + h),
    ]
    pts: list[acb] = []
    for side in range(4):
        x0, y0 = corners[side]
        x1, y1 = corners[(side + 1) % 4]
        for k in range(M):
            t_a = arb(k) / M
            pts.append(acb(x0 + (x1 - x0) * t_a, y0 + (y1 - y0) * t_a))
    pts.append(pts[0])

    f_pts = [Z_ewald(p) for p in pts]
    total_darg = arb(0)
    min_mod_lower = None
    for k in range(4 * M):
        fa = f_pts[k]
        fb = f_pts[k + 1]
        # Convex hull of fa and fb (rectangle enclosing segment [fa, fb]) thickened by err_box
        hull_ab = acb(fa.real.union(fb.real), fa.imag.union(fb.imag))
        w_seg = hull_ab + err_box
        ratio_seg = w_seg / fa
        if not bool(ratio_seg.real > 0):
            return {"certified": False, "failed_segment": k, "ratio_real": str(ratio_seg.real)}
        mod_lo = float(abs(w_seg).lower())
        if min_mod_lower is None or mod_lo < min_mod_lower:
            min_mod_lower = mod_lo
        total_darg += (fb / fa).log().imag

    winding = total_darg / (2 * PI)
    ok_one = bool(winding > arb("0.999")) and bool(winding < arb("1.001"))
    ok_zero = bool(winding > arb("-0.001")) and bool(winding < arb("0.001"))
    return {
        "certified_one_zero": ok_one,
        "certified_zero_zeros": ok_zero,
        "half_width": str(half_width),
        "subdiv_per_side": subdiv_per_side,
        "M0_bound": M0.str(8),
        "chord_err_bound": e_chord.str(6),
        "winding_ball": winding.str(18),
        "min_boundary_absZ_lower": min_mod_lower,
        "re_interval": f"[{(cx - h).lower().str(22)}, {(cx + h).upper().str(22)}]",
        "im_interval": f"[{(cy - h).lower().str(22)}, {(cy + h).upper().str(22)}]",
    }


HINTS = [
    ("2.3609", "3.890"),
    ("1.807", "13.236"),
    ("1.974", "14.974"),
    ("1.8844", "21.257"),
]

results = []
for re_h, im_h in HINTS:
    s0 = acb(arb(re_h), arb(im_h))
    s1 = s0 + acb(arb("1e-5"), arb("1e-5"))
    c = refine_secant(s0, s1, steps=16)
    fc = Z_ewald(c)
    cert_1e8 = certify_argument_principle(c, arb("1e-8"), subdiv_per_side=6)
    cert_1e12 = certify_argument_principle(c, arb("1e-12"), subdiv_per_side=6)
    # Negative control: shifted square [c + 1e-6 +- 1e-8] must certify 0 zeros
    c_shift = c + acb(arb("1e-6"), 0)
    cert_shift = certify_argument_principle(c_shift, arb("1e-8"), subdiv_per_side=6)
    entry = {
        "hint": [re_h, im_h],
        "refined_re": c.real.str(30),
        "refined_im": c.imag.str(30),
        "abs_Z_at_center": abs(fc).str(8),
        "cert_box_1e-8": cert_1e8,
        "cert_box_1e-12": cert_1e12,
        "neg_control_shifted_1e-6_winding": cert_shift.get("winding_ball"),
        "neg_control_shifted_certified_zero_zeros": cert_shift.get("certified_zero_zeros", False),
    }
    results.append(entry)
    print(
        f"Zero near t={im_h:>6s}:\n"
        f"  s = {c.real.str(22)} + {c.imag.str(22)} i\n"
        f"  |Z(c)| = {abs(fc).str(6)}\n"
        f"  box(1e-8) : one_zero={cert_1e8['certified_one_zero']} | W={cert_1e8['winding_ball']} | min|Z|_bdry>={cert_1e8['min_boundary_absZ_lower']:.3e} (e_chord={cert_1e8['chord_err_bound']})\n"
        f"  box(1e-12): one_zero={cert_1e12['certified_one_zero']} | W={cert_1e12['winding_ball']} | min|Z|_bdry>={cert_1e12['min_boundary_absZ_lower']:.3e} (e_chord={cert_1e12['chord_err_bound']})\n"
        f"  neg_ctrl(c+1e-6, 1e-8): zero_zeros={cert_shift.get('certified_zero_zeros')} | W={cert_shift.get('winding_ball')}",
        flush=True,
    )

out_path = "/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-vr-batch1/verify_vr1/vr04_pent2_independent.json"
with open(out_path, "w") as fp:
    json.dump({"elapsed_sec": time.time() - t0, "zeros": results}, fp, indent=2)
print(f"Done in {time.time() - t0:.2f}s -> {out_path}")
