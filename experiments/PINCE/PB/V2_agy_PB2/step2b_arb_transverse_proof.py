#!/usr/bin/env python3
"""Independent Verification VR-27 (PB2 Stage X) — Step 2b: 256-bit Arb Interval-Newton Proof of Exact Transverse Zero.

Proves beyond floating-point doubt that F_200000(sigma, phi) = 0 has a genuine mathematical root
(not merely a float64 near-zero of |F|) with Jacobian rank 2, at both:
  - sigma = 1.85 (Start a and blind Start b), and
  - sigma = 1.850967 (near the fold top > 1.8510 - 5e-5).

Method: Fix 10 of the 12 phases at exact rationalized midpoints from step2_independent_zeros.json,
and apply the rigorous 2D Interval-Newton / Krawczyk contraction theorem in 256-bit FLINT Arb ball
arithmetic on the 2-prime slice (phi_{p_a}, phi_{p_b}) around (phi_{p_a}^0, phi_{p_b}^0) with ball
radius r = 1e-10:
  K(X) = x0 - R * G(x0) + (I - R * DG(X)) * (X - x0)  subset  int(X)
implies existence and uniqueness of an exact zero phi* in X with det DG(phi*) != 0 (hence rank J = 2).
"""
import json
import math
import os
import time
from flint import arb, acb, ctx

ctx.prec = 256
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PRIMES_12 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def build_nacl_smooth_orbits(N: int):
    """Exact integer b_NaCl(n) = (-1)^n r_3(n) grouped into 37-smooth orbits."""
    m = math.isqrt(N)
    r2 = [0] * (N + 1)
    for x in range(-m, m + 1):
        xx = x * x
        for y in range(-m, m + 1):
            s = xx + y * y
            if s <= N:
                r2[s] += 1
    r3 = r2[:]
    for z in range(1, m + 1):
        zz = z * z
        for n in range(N + 1 - zz):
            r3[zz + n] += 2 * r2[n]

    orbits = {}  # exp_tuple -> list of (n, b_n * (N - n)^2) exact integer numerator (divide by N^2 later)
    for n in range(1, N + 1):
        rn = r3[n]
        if rn == 0:
            continue
        bn = rn if (n & 1) == 0 else -rn
        num = bn * (N - n) * (N - n)
        if num == 0:
            continue
        rem = n
        exps = [0] * 12
        for k, p in enumerate(PRIMES_12):
            while rem % p == 0:
                exps[k] += 1
                rem //= p
        et = tuple(exps)
        if et not in orbits:
            orbits[et] = []
        orbits[et].append((n, num))
    return orbits


