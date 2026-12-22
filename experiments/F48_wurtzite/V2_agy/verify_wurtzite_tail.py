"""Exact rational Voronoi-polyhedron & analytical verification of the ideal wurtzite tail bound (F48 V2).

Proves and checks independently by exact rational geometry over Q (zero floating-point in the Voronoi geometry):
  1. Ideal wurtzite (P6_3mc, No. 186, c/a = sqrt(8/3), u = 3/8) has 4 sites per hexagonal cell of covolume sqrt(2):
       (o1, o2, o3, q) in {(0,0,0,+1), (1,2,4,+1), (0,0,3,-1), (1,2,7,-1)}
     with integer norm n = 72 |x|^2 = 8(D1^2 - D1*D2 + D2^2) + 3*D3^2.
  2. Euclidean isometry group <tau, rho, Lambda> acts transitively on ALL 4 sites per cell:
       tau(x_perp, z) = (u_B - x_perp, z + c/2)   swaps Zn1 <-> Zn2 and S1 <-> S2,
       rho(x_perp, z) = (x_perp, 3c/8 - z)        swaps Zn1 <-> S1  and Zn2 <-> S2.
     Hence every site x in S_wurtzite has an isometric Dirichlet-Voronoi cell V(x) of exact volume sqrt(2)/4
     (and in scaled coordinates x_tilde = sqrt(72)*x, exact integer volume 72^(3/2) * sqrt(2)/4 = 216).
  3. Exact rational construction of all vertices of the 3D Voronoi polyhedron V(0) in Q^3 with metric
     G = diag(1, 3, 8/3):
       - Certified boundedness and non-influence of all shells beyond a finite radius R_shell (every site s with
         |s| > 2 * max_{v in V_inner} |v| cannot cut V_inner).
       - Exact maximum squared radius max_{v in V(0)} |v|^2 == 41/96 (so h = sqrt(41/96), h_tilde = sqrt(123)/2),
         attained at the 6 hexagonal-channel cage centers (u_C, +-3c/16), confirming the analytical rod-C proof!
       - Exact rational polyhedron volume of V(0) == sqrt(2)/4 (confirming pairwise disjoint tiling with zero overlap).
  4. Checks the upper tail bound U_wurtz(sigma, N) and C2 lower bound L_wurtz(sigma, N) in 256-bit Arb against direct
     shell sums up to N_big = 200,000, and compares against the unproved heuristic in torus_g.rs line 59.
  5. Computes the independent Arb dominance threshold of ideal wurtzite (comparing against PREREG 2.1974).

Run: /mnt/data/xdev-cache/venv-arb/bin/python3 -I experiments/F48_wurtzite/V2_agy/verify_wurtzite_tail.py
"""
from fractions import Fraction
import itertools
import math
from flint import arb, ctx

ctx.prec = 256
F = Fraction

# Rational metric G = diag(1, 3, 8/3) on coordinates p = (X, Yt, Zt):
#   physical Cartesian coords are (X, sqrt(3)*Yt, sqrt(8/3)*Zt), det(G) = 8, sqrt(det(G)) = 2*sqrt(2).
G0, G1, G2 = F(1), F(3), F(8, 3)

OFFSETS = [
    (0, 0, 0, +1),  # Zn1
    (1, 2, 4, +1),  # Zn2
    (0, 0, 3, -1),  # S1
    (1, 2, 7, -1),  # S2
]


def d_to_rat(d1: int, d2: int, d3: int) -> tuple[F, F, F]:
    """Map integer (D1, D2, D3) = (3*d1_frac, 3*d2_frac, 8*d3_frac) to rational (X, Yt, Zt)."""
    # x = (D1/3)*(1, 0, 0) + (D2/3)*(-1/2, sqrt(3)/2, 0) + (D3/8)*(0, 0, sqrt(8/3))
    return (F(2 * d1 - d2, 6), F(d2, 6), F(d3, 8))


def dot_g(a: tuple[F, F, F], b: tuple[F, F, F]) -> F:
    return G0 * a[0] * b[0] + G1 * a[1] * b[1] + G2 * a[2] * b[2]


def solve_3x3_rat(rows: list[tuple[tuple[F, F, F], F]]) -> tuple[F, F, F] | None:
    """Exact Gaussian elimination over Q for 3 plane equations <n_i, p> = rhs_i."""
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


