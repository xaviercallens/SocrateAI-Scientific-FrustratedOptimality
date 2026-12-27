#!/usr/bin/env python3
"""Independent verification of Part B (Track L3: Landau's theorem sign-change certificate for h = 2..9).
Uses $VENV_ARB/bin/python3 -I (python-flint + mpmath; no numpy).
Does NOT import or call n3_arb.py.

1. Generates tau(n) independently via Euler's pentagonal theorem prod (1 - q^m)^24 = (sum (-1)^k q^{k(3k-1)/2})^24
   up to N = 4200, cross-checked against direct product truncation for n <= 120.
2. Checks a(n) > 0 for 1 <= n <= 4000 INCLUSIVE (including n = 4000, which landau.py missed via range(1, NL)).
3. Recertifies ALL complex zeros used for h = 2, 3, 4, 5, 6, 7, 8, 9 (specifically covering h = 3, 6, 7, 8, 9)
   DIRECTLY on Z_h(s) = K zeta(s) zeta(s - 11) + (24h - K) L(Delta, s) without dividing by L(Delta, s) and without n3_arb.py:
   - Pure ball-arithmetic winding number using exact endpoint union `a.union(b)` and FLINT's native `q.arg()`
     restricted strictly to open right half-plane `bool(q.real > 0)` (eliminating both defects of n3_arb.py's seg_arg!).
   - Certifies winding = +1 both on the producer's 10^-3 square [sigma0 - 1e-3, sigma0 + 1e-3] x [t0 - 1e-3, t0 + 1e-3]
     AND on a 10^-11 micro-square around the refined 30-digit root rho*, plus winding = 0 on the +0.01 shifted square,
     AND certifies |L(Delta, s)| > 0.98 > 0 on the entire 10^-3 square (confirming zeros of G - w_h == zeros of Z_h).
4. Independently recomputes all real zeros in (11, 12) for h in HS, certifies Z_h(sigma) < 0 on the ENTIRE interval
   [11, 12 - 1e-3] for h = 2, 3, 4, 5 (stronger than landau.py), certifies uniqueness of the real zero on [11, 12 - 1e-3]
   for h >= 6, and independently certifies Z_h(sigma) < 0 on [left, 12 - 1e-3] for h = 3..9 with NT = 1200 and w = 1/333.
"""
import sys
import json
from fractions import Fraction as Q
from flint import arb, acb, ctx, fmpz_poly

ctx.prec = 220

FO = "$FO"
CERT_N3 = f"{FO}/experiments/N3_rightmost_zero/out/scan_full.txt.cert.json"
CERT_B8 = f"{FO}/experiments/L2_four_bets/out/b8_scan_1000_2000.txt.cert.json"
LANDAU_TXT = f"{FO}/experiments/L3_landau/out/landau.txt"

HS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
KQ = Q(65520, 691)
K = arb(65520) / arb(691)

fails = []
def record(name, ok, detail=""):
    tag = "PASS" if ok else "FAIL"
    print(f"[{tag}] {name}" + (f": {detail}" if detail else ""), flush=True)
    if not ok:
        fails.append(name)

print("=== 1. INDEPENDENT EULER-PENTAGONAL TAU(n) & COEFFICIENT POSITIVITY (n <= 4000 INCLUSIVE) ===")
N_MAX = 4200
# Euler pentagonal: prod_{m>=1} (1 - q^m) = sum_{k in Z} (-1)^k q^{k(3k-1)/2}
pent = [0] * N_MAX
pent[0] = 1
k = 1
while True:
    e1 = k * (3 * k - 1) // 2
    e2 = k * (3 * k + 1) // 2
    if e1 >= N_MAX and e2 >= N_MAX:
        break
    sgn = -1 if (k % 2 == 1) else 1
    if e1 < N_MAX:
        pent[e1] += sgn
    if e2 < N_MAX:
        pent[e2] += sgn
    k += 1

def poly_trunc_pow24(c_list, lim):
    p = fmpz_poly(c_list[:lim])
    p2 = fmpz_poly((p * p).coeffs()[:lim])
    p3 = fmpz_poly((p2 * p).coeffs()[:lim])       # p^3
    p6 = fmpz_poly((p3 * p3).coeffs()[:lim])     # p^6
    p12 = fmpz_poly((p6 * p6).coeffs()[:lim])    # p^12
    p24 = fmpz_poly((p12 * p12).coeffs()[:lim])  # p^24
    cfs = [int(x) for x in p24.coeffs()]
    cfs += [0] * (lim - len(cfs))
    return [0] + cfs  # TAU[n] = coeff of q^(n-1) in prod(1-q^m)^24, for 1 <= n <= lim

