#!/usr/bin/env python3
"""Independent V2 proof verification of the ideal wurtzite covering-radius tail bound (F48).

Verifier: Antigravity / Gemini (2026-12-22).

Geometry of ideal wurtzite (c/a = sqrt(8/3), u = 3/8, a = 1):
  - Hexagonal Bravais lattice Lambda = A2 (+) sqrt(8/3)*Z, unit cell volume V(Lambda) = sqrt(2).
  - 4 disjoint cosets S_k = Lambda + b_k:
      Zn (+1): b0 = (0,0,0),       b1 = (1/3, 2/3, 1/2)
      S  (-1): b2 = (0,0,3/8),     b3 = (1/3, 2/3, 7/8)
  - 4-slab disjoint hexagonal-prism tiling of R^3:
      z-slabs modulo c: [-1/16, 3/16]c (b0), [3/16, 7/16]c (b2), [7/16, 11/16]c (b1), [11/16, 15/16]c (b3).
      Each slab has thickness c/4 and horizontal tiling H_{A2} (Voronoi hexagon of A2, area sqrt(3)/2, circumradius 1/sqrt(3)).
      Every prism C_x has EXACT volume V_c = (sqrt(3)/2)*(c/4) = 1/(2*sqrt(2)) (density 2*sqrt(2)) and
      EXACT maximum radius from its site x:
        h = sqrt(1/3 + (3c/16)^2) = sqrt(1/3 + (9/256)*(8/3)) = sqrt(1/3 + 3/32) = sqrt(41/96) ~ 0.6535161309.
  - Mod-8 non-cancellation theorem:
      n(x) = 72|x|^2 = 8(D1^2 - D1*D2 + D2^2) + 3*D3^2.
      Zn has D3 in 4Z => n = 0 (mod 8); S has D3 odd => n = 3 (mod 8).
      Hence NO Zn and S ever share a norm n => |a_wurtz(n)| = #{x in S : 72|x|^2 = n} EXACTLY!
  - Rigorous upper bound (valid for r = sqrt(N/72) > 2h, i.e., N > 123, sigma > 3/2):
      sum_{n > N} |a(n)| n^{-sigma}
        <= 72^{-sigma} * 8*sqrt(2)*pi * [ u0^{3-2s}/(2s-3) + 2h*u0^{2-2s}/(2s-2) + h^2*u0^{1-2s}/(2s-1) ],  u0 = r - 2h.
  - Rigorous C2 lower bound beyond 2N (r2 = sqrt(2N/72), u2 = r2 + 2h):
      sum_{n > 2N} |a(n)| n^{-sigma}
        >= 72^{-sigma} * 8*sqrt(2)*pi * [ u2^{3-2s}/(2s-3) - 2h*u2^{2-2s}/(2s-2) + h^2*u2^{1-2s}/(2s-1) ].
"""
import math
from flint import arb, ctx

ctx.prec = 200
PI = arb.pi()
H_EXACT = (arb(41) / arb(96)).sqrt()
SQRT2 = arb(2).sqrt()


def wurtz_tail_upper_arb(sig: arb, n_max: int) -> arb:
    r = (arb(n_max) / arb(72)).sqrt()
    u0 = r - 2 * H_EXACT
    assert u0 > 0, f"Need sqrt(N/72) > 2h (N > 123), got N={n_max}"
    two_s = 2 * sig
    t1 = (u0 ** (3 - two_s)) / (two_s - 3)
    t2 = 2 * H_EXACT * (u0 ** (2 - two_s)) / (two_s - 2)
    t3 = (H_EXACT ** 2) * (u0 ** (1 - two_s)) / (two_s - 1)
    return (arb(72) ** (-sig)) * (8 * SQRT2 * PI) * (t1 + t2 + t3)


def wurtz_tail_beyond_lower_arb(sig: arb, two_n: int) -> arb:
    r2 = (arb(two_n) / arb(72)).sqrt()
    u2 = r2 + 2 * H_EXACT
    two_s = 2 * sig
    t1 = (u2 ** (3 - two_s)) / (two_s - 3)
    t2 = 2 * H_EXACT * (u2 ** (2 - two_s)) / (two_s - 2)
    t3 = (H_EXACT ** 2) * (u2 ** (1 - two_s)) / (two_s - 1)
    return (arb(72) ** (-sig)) * (8 * SQRT2 * PI) * (t1 - t2 + t3)


def wurtz_torus_g_f64_tail(sig: float, n_max: int) -> float:
    """Copy of torus_g.rs line 59-60 for comparison."""
    r = math.sqrt(n_max / 72.0) - 1.0
    dens = 4.0 / (math.sqrt(3.0) / 2.0 * math.sqrt(8.0 / 3.0))
    return (72.0 ** -sig) * dens * 4.0 * math.pi * (r ** (3.0 - 2.0 * sig)) / (2.0 * sig - 3.0)