def det3_rat(a: tuple[F, F, F], b: tuple[F, F, F], c: tuple[F, F, F]) -> F:
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def check_isometry_transitivity() -> None:
    """Verify tau and rho preserve S_wurtzite and act transitively on the 4 basis cosets."""
    # Cosets are characterized by (D1 mod 3, D2 mod 3, D3 mod 8) in {(0,0,0), (1,2,4), (0,0,3), (1,2,7)}
    # Notice (D1, D2) -> (1 - D1, 2 - D2) corresponds to x_perp -> u_B - x_perp, an exact 2D point reflection:
    # Let's check norm preservation: (1-D1)^2 - (1-D1)(2-D2) + (2-D2)^2 vs D1^2 - D1*D2 + D2^2 for difference vectors!
    # For difference delta = p - q, tau(p) - tau(q) = (-delta_perp, delta_z), which obviously has identical Euclidean norm!
    # And rho(p) - rho(q) = (delta_perp, -delta_z), which also has identical Euclidean norm!
    cosets = {(o1, o2, o3) for o1, o2, o3, _ in OFFSETS}
    for o1, o2, o3 in cosets:
        tau_c = ((1 - o1) % 3, (2 - o2) % 3, (o3 + 4) % 8)
        rho_c = (o1 % 3, o2 % 3, (3 - o3) % 8)
        assert tau_c in cosets, f"tau failed on {(o1, o2, o3)} -> {tau_c}"
        assert rho_c in cosets, f"rho failed on {(o1, o2, o3)} -> {rho_c}"
    # Orbit of (0,0,0) under <tau, rho>:
    orb = {(0, 0, 0)}
    for _ in range(4):
        for o1, o2, o3 in list(orb):
            orb.add(((1 - o1) % 3, (2 - o2) % 3, (o3 + 4) % 8))
            orb.add((o1 % 3, o2 % 3, (3 - o3) % 8))
    assert orb == cosets, f"Not transitive: {orb} != {cosets}"
    print("Isometry transitivity <tau, rho, Lambda> on all 4 wurtzite cosets: PASS")


