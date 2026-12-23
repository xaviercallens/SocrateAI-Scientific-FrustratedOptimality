"""V3 Independent Pure-Rational Verification of Ideal Wurtzite Covering Radius (h^2 = 41/96) & Cell Volume (216).

ZERO floating-point operations in the entire Voronoi geometry, convexity, topology, and volume computation:
  - Uses exact fractions.Fraction arithmetic in Q^3 with metric G = diag(1, 3, 8/3) (det G = 8, sqrt(det G) = 2*sqrt(2)).
  - Explicitly verifies completeness of the candidate lattice box (m1, m2, m3) in [-3, 3]^3 for all sites with n <= 250
    using exact positive-definite quadratic lower bounds (zero assumption of box completeness!).
  - Computes the exact 3D Dirichlet-Voronoi polyhedron V(b_alpha) independently for ALL FOUR Wyckoff sites
    (Zn1, Zn2, S1, S2) — proving directly (not merely assuming) that all four cells are congruent in volume (1/8 in Q^3
    => sqrt(2)/4 physical => 216 in x_tilde = sqrt(72)*x), topology (V=15, E=24, F=11, Euler V-E+F=2, every edge shared
    by exactly 2 faces with opposite orientations), convexity (strict positive 2D cross-product at every face corner),
    and exact maximum squared vertex distance h^2 = 41/96 (self-certifying 288 * h^2 = 123 < 180 < 250).
  - Verifies the analytical 1-page rod-C proof directly in Q (u_C = (2/3)a1 + (1/3)a2, z = 3c/16 and 11c/16).
  - Independently checks Arb upper tail bound U_wurtz(sigma, N) vs C2 lower bound and direct sums up to N_big = 200,000.

Run: /home/antigravity/red_team_work/venv/bin/python3 -I experiments/F48_wurtzite/V3_agy/v3_wurtzite_voronoi_exact.py
"""
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from functools import cmp_to_key
import itertools
import math
from flint import arb, ctx

ctx.prec = 256
F = Fraction

# Physical Cartesian coordinates for p = (X, Yt, Zt) in Q^3 are (X, sqrt(3)*Yt, sqrt(8/3)*Zt).
# Metric tensor G = diag(1, 3, 8/3), so det(G) = 8 and sqrt(det(G)) = 2*sqrt(2).
G0, G1, G2 = F(1), F(3), F(8, 3)

OFFSETS = [
    ("Zn1", 0, 0, 0, +1),
    ("Zn2", 1, 2, 4, +1),
    ("S1", 0, 0, 3, -1),
    ("S2", 1, 2, 7, -1),
]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def d_to_q3(d1: int, d2: int, d3: int) -> tuple[F, F, F]:
    """Map integer (D1, D2, D3) = (3*f1, 3*f2, 8*f3) to exact Q^3 coordinates (X, Yt, Zt)."""
    return (F(2 * d1 - d2, 6), F(d2, 6), F(d3, 8))


def sub3(a: tuple[F, F, F], b: tuple[F, F, F]) -> tuple[F, F, F]:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot_euc(a: tuple[F, F, F], b: tuple[F, F, F]) -> F:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def dot_g(a: tuple[F, F, F], b: tuple[F, F, F]) -> F:
    return G0 * a[0] * b[0] + G1 * a[1] * b[1] + G2 * a[2] * b[2]


def det3(a: tuple[F, F, F], b: tuple[F, F, F], c: tuple[F, F, F]) -> F:
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def solve_3x3(rows: list[tuple[tuple[F, F, F], F]]) -> tuple[F, F, F] | None:
    """Exact Gaussian elimination over Q."""
    m = [[rows[i][0][0], rows[i][0][1], rows[i][0][2], rows[i][1]] for i in range(3)]
    for col in range(3):
        piv = next((r for r in range(col, 3) if m[r][col] != 0), None)
        if piv is None:
            return None
        m[col], m[piv] = m[piv], m[col]
        pv = m[col][col]
        for j in range(col, 4):
            m[col][j] /= pv
        for r in range(3):
            if r != col and m[r][col] != 0:
                fac = m[r][col]
                for j in range(col, 4):
                    m[r][j] -= fac * m[col][j]
    return (m[0][3], m[1][3], m[2][3])