def enum_wurtz(n_max: int):
    """Exact enumeration using proven tight bounds |m1|,|m2| <= sqrt(N/6)/3 + 2, |m3| <= sqrt(N/3)/8 + 2."""
    a = [0] * (n_max + 1)
    cnt = [0] * (n_max + 1)
    r1 = int(math.sqrt(n_max / 6.0) / 3.0) + 2
    r3 = int(math.sqrt(n_max / 3.0) / 8.0) + 2
    basis = [(0, 0, 0, 1), (1, 2, 4, 1), (0, 0, 3, -1), (1, 2, 7, -1)]
    for m1 in range(-r1, r1 + 1):
        for m2 in range(-r1, r1 + 1):
            for m3 in range(-r3, r3 + 1):
                for o1, o2, o3, q in basis:
                    d1 = 3 * m1 + o1
                    d2 = 3 * m2 + o2
                    d3 = 8 * m3 + o3
                    n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3
                    if 0 < n <= n_max:
                        a[n] += q
                        cnt[n] += 1
    return a, cnt


def main():
    print("=== [1] GEOMETRIC VERIFICATION OF 4-SLAB HEXAGONAL-PRISM TILING ===")
    c_val = math.sqrt(8.0 / 3.0)
    vol_cell = (math.sqrt(3.0) / 2.0) * c_val
    vol_prism = vol_cell / 4.0
    h_num = math.sqrt(41.0 / 96.0)
    print(f"  c/a = sqrt(8/3) = {c_val:.12f}")
    print(f"  V(Lambda) = {vol_cell:.12f} (exact sqrt(2) = {math.sqrt(2):.12f})")
    print(f"  V(prism)  = {vol_prism:.12f} (density = {1.0/vol_prism:.12f} = 2*sqrt(2))")
    print(f"  h_exact   = sqrt(41/96) = {H_EXACT.str(15)} (2h = {(2*H_EXACT).str(12)}, min N > 288*h^2 = {288*41/96:.2f})")

    # Verify covering radius on 20x20x32 grid in one hexagonal cell
    # Site coordinates in Cartesian: a1=(1,0,0), a2=(-1/2, sqrt(3)/2, 0), a3=(0,0,c)
    def to_cart(f1, f2, f3):
        return (f1 - 0.5 * f2, 0.5 * math.sqrt(3.0) * f2, f3 * c_val)

    # For each slab, check max distance from any point in H_{A2} x slab_z to the slab's site
    # H_{A2} vertices are (1/3, 2/3) and (2/3, 1/3) in A2 fractional coords? Wait:
    # Let's check distance from (0,0) to (1/3, 2/3) in A2 with a1=(1,0), a2=(-1/2, sqrt(3)/2):
    # (1/3 - 1/3, sqrt(3)/3) = (0, 1/sqrt(3)) -> norm^2 = 1/3 EXACT!
    verts_a2 = [
        (1.0 / 3.0, 2.0 / 3.0),
        (2.0 / 3.0, 1.0 / 3.0),
        (1.0 / 3.0, -1.0 / 3.0),
        (-1.0 / 3.0, -2.0 / 3.0),
        (-2.0 / 3.0, -1.0 / 3.0),
        (-1.0 / 3.0, 1.0 / 3.0),
    ]
    for v1, v2 in verts_a2:
        x, y, _ = to_cart(v1, v2, 0.0)
        assert abs((x * x + y * y) - 1.0 / 3.0) < 1e-14
    slabs = [
        ("Zn(0,0,0)",       0.0,      -1.0 / 16.0,  3.0 / 16.0),
        ("S(0,0,3/8)",      6.0/16.0,  3.0 / 16.0,  7.0 / 16.0),
        ("Zn(1/3,2/3,1/2)", 8.0/16.0,  7.0 / 16.0, 11.0 / 16.0),
        ("S(1/3,2/3,7/8)", 14.0/16.0, 11.0 / 16.0, 15.0 / 16.0),
    ]
    total_thick = sum(hi - lo for _, _, lo, hi in slabs)
    assert abs(total_thick - 1.0) < 1e-15
    for label, z0, zlo, zhi in slabs:
        assert abs((zhi - zlo) - 0.25) < 1e-15
        dz = max(abs(z0 - zlo), abs(zhi - z0)) * c_val
        r_corner = math.sqrt(1.0 / 3.0 + dz * dz)
        assert abs(r_corner - h_num) < 1e-14
        print(f"  Slab {label:16s}: z in [{zlo:+.4f}, {zhi:+.4f}]c, thick=c/4, max|y-x|={r_corner:.12f} == sqrt(41/96)")

    print("\n=== [2] MOD-8 NON-CANCELLATION & ENUMERATION BOUND CHECK (1 <= n <= 100000) ===")
    N_BIG = 100000
    a_big, cnt_big = enum_wurtz(N_BIG)
    # Also cross-check against wider bounds up to N=5000 to verify zero missed lattice points!
    a_chk = [0] * 5001
    for m1 in range(-25, 26):
        for m2 in range(-25, 26):
            for m3 in range(-10, 11):
                for o1, o2, o3, q in [(0, 0, 0, 1), (1, 2, 4, 1), (0, 0, 3, -1), (1, 2, 7, -1)]:
                    d1, d2, d3 = 3 * m1 + o1, 3 * m2 + o2, 8 * m3 + o3
                    n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3
                    if 0 < n <= 5000:
                        a_chk[n] += q
    assert a_big[:5001] == a_chk, "Enumeration bound missed a point!"
    for n in range(1, N_BIG + 1):
        assert abs(a_big[n]) == cnt_big[n], f"Cancellation at n={n}!"
        if a_big[n] > 0:
            assert n % 8 == 0
        elif a_big[n] < 0:
            assert n % 8 == 3
    nz = [(n, a_big[n]) for n in range(1, 300) if a_big[n] != 0][:10]
    print(f"  Exact match with wide-box enumeration on 1..5000: PASS")
    print(f"  Mod-8 non-cancellation |a(n)| == site_count(n) on 1..{N_BIG}: PASS (0 cancellations!)")
    print(f"  First 10 shells: {nz}")

    print("\n=== [3] RIGOROUS UPPER BOUND vs C2 LOWER BOUND vs DIRECT TAIL vs torus_g f64 TAIL ===")
    for n_cut in (200, 2000, 20000):
        for sig_s in ("2.15", "2.19", "2.20"):
            sig = arb(sig_s)
            tu = wurtz_tail_upper_arb(sig, n_cut)
            # C2 lower bound: exact sum on n_cut < n <= 2*n_cut + rigorous beyond 2*n_cut
            s_ex = arb(0)
            for n in range(n_cut + 1, 2 * n_cut + 1):
                if cnt_big[n]:
                    s_ex += arb(cnt_big[n]) * (arb(n) ** (-sig))
            tl = s_ex + wurtz_tail_beyond_lower_arb(sig, 2 * n_cut)
            # True direct partial sum on n_cut < n <= N_BIG
            d_part = sum(cnt_big[n] * (n ** -float(sig_s)) for n in range(n_cut + 1, N_BIG + 1) if cnt_big[n])
            tg_f64 = wurtz_torus_g_f64_tail(float(sig_s), n_cut)
            assert tu.lower() > tl.upper(), f"Upper <= lower at N={n_cut}, s={sig_s}!"
            assert float(tu.lower()) > d_part, f"Upper <= direct partial at N={n_cut}, s={sig_s}!"
            print(
                f"  N={n_cut:5d} sig={sig_s}: C2_lower={tl.str(8)} < direct(N..1e5)={d_part:.6e} < "
                f"RIGOR_upper={tu.str(8)} | ratio(up/lo)={float((tu/tl).mid()):.4f} | "
                f"torus_g_f64={tg_f64:.6e} (torus_g < C2_lower? {tg_f64 < float(tl.lower())})"
            )

    print("\n=== [4] STRIP-WIDTH SLACK DELTA FOR WURTZITE (M=13, N=20000) ===")
    pr = [2, 3, 5, 7, 11, 13]
    def is_smooth(n):
        m = n
        for p in pr:
            while m % p == 0:
                m //= p
        return m == 1
    for sm in (2.15, 2.18, 2.19, 2.195):
        for w in (0.005, 0.001):
            hw = w / 2.0
            s1 = sm - hw
            e_term = sum(abs(a_big[n]) * math.log(n) * (n ** -s1) * hw for n in range(2, 20001) if a_big[n] and is_smooth(n))
            ns_s1 = sum(abs(a_big[n]) * (n ** -s1) for n in range(1, 20001) if a_big[n] and not is_smooth(n))
            ns_sm = sum(abs(a_big[n]) * (n ** -sm) for n in range(1, 20001) if a_big[n] and not is_smooth(n))
            t_s1 = float(wurtz_tail_upper_arb(arb(f"{s1:.6f}"), 20000).upper())
            t_sm_tg = wurtz_torus_g_f64_tail(sm, 20000)
            delta = e_term + (ns_s1 - ns_sm) + (t_s1 - t_sm_tg)
            print(f"  wurtzite sm={sm:.3f} width={w:.3f}: E={e_term:.6f} dNS={ns_s1-ns_sm:.6f} dTail={t_s1-t_sm_tg:.6f} => required_pad={delta:.6f}")


if __name__ == "__main__":
    main()