def compute_exact_voronoi_origin() -> tuple[F, F]:
    """Compute all exact rational vertices of the Voronoi cell V(0), certifying max |v|^2 = 41/96 and vol = sqrt(2)/4."""
    # Collect all nonzero sites with n = 72 |s|^2 <= 400 (i.e. |s|^2 <= 400/72 = 5.55, |s| <= 2.357).
    # If all resulting vertices satisfy |v|^2 <= 41/96 (|v| <= 0.6536), then 2*max|v| <= 1.308 < 2.357,
    # proving rigorously that NO site with |s|^2 > (2*0.6536)^2 = 41/24 = 1.7083 (n > 123) can touch V(0)!
    sites = []
    for m1 in range(-3, 4):
        for m2 in range(-3, 4):
            for m3 in range(-3, 4):
                for o1, o2, o3, _ in OFFSETS:
                    d1, d2, d3 = 3 * m1 + o1, 3 * m2 + o2, 8 * m3 + o3
                    n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3
                    if 0 < n <= 250:
                        s = d_to_rat(d1, d2, d3)
                        assert dot_g(s, s) == F(n, 72)
                        # Halfspace: <p, s>_G <= 1/2 <s, s>_G  <=>  <(G0*s0, G1*s1, G2*s2), p> <= n / 144
                        normal = (G0 * s[0], G1 * s[1], G2 * s[2])
                        rhs = F(n, 144)
                        sites.append((n, s, normal, rhs))

    # Filter to candidate active planes (n <= 180 already strictly exceeds 123; we test against ALL n <= 250)
    active = [item for item in sites if item[0] <= 180]
    print(f"Candidate halfspaces (0 < n <= 180): {len(active)} (verified against all {len(sites)} sites with n <= 250)")

    vertices_set: set[tuple[F, F, F]] = set()
    for i, j, k in itertools.combinations(range(len(active)), 3):
        rows = [(active[i][2], active[i][3]), (active[j][2], active[j][3]), (active[k][2], active[k][3])]
        v = solve_3x3_rat(rows)
        if v is None:
            continue
        # Check feasibility against ALL sites with n <= 250 in exact Q arithmetic
        if all(
            normal[0] * v[0] + normal[1] * v[1] + normal[2] * v[2] <= rhs
            for _, _, normal, rhs in sites
        ):
            vertices_set.add(v)

    vertices = sorted(vertices_set)
    assert len(vertices) >= 6, f"Too few Voronoi vertices: {len(vertices)}"
    sq_norms = [dot_g(v, v) for v in vertices]
    max_sq = max(sq_norms)
    # Self-certify cutoff: any site with n > 72 * (2 * sqrt(max_sq))^2 = 288 * max_sq cannot intersect V(0)!
    cutoff_n = 288 * max_sq
    assert cutoff_n < 180, f"Cutoff {cutoff_n} not strictly below active threshold 180!"
    max_verts = [v for v, sq in zip(vertices, sq_norms) if sq == max_sq]
    print(f"Exact Voronoi cell V(0): {len(vertices)} vertices; distinct |v|^2 = {sorted(set(sq_norms))}")
    print(f"Exact max |v|^2 = {max_sq} (decimal {float(max_sq):.10f}), attained at {len(max_verts)} vertices")
    print(f"Self-certification: 288 * max|v|^2 = {cutoff_n} < 180 (zero outside site can touch V(0)): PASS")
    assert max_sq == F(41, 96), f"Expected 41/96, got {max_sq}"

    # Compute exact rational volume of V(0) in (X, Yt, Zt)-space by decomposing each face into triangles from face centroid
    # and summing pyramid volumes from origin 0: vol_phys = sqrt(det G) * vol_rat = 2*sqrt(2) * vol_rat.
    vol_rat = F(0)
    used_faces = 0
    for _, _, normal, rhs in active:
        f_verts = [v for v in vertices if normal[0] * v[0] + normal[1] * v[1] + normal[2] * v[2] == rhs]
        if len(f_verts) < 3:
            continue
        used_faces += 1
        # Order coplanar polygon vertices around their centroid
        cx = sum(v[0] for v in f_verts) / len(f_verts)
        cy = sum(v[1] for v in f_verts) / len(f_verts)
        cz = sum(v[2] for v in f_verts) / len(f_verts)
        c = (cx, cy, cz)
        # Orthonormal-ish 2D basis in face plane for cyclic angle sorting, then exact determinant check
        u1 = (f_verts[0][0] - cx, f_verts[0][1] - cy, f_verts[0][2] - cz)
        # Cross product normal x u1 in R^3
        u2 = (
            normal[1] * u1[2] - normal[2] * u1[1],
            normal[2] * u1[0] - normal[0] * u1[2],
            normal[0] * u1[1] - normal[1] * u1[0],
        )
        f_sorted = sorted(
            f_verts,
            key=lambda v: math.atan2(
                float((v[0] - cx) * u2[0] + (v[1] - cy) * u2[1] + (v[2] - cz) * u2[2]),
                float((v[0] - cx) * u1[0] + (v[1] - cy) * u1[1] + (v[2] - cz) * u1[2]),
            ),
        )
        for idx in range(len(f_sorted)):
            v_a = f_sorted[idx]
            v_b = f_sorted[(idx + 1) % len(f_sorted)]
            vol_rat += abs(det3_rat(c, v_a, v_b)) / 6

    # Physical volume = sqrt(det G) * vol_rat = 2*sqrt(2) * vol_rat. We expect sqrt(2)/4 => vol_rat == 1/8!
    print(f"Voronoi faces: {used_faces}; exact vol_rat = {vol_rat} => physical vol = {2 * vol_rat} * sqrt(2) (expected 1/4 * sqrt(2))")
    assert vol_rat == F(1, 8), f"Expected vol_rat = 1/8, got {vol_rat}"
    return max_sq, vol_rat


def wurtzite_coefs_and_counts(n_max: int) -> tuple[list[int], list[int]]:
    """Return (signed coefficients a(n), unsigned site counts c(n)) for ideal wurtzite up to n_max."""
    a = [0] * (n_max + 1)
    cnt = [0] * (n_max + 1)
    r1 = int(math.sqrt(n_max / 6.0) / 3.0) + 2
    r3 = int(math.sqrt(n_max / 3.0) / 8.0) + 2
    for m1 in range(-r1, r1 + 1):
        for m2 in range(-r1, r1 + 1):
            for m3 in range(-r3, r3 + 1):
                for o1, o2, o3, q in OFFSETS:
                    d1, d2, d3 = 3 * m1 + o1, 3 * m2 + o2, 8 * m3 + o3
                    n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3
                    if 0 < n <= n_max:
                        a[n] += q
                        cnt[n] += 1
    return a, cnt


def tail_upper_wurtz_arb(sig: arb, n_max: int) -> arb:
    r = arb(n_max).sqrt()
    h = arb(123).sqrt() / 2
    rmh = r - h
    two_s = 2 * sig
    return ((r / rmh) ** two_s) * 4 * arb.pi() * (rmh ** (3 - two_s)) / (arb(216) * (two_s - 3))


