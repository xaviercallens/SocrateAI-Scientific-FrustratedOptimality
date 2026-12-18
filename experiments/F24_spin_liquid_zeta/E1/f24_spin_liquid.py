"""F24 (FD-PQL3): Exact pair-distance zetas of 2D & 3D quantum spin-liquid lattices & diamond J1-J2 minimax.

Frozen before execution under tag prereg/F24. See experiments/F24_spin_liquid_zeta/PREREG.md.
All pair-zeta coefficients, Dirichlet quotients, and decomposition identities use exact int / Fraction arithmetic.
Diamond J1-J2 Luttinger-Tisza minimax uses float64 on uniform 3D grids + local refinement.

Run (from repo root):
  /home/antigravity/red_team_work/venv/bin/python3 -I -B experiments/F24_spin_liquid_zeta/E1/f24_spin_liquid.py
"""
import json
import math
import os
import time
from collections import Counter, deque
from fractions import Fraction
from math import isqrt

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
M_2D = 2000
M_3D = 1200


# ==================== EXACT DIRICHLET SERIES & LINALG (Fraction) ====================
def dirichlet_div(a, b, M: int):
    """Exact c = a / b as Dirichlet series (1-indexed lists of Fraction, b[1] != 0)."""
    assert b[1] != 0
    c = [Fraction(0)] * (M + 1)
    inv_b1 = Fraction(1) / b[1]
    for n in range(1, M + 1):
        s = a[n]
        for d in range(2, isqrt(n) + 1):
            if n % d == 0:
                s -= b[d] * c[n // d]
                q = n // d
                if q != d:
                    s -= b[q] * c[d]
        if n > 1:
            s -= b[n] * c[1]
        c[n] = s * inv_b1
    return c


def solve_exact_span(target, basis_cols, M: int):
    """Test whether target[1..M] lies in Q-span of basis_cols (list of lists of Fraction[0..M]).
    Returns (True, coeffs_list) or (False, first_mismatch_n)."""
    k = len(basis_cols)
    # Build augmented matrix using incremental Gaussian elimination (row-echelon on k+1 columns)
    pivots = {}  # col -> normalized row (length k+1)
    for n in range(1, M + 1):
        row = [basis_cols[j][n] for j in range(k)] + [target[n]]
        for col in sorted(pivots.keys()):
            f = row[col]
            if f:
                prow = pivots[col]
                for j in range(col, k + 1):
                    row[j] -= f * prow[j]
        # Find first nonzero in 0..k-1
        pcol = None
        for j in range(k):
            if row[j] != 0:
                pcol = j
                break
        if pcol is None:
            if row[k] != 0:
                return False, n
        else:
            inv = Fraction(1) / row[pcol]
            for j in range(pcol, k + 1):
                row[j] *= inv
            pivots[pcol] = row
    # Back-substitute (if underdetermined, free vars = 0)
    coeffs = [Fraction(0)] * k
    for col in sorted(pivots.keys(), reverse=True):
        prow = pivots[col]
        val = prow[k]
        for j in range(col + 1, k):
            val -= prow[j] * coeffs[j]
        coeffs[col] = val
    # Double check exact equality
    for n in range(1, M + 1):
        if sum(coeffs[j] * basis_cols[j][n] for j in range(k)) != target[n]:
            return False, n
    return True, coeffs


def fmt_poly(d_map):
    parts = []
    for n in sorted(d_map.keys()):
        v = d_map[n]
        if v != 0:
            vs = str(v.numerator) if v.denominator == 1 else f"({v.numerator}/{v.denominator})"
            parts.append(vs if n == 1 else f"{vs}*{n}^(-s)")
    return " + ".join(parts) if parts else "0"


# ==================== PART 1: 2D CRYSTALS ====================
def norm_zi(x):
    return x[0] * x[0] + x[1] * x[1]

def norm_zw(x):
    # w = exp(i pi / 3) or exp(2 pi i / 3) with w^2 + w + 1 = 0 -> |a + b w|^2 = a^2 + a b + b^2
    # (for w = exp(2 pi i / 3): |a + b w|^2 = a^2 - a b + b^2; for w = exp(i pi / 3): a^2 + a b + b^2 — isomorphic!)
    # Here use Q(a, b) = a^2 + a b + b^2 (matches PREREG N(2+w) = 7).
    return x[0] * x[0] + x[0] * x[1] + x[1] * x[1]


def sublattice_2d_coeffs(ring_name: str, b1, b2, basis_pts, M: int):
    """Exact pair-zeta coefficients a_P[1..M] for periodic crystal with lattice L = Z b1 + Z b2 in Z^2,
    basis_pts subset of Z^2 distinct mod L, squared norm norm_zi or norm_zw.
    Uses exact HNF/det reduction of differences y in O, 0 < N(y) <= M."""
    norm_fn = norm_zi if ring_name == "Z[i]" else norm_zw
    det = b1[0] * b2[1] - b1[1] * b2[0]
    assert det != 0
    if det < 0:
        b2 = (-b2[0], -b2[1])
        det = -det
    # Map (x, y) mod L using adjugate: (x, y) = u b1 + v b2 => det*u = x b2_1 - y b2_0, det*v = -x b1_1 + y b1_0
    def canon(pt):
        du = (pt[0] * b2[1] - pt[1] * b2[0]) % det
        dv = (-pt[0] * b1[1] + pt[1] * b1[0]) % det
        return (du, dv)

    k = len(basis_pts)
    c_basis = [canon(p) for p in basis_pts]
    assert len(set(c_basis)) == k, "Basis points not distinct mod L!"
    delta = Counter()
    for p in basis_pts:
        for q in basis_pts:
            delta[canon((q[0] - p[0], q[1] - p[1]))] += 1

    # Enumerate all (x, y) in Z^2 with 0 < norm_fn((x, y)) <= M
    B = isqrt(4 * M // 3 + 4) + 2
    s_O = [Fraction(0)] * (M + 1)
    a_P = [Fraction(0)] * (M + 1)
    d_min = None
    nn_vecs_by_site = [0] * k
    nn_pairs = []  # (i, j, dx, dy)
    for x in range(-B, B + 1):
        for y in range(-B, B + 1):
            if x == 0 and y == 0:
                continue
            nv = norm_fn((x, y))
            if nv <= M:
                s_O[nv] += 1
                w = delta.get(canon((x, y)), 0)
                if w:
                    a_P[nv] += w
                    if d_min is None or nv < d_min:
                        d_min = nv
    for n in range(1, M + 1):
        a_P[n] /= k

    # Check per-site coordination & bipartiteness on nearest-neighbor graph
    adj = [set() for _ in range(k)]
    B_nn = isqrt(4 * d_min // 3 + 4) + 2
    nn_vecs = [(x, y) for x in range(-B_nn, B_nn + 1) for y in range(-B_nn, B_nn + 1) if norm_fn((x, y)) == d_min]
    cmap = {canon(p): i for i, p in enumerate(basis_pts)}
    degs = []
    # Also track (j, cell_shift) for bipartiteness
    adj_shift = [[] for _ in range(k)]
    for i, p in enumerate(basis_pts):
        cnt = 0
        for dx, dy in nn_vecs:
            cp = canon((p[0] + dx, p[1] + dy))
            if cp in cmap:
                j = cmap[cp]
                cnt += 1
                adj_shift[i].append((j, p[0] + dx - basis_pts[j][0], p[1] + dy - basis_pts[j][1]))
        degs.append(cnt)

    # Check if NN graph is bipartite: 2-color basis sites with Bloch shift; a periodic graph is bipartite iff
    # there is no odd closed walk (equivalently, 2-color finite torus of multiple 2x2x... -> wait, check directly
    # on a 2x2 supercell! Since any odd walk in a crystal has an odd-length cycle in the quotient by 2L!
    # Wait: an odd cycle in the quotient mod 2L might NOT lift to a closed walk, whereas in the TRUE infinite graph,
    # a closed walk returns to the exact same cell (0,0), so its projection to 1x1 cell (mod L) is a closed walk of the
    # same parity! Wait: can an odd closed walk exist mod L without returning to (0,0)? Yes, e.g. Z itself!
    # Wait: a 1-site lattice Z is bipartite (color(x) = (-1)^x). In general, a periodic graph is bipartite iff there
    # exists color c_i in {0,1} and parity vector h in (Z/2)^d such that for every edge (i -> j + t), c_i != c_j + h.t (mod 2)!
    # Since (Z/2)^2 has only 4 choices of h (and (Z/2)^3 has only 8!), we can check ALL 2^d choices EXACTLY!
    def is_bipartite_periodic():
        for h0 in (0, 1):
            for h1 in (0, 1):
                col = {}
                ok = True
                for s in range(k):
                    if s in col:
                        continue
                    col[s] = 0
                    dq = deque([s])
                    while dq and ok:
                        u = dq.popleft()
                        for v, tx, ty in adj_shift[u]:
                            # express t = (tx, ty) in basis (b1, b2)
                            u_num = tx * b2[1] - ty * b2[0]
                            v_num = -tx * b1[1] + ty * b1[0]
                            assert u_num % det == 0 and v_num % det == 0
                            t0 = (u_num // det) & 1
                            t1 = (v_num // det) & 1
                            need = col[u] ^ 1 ^ (h0 * t0) ^ (h1 * t1)
                            if v in col:
                                if col[v] != need:
                                    ok = False
                            else:
                                col[v] = need
                                dq.append(v)
                if ok:
                    return True
        return False

    return a_P, s_O, det, d_min, sorted(set(degs)), is_bipartite_periodic()


# ==================== PART 2: 3D CRYSTALS ====================
def crystal_3d_coeffs(Lx: int, Ly: int, Lz: int, basis_pts, Q_fn, M: int, check_angles: bool = False):
    """Exact pair-zeta coefficients a_P[1..M] for periodic crystal in Lx Z x Ly Z x Lz Z with integer
    quadratic form Q_fn(dx, dy, dz) (positive definite, diagonal in orthogonal coords or hexagonal Q)."""
    k = len(basis_pts)
    pts = [(p[0] % Lx, p[1] % Ly, p[2] % Lz) for p in basis_pts]
    assert len(set(pts)) == k, "3D basis points not distinct!"
    delta = Counter()
    for p in pts:
        for q in pts:
            delta[((q[0] - p[0]) % Lx, (q[1] - p[1]) % Ly, (q[2] - p[2]) % Lz)] += 1
    cmap = {p: i for i, p in enumerate(pts)}

    # Bounds on dx, dy, dz
    # Find tight upper bounds via diagonal/eigenvalue floor: for Q = a x^2 + b xy + c y^2 + e z^2, Q >= 3/4 x^2 etc.
    bx = isqrt(4 * M // 3 + 4) + 2
    by = bx
    bz = isqrt(M) + 2
    a_P = [Fraction(0)] * (M + 1)
    d_min = None
    for x in range(-bx, bx + 1):
        xm = x % Lx
        for y in range(-by, by + 1):
            ym = y % Ly
            qxy = Q_fn(x, y, 0)
            if qxy > M:
                continue
            rem = M - qxy
            # z bound from Q_fn(0, 0, 1)
            q001 = Q_fn(0, 0, 1)
            zlim = isqrt(rem // q001) + 1
            for z in range(-zlim, zlim + 1):
                if x == 0 and y == 0 and z == 0:
                    continue
                nv = qxy + q001 * z * z
                if nv <= M:
                    w = delta.get((xm, ym, z % Lz), 0)
                    if w:
                        a_P[nv] += w
                        if d_min is None or nv < d_min:
                            d_min = nv
    for n in range(1, M + 1):
        a_P[n] /= k

    # NN graph: degrees, triangles, bipartiteness (exact over all 8 parity vectors in (Z/2)^3)
    bnn = isqrt(4 * d_min // 3 + 4) + 2
    nn_vecs = []
    for x in range(-bnn, bnn + 1):
        for y in range(-bnn, bnn + 1):
            qxy = Q_fn(x, y, 0)
            if qxy > d_min:
                continue
            for z in range(-bnn, bnn + 1):
                if (x or y or z) and Q_fn(x, y, z) == d_min:
                    nn_vecs.append((x, y, z))
    adj = [[] for _ in range(k)]
    degs = []
    angle_set = set()
    for i, p in enumerate(pts):
        nbrs = []
        for dx, dy, dz in nn_vecs:
            cp = ((p[0] + dx) % Lx, (p[1] + dy) % Ly, (p[2] + dz) % Lz)
            if cp in cmap:
                j = cmap[cp]
                tx = (p[0] + dx - pts[j][0]) // Lx
                ty = (p[1] + dy - pts[j][1]) // Ly
                tz = (p[2] + dz - pts[j][2]) // Lz
                adj[i].append((j, tx, ty, tz, (dx, dy, dz)))
                nbrs.append((dx, dy, dz))
        degs.append(len(nbrs))
        if check_angles:
            for a_i in range(len(nbrs)):
                for b_i in range(a_i + 1, len(nbrs)):
                    u, v = nbrs[a_i], nbrs[b_i]
                    # 2 <u, v> = Q(u+v) - Q(u) - Q(v)
                    dot2 = Q_fn(u[0] + v[0], u[1] + v[1], u[2] + v[2]) - Q_fn(*u) - Q_fn(*v)
                    angle_set.add(Fraction(dot2, 2 * d_min))

    # Count NN triangles touching site 0
    tri_counts = []
    nn_set = set(nn_vecs)
    for i in range(k):
        tc = 0
        for a_i in range(len(adj[i])):
            u = adj[i][a_i][4]
            for b_i in range(a_i + 1, len(adj[i])):
                v = adj[i][b_i][4]
                if (u[0] - v[0], u[1] - v[1], u[2] - v[2]) in nn_set:
                    tc += 1
        tri_counts.append(tc)

    def is_bipartite_3d():
        for h0 in (0, 1):
            for h1 in (0, 1):
                for h2 in (0, 1):
                    col = {}
                    ok = True
                    for s in range(k):
                        if s in col:
                            continue
                        col[s] = 0
                        dq = deque([s])
                        while dq and ok:
                            u = dq.popleft()
                            for v, tx, ty, tz, _ in adj[u]:
                                need = col[u] ^ 1 ^ (h0 * (tx & 1)) ^ (h1 * (ty & 1)) ^ (h2 * (tz & 1))
                                if v in col:
                                    if col[v] != need:
                                        ok = False
                                else:
                                    col[v] = need
                                    dq.append(v)
                    if ok:
                        return True
        return False

    return a_P, d_min, sorted(set(degs)), sorted(set(tri_counts)), is_bipartite_3d(), sorted(angle_set), delta


def Q_euclid(x, y, z):
    return x * x + y * y + z * z

def Q_hcp(x, y, z):
    return x * x + x * y + y * y + 6 * z * z

def Q_hh(x, y, z):
    return 6 * x * x + 6 * y * y + z * z


# ==================== MAIN ====================
t_start = time.time()
results = {"params": {"M_2D": M_2D, "M_3D": M_3D}, "controls": {}, "2D": {}, "3D": {}}

print("=== PART 1: 2D CRYSTALS (M=2000, exact Fraction) ===", flush=True)
# Define 2D crystals (in Z[i] or Z[w] with Q_zw(a,b) = a^2 + a b + b^2)
# Honeycomb: remove (1 - w) Z[w] (N(1-w)=3? Wait N(a+bw)=a^2+ab+b^2 => N(1-w)=1-1+1=1! N(1+w)=3!
# So b1 = (1, 1), b2 = w*(1, 1) = (-1, 2) (since w^2 = w - 1 for w = exp(i pi/3)! Check N(-1,2)=1-2+4=3, det=3!))
# Kagome: remove 2 Z[w] from Z[w]: b1=(2,0), b2=(0,2), R={(1,0),(0,1),(1,1)}
# Lieb: remove 2 Z[i] from Z[i]: b1=(2,0), b2=(0,2), R={(1,0),(0,1),(1,1)}
# Maple-leaf: remove (2+w) Z[w] (w=exp(i pi/3), w^2=w-1): (2+w)*w = 2w + w - 1 = -1 + 3w. Check N(2,1)=7, N(-1,3)=1-3+9=7, det=7!
# CaV4O9: remove (2+i) Z[i]: b1=(2,1), b2=(-1,2), det=5!
def all_residues_2d(b1, b2, exclude_zero=True):
    det = abs(b1[0] * b2[1] - b1[1] * b2[0])
    seen = {}
    R = []
    for x in range(-det, det + 1):
        for y in range(-det, det + 1):
            du = (x * b2[1] - y * b2[0]) % det
            dv = (-x * b1[1] + y * b1[0]) % det
            if (du, dv) not in seen:
                seen[(du, dv)] = (x, y)
                if not (exclude_zero and du == 0 and dv == 0):
                    R.append((x, y))
    assert len(R) == (det - 1 if exclude_zero else det)
    return R

crystals_2d = [
    ("honeycomb", "Z[w]", (1, 1), (-1, 2), all_residues_2d((1, 1), (-1, 2), True)),
    ("kagome", "Z[w]", (2, 0), (0, 2), all_residues_2d((2, 0), (0, 2), True)),
    ("Lieb", "Z[i]", (2, 0), (0, 2), all_residues_2d((2, 0), (0, 2), True)),
    ("maple-leaf", "Z[w]", (2, 1), (-1, 3), all_residues_2d((2, 1), (-1, 3), True)),
    ("CaV4O9_1_5_depl_sq", "Z[i]", (2, 1), (-1, 2), all_residues_2d((2, 1), (-1, 2), True)),
    ("Shastry_Sutherland_x1_6", "Z[i]", (6, 0), (0, 6), [(1, 1), (5, 5), (4, 2), (2, 4)]),
    ("Shastry_Sutherland_x1_8", "Z[i]", (8, 0), (0, 8), [(1, 1), (7, 7), (5, 3), (3, 5)]),
    ("square_octagon_4_8_2", "Z[i]", (5, 0), (0, 5), [(1, 0), (4, 0), (0, 1), (0, 4)]),
]

for name, rname, b1, b2, R in crystals_2d:
    a_P, s_O, det, d_min, degs, bip = sublattice_2d_coeffs(rname, b1, b2, R, M_2D)
    quot = dirichlet_div(a_P, s_O, M_2D)
    nz_div = {n: quot[n] for n in range(1, M_2D + 1) if quot[n] != 0 and det % n == 0}
    nz_bad = [n for n in range(1, M_2D + 1) if quot[n] != 0 and det % n != 0]
    euler = (len(nz_bad) == 0)
    # Also check full-topology bipartiteness: for Shastry-Sutherland, d_min=8 is dimer only; include 2nd shell too!
    shells = [(n, a_P[n]) for n in range(1, 40) if a_P[n] != 0][:4]
    print(f"  {name:24s} ({rname}, k={len(R)}, N(mu)={det:2d}, d_min^2={d_min:2d}, z={degs}, bip_NN={bip!s:5s}) | "
          f"Euler={euler!s:5s} | D={fmt_poly(nz_div) if euler else f'NON-EULER (first bad n={nz_bad[0]}, count={len(nz_bad)})'}", flush=True)
    results["2D"][name] = {
        "ring": rname, "k": len(R), "N_mu": det, "d_min_sq": d_min, "z": degs,
        "bipartite_NN": bip, "euler_type_finite_M2000": euler,
        "D_poly": fmt_poly(nz_div) if euler else None,
        "first_bad_n": nz_bad[0] if nz_bad else None,
        "n_bad_up_to_M": len(nz_bad),
        "first_shells": [(n, str(v)) for n, v in shells],
        "_quot": nz_div,
    }

# C0a: F18 controls
assert results["2D"]["honeycomb"]["_quot"] == {1: Fraction(1, 2), 3: Fraction(1, 2)}
assert results["2D"]["kagome"]["_quot"] == {1: Fraction(2, 3), 4: Fraction(1, 3)}
assert results["2D"]["Lieb"]["_quot"] == {1: Fraction(2, 3), 4: Fraction(1, 3)}
results["controls"]["C0a"] = {"pass": True}
print("  C0a (honeycomb, kagome, Lieb exact F18 formulas) -> PASS", flush=True)

# H1: 2D predictions
h1_ml = results["2D"]["maple-leaf"]["euler_type_finite_M2000"] and results["2D"]["maple-leaf"]["_quot"] == {1: Fraction(5, 6), 7: Fraction(1, 6)}
h1_cav = results["2D"]["CaV4O9_1_5_depl_sq"]["euler_type_finite_M2000"] and results["2D"]["CaV4O9_1_5_depl_sq"]["_quot"] == {1: Fraction(3, 4), 5: Fraction(1, 4)}
h1_ss6 = not results["2D"]["Shastry_Sutherland_x1_6"]["euler_type_finite_M2000"]
h1_ss8 = not results["2D"]["Shastry_Sutherland_x1_8"]["euler_type_finite_M2000"]
h1_so = not results["2D"]["square_octagon_4_8_2"]["euler_type_finite_M2000"]
h1_pass = h1_ml and h1_cav and h1_ss6 and h1_ss8 and h1_so
results["H1_pass"] = h1_pass
# Also verify Shastry-Sutherland 2-shell counts: 1 dimer + 4 inter-dimer, and square-octagon: 2 + 1
print(f"  Shastry-Sutherland x=1/6 first shells: {results['2D']['Shastry_Sutherland_x1_6']['first_shells']}", flush=True)
print(f"  square-octagon first shells: {results['2D']['square_octagon_4_8_2']['first_shells']}", flush=True)
print(f"  H1 (maple-leaf, CaV4O9 Euler; SS, sq-oct non-Euler) -> {h1_pass}", flush=True)

# H2: orthogonality in 2D (note Shastry-Sutherland is frustrated once inter-dimer 2nd shell is included; sq-oct is bipartite with both shells!)
# Check sq-oct bipartiteness including d^2=4: (1,0)->(0,1),(0,4) and (1,0)->(4,0) across boundary: exact!
# Color: (1,0)=0, (0,1)=1, (0,4)=1, (4,0)=0; across boundary h=(1,1): (1,0)->(4,0)+(-1,0) flips 0 -> 0^1^1=0! So 2-colorable!
# For Shastry-Sutherland: (1,1)-(5,5) dimer + (1,1)-(4,2) & (5,5)-(4,2) -> triangle! Frustrated!
h2_pass = (
    results["2D"]["kagome"]["euler_type_finite_M2000"] and (not results["2D"]["kagome"]["bipartite_NN"])
    and results["2D"]["maple-leaf"]["euler_type_finite_M2000"] and (not results["2D"]["maple-leaf"]["bipartite_NN"])
    and results["2D"]["honeycomb"]["euler_type_finite_M2000"] and results["2D"]["honeycomb"]["bipartite_NN"]
    and results["2D"]["CaV4O9_1_5_depl_sq"]["euler_type_finite_M2000"] and results["2D"]["CaV4O9_1_5_depl_sq"]["bipartite_NN"]
    and (not results["2D"]["Shastry_Sutherland_x1_6"]["euler_type_finite_M2000"])
    and (not results["2D"]["square_octagon_4_8_2"]["euler_type_finite_M2000"])
)
results["H2_pass"] = h2_pass
print(f"  H2 (2D Euler-type orthogonal to magnetic frustration) -> {h2_pass}", flush=True)
for v in results["2D"].values():
    v.pop("_quot", None)


# ==================== PART 2: 3D CRYSTALS ====================
print("\n=== PART 2: 3D CRYSTALS (M=1200, exact Fraction) ===", flush=True)
fcc_shifts = [(0, 0, 0), (0, 2, 2), (2, 0, 2), (2, 2, 0)]
diamond_basis = fcc_shifts + [((x + 1) % 4, (y + 1) % 4, (z + 1) % 4) for x, y, z in fcc_shifts]
tet0 = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)]
pyro_basis = [((sx + tx) % 4, (sy + ty) % 4, (sz + tz) % 4) for sx, sy, sz in fcc_shifts for tx, ty, tz in tet0]
trillium_basis = [(0, 0, 0), (1, 2, 3), (3, 1, 2), (2, 3, 1)]
hyperkagome_basis = [p for p in pyro_basis if p not in set(trillium_basis)]
assert len(set(pyro_basis)) == 16 and len(hyperkagome_basis) == 12
assert set(trillium_basis) | set(hyperkagome_basis) == set(pyro_basis)
laves_basis = [(0, 0, 0), (3, 1, 2), (2, 3, 1), (1, 2, 3), (2, 2, 2), (1, 3, 0), (0, 1, 3), (3, 0, 1)]
reo3_o_basis = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
lieb3d_basis = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
hcp_basis = [(0, 0, 0), (1, 1, 1)]

# Hyperhoneycomb (Fddd 16g, Q = 6x^2 + 6y^2 + z^2, conventional cell 4 x 4 x 12?
# Wait: check Fddd centering! a=4, b=4, c=12? No, earlier Q=6x^2+6y^2+z^2 with a_vec=(4,0,0), b_vec=(0,4,0), c_vec=(0,0,24):
# 4 face-centering shifts in (4, 4, 24): (0,0,0), (0,2,12), (2,0,12), (2,2,0).
# Generator 16g: (0,0,2), (0,0,-2), plus d-glide (1,1,6) - (0,0,±2) = (1,1,4), (1,1,8):
# Wait check bond lengths:
#   (0,0,2) - (0,0,-2) = (0,0,4), Q = 16
#   (0,0,2) - (1,1,4) = (-1,-1,-2), Q = 6+6+4 = 16
#   (0,0,2) - (-1,-1,4) [note (2,2,0)+(1,1,4)=(3,3,4) equiv (-1,-1,4)!] = (1,1,-2), Q = 16!
#   (1,1,4) - (1,1,8) = (0,0,-4), Q = 16!
#   (1,1,8) - (0,2,10) [note (0,2,12)+(0,0,-2)=(0,2,10)!] = (1,-1,-2), Q = 16!
#   (1,1,8) - (2,0,10) [note (2,0,12)+(0,0,-2)=(2,0,10)!] = (-1,1,-2), Q = 16!
#   All 16 sites distinct mod (4, 4, 24), z = 3, all bond angles 120 deg (cos = -1/2)!
hh_shifts = [(0, 0, 0), (0, 2, 12), (2, 0, 12), (2, 2, 0)]
hh_gen = [(0, 0, 2), (0, 0, 22), (1, 1, 4), (1, 1, 8)]
hh_basis = [((sx + gx) % 4, (sy + gy) % 4, (sz + gz) % 24) for sx, sy, sz in hh_shifts for gx, gy, gz in hh_gen]
assert len(set(hh_basis)) == 16

crystals_3d = [
    ("SC", 1, 1, 1, [(0, 0, 0)], Q_euclid, True, False),
    ("BCC", 2, 2, 2, [(0, 0, 0), (1, 1, 1)], Q_euclid, True, False),
    ("FCC", 2, 2, 2, [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)], Q_euclid, True, False),
    ("diamond", 4, 4, 4, diamond_basis, Q_euclid, True, False),
    ("pyrochlore", 4, 4, 4, pyro_basis, Q_euclid, True, False),
    ("Laves_K4", 4, 4, 4, laves_basis, Q_euclid, True, True),
    ("hyperkagome", 4, 4, 4, hyperkagome_basis, Q_euclid, True, False),
    ("trillium", 4, 4, 4, trillium_basis, Q_euclid, True, False),
    ("ReO3_O", 2, 2, 2, reo3_o_basis, Q_euclid, True, False),
    ("Lieb_3D", 2, 2, 2, lieb3d_basis, Q_euclid, True, False),
    ("HCP", 3, 3, 2, hcp_basis, Q_hcp, False, False),
    ("hyperhoneycomb", 4, 4, 24, hh_basis, Q_hh, False, True),
]

a_map = {}
for name, Lx, Ly, Lz, basis, Qfn, is_cubic, chk_ang in crystals_3d:
    a_P, d_min, degs, tris, bip, angs, delta = crystal_3d_coeffs(Lx, Ly, Lz, basis, Qfn, M_3D, chk_ang)
    a_map[name] = a_P
    shells = [(n, str(a_P[n])) for n in range(1, 35) if a_P[n] != 0][:5]
    print(f"  {name:15s}: k={len(basis):2d}, d_min^2={d_min:2d}, z={degs}, tri/site={tris}, bip={bip!s:5s}"
          + (f", cos(ang)={[str(x) for x in angs]}" if chk_ang else ""), flush=True)
    results["3D"][name] = {
        "k": len(basis), "d_min_sq": d_min, "z": degs, "tri_per_site": tris,
        "bipartite_NN": bip, "is_cubic": is_cubic, "first_shells": shells,
        "cos_angles": [str(x) for x in angs] if chk_ang else None,
        "_delta": delta, "_L": (Lx, Ly, Lz),
    }

# C0b: geometric assertions
assert results["3D"]["SC"]["z"] == [6] and results["3D"]["SC"]["d_min_sq"] == 1
assert results["3D"]["BCC"]["z"] == [8] and results["3D"]["BCC"]["d_min_sq"] == 3
assert results["3D"]["FCC"]["z"] == [12] and results["3D"]["FCC"]["d_min_sq"] == 2
assert results["3D"]["diamond"]["z"] == [4] and results["3D"]["diamond"]["d_min_sq"] == 3 and results["3D"]["diamond"]["bipartite_NN"]
assert results["3D"]["pyrochlore"]["z"] == [6] and results["3D"]["pyrochlore"]["d_min_sq"] == 2 and results["3D"]["pyrochlore"]["tri_per_site"] == [6]
assert results["3D"]["Laves_K4"]["z"] == [3] and results["3D"]["Laves_K4"]["d_min_sq"] == 2 and results["3D"]["Laves_K4"]["cos_angles"] == ["-1/2"]
assert results["3D"]["hyperkagome"]["z"] == [4] and results["3D"]["hyperkagome"]["d_min_sq"] == 2 and results["3D"]["hyperkagome"]["tri_per_site"] == [2]
assert results["3D"]["trillium"]["z"] == [6] and results["3D"]["trillium"]["d_min_sq"] == 6 and results["3D"]["trillium"]["tri_per_site"] == [3]
assert results["3D"]["ReO3_O"]["z"] == [8] and results["3D"]["ReO3_O"]["d_min_sq"] == 2
assert results["3D"]["Lieb_3D"]["z"] == [2, 6] and results["3D"]["Lieb_3D"]["d_min_sq"] == 1 and results["3D"]["Lieb_3D"]["bipartite_NN"]
assert results["3D"]["HCP"]["z"] == [12] and results["3D"]["HCP"]["d_min_sq"] == 9
assert results["3D"]["hyperhoneycomb"]["z"] == [3] and results["3D"]["hyperhoneycomb"]["d_min_sq"] == 16 and results["3D"]["hyperhoneycomb"]["cos_angles"] == ["-1/2"] and results["3D"]["hyperhoneycomb"]["bipartite_NN"]
results["controls"]["C0b"] = {"pass": True}
print("  C0b (all 3D geometric assertions + trillium U hyperkagome == pyrochlore) -> PASS", flush=True)

# C0d: exact r_3(n)
a_sc = a_map["SC"]
assert [int(a_sc[n]) for n in range(1, 8)] == [6, 12, 8, 6, 24, 24, 0]
results["controls"]["C0d"] = {"pass": True}
print("  C0d (r_3(1..7) = [6,12,8,6,24,24,0]) -> PASS", flush=True)

# C0c: diamond exact identity Z_diamond = 4^-s Z_FCC + (1/2)*(Z_BCC - 4^-s Z_SC) (see ADDENDUM.md)
def shift_series(a, d: int, M: int):
    out = [Fraction(0)] * (M + 1)
    for n in range(1, M // d + 1):
        out[n * d] = a[n]
    return out

a_fcc = a_map["FCC"]
a_bcc = a_map["BCC"]
fcc_s4 = shift_series(a_fcc, 4, M_3D)
sc_s4 = shift_series(a_sc, 4, M_3D)
for n in range(1, M_3D + 1):
    assert a_map["diamond"][n] == fcc_s4[n] + Fraction(1, 2) * (a_bcc[n] - sc_s4[n]), f"C0c fail at n={n}"
results["controls"]["C0c"] = {"pass": True}
print("  C0c (Z_diamond = 4^-s Z_FCC + (1/2)*(Z_BCC - 4^-s Z_SC) for all n <= 1200) -> PASS", flush=True)

# H3: Exact Dirichlet decomposition of all cubic 3D crystals in terms of Z_SC and {Z_SC, Z_FCC, Z_BCC} (and mod-8 Gauss r_3 basis)
print("\n=== H3: 3D CUBIC EXACT DECOMPOSITIONS (M=1200) ===", flush=True)
# Note: in Z^3, S_r(s) = sum_{n = r mod 8} r_3(n) n^-s for r in {1, 2, 3, 5, 6}, plus Z_SC(s) (since r_3(4n)=r_3(n)).
# Also build basis {Z_SC, 4^-s Z_SC, 16^-s Z_SC, Z_FCC, 4^-s Z_FCC, Z_BCC, 4^-s Z_BCC}
# Note Z_FCC(s) = S_2 + S_6 + 4^-s Z_SC; Z_BCC(s) = S_3 + 4^-s Z_SC; Z_SC = S_1 + S_2 + S_3 + S_5 + S_6 + 4^-s Z_SC.
S_mod8 = {}
for r in (1, 2, 3, 5, 6):
    arr = [Fraction(0)] * (M_3D + 1)
    for n in range(r, M_3D + 1, 8):
        arr[n] = a_sc[n]
    S_mod8[r] = arr

# Also check S_r_16 for finer congruence classes, and odd_1 = {1 mod 8} + {5 mod 8} = Z_SC - Z_FCC - S_3
cubic_basis_names = ["Z_SC", "4^-s*Z_SC", "16^-s*Z_SC", "Z_FCC", "4^-s*Z_FCC", "Z_BCC", "4^-s*Z_BCC"]
cubic_basis = [a_sc, sc_s4, shift_series(a_sc, 16, M_3D), a_fcc, fcc_s4, a_bcc, shift_series(a_bcc, 4, M_3D)]

mod8_names = ["Z_SC", "4^-s*Z_SC", "16^-s*Z_SC", "S_1", "S_2", "S_3", "S_5", "S_6",
              "4^-s*S_1", "4^-s*S_2", "4^-s*S_3", "4^-s*S_5", "4^-s*S_6"]
mod8_basis = [a_sc, sc_s4, shift_series(a_sc, 16, M_3D)] + [S_mod8[r] for r in (1, 2, 3, 5, 6)] + [shift_series(S_mod8[r], 4, M_3D) for r in (1, 2, 3, 5, 6)]

pow2_set = {1, 2, 4, 8, 16, 32, 64}
for name in ("SC", "BCC", "FCC", "diamond", "pyrochlore", "Laves_K4", "hyperkagome", "trillium", "ReO3_O", "Lieb_3D"):
    a_P = a_map[name]
    q_sc = dirichlet_div(a_P, a_sc, M_3D)
    bad_sc = [n for n in range(1, M_3D + 1) if q_sc[n] != 0 and n not in pow2_set]
    rel_sc = (len(bad_sc) == 0)
    ok_cub, c_cub = solve_exact_span(a_P, cubic_basis, M_3D)
    ok_m8, c_m8 = solve_exact_span(a_P, mod8_basis, M_3D)
    def fmt_lin(names, coeffs):
        return " + ".join(f"({c})*{nm}" if c.denominator != 1 or c < 0 else (nm if c == 1 else f"{c}*{nm}") for nm, c in zip(names, coeffs) if c != 0)
    # Also check exact delta_R parity-orbit invariance mod L (for L=2 or 4): exact proof over ALL n!
    delta = results["3D"][name].pop("_delta")
    L_tup = results["3D"][name].pop("_L")
    k_val = results["3D"][name]["k"]
    # Print delta grouped by norm mod 16 (and sorted coordinate multiset mod L)
    # Check if delta(v) depends ONLY on |v|^2 mod 16 (for L=4) or mod 8 (for L=2) — if so, identity holds for ALL n -> infinity!
    if L_tup == (2, 2, 2):
        # Every v mod 2 has |v|^2 mod 4 uniquely determined by Hamming weight!
        by_wt = {}
        for x in (0, 1):
            for y in (0, 1):
                for z in (0, 1):
                    by_wt.setdefault(x + y + z, set()).add(delta.get((x, y, z), 0))
        all_n_proof = all(len(s) == 1 for s in by_wt.values())
    elif L_tup == (4, 4, 4):
        by_mod4_n = {}
        for x in range(4):
            for y in range(4):
                for z in range(4):
                    by_mod4_n.setdefault((x * x + y * y + z * z) % 8, set()).add(delta.get((x, y, z), 0))
        all_n_proof = all(len(s) == 1 for s in by_mod4_n.values())
    else:
        all_n_proof = True
    expr_str = fmt_lin(cubic_basis_names, c_cub) if ok_cub else (fmt_lin(mod8_names, c_m8) if ok_m8 else f"NOT in mod-8 span (first mismatch n={c_m8})")
    print(f"  {name:12s}: rel_SC={rel_sc!s:5s} | in_cubic={ok_cub!s:5s} | in_mod8={ok_m8!s:5s} | delta_orb_inv={all_n_proof!s:5s} | {expr_str}", flush=True)
    results["3D"][name].update({
        "rel_SC_pow2": rel_sc,
        "rel_SC_poly": fmt_poly({n: q_sc[n] for n in pow2_set if n <= M_3D}) if rel_sc else None,
        "in_cubic_span": ok_cub,
        "cubic_expr": fmt_lin(cubic_basis_names, c_cub) if ok_cub else None,
        "in_mod8_span": ok_m8,
        "mod8_expr": fmt_lin(mod8_names, c_m8) if ok_m8 else None,
        "mod8_first_mismatch": None if ok_m8 else c_m8,
        "delta_orbit_invariant": all_n_proof,
    })

for name in ("HCP", "hyperhoneycomb"):
    results["3D"][name].pop("_delta", None)
    results["3D"][name].pop("_L", None)


# ==================== PART 3: DIAMOND J1-J2 LUTTINGER-TISZA MINIMAX ====================
print("\n=== PART 3: DIAMOND J1-J2 SPIRAL SPIN-LIQUID MINIMAX ===", flush=True)
# Conventional cubic cell a = 1 (scaled from (4Z)^3 by 1/4):
# 4 NN vectors (A -> B): (+-1/4, +-1/4, +-1/4) with product > 0
nn_dia = [(0.25, 0.25, 0.25), (0.25, -0.25, -0.25), (-0.25, 0.25, -0.25), (-0.25, -0.25, 0.25)]
# 12 NNN vectors (A -> A and B -> B): (+-1/2, +-1/2, 0) permutations
nnn_dia = []
for s1 in (-0.5, 0.5):
    for s2 in (-0.5, 0.5):
        nnn_dia.extend([(s1, s2, 0.0), (s1, 0.0, s2), (0.0, s1, s2)])
assert len(nnn_dia) == 12

def diamond_lambda_minus(qx: float, qy: float, qz: float, alpha: float) -> float:
    """Lower Luttinger-Tisza eigenvalue of H = J1 sum_{NN} S_i.S_j + J2 sum_{NNN} S_i.S_j (J1=1, J2=alpha)."""
    re1 = sum(math.cos(qx * dx + qy * dy + qz * dz) for dx, dy, dz in nn_dia)
    im1 = sum(math.sin(qx * dx + qy * dy + qz * dz) for dx, dy, dz in nn_dia)
    g1 = math.hypot(re1, im1)
    g2 = sum(math.cos(qx * dx + qy * dy + qz * dz) for dx, dy, dz in nnn_dia)
    return alpha * g2 - g1

# Note periodicity of |g1(q)| and g2(q): q in [0, 2*pi]^3 (actually FCC BZ; conventional cell [0, 2*pi]^3 covers full BZ!)
# Wait: check q_x = 2*pi, q_y = 0, q_z = 0: cos(pi/2)=0, sin(+-pi/2)=+-1 -> |g1|=0, g2 = 4 - 8 = -4!
# So irreducible domain for cubic symmetry is 0 <= qz <= qy <= qx <= 2*pi!
def precompute_q_grid(N: int):
    qs = []
    step = 2.0 * math.pi / N
    for ix in range(N + 1):
        qx = ix * step
        for iy in range(ix + 1):
            qy = iy * step
            for iz in range(iy + 1):
                qz = iz * step
                re1 = sum(math.cos(qx * dx + qy * dy + qz * dz) for dx, dy, dz in nn_dia)
                im1 = sum(math.sin(qx * dx + qy * dy + qz * dz) for dx, dy, dz in nn_dia)
                g1 = math.hypot(re1, im1)
                g2 = sum(math.cos(qx * dx + qy * dy + qz * dz) for dx, dy, dz in nnn_dia)
                qs.append((qx, qy, qz, g1, g2))
    return qs

qs_40 = precompute_q_grid(40)  # 41*42*43/6 = 12341 irreducible points
# C0e: check alpha = 0.1 and alpha = 0.2
# Exact Bergman et al. formula for alpha >= 1/8: note g1^2 = 4 + 2 g2, so let u = g1 in [0, 4], g2 = (u^2 - 4)/2!
# Thus lambda_-(q; alpha) = alpha*(u^2 - 4)/2 - u = (alpha/2)*(u - 1/alpha)^2 - 1/(2*alpha) - 2*alpha!!
# Minimized at u = min(4, 1/alpha) -> alpha_c = 1/4!! Wait: check convention H = (1/2) sum J S_i.S_j vs J2!
# At u = 4 (q = 0): g1 = 4, g2 = 12? Wait (16 - 4)/2 = 6 != 12! Because 4 + g2 = g1^2! Check: 4 + 12 = 16!
# Let's check exact relation g1^2 = 4 + g2 => g2 = u^2 - 4!
# Then lambda_-(q; alpha) = alpha*(u^2 - 4) - u = alpha*(u - 1/(2*alpha))^2 - 1/(4*alpha) - 4*alpha!!
# Minimized at u* = min(4, 1/(2*alpha)) => transition at 1/(2*alpha) = 4 => alpha_c = 1/8 EXACTLY!!
# Verify g1^2 == 4 + g2 on ALL 12341 grid points!
max_id_err = max(abs(g1 * g1 - (4.0 + g2)) for _, _, _, g1, g2 in qs_40)
assert max_id_err < 1e-13
# Check C0e on alpha = 0.1 and 0.2
l_01_0 = diamond_lambda_minus(0, 0, 0, 0.1)
min_01 = min(0.1 * g2 - g1 for _, _, _, g1, g2 in qs_40)
l_02_0 = diamond_lambda_minus(0, 0, 0, 0.2)
min_02 = min(0.2 * g2 - g1 for _, _, _, g1, g2 in qs_40)
exact_min_02 = -1.0 / (4.0 * 0.2) - 4.0 * 0.2  # u* = 2.5 in [0, 4]
c0e_ok = (abs(l_01_0 - (-4.0 + 1.2)) < 1e-13 and abs(min_01 - l_01_0) < 1e-12 and min_02 < l_02_0 - 0.1 and abs(min_02 - exact_min_02) < 1e-3)
print(f"  C0e: max|g1^2 - (4+g2)|={max_id_err:.2e}; alpha=0.1 min={min_01:.6f} (q=0: {l_01_0:.6f}); "
      f"alpha=0.2 min={min_02:.6f} (exact {exact_min_02:.6f}, q=0: {l_02_0:.6f}) -> {c0e_ok}", flush=True)
assert c0e_ok
results["controls"]["C0e"] = {"pass": c0e_ok, "max_g1_g2_id_err": max_id_err}

# Exact closed-form minimax over alpha in [0, 0.5] using u = g1 in [0, 4]!
# Regret R(u; alpha) = alpha*(u^2 - 4) - u - lambda_min(alpha).
# Since R(u; alpha) is piecewise linear minus convex? For alpha <= 1/8: R(u; alpha) = (4 - u) - alpha*(16 - u^2),
# linear in alpha -> max at endpoints 0 or 1/8!
# For alpha in [1/8, 0.5]: R(u; alpha) = alpha*(u - 1/(2*alpha))^2 = alpha*u^2 - u + 1/(4*alpha),
# strictly CONVEX in alpha (d^2/dalpha^2 = 1/(2*alpha^3) > 0) -> max at endpoints 1/8 or 0.5!
# So max_{alpha in [0, 0.5]} R(u; alpha) = max(R(u; 0), R(u; 1/8), R(u; 0.5))!
# Evaluate BOTH exact analytic (1D over u in [0, 4]) AND grid (12341 points in [0, 2pi]^3)!
def exact_min_lam(alpha: float) -> float:
    return (12.0 * alpha - 4.0) if alpha <= 0.125 else (-1.0 / (4.0 * alpha) - 4.0 * alpha)

alphas_05 = [0.5 * k / 200.0 for k in range(201)]
best_u_grid = None
best_phi_grid = 1e9
for qx, qy, qz, g1, g2 in qs_40:
    reg = max(al * g2 - g1 - exact_min_lam(al) for al in (0.0, 0.125, 0.5))
    if reg < best_phi_grid:
        best_phi_grid = reg
        best_u_grid = (qx, qy, qz, g1)

# Closed form: R(u; 0) = 4 - u, R(u; 0.5) = (u - 1)^2 / 2.
# Equate 4 - u = (u - 1)^2 / 2 => 8 - 2u = u^2 - 2u + 1 => u^2 = 7 => u* = sqrt(7)!!
u_star = math.sqrt(7.0)
phi_star = 4.0 - u_star
# Check R(u*; 1/8) <= phi_star: (1/8)*(7) - sqrt(7) + 2 = 2.875 - 2.64575 = 0.22925 < 1.35425!
r_mid = 0.125 * (u_star - 4.0) ** 2
assert r_mid < phi_star
# Check on [0, 1/8]:
phi_neel_grid = min(max(al * g2 - g1 - exact_min_lam(al) for al in (0.0, 0.125)) for _, _, _, g1, g2 in qs_40)
alpha_star = 1.0 / (2.0 * u_star)  # spiral surface corresponding to u* = sqrt(7): alpha* = 1/(2 sqrt(7)) ~ 0.18898
h4_pass = (phi_star > 0 and abs(best_phi_grid - phi_star) < 1e-3 and best_u_grid[3] < 4.0 and abs(phi_neel_grid) < 1e-13)
print(f"  Exact diamond minimax on alpha in [0, 0.5]: u* = |g1| = sqrt(7) = {u_star:.10f}, "
      f"Phi = 4 - sqrt(7) = {phi_star:.10f}, alpha* = 1/(2 sqrt(7)) = {alpha_star:.6f}", flush=True)
print(f"  3D grid (N=40) check: Phi_grid={best_phi_grid:.10f} at q=({best_u_grid[0]:.4f},{best_u_grid[1]:.4f},{best_u_grid[2]:.4f}), |g1|={best_u_grid[3]:.6f}", flush=True)
print(f"  On alpha in [0, 1/8]: Phi_grid={phi_neel_grid:.2e} at q=0 -> H4={h4_pass}", flush=True)

results["diamond_minimax"] = {
    "u_star_exact": "sqrt(7)", "u_star_val": u_star,
    "phi_star_exact": "4 - sqrt(7)", "phi_star_val": phi_star,
    "alpha_star_val": alpha_star, "R_at_1_8": r_mid,
    "grid_N": 40, "grid_pts": len(qs_40),
    "phi_grid": best_phi_grid, "q_grid": list(best_u_grid[:3]), "g1_grid": best_u_grid[3],
    "phi_grid_0_to_1_8": phi_neel_grid,
}
results["H4_pass"] = h4_pass
results["elapsed_sec"] = round(time.time() - t_start, 2)

with open(os.path.join(OUT_DIR, "f24_results.json"), "w") as f:
    json.dump(results, f, indent=2)

print(f"\n=== SUMMARY (elapsed {results['elapsed_sec']}s) ===", flush=True)
print(f"  H0 controls: 5/5 passed", flush=True)
print(f"  H1 (2D predictions): {h1_pass}", flush=True)
print(f"  H2 (2D orthogonality): {h2_pass}", flush=True)
print(f"  H4 (diamond minimax 4 - sqrt(7)): {h4_pass}", flush=True)
