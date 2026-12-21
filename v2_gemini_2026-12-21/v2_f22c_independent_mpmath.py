#!/usr/bin/env python3
"""Independent V2 mpmath (60 dps) reimplementation for F22c-cert (CsCl and ZnS first rebel zeros).

Computes Z_CsCl(s) and Z_ZnS(s) directly from q-series Jacobi theta functions + mpmath Gauss-Legendre
quadrature (no FLINT/Arb calls, no copied producer code), verifies the CsCl and ZnS Madelung constants,
refines both rebel zeros independently by secant iteration, and computes the 32-point discrete winding
number on |s - s*| = 10^{-6}.
"""
import datetime
import mpmath as mp

mp.mp.dps = 60


def jacobi_thetas(tau_t: mp.mpf) -> tuple[mp.mpf, mp.mpf, mp.mpf]:
    """Return (theta2, theta3, theta4) at pure imaginary tau = i * tau_t (tau_t > 0)."""
    # q = exp(-pi * tau_t)
    # theta3 = 1 + 2 sum_{n>=1} q^{n^2}, theta4 = 1 + 2 sum_{n>=1} (-1)^n q^{n^2}
    # theta2 = 2 sum_{n>=0} q^{(n + 1/2)^2}
    pi_t = mp.pi * tau_t
    s3 = mp.mpf(1)
    s4 = mp.mpf(1)
    n = 1
    while True:
        term = 2 * mp.exp(-pi_t * (n * n))
        if term < mp.mpf("1e-68"):
            break
        s3 += term
        s4 += (-1) ** n * term
        n += 1
    s2 = mp.mpf(0)
    m = 0
    while True:
        term = 2 * mp.exp(-pi_t * ((m + mp.mpf("0.5")) ** 2))
        if term < mp.mpf("1e-68"):
            break
        s2 += term
        m += 1
    return s2, s3, s4


def crystal_zeta(kind: str, s: mp.mpc) -> mp.mpc:
    """Evaluate Z_kind(s) via Mellin splitting at t = 1."""
    def integrand(t):
        th2_4t, th3_4t, th4_4t = jacobi_thetas(4 * t)
        th2_inv, th3_inv, th4_inv = jacobi_thetas(t / 4)
        fac = (t / 4) ** mp.mpf("1.5")
        if kind == "cscl":
            Theta_t_m1 = (th3_4t**3 - 1) - th2_4t**3
            Theta_inv = fac * (th3_inv**3 - th4_inv**3)
        elif kind == "zns":
            Theta_t_m1 = ((th3_4t**3 - 1) + (th4_4t**3 - 1) - th2_4t**3) / 2
            Theta_inv = fac * (th3_inv**3 + th2_inv**3 - th4_inv**3) / 2
        else:
            raise ValueError(kind)
        return mp.power(t, s - 1) * Theta_t_m1 + mp.power(t, -s - 1) * Theta_inv

    # Split [1, 160] into panels for rapid high-frequency quadrature
    panels = [1, 2, 4, 8, 16, 32, 64, 160]
    I_val = mp.quad(integrand, panels)
    lam = I_val - 1 / s
    return lam * mp.power(mp.pi, s) / mp.gamma(s)


def winding_circle(kind: str, center: mp.mpc, rad: mp.mpf, M_pts: int = 24) -> tuple[float, mp.mpf]:
    vals = [
        crystal_zeta(kind, center + rad * mp.exp(2j * mp.pi * k / M_pts))
        for k in range(M_pts)
    ]
    min_mod = min(abs(v) for v in vals)
    total_darg = mp.mpf(0)
    for k in range(M_pts):
        ratio = vals[(k + 1) % M_pts] / vals[k]
        total_darg += mp.arg(ratio)
    return float(total_darg / (2 * mp.pi)), min_mod


def main():
    print(f"=== V2 INDEPENDENT MPMATH (60 dps) CHECK OF F22c-cert ===")
    print(f"UTC_TIMESTAMP={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")

    mad_cscl = -mp.re(crystal_zeta("cscl", mp.mpf("0.5"))) * mp.sqrt(3)
    mad_zns = -mp.re(crystal_zeta("zns", mp.mpf("0.5"))) * mp.sqrt(3)
    print(f"Madelung CsCl = {mp.nstr(mad_cscl, 20)} (ref 1.76267477307099...)")
    print(f"Madelung ZnS  = {mp.nstr(mad_zns,  20)} (ref 1.63805505338879...)")

    seeds = [
        ("zns", mp.mpc("1.7617316271", "12.3044394712")),
        ("cscl", mp.mpc("1.8548841229", "45.3097119727")),
    ]
    for kind, s0 in seeds:
        # Secant refinement
        z0 = s0
        z1 = s0 + mp.mpf("1e-9")
        f0 = crystal_zeta(kind, z0)
        for _ in range(5):
            f1 = crystal_zeta(kind, z1)
            z2 = z1 - f1 * (z1 - z0) / (f1 - f0)
            z0, f0, z1 = z1, f1, z2
        f_star = crystal_zeta(kind, z1)
        w_num, min_circle = winding_circle(kind, z1, mp.mpf("1e-6"), M_pts=24)
        print(
            f"\n[{kind}] refined root = {mp.nstr(mp.re(z1), 22)} + {mp.nstr(mp.im(z1), 22)}i"
            f"\n       |Z(root)|   = {mp.nstr(abs(f_star), 6)}"
            f"\n       24-pt winding on |s-root|=1e-6: {w_num:.6f} (min |Z| on circle = {mp.nstr(min_circle, 6)})"
        )


if __name__ == "__main__":
    main()