def sum_orbit_weights_arb(orbits, N: int, sigma_str: str):
    """Computes exact 256-bit Arb ball A_sigma(e) = N^-2 * sum_{(n, num)} num * n^-sigma for each smooth orbit."""
    sig = arb(sigma_str)
    invN2 = arb(1) / arb(N * N)
    # Precompute n^(-sig) via multiplicative table on primes? Direct arb(n)**(-sig) for 166k ints:
    # Fast multiplicative sieve of n^(-sig) in Arb!
    n_pow = [arb(0)] * (N + 1)
    n_pow[1] = arb(1)
    spf = list(range(N + 1))
    for i in range(2, math.isqrt(N) + 1):
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
    neg_sig = -sig
    for n in range(2, N + 1):
        p = spf[n]
        if p == n:
            n_pow[n] = arb(n) ** neg_sig
        else:
            n_pow[n] = n_pow[p] * n_pow[n // p]

    orbit_list = []
    for et, items in orbits.items():
        acc = arb(0)
        for n, num in items:
            acc += arb(num) * n_pow[n]
        orbit_list.append((et, acc * invN2))
    return orbit_list


def eval_2d_slice_arb(orbit_list, phi_balls, idx_a: int, idx_b: int):
    """Evaluates G = (Re F, Im F) and 2x2 Jacobian DG on (phi[idx_a], phi[idx_b]) in 256-bit Acb."""
    I = acb(0, 1)
    # Precompute prime power tables z_k^e = exp(i * e * phi_k)
    max_e = [max(et[k] for et, _ in orbit_list) for k in range(12)]
    zpow = []
    for k in range(12):
        pk = [acb(1)]
        if max_e[k] >= 1:
            z1 = (I * acb(phi_balls[k])).exp()
            cur = acb(1)
            for _ in range(max_e[k]):
                cur = cur * z1
                pk.append(cur)
        zpow.append(pk)

    F = acb(0)
    dF_da = acb(0)
    dF_db = acb(0)
    for et, w in orbit_list:
        prod = acb(w)
        for k in range(12):
            ek = et[k]
            if ek:
                prod *= zpow[k][ek]
        F += prod
        if et[idx_a]:
            dF_da += et[idx_a] * prod
        if et[idx_b]:
            dF_db += et[idx_b] * prod
    dF_da *= I
    dF_db *= I
    # G = (Re F, Im F), J2 = [[Re dF_da, Re dF_db], [Im dF_da, Im dF_db]]
    G = (F.real, F.imag)
    J2 = ((dF_da.real, dF_db.real), (dF_da.imag, dF_db.imag))
    return G, J2


def certify_slice_krawczyk(orbit_list, phi_float, p_a: int, p_b: int, rad_str: str = "1e-10"):
    idx_a = PRIMES_12.index(p_a)
    idx_b = PRIMES_12.index(p_b)
    # Fix all 12 coordinates as exact decimal rationals from repr(float)
    phi0 = [arb(repr(float(x))) for x in phi_float]

    # One exact Arb Newton refinement step at midpoint first to center well below 1e-25
    G0, J0 = eval_2d_slice_arb(orbit_list, phi0, idx_a, idx_b)
    det0 = J0[0][0] * J0[1][1] - J0[0][1] * J0[1][0]
    inv0 = ((J0[1][1] / det0, -J0[0][1] / det0), (-J0[1][0] / det0, J0[0][0] / det0))
    dx_a = inv0[0][0] * G0[0] + inv0[0][1] * G0[1]
    dx_b = inv0[1][0] * G0[0] + inv0[1][1] * G0[1]
    # Take exact zero-radius midpoints after 1 Arb Newton step
    phi0[idx_a] = arb(phi0[idx_a].mid()) - arb(dx_a.mid())
    phi0[idx_b] = arb(phi0[idx_b].mid()) - arb(dx_b.mid())
    phi0[idx_a] = arb(phi0[idx_a].mid())
    phi0[idx_b] = arb(phi0[idx_b].mid())

    # Point evaluation at exact midpoint x0
    Gx0, Jx0 = eval_2d_slice_arb(orbit_list, phi0, idx_a, idx_b)
    det_x0 = Jx0[0][0] * Jx0[1][1] - Jx0[0][1] * Jx0[1][0]
    # Preconditioner R = mid(Jx0^-1) (exact zero-radius real matrix)
    R00 = arb((Jx0[1][1] / det_x0).mid())
    R01 = arb((-Jx0[0][1] / det_x0).mid())
    R10 = arb((-Jx0[1][0] / det_x0).mid())
    R11 = arb((Jx0[0][0] / det_x0).mid())

    # Ball X = x0 + [-r, r]^2
    r = arb(rad_str)
    ball_delta = arb(0, r)
    phi_X = list(phi0)
    phi_X[idx_a] = phi0[idx_a] + ball_delta
    phi_X[idx_b] = phi0[idx_b] + ball_delta

    _, J_X = eval_2d_slice_arb(orbit_list, phi_X, idx_a, idx_b)
    det_X = J_X[0][0] * J_X[1][1] - J_X[0][1] * J_X[1][0]

    # Krawczyk operator relative to x0:
    # K(X) - x0 = -R * G(x0) + (I - R * J(X)) * [-r, r]^2
    y0 = -(R00 * Gx0[0] + R01 * Gx0[1])
    y1 = -(R10 * Gx0[0] + R11 * Gx0[1])

    M00 = arb(1) - (R00 * J_X[0][0] + R01 * J_X[1][0])
    M01 = -(R00 * J_X[0][1] + R01 * J_X[1][1])
    M10 = -(R10 * J_X[0][0] + R11 * J_X[1][0])
    M11 = arb(1) - (R10 * J_X[0][1] + R11 * J_X[1][1])

    K_rel_0 = y0 + M00 * ball_delta + M01 * ball_delta
    K_rel_1 = y1 + M10 * ball_delta + M11 * ball_delta

    sup_K0 = abs(K_rel_0).upper()
    sup_K1 = abs(K_rel_1).upper()
    strict_inside = bool(sup_K0 < r and sup_K1 < r and not det_X.contains(0))
    abs_G0 = (Gx0[0] ** 2 + Gx0[1] ** 2).sqrt().upper()
    return {
        "primes_slice": [p_a, p_b],
        "box_radius": str(r),
        "abs_F_at_center_upper": abs_G0.str(10),
        "Krawczyk_sup_0": sup_K0.str(10),
        "Krawczyk_sup_1": sup_K1.str(10),
        "contraction_ratio": max(float(sup_K0 / r), float(sup_K1 / r)),
        "det_J2_on_box": det_X.str(12, radius=True),
        "certified_unique_transverse_zero": strict_inside,
    }


def main():
    t0 = time.time()
    print("=== VR-27 STEP 2b: 256-BIT ARB KRAWCZYK PROOF OF GENUINE TRANSVERSE ZEROS (N=200,000) ===", flush=True)
    with open(os.path.join(OUT_DIR, "step2_independent_zeros.json")) as f:
        d = json.load(f)

    orbits = build_nacl_smooth_orbits(200_000)
    print(f"[OK] Built {len(orbits)} exact integer NaCl N=200,000 smooth orbits in {time.time()-t0:.2f}s", flush=True)

    orb_185 = sum_orbit_weights_arb(orbits, 200_000, "1.85")
    print(f"[OK] Summed 256-bit Arb weights at sigma = 1.85 in {time.time()-t0:.2f}s", flush=True)

    c_txt = certify_slice_krawczyk(
        orb_185,
        d["nacl_200k_185_from_txt"]["phases_rad"],
        *d["nacl_200k_185_from_txt"]["best_minor_primes"],
        rad_str="1e-10",
    )
    print("  1) sigma = 1.85 (from printed phases start):", json.dumps(c_txt), flush=True)
    assert c_txt["certified_unique_transverse_zero"]

    c_blind = certify_slice_krawczyk(
        orb_185,
        d["nacl_200k_185_blind"]["phases_rad"],
        *d["nacl_200k_185_blind"]["best_minor_primes"],
        rad_str="1e-10",
    )
    print("  2) sigma = 1.85 (from independent blind start):", json.dumps(c_blind), flush=True)
    assert c_blind["certified_unique_transverse_zero"]

    top_info = d["nacl_200k_max"]["transverse_near_top"]
    sig_top_str = f"{top_info['sigma']:.6f}"
    orb_top = sum_orbit_weights_arb(orbits, 200_000, sig_top_str)
    c_top = certify_slice_krawczyk(
        orb_top,
        top_info["phases_rad"],
        *top_info["best_minor_primes"],
        rad_str="1e-10",
    )
    print(f"  3) sigma = {sig_top_str} (near fold top > 1.85):", json.dumps(c_top), flush=True)
    assert c_top["certified_unique_transverse_zero"]

    res = {
        "prec_bits": 256,
        "N": 200000,
        "sigma_1.85_from_printed_start": c_txt,
        "sigma_1.85_from_blind_start": c_blind,
        f"sigma_{sig_top_str}_near_top": c_top,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    with open(os.path.join(OUT_DIR, "step2b_arb_transverse_proof.json"), "w") as jf:
        json.dump(res, jf, indent=2)
    print(f"[DONE] All 3 finite-N zeros rigorously Krawczyk-certified in 256-bit Arb ({time.time()-t0:.2f}s)!", flush=True)


if __name__ == "__main__":
    main()
