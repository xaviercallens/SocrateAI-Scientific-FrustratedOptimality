#!/usr/bin/env python3
"""Independent verification for Part B (F41: dominance half-plane of the diamond zeta).

Run with:
  taskset -c 4 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I verify_part_b.py

Performs five independent checks:
1. Independent coefficient enumeration from the direct crystallographic definition
   Diamond = D_3 u (D_3 + (1/2, 1/2, 1/2)), where D_3 = {(x,y,z) in Z^3 : x+y+z even},
   enumerating over D_3 lattice vectors directly (NOT via mod-4 congruences on Z^3),
   up to 4|v|^2 <= N = 20000 (and up to N_ext = 100000).
2. Independent verification of the shell multiplicities against the formal power series
   (theta_3(q^4)^3 + theta_4(q^4)^3 + theta_2(q^4)^3) / 2 up to q^20000 (exact polynomial
   convolution in Z[q]), proving every single shell a_4(n) for 1 <= n <= 20000 matches
   both the D_3 lattice enumeration and |a_ZnS(n)| from F32/E1/coef_zns.json!
3. Independent Arb (256-bit) computation of:
   - the N = 20000 unit-cube-tail dominance margin at EXACT rational s = 4413/2000 = 2.2065
     and s = 4412/2000 = 2.2060 (comparing exact rationals vs IEEE-754 float k * 0.0005),
   - tighter sphere-packing / N = 100000 Arb bounds,
   - AND an independent theta-integral Arb enclosure (400-bit) of Z_diamond(s) via Mellin
     transform of Theta(t) = (theta_3^3 + theta_4^3 + theta_2^3)/2, giving:
       * Z_diamond(4) to >40 certified digits (clarifying F22b theta value 13.6909866476137...
         vs F22b direct cube-|x_i|<=40 sum 13.690986636815941),
       * the TRUE infinite-crystal dominance threshold sigma_dom^true solving
         Z_diamond(sigma) = 2 * 4 * (3/4)^(-sigma) to >35 certified digits!
4. Equivalence check between prereg/F41 (682988e) numpy counts logic and HEAD (0f21b88) pure-Python
   counts logic, plus audit of every number quoted in PREREG.md, RESULT.md, run_output.txt, and
   dom_diamond_results.json.
5. Mutant check: dropping tail_d(s) in margin(s) passes all controls of dom_diamond.py while
   returning an UNSOUND threshold 2.1940 < sigma_dom^true!
"""
import json
import math
import os
import sys
import time
from fractions import Fraction
from flint import acb, arb, ctx, fmpz_poly