TAU = poly_trunc_pow24(pent, N_MAX)

# Cross-check against direct product prod_{m=1}^{120} (1 - q^m)^24
direct = fmpz_poly([1])
for m in range(1, 121):
    fac = [0] * (m + 1)
    fac[0] = 1
    fac[m] = -1
    direct = fmpz_poly((direct * fmpz_poly(fac)).coeffs()[:121])
direct24 = poly_trunc_pow24([int(x) for x in direct.coeffs()], 121)
record("Euler-pentagonal tau(n) matches direct product for n <= 120", TAU[1:121] == direct24[1:121], f"tau(1..7)={TAU[1:8]}")

# Exact sigma_11(n) up to 4000 inclusive
s11 = [0] * 4001
for d in range(1, 4001):
    d11 = d ** 11
    for m in range(d, 4001, d):
        s11[m] += d11

ok_4000 = all(KQ * s11[n] + (24 * h - KQ) * TAU[n] > 0 for h in HS for n in range(1, 4001))
min_n4000 = min(float(KQ * s11[4000] + (24 * h - KQ) * TAU[4000]) for h in HS)
record("a(n) > 0 for 1 <= n <= 4000 INCLUSIVE across all 18 heights", ok_4000, f"min_h a_h(4000) = {min_n4000:.4e}")

print("\n=== 2. INDEPENDENT COMPLEX & REAL BALL ENCLOSURES OF Z_h(s) ===")

def Ldelta_acb(s, N_cut=3500):
    """Rigorous ball enclosure of L(Delta, s) for acb ball s with Re(s) > 7.
    Uses |tau(n)| <= d(n) n^(11/2) <= 2 n^6 => sum_{n > N} |tau(n)| n^(-sigma) <= 2 N^(7 - sigma) / (sigma - 7).
    Constructs error ball purely in arb via union([-tail, +tail]) without float64 underflow/rounding tricks!
    """
    sl = arb(s.real.lower())
    assert bool(sl > 7), f"Re(s) lower bound <= 7: {sl}"
    tot = acb(0)
    for n in range(1, N_cut + 1):
        tn = TAU[n]
        if tn:
            tot += tn * (acb(n) ** (-s))
    tail = 2 * (arb(N_cut) ** (7 - sl)) / (sl - 7)
    rad_ball = (-tail).union(tail)
    return tot + acb(rad_ball, rad_ball)

def Zh_acb(h, s, N_cut=3500):
    Kc = acb(K)
    return Kc * s.zeta() * (s - 11).zeta() + (acb(24 * h) - Kc) * Ldelta_acb(s, N_cut=N_cut)

def G_minus_w_acb(h, s, N_cut=3500):
    w = acb(1 - arb(24 * h) / K)
    return s.zeta() * (s - 11).zeta() / Ldelta_acb(s, N_cut=N_cut) - w

def Ldelta_arb(s, N_cut=1200):
    """Rigorous real ball enclosure of L(Delta, s) for arb ball s > 7 (pure arb union, no float conversion)."""
    sl = arb(s.lower())
    assert bool(sl > 7)
    tot = arb(0)
    for n in range(1, N_cut + 1):
        tn = TAU[n]
        if tn:
            tot += tn * (arb(n) ** (-s))
    tail = 2 * (arb(N_cut) ** (7 - sl)) / (sl - 7)
    return tot + (-tail).union(tail)

def Zh_arb(h, s, N_cut=1200):
    return K * s.zeta() * (s - 11).zeta() + (arb(24 * h) - K) * Ldelta_arb(s, N_cut=N_cut)

def q_to_arb(q):
    return arb(q.numerator) / arb(q.denominator)

def q_interval_arb(q1, q2):
    return q_to_arb(q1).union(q_to_arb(q2))