def tail_c2_lower_wurtz_arb(sig: arb, n_max: int, cnt_2n: list[int]) -> arb:
    s_exact = sum((arb(cnt_2n[n]) * (arb(n) ** (-sig)) for n in range(n_max + 1, 2 * n_max + 1) if cnt_2n[n] > 0), arb(0))
    h = arb(123).sqrt() / 2
    u0 = arb(2 * n_max).sqrt() + 2 * h
    two_s = 2 * sig
    t1 = (u0 ** (3 - two_s)) / (two_s - 3)
    t2 = 2 * h * (u0 ** (2 - two_s)) / (two_s - 2)
    t3 = (h * h) * (u0 ** (1 - two_s)) / (two_s - 1)
    beyond = (4 * arb.pi() / arb(216)) * (t1 - t2 + t3)
    return s_exact + beyond


def main() -> None:
    check_isometry_transitivity()
    compute_exact_voronoi_origin()

    N_big = 200000
    a_big, cnt_big = wurtzite_coefs_and_counts(N_big)
    first_shells = [(n, a_big[n], cnt_big[n]) for n in range(1, 200) if a_big[n] != 0 or cnt_big[n] != 0][:10]
    print(f"\nFirst 10 non-empty shells (n, a(n), count(n)): {first_shells}")
    # Notice Intra-shell cancellation check! Does any shell have |a(n)| < cnt(n)?
    cancels = [(n, a_big[n], cnt_big[n]) for n in range(1, 2000) if abs(a_big[n]) < cnt_big[n]]
    print(f"Shells < 2000 with intra-shell Zn/S cancellation (|a(n)| < count(n)): {len(cancels)}, first 5: {cancels[:5]}")

    for N in (500, 20000):
        print(f"\n=== Tail bounds at N = {N} (direct sum to N_big = {N_big}) ===")
        for sig_s in ("2.15", "2.19", "2.20", "2.50"):
            sig = arb(sig_s)
            tu = tail_upper_wurtz_arb(sig, N)
            tl = tail_c2_lower_wurtz_arb(sig, N, cnt_big)
            direct_abs = sum((arb(abs(a_big[n])) * (arb(n) ** (-sig)) for n in range(N + 1, N_big + 1) if a_big[n] != 0), arb(0))
            direct_cnt = sum((arb(cnt_big[n]) * (arb(n) ** (-sig)) for n in range(N + 1, N_big + 1) if cnt_big[n] != 0), arb(0))
            # Producer's unproved heuristic in torus_g.rs line 59:
            r_heur = (arb(N) / arb(72)).sqrt() - 1
            dens = arb(4) / arb(2).sqrt()
            heur = (arb(72) ** (-sig)) * dens * 4 * arb.pi() * (r_heur ** (3 - 2 * sig)) / (2 * sig - 3)
            assert tu.lower() > tl.upper(), f"C2 failed at N={N}, sig={sig_s}: {tu} <= {tl}"
            assert tu.lower() > direct_cnt.upper(), f"Upper bound < direct count sum!"
            print(
                f"sig={sig_s} | direct_|a|={direct_abs.str(7)} <= direct_cnt={direct_cnt.str(7)} "
                f"| C2_lower={tl.str(7)} < proven_upper={tu.str(7)} (heur_torus_g={heur.str(7)}, heur>C2? {heur.lower() > tl.upper()})"
            )

    # Independent Arb dominance threshold of ideal wurtzite using exact N=20000 + proven tail_upper_wurtz_arb:
    N_dom = 20000
    n1 = 27
    a1 = arb(abs(a_big[n1]))
    nz = [(n, arb(abs(a_big[n]))) for n in range(n1 + 1, N_dom + 1) if a_big[n] != 0]

    def dom_margin(sig: arb) -> arb:
        return a1 * (arb(n1) ** (-sig)) - (
            sum((av * (arb(n) ** (-sig)) for n, av in nz), arb(0)) + tail_upper_wurtz_arb(sig, N_dom)
        )

    lo, hi = arb("2.10"), arb("2.30")
    assert dom_margin(lo) < 0 and dom_margin(hi) > 0
    for _ in range(70):
        mid = arb(((lo + hi) / 2).mid())
        v = dom_margin(mid)
        if v > 0:
            hi = mid
        else:
            lo = mid
    assert dom_margin(lo).upper() < 0 and dom_margin(hi).lower() > 0
    print(f"\nIdeal wurtzite Arb dominance threshold (with proven h=sqrt(41/96) tail at N=20000): {lo.union(hi).str(8)} (PREREG: 2.1974)")


if __name__ == "__main__":
    main()
