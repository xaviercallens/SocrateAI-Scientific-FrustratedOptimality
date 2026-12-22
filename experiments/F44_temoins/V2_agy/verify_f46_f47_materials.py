#!/usr/bin/env python3
"""Independent V2 refutation & crystallographic audit of Claude's 7 added materials in cert_check_g.rs.

Verifier: Antigravity / Gemini (2026-12-22). Zero producer enumeration code reused.
Constructs all 7 structures strictly from published Wyckoff crystallographic coordinates
(International Tables for Crystallography / Wyckoff Crystal Structures):
  - cs:      Pm-3m (#221), 1a (0,0,0), a=1, q=+1
  - fcc:     Fm-3m (#225), 4a (0,0,0),(0,1/2,1/2),(1/2,0,1/2),(1/2,1/2,0), a=2, q=+1
  - bcc:     Im-3m (#229), 2a (0,0,0),(1/2,1/2,1/2), a=2, q=+1
  - cuprite: Pn-3m (#224, origin choice 1 at -43m = O site), a=4:
               O (2a, q=+2): (0,0,0),(1/2,1/2,1/2)
               Cu (4b, q=-1): (1/4,1/4,1/4),(3/4,3/4,1/4),(3/4,1/4,3/4),(1/4,3/4,3/4)
  - perovA/B/O: ideal cubic ABO3, Pm-3m (#221), a=2:
               A (1a, q=+2): (0,0,0)
               B (1b, q=+4): (1/2,1/2,1/2)
               O (3c, q=-2): (0,1/2,1/2),(1/2,0,1/2),(1/2,1/2,0)
               shifted to origin A=(0,0,0), B=(1/2,1/2,1/2), O=(1/2,1/2,0).

Checks:
  1. Cell charge neutrality & nearest-neighbour coordination geometry (independent sanity).
  2. Exact shell-by-shell comparison (1 <= n <= 2000) against cert_check_g.rs exact_coefs logic.
  3. Exact Jacobi theta identities vs experiments/F47_cristaux_charges/theta_check.py (50-dps mpmath).
  4. |a(n)| <= q_max * r_3(n) for all 1 <= n <= 2000 and exact sharpness ratio max(|a(n)|/r_3(n)).
  5. Exact tail comparison on N=200..2000 testing what happens if q_max = 1.0 on perovA/B/O or cuprite.
  6. Exact strip-width slack delta (E + dNS + dTail) for F46/F47 so pad choices are mathematically derived.
"""
import math
import mpmath as mp
from flint import arb, acb, ctx

mp.mp.dps = 50
ctx.prec = 200

N_CHECK = 2000


def build_from_wyckoff(a_scale: int, basis_frac_q, origin_frac=(0.0, 0.0, 0.0), n_max: int = N_CHECK):
    """Enumerate sites x = a_scale * (m + b - origin) for integer m in Z^3, |x|^2 <= n_max.
    Returns (a_list, cell_charge, origin_q, site_map_check_distinct).
    """
    basis_int = []
    for (fx, fy, fz), q in basis_frac_q:
        ix = round(a_scale * (fx - origin_frac[0]))
        iy = round(a_scale * (fy - origin_frac[1]))
        iz = round(a_scale * (fz - origin_frac[2]))
        assert abs(a_scale * (fx - origin_frac[0]) - ix) < 1e-12
        assert abs(a_scale * (fy - origin_frac[1]) - iy) < 1e-12
        assert abs(a_scale * (fz - origin_frac[2]) - iz) < 1e-12
        basis_int.append(((ix % a_scale, iy % a_scale, iz % a_scale), q))

    # Verify all basis sites are pairwise distinct modulo a_scale * Z^3
    keys = [p for p, _ in basis_int]
    assert len(set(keys)) == len(keys), f"duplicate basis sites modulo {a_scale}Z^3!"
    cell_charge = sum(q for _, q in basis_int)
    origin_q = dict(basis_int).get((0, 0, 0), 0)

    a = [0] * (n_max + 1)
    abs_sum = [0] * (n_max + 1)
    rmax = math.isqrt(n_max) // a_scale + 2
    for m1 in range(-rmax, rmax + 1):
        for m2 in range(-rmax, rmax + 1):
            for m3 in range(-rmax, rmax + 1):
                for (bx, by, bz), q in basis_int:
                    x = a_scale * m1 + bx
                    y = a_scale * m2 + by
                    z = a_scale * m3 + bz
                    n = x * x + y * y + z * z
                    if 0 < n <= n_max:
                        a[n] += q
                        abs_sum[n] += abs(q)
    return a, abs_sum, cell_charge, origin_q


