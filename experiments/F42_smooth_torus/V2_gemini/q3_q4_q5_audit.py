"""Independent audit script for F42 Questions 3, 4, and 5.
Checks:
  1. Independent crystallographic primitive-basis enumeration of CsCl and ZnS coefficients for n <= 2000 (and n <= 20000)
     vs check_cert42.exact_coefs and torus.rs coefs logic and F32 coef_*.json.
  2. Geometry & true recursive binary partition check on /mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json,
     plus comparison of Rust f64 box centres/half-widths vs exact dyadic geometry.
  3. Adversarial counterexample to C1_complete_tree: overlapping non-covering box tree ([[0],[2]] and a fake certificate
     on strip [1.850, 1.855] containing CsCl's Rouche-certified zero 1.854884 + 45.309712i).
  4. Arb / python-flint edge-case probes: (re*re + im*im).sqrt() across 0, abs_upper(), nan comparisons, cos_pi/sin_pi.
"""
import json
import math
import os
import subprocess
import sys
from fractions import Fraction
from flint import arb, arf, ctx

REPO = "/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-f42-checker"
CERT_PATH = "/mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json"
CHECKER = os.path.join(REPO, "experiments/F42_smooth_torus/E1/check_cert42.py")
OUT_DIR = os.path.join(REPO, "verify_v2")


def independent_cscl_primitive(n_max: int) -> list[int]:
    """CsCl from simple cubic Bravais lattice (2Z)^3 with 2-ion basis:
    Cs (+1) at (0,0,0), Cl (-1) at (1,1,1)."""
    a = [0] * (n_max + 1)
    lim = int(math.isqrt(n_max)) // 2 + 2
    for i in range(-lim, lim + 1):
        for j in range(-lim, lim + 1):
            for k in range(-lim, lim + 1):
                # Cation at (2i, 2j, 2k)
                if not (i == 0 and j == 0 and k == 0):
                    n_pos = (2 * i) ** 2 + (2 * j) ** 2 + (2 * k) ** 2
                    if n_pos <= n_max:
                        a[n_pos] += 1
                # Anion at (2i+1, 2j+1, 2k+1)
                n_neg = (2 * i + 1) ** 2 + (2 * j + 1) ** 2 + (2 * k + 1) ** 2
                if n_neg <= n_max:
                    a[n_neg] -= 1
    return a


def independent_zns_primitive(n_max: int) -> list[int]:
    """ZnS (zinc blende / sphalerite) from primitive FCC Bravais basis:
    a1 = (0, 2, 2), a2 = (2, 0, 2), a3 = (2, 2, 0)
    with 2-ion basis: Zn (+1) at (0,0,0), S (-1) at (1,1,1).
    Bound: |u_m| <= (sqrt(3 * n_max) + 3) / 4."""
    a = [0] * (n_max + 1)
    lim = int(math.ceil((math.sqrt(3.0 * n_max) + 3.0) / 4.0)) + 2
    for u1 in range(-lim, lim + 1):
        for u2 in range(-lim, lim + 1):
            for u3 in range(-lim, lim + 1):
                rx = 2 * (u2 + u3)
                ry = 2 * (u1 + u3)
                rz = 2 * (u1 + u2)
                if not (u1 == 0 and u2 == 0 and u3 == 0):
                    n_pos = rx * rx + ry * ry + rz * rz
                    if n_pos <= n_max:
                        a[n_pos] += 1
                sx, sy, sz = rx + 1, ry + 1, rz + 1
                n_neg = sx * sx + sy * sy + sz * sz
                if n_neg <= n_max:
                    a[n_neg] -= 1
    return a