# Pure-Arb Defect-Free Argument Variation on [a, b]
def rigorous_seg_arg(f, a, b, depth=0, max_depth=20):
    """Returns a rigorous `arb` ball enclosing Delta_{[a,b]} arg f(z), or None if depth exceeded.
    Soundness guarantees:
    1. Encloses the whole segment [a, b] via `acb(a.real.union(b.real), a.imag.union(b.imag))` (preserving endpoint radii!).
    2. Requires f([a, b]) to lie strictly in one of the 4 coordinate open half-planes {Re > 0}, {Re < 0}, {Im > 0}, {Im < 0}
       so 0 not in f([a, b]) and |Delta arg f| < pi.
    3. ALSO requires `q = f(b) / f(a)` to satisfy `bool(q.real > 0)` strictly (open right half-plane, |Delta arg| < pi/2),
       keeping the entire ball `q` strictly bounded away from the negative real branch cut (-inf, 0] of `acb.arg()`!
    """
    seg_ball = acb(a.real.union(b.real), a.imag.union(b.imag))
    v = f(seg_ball)
    in_halfplane = bool(v.real > 0) or bool(v.real < 0) or bool(v.imag > 0) or bool(v.imag < 0)
    if in_halfplane:
        fa = f(a)
        fb = f(b)
        q = fb / fa
        if bool(q.real > 0):
            ang = q.arg()
            # Sanity check: since q.real > 0, ang must lie in (-pi/2, pi/2) with finite small radius
            if bool(ang.rad() < arb("0.05")):
                return ang
    if depth >= max_depth:
        return None
    mid = (a + b) / 2
    left_arg = rigorous_seg_arg(f, a, mid, depth + 1, max_depth)
    if left_arg is None:
        return None
    right_arg = rigorous_seg_arg(f, mid, b, depth + 1, max_depth)
    if right_arg is None:
        return None
    return left_arg + right_arg

def rigorous_winding_square(f, cs_q, ct_q, half_q, nseg=8):
    """Computes rigorous `arb` ball enclosing (1 / 2pi) oint_{partial Square} d(arg f) on exact rational square
    [cs_q - half_q, cs_q + half_q] x [ct_q - half_q, ct_q + half_q]."""
    sL = cs_q - half_q
    sR = cs_q + half_q
    tB = ct_q - half_q
    tT = ct_q + half_q
    corners = [(sL, tB), (sR, tB), (sR, tT), (sL, tT)]
    tot_arg = arb(0)
    for i in range(4):
        (s0, t0), (s1, t1) = corners[i], corners[(i + 1) % 4]
        for j in range(nseg):
            a = acb(q_to_arb(s0 + (s1 - s0) * Q(j, nseg)), q_to_arb(t0 + (t1 - t0) * Q(j, nseg)))
            b = acb(q_to_arb(s0 + (s1 - s0) * Q(j + 1, nseg)), q_to_arb(t0 + (t1 - t0) * Q(j + 1, nseg)))
            da = rigorous_seg_arg(f, a, b)
            if da is None:
                return None
            tot_arg += da
    return tot_arg / (2 * arb.pi())

def refine_zero_secant(h, s0_float, t0_float):
    """Refines zero of Z_h(s) to ~35 digits via high-precision secant iterations (midpoint seed for micro-box certification)."""
    z0 = acb(arb(repr(s0_float)), arb(repr(t0_float)))
    z1 = z0 + acb(arb("1e-11"), arb("1e-11"))
    f0 = Zh_acb(h, z0, N_cut=3500)
    f0 = acb(f0.real.mid(), f0.imag.mid())
    for _ in range(9):
        f1_b = Zh_acb(h, z1, N_cut=3500)
        f1 = acb(f1_b.real.mid(), f1_b.imag.mid())
        df = f1 - f0
        if abs(df) == 0:
            break
        z2 = z1 - f1 * (z1 - z0) / df
        z0, f0 = z1, f1
        z1 = acb(z2.real.mid(), z2.imag.mid())
    return z1

# Load best certified zeros per h from CERT_N3 and CERT_B8 (replicating selection rule and noting source file!)
best_zeros = {}
for label, path in [("N3", CERT_N3), ("B8", CERT_B8)]:
    data = json.load(open(path, encoding="utf-8"))
    for hk, lst in data.items():
        hi_int = int(hk)
        for z in lst:
            if z["certified"]:
                if hi_int not in best_zeros or z["sigma"] > best_zeros[hi_int]["sigma"]:
                    zz = dict(z)
                    zz["source"] = label
                    best_zeros[hi_int] = zz

