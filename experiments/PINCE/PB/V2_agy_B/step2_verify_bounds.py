"""Independent Step-2 audit of analytical and quadrature bounds in pb_stageB.py.
Does NOT import pb_stageB.py. Tests:
1. FLINT semantics: acb(0).modular_theta indexing, arb(0, ball) radius behavior, str(90, radius=True) round-trip containment.
2. Explicit counterexample g(z) = T_{2*GLn}(z) proving Trefethen ATAP Th. 19.3 uses n = N_pts - 1 (n+1 points),
   so pb_stageB.py's RHO**(-2*GLn) underestimates the Gauss-Legendre bound by a factor of RHO^2 = 16 (and violates the actual
   GL error on T_{2*GLn} by >10x at rho = 4 for GLn = 2, 28, 40).
3. Dense sampling on the shifted Bernstein ellipse m + h * E_4 for NaCl and CsCl to verify Mbound(u1, u2), plus
   impact of the 16x QERR correction (and rez**(-s.real - 1)) on the certified radii of B0, B2, and B1.
"""
import json
import math
from flint import arb, acb, ctx

ctx.prec = 256
PI = arb.pi()
I = acb(0, 1)

print("=== 1. FLINT / Arb Semantics Checks ===")
tau_test = acb(arb("0.3"), arb("1.2"))
th = acb(0).modular_theta(tau_test)
th2_direct = sum((acb(0, 1) * PI * (acb(m) + arb("0.5")) ** 2 * tau_test).exp() for m in range(-25, 26))
th3_direct = sum((acb(0, 1) * PI * (acb(m) ** 2) * tau_test).exp() for m in range(-25, 26))
print("  |th[1] - th2_direct| =", abs(th[1] - th2_direct).upper().str(5))
print("  |th[2] - th3_direct| =", abs(th[2] - th3_direct).upper().str(5))
assert abs(th[1] - th2_direct) < arb("1e-60")
assert abs(th[2] - th3_direct) < arb("1e-60")

ball_x = arb("1.0") + arb(0, arb("0.25"))
wrap = arb(0, ball_x)
print("  ball_x =", ball_x, "-> arb(0, ball_x) =", wrap, "rad =", wrap.rad())
assert wrap.rad() >= ball_x.upper()

rt = arb(ball_x.str(90, radius=True))
print("  str(90) round-trip contains original:", rt.contains(ball_x))
assert rt.contains(ball_x)

print("\n=== 2. Counterexample to RHO**(-2*GLn) in Trefethen ATAP Thm 19.3 ===")
RHO = arb(4)
for GLn in (1, 2, 28, 40):
    GL = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]
    m_deg = 2 * GLn
    # Chebyshev T_{2*GLn}(x) = cos(2*GLn * acos(x)); on [-1, 1] exact integral is -2 / (m_deg^2 - 1)
    exact_I = -arb(2) / (m_deg * m_deg - 1)
    # Evaluate T_{m_deg}(xk) via Chebyshev recurrence
    quad_I = arb(0)
    for xk, wk in GL:
        t_prev, t_curr = arb(1), xk
        for _ in range(m_deg - 1):
            t_prev, t_curr = t_curr, 2 * xk * t_curr - t_prev
        quad_I += wk * t_curr
    actual_err = abs(exact_I - quad_I)
    # On E_rho, T_m(z) = (zeta^m + zeta^-m)/2 with |zeta| = rho, so sup_{z in E_rho} |T_m(z)| = (rho^m + rho^-m)/2
    M_ellipse = (RHO ** m_deg + RHO ** (-m_deg)) / 2
    pb_bound = arb(64) / 15 * M_ellipse * RHO ** (-2 * GLn) / (RHO ** 2 - 1)
    corrected_bound = arb(64) / 15 * M_ellipse * RHO ** (-2 * (GLn - 1)) / (RHO ** 2 - 1)
    ratio = actual_err / pb_bound
    print(f"  GLn={GLn:2d} (m={m_deg:2d}): actual |I - I_GLn| = {actual_err.str(8)} | "
          f"pb_stageB bound = {pb_bound.str(8)} (VIOLATED by {ratio.str(5)}x!) | "
          f"16x corrected bound = {corrected_bound.str(8)} (valid: {bool(corrected_bound >= actual_err)})")
    assert actual_err > pb_bound * 9
    assert corrected_bound > actual_err

print("\n=== 3. Dense Sampling of Integrand on Shifted Bernstein Ellipse m + h*E_4 ===")
def leg(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)