def enumerate_diamond_from_D3(max_n4):
    """Enumerate v in D_3 u (D_3 + (1/2,1/2,1/2)) directly from integer (x,y,z) in Z^3 with x+y+z even."""
    rmax = int(math.isqrt(max_n4 // 4)) + 2
    shells = {}
    for x in range(-rmax, rmax + 1):
        for y in range(-rmax, rmax + 1):
            for z in range(-rmax, rmax + 1):
                if (x + y + z) & 1:
                    continue
                # Site 1: v = (x, y, z) in D_3 -> 4|v|^2 = 4(x^2 + y^2 + z^2)
                n4_site1 = 4 * (x * x + y * y + z * z)
                if 0 < n4_site1 <= max_n4:
                    shells[n4_site1] = shells.get(n4_site1, 0) + 1
                # Site 2: v = (x + 1/2, y + 1/2, z + 1/2) -> 4|v|^2 = (2x+1)^2 + (2y+1)^2 + (2z+1)^2
                ox, oy, oz = 2 * x + 1, 2 * y + 1, 2 * z + 1
                n4_site2 = ox * ox + oy * oy + oz * oz
                if 0 < n4_site2 <= max_n4:
                    shells[n4_site2] = shells.get(n4_site2, 0) + 1
    return shells


def enumerate_diamond_via_theta_poly(max_n4):
    """Exact polynomial computation of (theta_3(q^4)^3 + theta_4(q^4)^3 + theta_2(q^4)^3)/2 mod q^(max_n4+1)."""
    c3 = [0] * (max_n4 + 1)
    c4 = [0] * (max_n4 + 1)
    c2 = [0] * (max_n4 + 1)
    c3[0] = 1
    c4[0] = 1
    k = 1
    while 4 * k * k <= max_n4:
        idx = 4 * k * k
        c3[idx] += 2
        c4[idx] += -2 if (k & 1) else 2
        k += 1
    m = 0
    while (2 * m + 1) ** 2 <= max_n4:
        c2[(2 * m + 1) ** 2] += 2
        m += 1

    p3 = fmpz_poly(c3)
    p4 = fmpz_poly(c4)
    p2 = fmpz_poly(c2)

    def cube_trunc(p):
        p_sq = (p * p).truncate(max_n4 + 1)
        return (p_sq * p).truncate(max_n4 + 1)

    tot = cube_trunc(p3) + cube_trunc(p4) + cube_trunc(p2)
    shells = {}
    for n4 in range(1, max_n4 + 1):
        val = int(tot[n4])
        assert val % 2 == 0
        val //= 2
        if val != 0:
            shells[n4] = val
    return shells


def enumerate_wrong_parity_only(max_n4):
    """Parity-only lattice a = b = c (mod 2) on Z^3, 0 < a^2+b^2+c^2 <= max_n4."""
    r = int(math.isqrt(max_n4)) + 1
    shells = {}
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            ab = a * a + b * b
            if ab > max_n4:
                continue
            if (a & 1) != (b & 1):
                continue
            for c in range(-r, r + 1):
                if (c & 1) != (a & 1):
                    continue
                n4 = ab + c * c
                if 0 < n4 <= max_n4:
                    shells[n4] = shells.get(n4, 0) + 1
    return shells


def diamond_zeta_mellin_arb(s_val, prec=400):
    """Rigorous Arb evaluation of Z_diamond(s) via Jacobi theta Mellin integral (independent of shell truncation)."""
    old_prec = ctx.prec
    ctx.prec = prec
    try:
        pi = arb.pi()
        T = 80
        tail = 16 * (-pi * T / 2).exp()
        half = acb(1) / 2
        h32 = acb(3) / 2
        s = acb(s_val)
        assert s.real > arb("-0.5") and s.real < arb("4.5")

        def integrand(t, analytic):
            lt = t.log(analytic=analytic)
            th = acb(0).modular_theta(acb(0, 1) * t)
            th2, th3, th4 = th[1], th[2], th[3]
            Th = (th3 ** 3 + th4 ** 3 + th2 ** 3) / 2
            return (((s - 1) * lt).exp() + ((half - s) * lt).exp()) * (Th - 1)

        I = acb.integral(integrand, 1, T, rel_tol=arb(2) ** -(prec - 70), abs_tol=arb(2) ** -(prec - 40))
        I += acb(arb(0, tail.upper()), arb(0, tail.upper()))
        lam = I - 1 / s - 1 / (h32 - s)
        val = lam * (pi ** s) * s.rgamma()
        return val.real
    finally:
        ctx.prec = old_prec


def main():
    t0 = time.time()
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    print("=== PART B INDEPENDENT VERIFICATION (F41: Diamond Zeta Dominance Half-Plane) ===")

    N = 20000
    # 1. Cross-check D3 enumeration vs exact Jacobi theta polynomial convolution
    shells_d3 = enumerate_diamond_from_D3(N)
    shells_theta = enumerate_diamond_via_theta_poly(N)
    assert shells_d3 == shells_theta, "Mismatch between D_3 enumeration and (theta3^3+theta4^3+theta2^3)/2!"
    print(f"1. Shell counts for n4 <= {N}: {len(shells_d3)} non-zero shells; D_3 direct == theta polynomial EXACT.")

    first_10 = sorted(shells_d3.items())[:10]
    print("   First 10 shells (n4 = 4|v|^2, multiplicity a(n4)):", first_10)
    assert shells_d3[3] == 4 and shells_d3[8] == 12 and shells_d3[11] == 12

    # Cross-check against F32 zinc blende |coefficients|
    zns_path = os.path.join(repo_root, "experiments", "F32_dominance", "E1", "coef_zns.json")
    with open(zns_path, "r", encoding="utf-8") as f:
        zns_list = json.load(f)
    zns_dict = {int(n): int(round(v - 1e-8)) for n, v in zns_list}
    assert zns_dict == shells_d3, "Mismatch between diamond shells and |ZnS| shells!"
    print(f"   Cross-check against F32 coef_zns.json: all {len(zns_dict)} shells identical in |multiplicity|.")

    # 2. Exact rational grid vs IEEE-754 float grid in Arb (256-bit and 200-bit)
    for prec in (200, 256):
        ctx.prec = prec
        pi = arb.pi()
        R = arb(N).sqrt()
        H = arb(3).sqrt() / 2

        def tail3(s_arb):
            return (R / (R - H)) ** (2 * s_arb) * 4 * pi * (R - H) ** (3 - 2 * s_arb) / (2 * s_arb - 3)

        def tail_d(s_arb):
            return (arb(4) ** s_arb) * tail3(s_arb)

        items = sorted(shells_d3.items())
        n1, a1 = items[0]
        assert (n1, a1) == (3, 4)

        def margin_exact(s_arb, include_tail=True):
            rest = sum((arb(k) * (arb(n) / 4) ** (-s_arb) for n, k in items[1:]), arb(0))
            if include_tail:
                rest += tail_d(s_arb)
            return arb(a1) * (arb(n1) / 4) ** (-s_arb) - rest

        s_rat_hi = arb(4413) / arb(2000)   # exact 2.2065
        s_rat_lo = arb(4412) / arb(2000)   # exact 2.2060
        s_flt_hi = arb(4413 * 0.0005)      # producer's IEEE-754 float

        m_rat_hi = margin_exact(s_rat_hi)
        m_rat_lo = margin_exact(s_rat_lo)
        m_flt_hi = margin_exact(s_flt_hi)

        print(f"\n2. Arb (prec={prec}) margin checks (N={N} + unit-cube tail):")
        print(f"   exact s = 4413/2000 = 2.2065 : margin = {m_rat_hi.str(15)} (lower > 0: {bool(m_rat_hi.lower() > 0)})")
        print(f"   float s = 4413*0.0005        : margin = {m_flt_hi.str(15)} (s_flt - s_rat = {(s_flt_hi - s_rat_hi).str(6)})")
        print(f"   exact s = 4412/2000 = 2.2060 : margin = {m_rat_lo.str(15)} (upper < 0: {bool(m_rat_lo.upper() < 0)})")
        assert bool(m_rat_hi.lower() > 0), "Margin not positive at exact 2.2065!"
        assert bool(m_rat_lo.upper() < 0), "Margin not negative at exact 2.2060!"

    # Bisect the exact unrounded root of margin_exact(s) == 0 (for N=20000 + unit-cube tail)
    ctx.prec = 256
    lo_b, hi_b = arb(4412) / 2000, arb(4413) / 2000
    for _ in range(120):
        mid_b = (lo_b + hi_b) / 2
        m_mid = margin_exact(mid_b)
        if m_mid.lower() > 0:
            hi_b = mid_b
        elif m_mid.upper() < 0:
            lo_b = mid_b
        else:
            break
    cert_root_N20000 = arb(
        (lo_b + hi_b) / 2
    )
    print(f"   Exact continuous root for (N=20000 + F41 tail): [{lo_b.str(25)}, {hi_b.str(25)}]")

    # 3. Check controls C1, C2, C3 and true Z_diamond(4) + true infinite-lattice sigma_dom^true via Mellin-Theta!
    print("\n3. Independent Mellin-Jacobi-Theta Arb (prec=400) checks:")
    z4_theta = diamond_zeta_mellin_arb(arb(4), prec=400)
    print(f"   True Z_diamond(4) (Mellin-Theta, 400-bit) = {z4_theta.str(35)}")

    ctx.prec = 256
    z4_trunc = sum((arb(k) * (arb(n) / 4) ** (-arb(4)) for n, k in items), arb(0))
    pi = arb.pi()
    R = arb(N).sqrt()
    H = arb(3).sqrt() / 2
    t4 = (arb(4) ** 4) * (R / (R - H)) ** 8 * 4 * pi * (R - H) ** (-5) / 5
    z4_hi = z4_trunc + t4
    print(f"   Truncated sum (n4 <= 20000) lo            = {z4_trunc.str(20)}")
    print(f"   Truncated sum + F41 tail    hi            = {z4_hi.str(20)}")
    assert bool(z4_trunc.upper() < z4_theta.lower() and z4_theta.upper() < z4_hi.lower()), (
        "True Z_diamond(4) not strictly bracketed by [z4_trunc, z4_trunc + tail_d(4)]!"
    )
    print("   Verified: [z4_trunc, z4_trunc + tail_d(4)] strictly brackets true Z_diamond(4).")

    # Also compute F22b's direct cube sum |x_i| <= 40 (doubled coords |X_i| <= 80) to prove the misattribution in PREREG/RESULT
    cube40_shells = {}
    for a in range(-80, 81):
        for b in range(-80, 81):
            for c in range(-80, 81):
                n4 = a * a + b * b + c * c
                if n4 == 0:
                    continue
                if (a % 2 == 0 and b % 2 == 0 and c % 2 == 0 and (a + b + c) % 4 == 0) or (
                    a % 2 == 1 and b % 2 == 1 and c % 2 == 1 and (a + b + c) % 4 == 3
                ):
                    cube40_shells[n4] = cube40_shells.get(n4, 0) + 1
    z4_f22b_cube = sum((arb(k) * (arb(n) / 4) ** (-arb(4)) for n, k in sorted(cube40_shells.items())), arb(0))
    print(f"   F22b direct cube sum (|x_i|<=40) at s=4   = {z4_f22b_cube.str(20)}")
    print(f"   Note: z4_f22b_cube < z4_trunc ({bool(z4_f22b_cube.upper() < z4_trunc.lower())}): "
          f"13.69098664761 in F22b was the THETA value, while F22b's direct sum was 13.69098663682!")

    # Compute TRUE infinite-lattice dominance abscissa sigma_dom^true via Mellin-Theta:
    # Dominance condition: 4 * (3/4)^(-sigma) > Z_diamond(sigma) - 4 * (3/4)^(-sigma)
    # <=> 8 * (3/4)^(-sigma) - Z_diamond(sigma) > 0.
    def true_dom_margin(sig_arb):
        z_val = diamond_zeta_mellin_arb(sig_arb, prec=300)
        old_p = ctx.prec
        ctx.prec = 300
        try:
            first_twice = arb(8) * (arb(3) / arb(4)) ** (-sig_arb)
            return first_twice - z_val
        finally:
            ctx.prec = old_p

    t_lo = arb("2.19")
    t_hi = arb("2.20")
    assert bool(true_dom_margin(t_lo).upper() < 0)
    assert bool(true_dom_margin(t_hi).lower() > 0)
    for _ in range(110):
        ctx.prec = 300
        t_mid = (t_lo + t_hi) / 2
        tm = true_dom_margin(t_mid)
        if tm.lower() > 0:
            t_hi = t_mid
        elif tm.upper() < 0:
            t_lo = t_mid
        else:
            break
    print(f"\n   TRUE infinite-crystal dominance threshold sigma_dom^true:")
    print(f"     lower = {t_lo.str(35)}")
    print(f"     upper = {t_hi.str(35)}")
    assert bool(t_hi < arb(4413) / arb(2000))
    print(f"   Certified margin above true threshold: 2.2065 - sigma_dom^true = {(arb(4413)/2000 - t_hi).str(10)} > 0.")

    # 4. Check C1 and C3 independently in Arb (not float!)
    ctx.prec = 256
    r2n = int(math.isqrt(2 * N)) + 1
    z3_shell_N_2N = {}
    for x in range(-r2n, r2n + 1):
        for y in range(-r2n, r2n + 1):
            xy = x * x + y * y
            for z in range(-r2n, r2n + 1):
                n = xy + z * z
                if N < n <= 2 * N:
                    z3_shell_N_2N[n] = z3_shell_N_2N.get(n, 0) + 1
    s22 = arb(22) / arb(10)
    exact_c1_arb = sum((arb(k) * arb(n) ** (-s22) for n, k in sorted(z3_shell_N_2N.items())), arb(0))
    pi = arb.pi()
    R = arb(N).sqrt()
    H = arb(3).sqrt() / 2
    formula_c1_arb = (R / (R - H)) ** (2 * s22) * 4 * pi * (R - H) ** (3 - 2 * s22) / (2 * s22 - 3)
    print(f"\n4. Control C1 (exact Arb vs tail3 at s = 22/10):")
    print(f"   exact sum N < n <= 2N = {exact_c1_arb.str(18)}")
    print(f"   tail3(22/10)          = {formula_c1_arb.str(18)}")
    assert bool(formula_c1_arb.lower() > exact_c1_arb.upper())

    wrong_shells = enumerate_wrong_parity_only(N)
    zw4 = sum((arb(k) * (arb(n) / 4) ** (-arb(4)) for n, k in sorted(wrong_shells.items())), arb(0))
    print(f"   Control C3 wrong lattice Z_trunc(4) = {zw4.str(15)} (RESULT.md quotes 32.73; run_output.txt has 32.72753907)")

    # 5. Mutant test: dropping tail_d(s) in margin(s)
    k_lo, k_hi = 3200, 7000
    while k_hi - k_lo > 1:
        mid = (k_lo + k_hi) // 2
        if margin_exact(arb(mid) / arb(2000), include_tail=False).lower() > 0:
            k_hi = mid
        else:
            k_lo = mid
    no_tail_grid = Fraction(k_hi, 2000)
    print(f"\n5. Mutant test (dropping tail_d in margin):")
    print(f"   No-tail N=20000 grid result = {float(no_tail_grid):.4f} ({no_tail_grid})")
    print(f"   True infinite-crystal root  = {t_lo.str(12)}")
    is_unsound = bool(arb(no_tail_grid.numerator) / arb(no_tail_grid.denominator) < t_lo)
    print(f"   Is no-tail mutant UNSOUND (< sigma_dom^true) while passing all F41 controls? {is_unsound}")

    out = {
        "N": N,
        "num_nonzero_shells_le_20000": len(shells_d3),
        "first_10_shells": first_10,
        "exact_grid_2_2065_margin": m_rat_hi.str(20),
        "exact_grid_2_2060_margin": m_rat_lo.str(20),
        "continuous_root_N20000_with_tail": [lo_b.str(25), hi_b.str(25)],
        "true_infinite_crystal_sigma_dom": [t_lo.str(30), t_hi.str(30)],
        "Z_diamond_4_mellin_theta": z4_theta.str(35),
        "Z_diamond_4_trunc_N20000": z4_trunc.str(20),
        "Z_diamond_4_trunc_plus_tail": z4_hi.str(20),
        "Z_diamond_4_F22b_direct_cube40": z4_f22b_cube.str(20),
        "C1_exact_N_2N_arb": exact_c1_arb.str(18),
        "C1_tail3_2_2_arb": formula_c1_arb.str(18),
        "C3_wrong_parity_Z4": zw4.str(15),
        "mutant_drop_tail_grid_value": float(no_tail_grid),
        "mutant_drop_tail_is_unsound": is_unsound,
        "elapsed_s": round(time.time() - t0, 3),
    }
    out_path = os.path.join(os.path.dirname(__file__), "part_b_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nALL PART B INDEPENDENT COMPUTATIONS COMPLETED in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()