def sort_polygon_pure_q(
    verts: list[tuple[F, F, F]], normal: tuple[F, F, F], centroid: tuple[F, F, F]
) -> list[tuple[F, F, F]]:
    """Pure-Q cyclic counterclockwise ordering of coplanar polygon vertices viewed from +normal (zero float!)."""
    u0 = sub3(verts[0], centroid)

    def half_id(v: tuple[F, F, F]) -> int:
        if v == verts[0]:
            return 0
        dv = sub3(v, centroid)
        s = det3(normal, u0, dv)
        if s > 0:
            return 1
        if s == 0 and dot_euc(u0, dv) > 0:
            return 0
        return 2

    def cmp_v(a: tuple[F, F, F], b: tuple[F, F, F]) -> int:
        if a == b:
            return 0
        ha, hb = half_id(a), half_id(b)
        if ha != hb:
            return -1 if ha < hb else 1
        d = det3(normal, sub3(a, centroid), sub3(b, centroid))
        if d > 0:
            return -1
        if d < 0:
            return 1
        return 0

    return sorted(verts, key=cmp_to_key(cmp_v))


def prove_box_completeness() -> None:
    """Prove algebraically that any shift (dm1, dm2, dm3) with max(|dm1|, |dm2|, |dm3|) >= 4 has n > 250."""
    # Relative difference vector between any two sites has:
    #   d1 = 3*dm1 + delta_o1  with delta_o1 in {-1, 0, +1}
    #   d2 = 3*dm2 + delta_o2  with delta_o2 in {-2, 0, +2}
    #   d3 = 8*dm3 + delta_o3  with delta_o3 in {-7, ..., +7}
    # Since d1^2 - d1*d2 + d2^2 = 3/4 * d1^2 + (d2 - d1/2)^2 >= 3/4 * d1^2 (and symmetrically >= 3/4 * d2^2):
    #   If |dm1| >= 4: |d1| >= 3*4 - 1 = 11 => 8*(3/4)*11^2 = 6*121 = 726 > 250.
    #   If |dm2| >= 4: |d2| >= 3*4 - 2 = 10 => 8*(3/4)*10^2 = 6*100 = 600 > 250.
    #   If |dm3| >= 2: |d3| >= 8*2 - 7 = 9  => 3*9^2 = 243; for |dm3| >= 3: |d3| >= 17 => 3*17^2 = 867 > 250.
    assert 6 * (3 * 4 - 1) ** 2 == 726 > 250
    assert 6 * (3 * 4 - 2) ** 2 == 600 > 250
    assert 3 * (8 * 3 - 7) ** 2 == 867 > 250
    print(
        "Box completeness proof for [-3, 3]^3 (all relative pairs with n <= 250): "
        "min n outside box >= min(726, 600, 867) = 600 > 250 -> PASS"
    )