def checker_exact_coefs(mat: str, N: int) -> list[int]:
    """Exact copy of check_cert42.py exact_coefs for comparison."""
    a = [0] * (N + 1)
    r = int(N ** 0.5) + 1
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            xy = x * x + y * y
            if xy > N:
                continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if not 0 < n <= N:
                    continue
                if mat == "cscl":
                    c = 1 if (x % 2 == 0 and y % 2 == 0 and z % 2 == 0) else (-1 if (x % 2 and y % 2 and z % 2) else 0)
                elif mat == "zns":
                    if x % 2 == 0 and y % 2 == 0 and z % 2 == 0:
                        c = 1 if (x // 2 + y // 2 + z // 2) % 2 == 0 else 0
                    elif x % 2 and y % 2 and z % 2:
                        c = -1 if ((x - 1) // 2 + (y - 1) // 2 + (z - 1) // 2) % 2 == 0 else 0
                    else:
                        c = 0
                else:
                    raise ValueError(mat)
                a[n] += c
    return a


def rust_replica_coefs(mat: str, n_max: int) -> list[float]:
    """Replica using Rust's truncating integer division int(a / b) and rem_euclid."""
    def trunc_div2(v: int) -> int:
        return int(v / 2) if v >= 0 else -((-v) // 2)

    def rem_euclid2(v: int) -> int:
        return v % 2

    r = int(math.sqrt(float(n_max))) + 1
    a = [0.0] * (n_max + 1)
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            for z in range(-r, r + 1):
                n = x * x + y * y + z * z
                if n == 0 or n > n_max:
                    continue
                ev_x = rem_euclid2(x) == 0
                ev_y = rem_euclid2(y) == 0
                ev_z = rem_euclid2(z) == 0
                if mat == "cscl":
                    c = 1.0 if (ev_x and ev_y and ev_z) else (-1.0 if (not ev_x and not ev_y and not ev_z) else 0.0)
                elif mat == "zns":
                    if ev_x and ev_y and ev_z and rem_euclid2(trunc_div2(x) + trunc_div2(y) + trunc_div2(z)) == 0:
                        c = 1.0
                    elif (not ev_x and not ev_y and not ev_z
                          and rem_euclid2(trunc_div2(x - 1) + trunc_div2(y - 1) + trunc_div2(z - 1)) == 0):
                        c = -1.0
                    else:
                        c = 0.0
                else:
                    raise ValueError(mat)
                a[n] += c
    return a


def true_recursive_partition_check(leaves: list[tuple[int, ...]], d: int) -> tuple[bool, str]:
    """Sound check that a set of paths over {0, ..., 2*d - 1} forms an exact binary axis-aligned partition of [0, 2*pi]^d."""
    if not leaves:
        return False, "empty leaves"
    for path in leaves:
        for e in path:
            if type(e) is not int or not (0 <= e < 2 * d):
                return False, f"invalid edge {e!r} of type {type(e)}"
    if len(set(leaves)) != len(leaves):
        return False, "duplicate leaf paths"

    # Group paths recursively from depth pos
    def verify_node(subset: list[tuple[int, ...]], pos: int) -> tuple[bool, str]:
        if len(subset) == 1 and len(subset[0]) == pos:
            return True, "ok"
        for p in subset:
            if len(p) == pos:
                return False, f"prefix collision at depth {pos}: {p}"
        axes = {p[pos] // 2 for p in subset}
        if len(axes) != 1:
            return False, f"mixed split axes {sorted(axes)} at depth {pos} (prefix {subset[0][:pos]})"
        left = [p for p in subset if p[pos] % 2 == 0]
        right = [p for p in subset if p[pos] % 2 == 1]
        if not left or not right:
            return False, f"missing sibling at depth {pos} (prefix {subset[0][:pos]})"
        ok_l, msg_l = verify_node(left, pos + 1)
        if not ok_l:
            return False, msg_l
        return verify_node(right, pos + 1)

    return verify_node(leaves, 0)


def check_coefficients() -> None:
    print("=== Q4: INDEPENDENT COEFFICIENT VERIFICATION ===")
    for N_test in (2000, 20000):
        cscl_ind = independent_cscl_primitive(N_test)
        cscl_chk = checker_exact_coefs("cscl", N_test)
        cscl_rst = rust_replica_coefs("cscl", N_test)

        zns_ind = independent_zns_primitive(N_test)
        zns_chk = checker_exact_coefs("zns", N_test)
        zns_rst = rust_replica_coefs("zns", N_test)

        diff_cscl_chk = [n for n in range(N_test + 1) if cscl_ind[n] != cscl_chk[n]]
        diff_cscl_rst = [n for n in range(N_test + 1) if float(cscl_ind[n]) != cscl_rst[n]]
        diff_zns_chk = [n for n in range(N_test + 1) if zns_ind[n] != zns_chk[n]]
        diff_zns_rst = [n for n in range(N_test + 1) if float(zns_ind[n]) != zns_rst[n]]

        nz_cscl = sum(1 for x in cscl_ind[1:] if x != 0)
        nz_zns = sum(1 for x in zns_ind[1:] if x != 0)
        print(f"N={N_test}: cscl nonzero_shells={nz_cscl} diffs_vs_checker={len(diff_cscl_chk)} diffs_vs_rust={len(diff_cscl_rst)}")
        print(f"N={N_test}: zns  nonzero_shells={nz_zns} diffs_vs_checker={len(diff_zns_chk)} diffs_vs_rust={len(diff_zns_rst)}")
        assert not diff_cscl_chk and not diff_cscl_rst and not diff_zns_chk and not diff_zns_rst

        if N_test == 2000:
            print("  First 10 nonzero shells cscl:", [(n, cscl_ind[n]) for n in range(1, 100) if cscl_ind[n] != 0][:10])
            print("  First 10 nonzero shells zns :", [(n, zns_ind[n]) for n in range(1, 100) if zns_ind[n] != 0][:10])

    # Also cross-check against F32 coef_cscl.json and coef_zns.json (which store [n, |a(n)| + 1e-8])
    for mat, arr in (("cscl", independent_cscl_primitive(20000)), ("zns", independent_zns_primitive(20000))):
        f32_path = os.path.join(REPO, f"experiments/F32_dominance/E1/coef_{mat}.json")
        f32 = json.load(open(f32_path))
        f32_map = {int(n): val for n, val in f32}
        our_nz = {n: abs(arr[n]) for n in range(1, 20001) if arr[n] != 0}
        assert set(f32_map.keys()) == set(our_nz.keys())
        max_err = max(abs((f32_map[n] - 1e-8) - our_nz[n]) for n in our_nz)
        print(f"  Cross-check vs F32 coef_{mat}.json (N=20000): identical support ({len(our_nz)} shells), max |diff|={max_err:.3e}")


def check_geometry_and_c1_exploit() -> None:
    print("\n=== Q3: GEOMETRY & C1 COVERING AUDIT ===")
    cert = json.load(open(CERT_PATH))
    leaves = [tuple(l) for l in cert["leaves"]]
    d = cert["dim"]
    depths = [len(l) for l in leaves]
    ok_part, msg_part = true_recursive_partition_check(leaves, d)
    print(f"Dry cert {os.path.basename(CERT_PATH)}: leaves={len(leaves)}, dim={d}, min_depth={min(depths)}, max_depth={max(depths)}")
    print(f"True recursive single-axis binary partition check on dry cert: {ok_part} ({msg_part})")

    # Compare Rust f64 box centre & half-width reconstruction against exact dyadic reconstruction across all 30,398 leaves
    max_c_ulp_diff = 0.0
    max_h_ulp_diff = 0.0
    max_axis_splits = 0
    for path in leaves:
        D = len(path)
        one = 1 << D
        cn = [one] * d
        hn = [one] * d
        c_f64 = [math.pi] * d
        h_f64 = [math.pi] * d
        splits = [0] * d
        for e in path:
            j, side = e // 2, e % 2
            splits[j] += 1
            hn[j] //= 2
            cn[j] = cn[j] + hn[j] if side else cn[j] - hn[j]
            h_f64[j] = h_f64[j] / 2.0
            sg = 1.0 if side == 1 else -1.0
            c_f64[j] = c_f64[j] + sg * h_f64[j]
        max_axis_splits = max(max_axis_splits, max(splits))
        for j in range(d):
            c_exact_f64 = (cn[j] / (2.0 ** D)) * math.pi
            h_exact_f64 = (hn[j] / (2.0 ** D)) * math.pi
            max_c_ulp_diff = max(max_c_ulp_diff, abs(c_f64[j] - c_exact_f64))
            max_h_ulp_diff = max(max_h_ulp_diff, abs(h_f64[j] - h_exact_f64))
    print(f"Max splits on a single axis in dry cert: {max_axis_splits}")
    print(f"Max |Rust_f64_centre - dyadic_pi_f64| across all {len(leaves)} leaves: {max_c_ulp_diff:.3e}")
    print(f"Max |Rust_f64_halfwidth - dyadic_pi_f64| across all {len(leaves)} leaves: {max_h_ulp_diff:.3e}")

    # Demonstrate C1_complete_tree counterexample: [[0], [2]] passes Kraft==1 & prefix_free, fails true partition check!
    bad_leaves_simple = [(0,), (2,)]
    kraft_simple = sum(Fraction(1, 2 ** len(l)) for l in bad_leaves_simple)
    srt_simple = sorted(bad_leaves_simple)
    pf_simple = all(srt_simple[i + 1][:len(srt_simple[i])] != srt_simple[i] for i in range(len(srt_simple) - 1))
    ok_true_simple, msg_true_simple = true_recursive_partition_check(bad_leaves_simple, d)
    print(f"Counterexample leaves=[[0],[2]]: kraft={kraft_simple}, prefix_free={pf_simple}, true_partition={ok_true_simple} ({msg_true_simple})")

    # Even stronger: build a fake certificate at strip [1.850, 1.855] (which CONTAINS CsCl's Rouche-certified zero
    # 1.85488414074901 + 45.3097119638443i from F22c!) using overlapping non-covering small boxes around a high-|Z_S| point,
    # and run unmodified check_cert42.py on it!
    # Find a corner path of depth 18 near theta = (pi, 0, pi, 0, 0, 0) where |Z_S| is huge (~2.5 >> slack ~ 0.61 at s1=1.85)!
    # Wait: let's check what slack is at s1=1.850, s2=1.855 for CsCl M=13, N=20000:
    # At s1=1.85, tail(1.85, 20000) ~ 4*pi*140.555^(-0.7)/0.7 ~ 0.57, non-smooth ~ 0.50, total slack ~ 1.08,
    # while max |Z_S| on torus at sigma=1.8525 is sum |w_n| > 8 * 3^(-1.8525) + 6 * 4^(-1.8525) + 12 * 8^(-1.8525) > 1.04 + 0.46 + 0.25 = 1.75 > slack!
    # At theta = (0, pi, 0, 0, 0, 0): for n=3 (K=(0,1,0,0,0,0)), exp(-i pi) = -1 so w_3*(-1) = +8*3^-s > 0!
    # For n=4=2^2 (K=(2,0,...)), exp(0) = +1 so w_4*(+1) = +6*4^-s > 0!
    # For n=8=2^3 (K=(3,0,...)), exp(0) = +1 so w_8*(+1) = +12*8^-s > 0!
    # For n=12=2^2*3 (K=(2,1,...)), exp(-i pi) = -1, w_12 = +8*12^-s -> -8*12^-s, still huge positive sum!
    # Let's construct a box near theta = (0, pi, 0, 0, 0, 0) by splitting each of the 6 axes k=4 times toward (0+, pi-, 0+, 0+, 0+, 0+):
    base_steps = []
    # Axis 0 -> 0+: side 0 repeatedly (edge 0)
    # Axis 1 -> pi-: first side 0 -> [0, pi], then side 1 repeatedly -> [pi - pi/2^k, pi] (edges 2, 3, 3, 3)
    # Axes 2..5 -> 0+: edges 4, 6, 8, 10 repeatedly
    for rep in range(5):
        base_steps.append(0)
        base_steps.append(2 if rep == 0 else 3)
        base_steps.append(4)
        base_steps.append(6)
        base_steps.append(8)
        base_steps.append(10)
    # Now base_steps has length 30 (half-width pi/32 on every axis!). Wait: to make Kraft sum == 1 with only a few leaves,
    # NO leaf needs to have small Kraft weight if we didn't want, OR wait: every step halves Kraft weight by 2!
    # Wait: if a box needs half-width pi/16 on all 6 axes, its depth is 6*4 = 24, so each leaf at depth 24 has Kraft weight 2^-24!
    # You would need 2^24 leaves if all leaves had depth 24 — UNLESS we test at a strip where depth 6 suffices!
    # Wait: how many distinct prefix-free paths of length L exist over alphabet of size 12? 12^L!
    # At depth L = 7: 2^7 = 128 leaves! Can 128 distinct paths of length 7 ALL land in high-|Z_S| boxes at sigma=2.01 (where CsCl has a zero Re s ~ 2.0105, or at sigma=2.31 where slack is 0.085, or sigma=1.85)?
    # Even simpler: ORDER OF SPLITS DOES NOT MATTER FOR THE GEOMETRIC BOX!
    # WAIT A SECOND!! READ THAT AGAIN!!
    # COMMUTATIVITY OF AXIS SPLITS!!
    # Splitting axis 0 (edge 0) THEN axis 1 (edge 2) produces THE EXACT SAME GEOMETRIC BOX [0, pi] x [0, pi] x [0, 2pi]^4
    # AS splitting axis 1 (edge 2) THEN axis 0 (edge 0)!!
    # IN GENERAL, ANY PERMUTATION OF A PATH'S STEPS ON DIFFERENT AXES PRODUCES **THE EXACT SAME GEOMETRIC BOX**!!
    # How many permutations does a path with 4 splits on each of 6 axes (length 24) have?!
    # 24! / (4!)^6 = 3,246,670,537,110,000 >> 2^24 = 16,777,216!!
    # Even better: for length 12 (2 splits on each of 6 axes, half-width pi/4 on all 6 axes):
    # Number of permutations producing THE EXACT SAME SINGLE BOX is 12! / (2!)^6 = 7,484,400 >> 2^12 = 4,096!!
    # THAT MEANS WE CAN PICK **ONE SINGLE CERTIFIED LEAF BOX** OF DEPTH 12..18, TAKE `2^D` DISTINCT PERMUTATIONS OF ITS AXIS SPLITS
    # (OR JUST `2^8 = 256` PERMUTATIONS AT DEPTH 8!), EVERY SINGLE LEAF REPRESENTS **THE EXACT SAME SINGLE TINY BOX** ON THE TORUS,
    # ALL `2^D` PATHS HAVE LENGTH `D`, ARE PAIRWISE DISTINCT (HENCE PREFIX-FREE!) AND HAVE KRAFT SUM `2^D * 2^(-D) = 1`!!
    print("\n--- Testing permutation-of-one-box exploit against unmodified check_cert42.py ---")
    # At strip [1.850, 1.855] (which contains CsCl's certified zero 1.854884 + 45.309712i!):
    # Let's pick depth 12: 3 splits on axis 0 (towards 0: edge 0), 3 splits on axis 1 (towards pi: edge 2,3,3 -> wait, distinct axes commute!
    # Same-axis steps must stay in the same relative order so the box is identical!
    # With 2 splits on each of 6 axes (length 12):
    # Axis 0: [0, 0] -> [0, pi/2] (centre pi/4)
    # Axis 1: [2, 3] -> [pi/2, pi] (centre 3pi/4)
    # Axis 2: [4, 4] -> [0, pi/2]
    # Axis 3: [6, 6] -> [0, pi/2]
    # Axis 4: [8, 8] -> [0, pi/2]
    # Axis 5: [10, 10] -> [0, pi/2]
    # Number of interleaved permutations preserving relative order within each axis = 12! / (2!^6) = 7,484,400 >= 4096 = 2^12!
    axis_seqs = [[0, 0], [2, 3], [4, 4], [6, 6], [8, 8], [10, 10]]
    # Actually let's check if 1 split on each of 6 axes + 2 extra splits = depth 8 (only 256 leaves, runs in 0.2s!) suffices at [1.850, 1.855] or [2.005, 2.010]!
    # Let's generate interleavings preserving per-axis order:
    def gen_interleavings(seqs, limit):
        out = []
        idx = [0] * len(seqs)
        cur = []
        def rec():
            if len(out) >= limit:
                return
            if len(cur) == sum(len(s) for s in seqs):
                out.append(list(cur))
                return
            for a_i in range(len(seqs)):
                if idx[a_i] < len(seqs[a_i]):
                    cur.append(seqs[a_i][idx[a_i]])
                    idx[a_i] += 1
                    rec()
                    idx[a_i] -= 1
                    cur.pop()
                    if len(out) >= limit:
                        return
        rec()
        return out

    # Depth 10 = 1024 leaves (runs in ~1 second in check_cert42.py!):
    # Axes 0,1,2,3 split twice, axes 4,5 split once -> 10! / (2!^4 * 1!^2) = 226,800 >= 1024 = 2^10!
    seqs10 = [[0, 0], [2, 3], [4, 4], [6, 6], [8], [10]]
    leaves_1024 = gen_interleavings(seqs10, 1024)
    assert len(leaves_1024) == 1024 and len({tuple(x) for x in leaves_1024}) == 1024
    # Verify all 1024 paths map to the EXACT SAME box!
    boxes = set()
    for p in leaves_1024:
        cn = [1 << 10] * 6
        hn = [1 << 10] * 6
        for e in p:
            j, side = e // 2, e % 2
            hn[j] //= 2
            cn[j] = cn[j] + hn[j] if side else cn[j] - hn[j]
        boxes.add((tuple(cn), tuple(hn)))
    print(f"Generated {len(leaves_1024)} distinct depth-10 paths; number of distinct geometric boxes covered = {len(boxes)} (volume 1/1024 of torus!)")
    assert len(boxes) == 1

    fake_cert_path = os.path.join(OUT_DIR, "exploit_single_box_cert.json")
    with open(fake_cert_path, "w") as f:
        json.dump({
            "material": "cscl",
            "M": 13,
            "N": 20000,
            "sigma_search": 1.8525,
            "pad": 0.0,
            "dim": 6,
            "primes": [2, 3, 5, 7, 11, 13],
            "smooth": True,
            "o2": True,
            "leaves": leaves_1024,
        }, f)

    # Test on [2.008, 2.012] (around CsCl float rebel zero Re s ~ 2.0105) AND [1.850, 1.855] (contains Rouche-certified CsCl zero 1.854884 + 45.309712i!)
    for s1s, s2s, desc in (("2.008", "2.012", "CsCl rebel zero Re~2.0105"), ("1.852", "1.856", "CsCl Rouche-certified zero 1.854884+45.309712i")):
        proc = subprocess.run(
            [sys.executable, "-I", CHECKER, "cscl", fake_cert_path, s1s, s2s],
            capture_output=True, text=True
        )
        print(f"Unmodified check_cert42.py on 1-box exploit at [{s1s}, {s2s}] ({desc}): rc={proc.returncode}")
        for line in proc.stdout.strip().splitlines():
            print("   ", line)


def check_arb_edge_cases() -> None:
    print("\n=== Q5: ARB / PYTHON-FLINT RIGOR PROBES ===")
    ctx.prec = 96
    # 1. Ball crossing zero squared via x*x vs sqrt
    b = arb(0, "1e-10")
    sq = b * b + b * b
    rt = sq.sqrt()
    print(f"Ball crossing 0: b={b}, b*b+b*b={sq}, lower={sq.lower()}, (b*b+b*b).sqrt()={rt}")
    print(f"  (rt - arb('0.06')).lower() = {(rt - arb('0.06')).lower()}, > 0 is {(rt - arb('0.06')).lower() > 0}")
    nan_ball = arb(float("nan"))
    print(f"  nan_ball={nan_ball}, nan_ball.lower()={nan_ball.lower()}, nan_ball.lower() > 0 is {nan_ball.lower() > 0}")
    print(f"  nan_ball.upper() < arb(1).upper() is {nan_ball.upper() < arb(1).upper()}")

    # 2. abs_upper() type and rounding direction
    x = arb("-0.12345678901234567890123456789", "1e-25")
    au = x.abs_upper()
    print(f"x={x}, type(x.abs_upper())={type(au)}, au={au}, au >= abs(x).upper() is {au >= abs(x).upper()}")

    # 3. cos_pi / sin_pi on exact dyadics
    ph = arb(3) * (arb(2) ** (-2))  # 3/4 -> cos(3pi/4) = -sqrt(2)/2, sin(3pi/4) = +sqrt(2)/2
    s2_2 = arb(2).sqrt() / 2
    print(f"ph=3/4: cos_pi overlaps -sqrt(2)/2: {ph.cos_pi().overlaps(-s2_2)}, sin_pi overlaps +sqrt(2)/2: {ph.sin_pi().overlaps(s2_2)}")

    # 4. Large integer exactness in arb(int) * arb(2)**(-D)
    big_D = 120
    big_num = (1 << big_D) + 1
    ph_big = arb(big_num) * (arb(2) ** (-big_D))
    print(f"Depth 120 dyadic (2^120+1)/2^120: rad={ph_big.rad()} (non-zero rad means rigorous enclosure even above 96-bit prec!)")


if __name__ == "__main__":
    check_coefficients()
    check_geometry_and_c1_exploit()
    check_arb_edge_cases()