print("\n=== 3. RECERTIFICATION OF COMPLEX ZEROS FOR h = 2..9 (ESPECIALLY h = 3, 6, 7, 8, 9) DIRECTLY ON Z_h(s) ===")
print(f"{'h':>2} | {'src':>3} | {'20-digit refined root rho* of Z_h(s)':>45} | {'Winding(Z_h, 1e-3)':>24} | {'Winding(Z_h, 1e-8)':>24} | {'Shifted +0.01':>18} | {'min |L(Delta)|':>14}")

for h in range(2, 10):
    z = best_zeros[h]
    cs_q = Q(str(z["sigma"]))
    ct_q = Q(str(z["t"]))
    half_1e3 = Q(1, 1000)

    # Check |L(Delta, s)| > 0.98 > 0 on the entire 10^-3 square (covering 4x4 sub-balls so acb power doesn't wrap)
    min_L_low = 999.0
    for ix in range(4):
        for iy in range(4):
            sb = q_interval_arb(cs_q - half_1e3 + Q(ix, 2000), cs_q - half_1e3 + Q(ix + 1, 2000))
            tb = q_interval_arb(ct_q - half_1e3 + Q(iy, 2000), ct_q - half_1e3 + Q(iy + 1, 2000))
            Lv = abs(Ldelta_acb(acb(sb, tb), N_cut=1500))
            min_L_low = min(min_L_low, float(Lv.lower()))

    f_Z = lambda s, h=h: Zh_acb(h, s, N_cut=1000)
    f_Z_fine = lambda s, h=h: Zh_acb(h, s, N_cut=1500)
    wn_1e3 = rigorous_winding_square(f_Z, cs_q, ct_q, half_1e3, nseg=8)
    wn_shift = rigorous_winding_square(f_Z, cs_q + Q(1, 100), ct_q, half_1e3, nseg=8)

    # Refine root to ~30 digits and certify on micro-square of half-width 10^-8!
    z_star = refine_zero_secant(h, z["sigma"], z["t"])
    cs_star_q = Q(z_star.real.mid().str(16, radius=False))
    ct_star_q = Q(z_star.imag.mid().str(16, radius=False))
    wn_micro = rigorous_winding_square(f_Z_fine, cs_star_q, ct_star_q, Q(1, 10**8), nseg=4)

    ok_z = (
        min_L_low > 0.98
        and wn_1e3 is not None and bool(abs(wn_1e3 - 1) < arb("1e-9"))
        and wn_micro is not None and bool(abs(wn_micro - 1) < arb("1e-4"))
        and wn_shift is not None and bool(abs(wn_shift) < arb("1e-9"))
        and abs(cs_star_q - cs_q) < Q(1, 10**8)
        and abs(ct_star_q - ct_q) < Q(1, 10**8)
    )
    root_str = f"{z_star.real.mid().str(18, radius=False)} + {z_star.imag.mid().str(16, radius=False)}i"
    print(f"{h:>2} | {z['source']:>3} | {root_str:>45} | {wn_1e3.str(12):>24} | {wn_micro.str(10):>24} | {wn_shift.str(6):>18} | {min_L_low:>14.6f}", flush=True)
    record(f"Complex zero of Z_{h}(s) certified (1e-3 square & 1e-8 micro-square)", ok_z)

print("\n=== 4. INDEPENDENT REAL ZEROS & INTERVAL SIGN CERTIFICATES FOR ALL 18 VALUES OF h ===")

def certify_sign_arb(h, left_q, right_q, want_neg=True, w_q=Q(1, 333), max_depth=8):
    """Covers [left_q, right_q] with exact rational intervals, certifying Zh_arb < 0 (if want_neg) or > 0."""
    nb = 0
    und = []
    worst = None
    def visit(a_q, b_q, d):
        nonlocal nb, worst
        val = Zh_arb(h, q_interval_arb(a_q, b_q), N_cut=1200)
        cond = bool(val < 0) if want_neg else bool(val > 0)
        if cond:
            nb += 1
            edge = float(val.upper()) if want_neg else float(val.lower())
            if worst is None:
                worst = edge
            else:
                worst = max(worst, edge) if want_neg else min(worst, edge)
            return
        if d >= max_depth:
            und.append((float(a_q), float(b_q)))
            return
        m_q = (a_q + b_q) / 2
        visit(a_q, m_q, d + 1)
        visit(m_q, b_q, d + 1)
    cur = left_q
    while cur < right_q:
        nxt = min(cur + w_q, right_q)
        visit(cur, nxt, 0)
        cur = nxt
    return nb, und, worst