def verify_voronoi_site(site_idx: int) -> dict:
    """Compute exact pure-Q Voronoi polyhedron V(b_site_idx) centered at origin (shifted by -b_site_idx)."""
    name, o1_0, o2_0, o3_0, _ = OFFSETS[site_idx]
    sites = []
    for dm1 in range(-3, 4):
        for dm2 in range(-3, 4):
            for dm3 in range(-3, 4):
                for _, o1, o2, o3, _ in OFFSETS:
                    d1 = 3 * dm1 + (o1 - o1_0)
                    d2 = 3 * dm2 + (o2 - o2_0)
                    d3 = 8 * dm3 + (o3 - o3_0)
                    n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3
                    if 0 < n <= 250:
                        s = d_to_q3(d1, d2, d3)
                        assert dot_g(s, s) == F(n, 72)
                        # Bisector half-space: <p, s>_G <= 1/2 <s, s>_G <=> <normal, p>_euc <= n/144
                        normal = (G0 * s[0], G1 * s[1], G2 * s[2])
                        rhs = F(n, 144)
                        sites.append((n, s, normal, rhs))

    active = [it for it in sites if it[0] <= 180]
    verts_set: set[tuple[F, F, F]] = set()
    for i, j, k in itertools.combinations(range(len(active)), 3):
        v = solve_3x3([(active[i][2], active[i][3]), (active[j][2], active[j][3]), (active[k][2], active[k][3])])
        if v is None:
            continue
        if all(dot_euc(normal, v) <= rhs for _, _, normal, rhs in sites):
            verts_set.add(v)

    verts = sorted(verts_set)
    sq_norms = [dot_g(v, v) for v in verts]
    max_sq = max(sq_norms)
    cutoff_n = 288 * max_sq  # 72 * (2*h)^2
    assert cutoff_n == F(123) < 180, f"Unexpected cutoff {cutoff_n}"
    assert max_sq == F(41, 96), f"Expected 41/96, got {max_sq}"

    # Pure-Q faces, convexity, orientable 2-manifold edge check, Euler V-E+F=2, and exact signed volume
    vol_rat = F(0)
    directed_edges: Counter[tuple[tuple[F, F, F], tuple[F, F, F]]] = Counter()
    undirected_edges: set[frozenset[tuple[F, F, F]]] = set()
    faces_used = 0
    face_sizes = []
    for n_site, _, normal, rhs in active:
        f_verts = [v for v in verts if dot_euc(normal, v) == rhs]
        if len(f_verts) < 3:
            continue
        faces_used += 1
        face_sizes.append((n_site, len(f_verts)))
        cx = sum(v[0] for v in f_verts) / len(f_verts)
        cy = sum(v[1] for v in f_verts) / len(f_verts)
        cz = sum(v[2] for v in f_verts) / len(f_verts)
        c = (cx, cy, cz)
        f_sorted = sort_polygon_pure_q(f_verts, normal, c)
        m = len(f_sorted)
        # Strict convexity check in pure Q
        for idx in range(m):
            va = f_sorted[idx]
            vb = f_sorted[(idx + 1) % m]
            vc = f_sorted[(idx + 2) % m]
            turn = det3(normal, sub3(vb, va), sub3(vc, vb))
            assert turn > 0, f"Non-convex or misordered face on {name}: turn={turn}"
            directed_edges[(va, vb)] += 1
            undirected_edges.add(frozenset((va, vb)))
            tet_det = det3(c, va, vb)
            assert tet_det > 0, f"Non-positive oriented tetrahedron on {name}: {tet_det}"
            vol_rat += tet_det / 6

    # Closed orientable 2-manifold check: every directed edge (u, v) appears ONCE and its reverse (v, u) ONCE
    for (u, v), cnt in directed_edges.items():
        assert cnt == 1, f"Duplicate directed edge on {name}"
        assert directed_edges[(v, u)] == 1, f"Unmatched edge on {name}"
    v_cnt, e_cnt, f_cnt = len(verts), len(undirected_edges), faces_used
    assert v_cnt - e_cnt + f_cnt == 2, f"Euler failed: {v_cnt}-{e_cnt}+{f_cnt} != 2"
    assert vol_rat == F(1, 8), f"Expected vol_rat = 1/8, got {vol_rat}"

    sq_hist = dict(sorted(Counter(sq_norms).items()))
    print(
        f"  Site {name:<3}: V={v_cnt}, E={e_cnt}, F={f_cnt} (V-E+F={v_cnt-e_cnt+f_cnt}), "
        f"sq_norms={sq_hist}, max|v|^2={max_sq}, 288*h^2={cutoff_n}<180, "
        f"vol_rat={vol_rat} => V_phys=sqrt(2)/4, V_tilde=216 -> PASS"
    )
    return {"name": name, "V": v_cnt, "E": e_cnt, "F": f_cnt, "max_sq": max_sq, "vol_rat": vol_rat, "faces": sorted(face_sizes)}


def verify_analytical_rod_c_proof() -> None:
    """Verify the analytical covering point p* = (u_C, 3c/16) and its 6 nearest equidistant sites in pure Q."""
    # u_C = (2/3)*a1 + (1/3)*a2 => (D1, D2) = (2, 1) in Q^3: X = (4-1)/6 = 1/2, Yt = 1/6; Zt = 3/16.
    p_star = (F(1, 2), F(1, 6), F(3, 16))
    min_d2 = None
    nearest = []
    for m1 in range(-2, 3):
        for m2 in range(-2, 3):
            for m3 in range(-2, 3):
                for name, o1, o2, o3, _ in OFFSETS:
                    s = d_to_q3(3 * m1 + o1, 3 * m2 + o2, 8 * m3 + o3)
                    d2 = dot_g(sub3(p_star, s), sub3(p_star, s))
                    if min_d2 is None or d2 < min_d2:
                        min_d2 = d2
                        nearest = [(name, (3 * m1 + o1, 3 * m2 + o2, 8 * m3 + o3))]
                    elif d2 == min_d2:
                        nearest.append((name, (3 * m1 + o1, 3 * m2 + o2, 8 * m3 + o3)))
    assert min_d2 == F(41, 96), f"p* min dist^2 = {min_d2} != 41/96"
    assert len(nearest) == 6, f"Expected 6 equidistant cage atoms around p*, got {len(nearest)}"
    print(f"Analytical cage center p*=(u_C, 3c/16): dist^2 = {min_d2} (41/96), equidistant sites = {len(nearest)} ({nearest}) -> PASS")