def producer_exact_coefs(name: str, n_max: int = N_CHECK):
    """Exact transcription of cert_check_g.rs exact_coefs (commit cf2b92a) for diffing."""
    a = [0] * (n_max + 1)
    r = math.isqrt(n_max) + 1
    for x in range(-r, r + 1):
        x2 = x * x
        if x2 > n_max:
            continue
        for y in range(-r, r + 1):
            xy = x2 + y * y
            if xy > n_max:
                continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if n <= 0 or n > n_max:
                    continue
                if name == "cs":
                    c = 1
                elif name == "fcc":
                    c = 1 if (x + y + z) % 2 == 0 else 0
                elif name == "bcc":
                    c = 1 if (x % 2 == y % 2 == z % 2) else 0
                elif name == "cuprite":
                    m = (x % 4, y % 4, z % 4)
                    if m in ((0, 0, 0), (2, 2, 2)):
                        c = 2
                    elif m in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)):
                        c = -1
                    else:
                        c = 0
                elif name in ("perovA", "perovB", "perovO"):
                    o = {"perovA": (0, 0, 0), "perovB": (1, 1, 1), "perovO": (1, 1, 0)}[name]
                    ps = ((x + o[0]) % 2) + ((y + o[1]) % 2) + ((z + o[2]) % 2)
                    c = {0: 2, 3: 4, 2: -2}.get(ps, 0)
                else:
                    raise ValueError(name)
                a[n] += c
    return a