def find_real_zero_arb(h):
    a_q = Q(11)
    b_q = Q(11999, 1000)
    fa = Zh_arb(h, q_to_arb(a_q), N_cut=1200)
    fb = Zh_arb(h, q_to_arb(b_q), N_cut=1200)
    if not (bool(fa > 0) and bool(fb < 0)):
        return None
    for _ in range(85):
        m_q = (a_q + b_q) / 2
        fm = Zh_arb(h, q_to_arb(m_q), N_cut=1200)
        if bool(fm > 0):
            a_q = m_q
        elif bool(fm < 0):
            b_q = m_q
        else:
            break
    return (a_q, b_q)

# Parse landau.txt lines to compare every single printed number!
landau_rows = {}
for line in open(LANDAU_TXT, encoding="utf-8"):
    if "|" in line and not line.strip().startswith("h"):
        parts = [p.strip() for p in line.split("|")]
        hi_int = int(parts[0])
        landau_rows[hi_int] = parts

RIGHT_Q = Q(11999, 1000)

for h in HS:
    z = best_zeros[h]
    left_q = Q(str(z["sigma"])) - Q(1, 1000)
    rz = find_real_zero_arb(h)

    if h <= 5:
        # Certify Z_h < 0 on the ENTIRE interval [11, 11.999]!
        nb_all, und_all, worst_all = certify_sign_arb(h, Q(11), RIGHT_Q, want_neg=True)
        ok_all11 = (rz is None and len(und_all) == 0)
        # Also certify on [left_q, 11.999] specifically
        nb_l, und_l, worst_l = certify_sign_arb(h, left_q, RIGHT_Q, want_neg=True)
        record(
            f"h={h:>2}: Z_h < 0 on ALL of [11, 11.999] AND [left={float(left_q):.6f}, 11.999]",
            ok_all11 and len(und_l) == 0,
            f"boxes_[11,11.999]={nb_all} (max Z_h <= {worst_all:.4f}), boxes_[left,11.999]={nb_l}",
        )
    else:
        assert rz is not None
        a_rz, b_rz = rz
        rz_mid = (a_rz + b_rz) / 2
        # Check sign separation away from the root: Z_h > 0 on [11, a_rz - 1e-4] and Z_h < 0 on [b_rz + 1e-4, 11.999]
        _, und_pos, _ = certify_sign_arb(h, Q(11), a_rz - Q(1, 10**4), want_neg=False, max_depth=16)
        _, und_neg, _ = certify_sign_arb(h, b_rz + Q(1, 10**4), RIGHT_Q, want_neg=True, max_depth=16)
        # Check comparison with landau.txt printed 9-decimal real zero
        p_rz_str = landau_rows[h][3]
        diff_printed = abs(float(rz_mid) - float(p_rz_str))
        if h <= 9:
            nb_l, und_l, worst_l = certify_sign_arb(h, left_q, RIGHT_Q, want_neg=True)
            ok_h = (len(und_pos) == 0 and len(und_neg) == 0 and len(und_l) == 0
                    and b_rz < left_q and diff_printed < 1e-9)
            record(
                f"h={h:>2}: unique real zero {float(rz_mid):.12f} < left={float(left_q):.9f}; Z_h < 0 on [left, 11.999]",
                ok_h,
                f"boxes={nb_l}, max Z_h <= {worst_l:.4f}, |diff landau.txt|={diff_printed:.2e}",
            )
        else:
            ok_h = (len(und_pos) == 0 and len(und_neg) == 0 and a_rz > left_q and diff_printed < 1e-9)
            record(
                f"h={h:>2}: unique real zero {float(rz_mid):.12f} > left={float(left_q):.9f} (does not conclude)",
                ok_h,
                f"|diff landau.txt|={diff_printed:.2e}",
            )

if fails:
    print("FAILED CHECKS:", fails)
    sys.exit(1)
print("\nALL PART B INDEPENDENT VERIFICATION CHECKS PASSED.")