def check_ellipse_sample(crystal, T, sig_val, u1_f, u2_f, n_angles=128):
    q = 1
    for p in T:
        q *= p
    s = acb(arb(str(sig_val)))
    # Build CRT What independently
    L = {}
    SAW = arb(1)
    for p in T:
        x = acb(p) ** (-2 * s)
        D = (1 - x) * (1 - p * x)
        al = 1 + 2 * x * (p + 1 - p * x) / D
        be = -2 / D
        ga = -2 * x / D
        lp = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
        lh = [sum((lp[r] * (-2 * PI * I * acb(b * r) / p).exp() for r in range(p)), acb(0)) / p for b in range(p)]
        ubar = pow(q // p, -1, p)
        L[p] = (lh, ubar)
        SAW *= sum((abs(v) for v in lh), arb(0)).upper()
    What = []
    for a in range(q):
        v = acb(1)
        for p in T:
            v *= L[p][0][(a * L[p][1]) % p]
        What.append(v)

    u1, u2 = arb(str(u1_f)), arb(str(u2_f))
    m, h = (u1 + u2) / 2, (u2 - u1) / 2
    a_ax, b_ax = arb("2.125"), arb("1.875")
    max_seen = arb(0)
    min_rez = arb("1e100")
    max_absz = arb(0)
    for j in range(n_angles):
        th_ang = 2 * PI * j / n_angles
        z = m + h * (a_ax * th_ang.cos() + I * b_ax * th_ang.sin())
        min_rez = min(min_rez, z.real.lower())
        max_absz = max(max_absz, abs(z).upper())
        t = 1 / z
        tot = acb(0)
        for a in range(q):
            if crystal == "nacl":
                mth = acb(0).modular_theta(1 + acb(2 * a) / q + I * t)
                phi_a = mth[2] ** 3
            else:
                mth = acb(0).modular_theta(acb(8 * a) / q + 4 * I * t)
                phi_a = mth[2] ** 3 - mth[1] ** 3
            tot += What[a] * phi_a
        fz = (-(s + 1) * z.log()).exp() * tot
        max_seen = max(max_seen, abs(fz).upper())

    c = PI / (4 * q * q)
    rez_b = u1 * arb("0.4375")
    absz_b = u2 * arb("1.28125")
    a1 = (PI / (c * rez_b)).sqrt() / 2
    a2 = (-c * rez_b).exp() / (1 - (-3 * c * rez_b).exp())
    E = a1 if a1 < a2 else a2
    phi_b = 8 * absz_b ** arb("1.5") * E ** 3 if crystal == "nacl" else arb("1.5") * absz_b ** arb("1.5") * E * (1 + 2 * E) ** 2
    M_b = (rez_b ** (-s.real - 1) * SAW * phi_b).upper()
    print(f"  {crystal} T={T} [{u1_f}, {u2_f}]: min_Re_z={min_rez.str(6)} (>= {rez_b.str(6)}), "
          f"max_|z|={max_absz.str(6)} (<= {absz_b.str(6)}), max_|f|={max_seen.str(6)} <= Mbound={M_b.str(6)}")
    assert min_rez >= rez_b.lower() - arb("1e-50")
    assert max_absz <= absz_b.upper() + arb("1e-50")
    assert max_seen <= M_b

check_ellipse_sample("cscl", [11], "1.873", 1.0, 2.0)
check_ellipse_sample("cscl", [11], "1.873", 64.0, 128.0)
check_ellipse_sample("cscl", [11], "1.873", 16384.0, 24650.0)
check_ellipse_sample("nacl", [3, 5], "1.79", 1.0, 2.0)
check_ellipse_sample("nacl", [3, 5], "1.79", 256.0, 512.0)

print("\n=== 4. Impact of 16x QERR Correction on Certified JSON Files ===")
for fn in ("B0_cscl_11.json", "B2_cscl_7_11_19.json", "B1_nacl_3_5_11_17_29.json"):
    d = json.load(open(f"experiments/PINCE/PB/B/{fn}"))
    print(f"  File: {fn} (prec={d['prec']})")
    for row in d["values"]:
        sig = arb(row["s"][0])
        v = arb(row["value_re"])
        qerr_stored = arb(row["QERR"])
        tail_d = arb(row["TAIL_D"])
        tail_u = arb(row["TAIL_U"])
        scale = (PI ** sig * acb(sig).rgamma().real).upper()
        old_err_scaled = ((qerr_stored + tail_d + tail_u) * scale).upper()
        new_err_scaled = ((16 * qerr_stored + tail_d + tail_u) * scale).upper()
        added_extra = (15 * qerr_stored * scale).upper()
        corrected_rad = v.rad() + added_extra
        exceeds_stored_rad = new_err_scaled > arb(v.rad())
        still_excludes_zero = abs(v.mid()) > corrected_rad
        print(f"    s={row['s'][0][:10]}: stored v.rad={arb(v.rad()).str(4)} | "
              f"1*QERR*scale={old_err_scaled.str(4)} | 16*QERR*scale={new_err_scaled.str(4)} | "
              f"exceeds stored v.rad? {exceeds_stored_rad} | corrected v.rad={corrected_rad.str(4)} | "
              f"sign safe? {still_excludes_zero}")