def verify_covolume_and_tail_arb() -> None:
    """Verify exact covolume scaling to 216 and Arb tail upper vs C2 lower vs direct sum up to N=200000."""
    # covol(Lambda) = det([[1, -1/2, 0], [0, sqrt(3)/2, 0], [0, 0, sqrt(8/3)]]) = sqrt(3)/2 * sqrt(8/3) = sqrt(2)
    # 4 sites per cell => V_phys = sqrt(2)/4; in x_tilde = sqrt(72)*x:
    # V_tilde^2 = 72^3 * (2 / 16) = 373248 / 8 = 46656 = 216^2!
    assert F(72**3 * 2, 16) == F(216**2)
    # h_tilde^2 = 72 * (41/96) = 123/4 => h_tilde = sqrt(123)/2
    assert F(72) * F(41, 96) == F(123, 4)
    print("Exact integer scaling identities: V_tilde^2 = 72^3*(2/16) = 46656 = 216^2, h_tilde^2 = 72*(41/96) = 123/4 -> PASS")

    # Direct shell enumeration up to N_big = 200,000
    n_big = 200000
    a = [0] * (n_big + 1)
    cnt = [0] * (n_big + 1)
    r1 = int(math.sqrt(n_big / 6.0) / 3.0) + 2
    r3 = int(math.sqrt(n_big / 3.0) / 8.0) + 2
    for m1 in range(-r1, r1 + 1):
        for m2 in range(-r1, r1 + 1):
            for m3 in range(-r3, r3 + 1):
                for _, o1, o2, o3, q in OFFSETS:
                    d1, d2, d3 = 3 * m1 + o1, 3 * m2 + o2, 8 * m3 + o3
                    n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3
                    if 0 < n <= n_big:
                        a[n] += q
                        cnt[n] += 1
    # Verify mod-8 species separation: zero intra-shell cancellation for ALL 1 <= n <= 200,000
    mismatches = sum(1 for n in range(1, n_big + 1) if abs(a[n]) != cnt[n])
    assert mismatches == 0, f"Found {mismatches} shells with Zn/S mixing!"
    print(f"Species separation |a(n)| == count(n) for all 1 <= n <= {n_big}: PASS (0 mixed shells)")

    # Check Arb tail bounds at N = 20000 and sigma in {2.15, 2.20}
    n_cut = 20000
    h_t = arb(123).sqrt() / 2
    r_cut = arb(n_cut).sqrt()
    rmh = r_cut - h_t
    u0 = arb(2 * n_cut).sqrt() + 2 * h_t
    for sig_s in ("2.15", "2.20"):
        sig = arb(sig_s)
        two_s = 2 * sig
        tu = ((r_cut / rmh) ** two_s) * 4 * arb.pi() * (rmh ** (3 - two_s)) / (arb(216) * (two_s - 3))
        s_2n = sum((arb(cnt[n]) * (arb(n) ** (-sig)) for n in range(n_cut + 1, 2 * n_cut + 1) if cnt[n] > 0), arb(0))
        beyond = (4 * arb.pi() / arb(216)) * (
            (u0 ** (3 - two_s)) / (two_s - 3)
            - 2 * h_t * (u0 ** (2 - two_s)) / (two_s - 2)
            + (h_t * h_t) * (u0 ** (1 - two_s)) / (two_s - 1)
        )
        c2_lo = s_2n + beyond
        direct = sum((arb(cnt[n]) * (arb(n) ** (-sig)) for n in range(n_cut + 1, n_big + 1) if cnt[n] > 0), arb(0))
        assert tu.lower() > c2_lo.upper() > direct.upper()
        print(
            f"  Arb tail N={n_cut} sig={sig_s}: direct(to 200k)={direct.str(8)} < "
            f"C2_lower={c2_lo.str(8)} < U_wurtz={tu.str(8)} -> PASS"
        )


def main() -> None:
    print(f"UTC_START={utc_now()}")
    prove_box_completeness()
    print("=== EXACT PURE-Q VORONOI POLYHEDRA FOR ALL 4 WYCKOFF SITES (ZERO FLOAT) ===")
    results = [verify_voronoi_site(idx) for idx in range(4)]
    # Check all 4 sites have identical face-multiplicity spectrum
    for r in results[1:]:
        assert r["faces"] == results[0]["faces"], f"Face spectrum mismatch: {r['name']}"
    print(f"All 4 Wyckoff sites share identical face spectrum (n_neighbor, face_gon): {results[0]['faces']} -> PASS")
    verify_analytical_rod_c_proof()
    verify_covolume_and_tail_arb()
    print(f"UTC_END={utc_now()}")


if __name__ == "__main__":
    main()