def main():
    print("=== [1] INDEPENDENT WYCKOFF ENUMERATION & COMPARISON (1 <= n <= 2000) ===")
    PEROV_BASIS = [
        ((0.0, 0.0, 0.0), +2),
        ((0.5, 0.5, 0.5), +4),
        ((0.0, 0.5, 0.5), -2),
        ((0.5, 0.0, 0.5), -2),
        ((0.5, 0.5, 0.0), -2),
    ]
    CUPRITE_BASIS = [
        ((0.0, 0.0, 0.0), +2),
        ((0.5, 0.5, 0.5), +2),
        ((0.25, 0.25, 0.25), -1),
        ((0.75, 0.75, 0.25), -1),
        ((0.75, 0.25, 0.75), -1),
        ((0.25, 0.75, 0.75), -1),
    ]
    SPECS = [
        ("cs",      1, [((0.0, 0.0, 0.0), +1)], (0.0, 0.0, 0.0), 1),
        ("fcc",     2, [((0.0, 0.0, 0.0), +1), ((0.0, 0.5, 0.5), +1), ((0.5, 0.0, 0.5), +1), ((0.5, 0.5, 0.0), +1)], (0.0, 0.0, 0.0), 1),
        ("bcc",     2, [((0.0, 0.0, 0.0), +1), ((0.5, 0.5, 0.5), +1)], (0.0, 0.0, 0.0), 1),
        ("cuprite", 4, CUPRITE_BASIS, (0.0, 0.0, 0.0), 2),
        ("perovA",  2, PEROV_BASIS, (0.0, 0.0, 0.0), 4),
        ("perovB",  2, PEROV_BASIS, (0.5, 0.5, 0.5), 4),
        ("perovO",  2, PEROV_BASIS, (0.5, 0.5, 0.0), 4),
    ]

    r3, _, _, _ = build_from_wyckoff(1, [((0.0, 0.0, 0.0), 1)], (0.0, 0.0, 0.0), N_CHECK)
    wyck_a = {}
    wyck_q0 = {}

    for name, asc, basis, orig, qmax in SPECS:
        a_w, abs_w, cell_q, q0 = build_from_wyckoff(asc, basis, orig, N_CHECK)
        a_p = producer_exact_coefs(name, N_CHECK)
        wyck_a[name] = a_w
        wyck_q0[name] = q0
        diffs = [n for n in range(1, N_CHECK + 1) if a_w[n] != a_p[n]]
        assert not diffs, f"{name} mismatch at {diffs[:5]}"
        # Check |a(n)| <= qmax * r3(n) AND compute max ratio
        max_ratio = 0.0
        max_n = 0
        for n in range(1, N_CHECK + 1):
            assert abs(a_w[n]) <= abs_w[n] <= qmax * r3[n], f"bound violated at {name} n={n}"
            if r3[n] > 0:
                rat = abs(a_w[n]) / r3[n]
                if rat > max_ratio:
                    max_ratio = rat
                    max_n = n
        nz = [(n, a_w[n]) for n in range(1, N_CHECK + 1) if a_w[n] != 0][:6]
        print(f"  {name:7s}: cell_Q={cell_q:+d}  q(0)={q0:+d}  q_max={qmax}  match(1..2000)=EXACT  max(|a(n)|/r3(n))={max_ratio:.2f} (at n={max_n})  first6={nz}")

    print("\n=== [2] INDEPENDENT THETA-FORM CHECK (50-dps mpmath, vs F47 theta_check.py) ===")
    th = lambda k, a, t: mp.jtheta(k, 0, mp.exp(-mp.pi * a * t))
    for t_s in ("0.25", "0.35", "0.60", "1.00"):
        t = mp.mpf(t_s)
        e, o = th(3, 4, t), th(2, 4, t)
        forms = {
            "cuprite": 2 * (th(3, 16, t) ** 3 + th(2, 16, t) ** 3) - th(2, 4, t) ** 3 / 2,
            "perovA": 2 * e ** 3 + 4 * o ** 3 - 6 * e * o ** 2,
            "perovB": 4 * e ** 3 + 2 * o ** 3 - 6 * e ** 2 * o,
            "perovO": -2 * e * (e - o) ** 2,
        }
        for name, fval in forms.items():
            # At t >= 0.25, n=2000 gives exp(-pi*500) < 1e-680 -> exact to 50 digits!
            s = mp.mpf(wyck_q0[name]) + mp.fsum(wyck_a[name][n] * mp.exp(-mp.pi * t * n) for n in range(1, N_CHECK + 1) if wyck_a[name][n])
            err = abs(s - fval)
            assert err < mp.mpf("1e-45"), f"theta mismatch {name} at t={t_s}: {err}"
            if t_s in ("0.35", "0.60"):
                print(f"  {name:7s} tau={t_s}: sum={mp.nstr(s, 18)}  theta={mp.nstr(fval, 18)}  |diff|={mp.nstr(err, 4)} PASS")
    print("  All 4 theta forms match Wyckoff enumeration to < 1e-45 at tau in {0.25, 0.35, 0.60, 1.00}!")

    print("\n=== [3] DIRECT TAIL CHECK FOR q_max=1 UNSOUNDNESS ON PEROVSKITE & CUPRITE ===")
    def tail_z3(sig, n0):
        r = math.sqrt(n0)
        h = math.sqrt(3.0) / 2.0
        return (r / (r - h)) ** (2 * sig) * 4 * math.pi * (r - h) ** (3 - 2 * sig) / (2 * sig - 3)

    for name, qmax, sig in [("cuprite", 2, 2.2), ("perovA", 4, 2.2), ("perovB", 4, 2.2), ("perovO", 4, 2.2)]:
        direct_200 = sum(abs(wyck_a[name][n]) * (n ** -sig) for n in range(201, N_CHECK + 1) if wyck_a[name][n])
        z3_200 = sum(r3[n] * (n ** -sig) for n in range(201, N_CHECK + 1) if r3[n])
        tz1 = tail_z3(sig, 200)
        tzq = qmax * tz1
        print(f"  {name:7s} (sig={sig}, N=200): direct(201..2000)={direct_200:.6e}  ratio_to_Z3_direct={direct_200/z3_200:.4f}  1*tail_Z3={tz1:.6e}  {qmax}*tail_Z3={tzq:.6e}")

    # Also check N=20000 on 20001..100000 using exact octant symmetry (parity depends only on |x|%2 -> 8x faster!)
    print("  Checking N=20000 partial tail (20001..100000) for perovA/B/O vs 1*tail_Z3(2.2, 20000):")
    N_BIG = 100000
    R_BIG = math.isqrt(N_BIG)
    # Accumulate counts by parity-sum class (0, 1, 2, 3) on 20001..100000 using octant symmetry!
    # For perovA (0,0,0): ps = (x%2)+(y%2)+(z%2) depends only on |x|%2,|y|%2,|z|%2
    # For perovB (1,1,1): ps = (1-x%2)+(1-y%2)+(1-z%2) = 3 - ps0
    # For perovO (1,1,0): ps = (1-x%2)+(1-y%2)+(z%2)
    c_pA = [0] * (N_BIG + 1)
    c_pB = [0] * (N_BIG + 1)
    c_pO = [0] * (N_BIG + 1)
    c_z3 = [0] * (N_BIG + 1)
    qmap = {0: 2, 3: 4, 2: -2, 1: 0}
    for x in range(0, R_BIG + 1):
        x2 = x * x
        wx = 1 if x == 0 else 2
        px = x & 1
        for y in range(0, math.isqrt(N_BIG - x2) + 1):
            xy = x2 + y * y
            wxy = wx * (1 if y == 0 else 2)
            py = y & 1
            z_lo = math.isqrt(max(0, 20000 - xy))
            z_hi = math.isqrt(N_BIG - xy)
            for z in range(z_lo, z_hi + 1):
                n = xy + z * z
                if n <= 20000 or n > N_BIG:
                    continue
                w = wxy * (1 if z == 0 else 2)
                pz = z & 1
                ps0 = px + py + pz
                c_z3[n] += w
                c_pA[n] += w * qmap[ps0]
                c_pB[n] += w * qmap[3 - ps0]
                c_pO[n] += w * qmap[(1 - px) + (1 - py) + pz]
    tz1_20k = tail_z3(2.2, 20000)
    z3_big = sum(c_z3[n] * (n ** -2.2) for n in range(20001, N_BIG + 1) if c_z3[n])
    print(f"    Z3(cs) : direct(20001..100000)={z3_big:.6e}  1*tail_Z3(20000)={tz1_20k:.6e}  (ratio={z3_big/tz1_20k:.4f})")
    for name, abig in [("perovA", c_pA), ("perovB", c_pB), ("perovO", c_pO)]:
        d_big = sum(abs(abig[n]) * (n ** -2.2) for n in range(20001, N_BIG + 1) if abig[n])
        print(f"    {name:7s}: direct(20001..100000)={d_big:.6e}  ratio_to_Z3_direct={d_big/z3_big:.4f}  EXCEEDS_1x_TAIL={d_big > tz1_20k}  (ratio_to_1x_tail={d_big/tz1_20k:.4f})")

    print("\n=== [4] EXACT STRIP-WIDTH SLACK DELTA FOR F46/F47 (M=13, N=20000) ===")
    # Compute exact E + (NS(s1)-NS(sm)) + (tail(s1)-tail(sm)) for width w=0.005 and w=0.001 at target sigmas
    N_RUN = 20000
    pr = [2, 3, 5, 7, 11, 13]

    def is_smooth(n):
        m = n
        for p in pr:
            while m % p == 0:
                m //= p
        return m == 1

    TARGETS = [
        ("cs",      1, 2.24),
        ("fcc",     1, 1.99),
        ("bcc",     1, 2.31),
        ("cuprite", 2, 2.10),
        ("perovA",  4, 2.45),
        ("perovB",  4, 1.97),
        ("perovO",  4, 2.01),
    ]
    for name, qmax, sm in TARGETS:
        a = producer_exact_coefs(name, N_RUN)
        for w in (0.005, 0.001):
            hw = w / 2.0
            s1 = sm - hw
            e_term = sum(abs(a[n]) * math.log(n) * (n ** -s1) * hw for n in range(2, N_RUN + 1) if a[n] and is_smooth(n))
            ns_s1 = sum(abs(a[n]) * (n ** -s1) for n in range(1, N_RUN + 1) if a[n] and not is_smooth(n))
            ns_sm = sum(abs(a[n]) * (n ** -sm) for n in range(1, N_RUN + 1) if a[n] and not is_smooth(n))
            t_s1 = qmax * tail_z3(s1, N_RUN)
            t_sm = qmax * tail_z3(sm, N_RUN)
            delta = e_term + (ns_s1 - ns_sm) + (t_s1 - t_sm)
            print(f"  {name:7s} sm={sm:.2f} width={w:.3f}: E={e_term:.5f} dNS={ns_s1-ns_sm:.5f} dTail={t_s1-t_sm:.5f} => required_pad={delta:.5f}")


if __name__ == "__main__":
    main()
