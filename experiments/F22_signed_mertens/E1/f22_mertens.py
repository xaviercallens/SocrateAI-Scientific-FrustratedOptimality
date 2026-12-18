"""F22 (FD-M1): Signed Mertens function M_L(x) of frustration & cancellation ratio R_L(x) = |M_L(x)| / S_L(x).

Frozen before execution under tag prereg/F22. See experiments/F22_signed_mertens/PREREG.md.
Uses exact Python int for E8 and 256-bit Arb ball arithmetic (python-flint) for rank-24 lattices
so cancellation in M_L(x) is rigorously bounded (no float64 catastrophic cancellation).

Run (from repo root):
  /home/antigravity/red_team_work/venv/bin/python3 -I experiments/F22_signed_mertens/E1/f22_mertens.py
"""
import heapq
import json
import math
import os
import sys
import time
from fractions import Fraction

from flint import acb, arb, ctx, fmpz_poly

ctx.prec = 256

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(OUT_DIR, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "experiments", "F15_night", "M"))
from mlib import H, e8_coeffs, niemeier_coeffs, sieve_spf, sigma_k_table, tau_table

X_ROOTS = 200_000
X_E8_REC = 100_000
X_E8_MULT = 1_000_000
X_LEECH = 30_000

# Committed F15-M reference S(X) values (from experiments/F15_night/M/data/*.json)
F15_REF = {
    ("E8", 100_000): 1.6384140288008522e19,
    ("E8", 1_000_000): 1.638220024916642e23,
    ("A1^24", 100_000): 5.779168270519079e61,
    ("A2^12", 100_000): 6.108580193849425e59,
    ("A3^8", 100_000): 4.7906799036806587e58,
    ("D24", 100_000): 3.918984634010987e57,
    ("Leech", 10_000): 4.198287079424888e50,
}


def make_checkpoints_int(X: int, per_decade: int = 80):
    n_steps = int(per_decade * math.log10(X)) + 1
    cps = set(int(round(10 ** (j / per_decade))) for j in range(n_steps))
    cps.update([1, 10, 100, 1000, 10_000, 100_000, 1_000_000, X])
    return sorted(c for c in cps if 1 <= c <= X)


def make_checkpoints_float(X: int, per_decade: int = 80):
    n_steps = int(per_decade * math.log10(X)) + 1
    cps = set(10 ** (j / per_decade) for j in range(n_steps))
    cps.update([1.0, 10.0, 100.0, 1000.0, 10_000.0, float(X)])
    return sorted(c for c in cps if 1.0 <= c <= float(X))


def ols_slope(xs, ys):
    n = len(xs)
    assert n >= 2
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den > 0 else float("nan")


def pearson_r(xs, ys):
    n = len(xs)
    assert n >= 2
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 0 and dy > 0 else float("nan")


def e8_mult_m(N: int):
    """Exact multiplicative m_{E8}(n) for 1/(zeta(s)zeta(s-3)): m(p)=-(1+p^3), m(p^2)=p^3, m(p^k)=0 (k>=3)."""
    spf = sieve_spf(N)
    m = [0] * (N + 1)
    m[1] = 1
    for n in range(2, N + 1):
        p = spf[n]
        q = n // p
        if q % p != 0:
            m[n] = m[q] * (-(1 + p ** 3))
        else:
            q2 = q // p
            if q2 % p != 0:
                m[n] = m[q2] * (p ** 3)
            else:
                m[n] = 0
    return m


def roots_recurrence_scaled(a, X: int, spf):
    """Return (M_int, Om, a1) where M_int[n] = a1^Om[n] * m_L(n) is exact int."""
    a1 = a[1]
    Om = [0] * (X + 1)
    for n in range(2, X + 1):
        Om[n] = Om[n // spf[n]] + 1
    max_om = max(Om)
    pows = [1] * (max_om + 1)
    for k in range(1, max_om + 1):
        pows[k] = pows[k - 1] * a1
    A = [0] * (X + 1)
    for d in range(2, X + 1):
        A[d] = a[d] * pows[Om[d] - 1]
    M = [0] * (X + 1)
    M[1] = 1
    for k in range(1, X // 2 + 1):
        Mk = M[k]
        if Mk == 0:
            continue
        lim = X // k
        kd = k
        for d in range(2, lim + 1):
            kd += k
            M[kd] -= A[d] * Mk
    return M, Om, a1, pows


t_start = time.time()
results = {"params": {"prec": ctx.prec, "X_ROOTS": X_ROOTS, "X_E8_REC": X_E8_REC, "X_E8_MULT": X_E8_MULT, "X_LEECH": X_LEECH},
           "controls": {}, "lattices": {}}

# ==================== 1. E8 (exact int + recurrence control) ====================
print("=== 1. E8 (exact int, X=1e6; recurrence control X=1e5) ===", flush=True)
t0 = time.time()
m_e8 = e8_mult_m(X_E8_MULT)
spf_roots = sieve_spf(X_ROOTS)
a_e8 = e8_coeffs(X_E8_REC)
M_e8_rec, Om_e8, a1_e8, pows_e8 = roots_recurrence_scaled(a_e8, X_E8_REC, spf_roots)
c0a_ok = True
for n in range(1, X_E8_REC + 1):
    if M_e8_rec[n] != m_e8[n] * pows_e8[Om_e8[n]]:
        c0a_ok = False
        print(f"  C0a FAIL at n={n}", flush=True)
        break
assert c0a_ok
print(f"  C0a E8 multiplicative == recurrence for all n <= {X_E8_REC}: True ({time.time()-t0:.2f}s)", flush=True)
results["controls"]["C0a"] = {"pass": c0a_ok}

# Accumulate E8 in exact int
cps_e8 = make_checkpoints_int(X_E8_MULT, 80)
M_acc = 0
S_acc = 0
max_abs_M = 0
sign_changes = 0
prev_sign = 0
ci = 0
cp_out_e8 = []
zeros_e8 = 0
for n in range(1, X_E8_MULT + 1):
    v = m_e8[n]
    if v == 0:
        zeros_e8 += 1
    else:
        M_acc += v
        S_acc += abs(v)
        am = abs(M_acc)
        if am > max_abs_M:
            max_abs_M = am
        sgn = 1 if M_acc > 0 else (-1 if M_acc < 0 else 0)
        if sgn != 0:
            if prev_sign != 0 and sgn != prev_sign:
                sign_changes += 1
            prev_sign = sgn
    if ci < len(cps_e8) and n == cps_e8[ci]:
        R = abs(M_acc) / S_acc if S_acc > 0 else 0.0
        cp_out_e8.append({
            "x": n, "M": float(M_acc), "S": float(S_acc),
            "M_str": str(M_acc), "R": R, "max_abs_M": float(max_abs_M),
            "sign_changes": sign_changes,
        })
        ci += 1

s_e8_1e5 = next(c["S"] for c in cp_out_e8 if c["x"] == 100_000)
s_e8_1e6 = next(c["S"] for c in cp_out_e8 if c["x"] == 1_000_000)
r_e8_1e6 = next(c["R"] for c in cp_out_e8 if c["x"] == 1_000_000)
err_e8_5 = abs(s_e8_1e5 - F15_REF[("E8", 100_000)]) / F15_REF[("E8", 100_000)]
err_e8_6 = abs(s_e8_1e6 - F15_REF[("E8", 1_000_000)]) / F15_REF[("E8", 1_000_000)]
assert err_e8_5 < 1e-13 and err_e8_6 < 1e-13
# Running envelope slope on [10^3, 10^6]
env_pts = [c for c in cp_out_e8 if 1000 <= c["x"] <= 1_000_000 and c["max_abs_M"] > 0]
e8_env_slope = ols_slope([math.log(c["x"]) for c in env_pts], [math.log(c["max_abs_M"]) for c in env_pts])
e8_s_slope = ols_slope([math.log(c["x"]) for c in env_pts], [math.log(c["S"]) for c in env_pts])
e8_h1 = (3.3 <= e8_env_slope <= 3.7) and (r_e8_1e6 < 0.01)
max_R_e8_dec = max(c["R"] for c in cp_out_e8 if 10_000 <= c["x"] <= 100_000)
print(f"  E8: S(1e6)={s_e8_1e6:.12e} (rel err vs F15={err_e8_6:.2e}), M(1e6)={M_acc}, R(1e6)={r_e8_1e6:.4e}", flush=True)
print(f"  E8: sign_changes={sign_changes}, zeros_m={zeros_e8}, S_slope={e8_s_slope:.4f}, env_M_slope={e8_env_slope:.4f} -> H1={e8_h1}", flush=True)
results["lattices"]["E8"] = {
    "X": X_E8_MULT, "sign_changes": sign_changes, "zeros_m": zeros_e8,
    "S_slope_1e3_1e6": e8_s_slope, "env_M_slope_1e3_1e6": e8_env_slope,
    "R_final": r_e8_1e6, "max_R_1e4_1e5": max_R_e8_dec,
    "M_final_exact": str(M_acc), "S_final_exact": str(S_acc),
    "f15_rel_err_1e5": err_e8_5, "f15_rel_err_1e6": err_e8_6,
    "checkpoints": cp_out_e8,
}
results["H1_pass"] = e8_h1
del m_e8, M_e8_rec, a_e8

# ==================== 2. Rooted Niemeier lattices (256-bit Arb, X=200_000) ====================
print(f"\n=== 2. Rooted Niemeier lattices (X={X_ROOTS}, 256-bit Arb) ===", flush=True)
t0 = time.time()
s11 = sigma_k_table(X_ROOTS, 11)
tau = tau_table(X_ROOTS)
print(f"  Shared sigma_11 and tau up to {X_ROOTS} built in {time.time()-t0:.2f}s", flush=True)

cps_roots = make_checkpoints_int(X_ROOTS, 80)
c0b_ok = True
c0c_ok = True
c0d_ok = True
max_rel_rad_all = 0.0

for name in ("A1^24", "A2^12", "A3^8", "D24"):
    tn = time.time()
    a = niemeier_coeffs(H[name], X_ROOTS, s11=s11, tau=tau)
    M_int, Om, a1, pows = roots_recurrence_scaled(a, X_ROOTS, spf_roots)
    # C0c: exact Fraction convolution for n in {1..20, 360, 720}
    for n in list(range(1, 21)) + [360, 720]:
        conv = sum(Fraction(a[d], a1) * Fraction(M_int[n // d], pows[Om[n // d]]) for d in range(1, n + 1) if n % d == 0)
        if conv != (1 if n == 1 else 0):
            c0c_ok = False
            raise RuntimeError(f"C0c fail on {name} n={n}")
    max_om = max(Om)
    inv_pows_arb = [arb(a1) ** (-k) for k in range(max_om + 1)]
    M_arb = arb(0)
    S_arb = arb(0)
    max_abs_M = arb(0)
    sign_changes = 0
    prev_sign = 0
    ci = 0
    cp_out = []
    max_rel_rad = 0.0
    for n in range(1, X_ROOTS + 1):
        mn = M_int[n]
        if mn != 0:
            v = arb(mn) * inv_pows_arb[Om[n]]
            M_arb += v
            S_arb += abs(v)
            am = abs(M_arb)
            if bool(am > max_abs_M):
                max_abs_M = am
            elif M_arb.contains(0):
                pass
            if bool(M_arb > 0):
                sgn = 1
            elif bool(M_arb < 0):
                sgn = -1
            else:
                sgn = 0
            if sgn != 0:
                if prev_sign != 0 and sgn != prev_sign:
                    sign_changes += 1
                prev_sign = sgn
        if ci < len(cps_roots) and n == cps_roots[ci]:
            if not M_arb.contains(0):
                rr = float((M_arb.rad() / abs(M_arb).lower()).upper())
                if rr > max_rel_rad:
                    max_rel_rad = rr
                if rr >= 1e-30:
                    c0d_ok = False
            R_val = float((abs(M_arb) / S_arb).mid()) if bool(S_arb > 0) else 0.0
            cp_out.append({
                "x": n, "M": float(M_arb.mid()), "S": float(S_arb.mid()),
                "R": R_val, "max_abs_M": float(max_abs_M.mid()),
                "sign_changes": sign_changes,
            })
            ci += 1
    if max_rel_rad > max_rel_rad_all:
        max_rel_rad_all = max_rel_rad
    s_1e5 = next(c["S"] for c in cp_out if c["x"] == 100_000)
    rel_err = abs(s_1e5 - F15_REF[(name, 100_000)]) / F15_REF[(name, 100_000)]
    if rel_err >= 1e-13:
        c0b_ok = False
    assert c0b_ok, f"C0b fail on {name}: rel_err={rel_err}"
    env_pts = [c for c in cp_out if 1000 <= c["x"] <= X_ROOTS and c["max_abs_M"] > 0]
    env_slope = ols_slope([math.log(c["x"]) for c in env_pts], [math.log(c["max_abs_M"]) for c in env_pts])
    s_slope = ols_slope([math.log(c["x"]) for c in env_pts], [math.log(c["S"]) for c in env_pts])
    max_R_dec = max(c["R"] for c in cp_out if 10_000 <= c["x"] <= 100_000)
    min_R_dec = min(c["R"] for c in cp_out if 10_000 <= c["x"] <= 100_000)
    print(f"  {name:6s}: {time.time()-tn:.1f}s | S(1e5) err={rel_err:.2e} | max_arb_rr={max_rel_rad:.2e} | "
          f"sign_chg={sign_changes:6d} | S_slope={s_slope:.4f} | env_M_slope={env_slope:.4f} | "
          f"R[1e4,1e5]=[{min_R_dec:.2e}, {max_R_dec:.2e}]", flush=True)
    results["lattices"][name] = {
        "X": X_ROOTS, "a1": a1, "sign_changes": sign_changes,
        "S_slope_1e3_2e5": s_slope, "env_M_slope_1e3_2e5": env_slope,
        "R_final": cp_out[-1]["R"], "max_R_1e4_1e5": max_R_dec, "min_R_1e4_1e5": min_R_dec,
        "M_final_arb": M_arb.str(20), "S_final_arb": S_arb.str(20),
        "f15_rel_err_1e5": rel_err, "max_arb_rel_rad": max_rel_rad,
        "checkpoints": cp_out,
    }
    del a, M_int, Om

# ==================== 3. Leech lattice (256-bit Arb, X=30_000) ====================
print(f"\n=== 3. Leech lattice (X={X_LEECH}, 256-bit Arb) ===", flush=True)
tl = time.time()
NA = 2 * X_LEECH
a_leech = niemeier_coeffs(0, NA, s11=s11[:NA + 1], tau=tau[:NA + 1])
assert a_leech[1] == 0 and a_leech[2] == 196560 and a_leech[3] == 16773120 and a_leech[4] == 398034000
a2 = a_leech[2]
KS = int(math.log(X_LEECH) / math.log(1.5)) + 4
ONE = 1 << KS
XK = X_LEECH << KS

Dg = [0] * (NA + 1)
Bn = [0] * (NA + 1)
for n in range(3, NA + 1):
    k = 0
    t = n
    while (t & 1) == 0:
        t >>= 1
        k += 1
    om = 0
    while t > 1:
        t //= spf_roots[t]
        om += 1
    Dg[n] = k - 1 + 2 * om
    assert Dg[n] >= 1
    Bn[n] = a_leech[n] * (a2 ** (Dg[n] - 1))

inv_a2_pows = {}
def inv_a2(deg: int) -> arb:
    if deg not in inv_a2_pows:
        inv_a2_pows[deg] = arb(a2) ** (-deg)
    return inv_a2_pows[deg]

M_map = {ONE: 1}
DEG_map = {ONE: 0}
heap = [ONE]
cps_leech = make_checkpoints_float(X_LEECH, 80)
M_arb = arb(0)
S_arb = arb(0)
max_abs_M = arb(0)
sign_changes = 0
prev_sign = 0
ci = 0
count = 0
zeros_leech = 0
cp_out_leech = []
max_rel_rad_leech = 0.0
small_exact = {}  # Fraction(key, ONE) -> Fraction m(lam) for lam <= 30 (C0c)

while heap:
    key = heapq.heappop(heap)
    Mk = M_map.pop(key)
    dk = DEG_map.pop(key)
    lam_num_le_30 = (key <= (30 << KS))
    while ci < len(cps_leech) and (cps_leech[ci] * ONE) < key:
        if not M_arb.contains(0):
            rr = float((M_arb.rad() / abs(M_arb).lower()).upper())
            if rr > max_rel_rad_leech:
                max_rel_rad_leech = rr
            if rr >= 1e-30:
                c0d_ok = False
        R_val = float((abs(M_arb) / S_arb).mid()) if bool(S_arb > 0) else 0.0
        cp_out_leech.append({
            "x": cps_leech[ci], "M": float(M_arb.mid()), "S": float(S_arb.mid()),
            "R": R_val, "max_abs_M": float(max_abs_M.mid()),
            "sign_changes": sign_changes, "count": count,
        })
        ci += 1
    count += 1
    if lam_num_le_30:
        small_exact[Fraction(key, ONE)] = Fraction(Mk, a2 ** dk)
    if Mk == 0:
        zeros_leech += 1
        continue
    v = arb(Mk) * inv_a2(dk)
    M_arb += v
    S_arb += abs(v)
    am = abs(M_arb)
    if bool(am > max_abs_M):
        max_abs_M = am
    sgn = 1 if bool(M_arb > 0) else (-1 if bool(M_arb < 0) else 0)
    if sgn != 0:
        if prev_sign != 0 and sgn != prev_sign:
            sign_changes += 1
        prev_sign = sgn
    nmax = (2 * XK) // key
    for n in range(3, nmax + 1):
        kk = key * n
        if kk & 1:
            raise RuntimeError("2-adic budget KS exceeded")
        ck = kk >> 1
        c = Bn[n] * Mk
        if ck in M_map:
            M_map[ck] -= c
        else:
            M_map[ck] = -c
            DEG_map[ck] = dk + Dg[n]
            heapq.heappush(heap, ck)

while ci < len(cps_leech):
    if not M_arb.contains(0):
        rr = float((M_arb.rad() / abs(M_arb).lower()).upper())
        if rr > max_rel_rad_leech:
            max_rel_rad_leech = rr
        if rr >= 1e-30:
            c0d_ok = False
    R_val = float((abs(M_arb) / S_arb).mid()) if bool(S_arb > 0) else 0.0
    cp_out_leech.append({
        "x": cps_leech[ci], "M": float(M_arb.mid()), "S": float(S_arb.mid()),
        "R": R_val, "max_abs_M": float(max_abs_M.mid()),
        "sign_changes": sign_changes, "count": count,
    })
    ci += 1

# C0c for Leech: exact Fraction convolution for lam <= 30
b_leech_small = {Fraction(n, 2): Fraction(a_leech[n], a2) for n in range(2, 61)}
conv_map = {}
for l1, v1 in b_leech_small.items():
    for l2, v2 in small_exact.items():
        p = l1 * l2
        if p <= 30:
            conv_map[p] = conv_map.get(p, Fraction(0)) + v1 * v2
for p, val in conv_map.items():
    if val != (1 if p == 1 else 0):
        c0c_ok = False
        raise RuntimeError(f"C0c Leech fail at lam={p}: {val}")

cp_1e4 = next(c for c in cp_out_leech if abs(c["x"] - 10_000.0) < 1e-9)
err_leech_1e4 = abs(cp_1e4["S"] - F15_REF[("Leech", 10_000)]) / F15_REF[("Leech", 10_000)]
assert err_leech_1e4 < 1e-13 and cp_1e4["count"] == 97325
if max_rel_rad_leech > max_rel_rad_all:
    max_rel_rad_all = max_rel_rad_leech
assert c0b_ok and c0c_ok and c0d_ok

env_pts_l = [c for c in cp_out_leech if 100.0 <= c["x"] <= X_LEECH and c["max_abs_M"] > 0]
l_env_slope = ols_slope([math.log(c["x"]) for c in env_pts_l], [math.log(c["max_abs_M"]) for c in env_pts_l])
l_s_slope = ols_slope([math.log(c["x"]) for c in env_pts_l], [math.log(c["S"]) for c in env_pts_l])
h2_pass = (sign_changes >= 10)
print(f"  Leech: {time.time()-tl:.1f}s | elems={count} | S(1e4) err={err_leech_1e4:.2e} (cnt@1e4={cp_1e4['count']}) | "
      f"max_arb_rr={max_rel_rad_leech:.2e} | sign_chg={sign_changes} -> H2={h2_pass}", flush=True)
print(f"  Leech: S_slope[100,3e4]={l_s_slope:.4f} | env_M_slope[100,3e4]={l_env_slope:.4f} | "
      f"M(3e4)={M_arb.str(12)} | R(3e4)={cp_out_leech[-1]['R']:.4e}", flush=True)

results["controls"]["C0b"] = {"pass": c0b_ok, "leech_1e4_count": cp_1e4["count"], "leech_1e4_rel_err": err_leech_1e4}
results["controls"]["C0c"] = {"pass": c0c_ok, "leech_small_terms_checked": len(conv_map)}
results["controls"]["C0d"] = {"pass": c0d_ok, "max_arb_rel_rad": max_rel_rad_all}
results["H2_pass"] = h2_pass

# ==================== 4. H3: 51-zero Perron explicit sum for Leech ====================
print("\n=== 4. H3: 51-zero Perron explicit-formula comparison for Leech ===", flush=True)
cert_path = os.path.join(REPO_ROOT, "experiments", "F1_leech_zeros", "certificate_1000.json")
cert_data = json.load(open(cert_path))
N_Z = 2000
LOG_N = [arb(0)] + [arb(n).log() for n in range(1, N_Z + 1)]
C_E = arb(65520) / 691

def Z_and_Zp(s: acb):
    """Return (Z(s), Z'(s)) for Leech Epstein zeta using Arb midpoint at 150 bits (tail < 1e-16)."""
    z_s = s.zeta()
    z_s11 = (s - 11).zeta()
    # derivatives via arb/acb high-order complex step (200-bit prec, h = 1e-25)
    h = arb(10) ** (-25)
    dz_s = ((s + h).zeta() - (s - h).zeta()) / (2 * h)
    dz_s11 = ((s - 11 + h).zeta() - (s - 11 - h).zeta()) / (2 * h)
    ld = acb(0)
    dld = acb(0)
    ms = -s
    for n in range(1, N_Z + 1):
        tn = tau[n]
        if tn:
            term = tn * (ms * LOG_N[n]).exp()
            ld += term
            dld -= term * LOG_N[n]
    zv = C_E * (z_s * z_s11 - ld)
    dzv = C_E * (dz_s * z_s11 + z_s * dz_s11 - dld)
    return zv, dzv

ctx.prec = 200
residues = []
c0e_ok = True
for idx, box in enumerate(cert_data["boxes"], 1):
    z = acb(box["center"][0], box["center"][1])
    for _ in range(10):
        fv, dfv = Z_and_Zp(z)
        step = fv / dfv
        z = (z - step).mid()
        if float(abs(step).upper()) < 1e-22:
            break
    fv, dfv = Z_and_Zp(z)
    assert float(abs(fv).upper()) < 1e-13, f"Zero #{idx} did not refine: |Z|={abs(fv)}"
    if idx in (1, 46):
        h = arb(10) ** (-18)
        fp, _ = Z_and_Zp(z + h)
        fm, _ = Z_and_Zp(z - h)
        fd = (fp - fm) / (2 * h)
        rel = float((abs(fd - dfv) / abs(dfv)).upper())
        print(f"  C0e zero #{idx} ({z.real.str(10, radius=False)}+{z.imag.str(10, radius=False)}i): |Z'| fd rel err = {rel:.2e}", flush=True)
        if rel >= 1e-15:
            c0e_ok = False
    # residue of a(2) / (rho * 2^rho * Z'(rho))
    coeff = arb(a2) / (z * (acb(2) ** z) * dfv)
    residues.append((idx, complex(float(z.real.mid()), float(z.imag.mid())), complex(float(coeff.real.mid()), float(coeff.imag.mid()))))
assert c0e_ok
results["controls"]["C0e"] = {"pass": c0e_ok}

xs_cmp = []
m_norm = []
p51_norm = []
p1_norm = []
sign_agree_51 = 0
for c in cp_out_leech:
    x = c["x"]
    if 100.0 <= x <= X_LEECH:
        lx = math.log(x)
        # M_51(x) / S(x): work in log-scaled amplitude to avoid float64 overflow (x^13 ~ 1e58 ok in float64)
        s_val = c["S"]
        m_val = c["M"]
        tot51 = 0.0
        tot1 = 0.0
        for idx, rho, coeff in residues:
            # 2 * Re(coeff * exp(rho * lx))
            term = 2.0 * (coeff * complex(math.exp(rho.real * lx)) * complex(math.cos(rho.imag * lx), math.sin(rho.imag * lx))).real
            tot51 += term
            if idx == 1:
                tot1 = term
        xs_cmp.append(x)
        m_norm.append(m_val / s_val)
        p51_norm.append(tot51 / s_val)
        p1_norm.append(tot1 / s_val)
        if (m_val > 0 and tot51 > 0) or (m_val < 0 and tot51 < 0):
            sign_agree_51 += 1

r_51 = pearson_r(m_norm, p51_norm)
r_1 = pearson_r(m_norm, p1_norm)
h3_pass = (r_51 > 0.5)
max_R_leech_dec = max(c["R"] for c in cp_out_leech if 3000.0 <= c["x"] <= 30_000.0)
print(f"  Perron [100, 3e4] ({len(xs_cmp)} pts): r(M, M_51)={r_51:.4f} (sign agree {sign_agree_51}/{len(xs_cmp)}), r(M, M_1)={r_1:.4f} -> H3={h3_pass}", flush=True)

results["lattices"]["Leech"] = {
    "X": X_LEECH, "elements": count, "zeros_m": zeros_leech,
    "sign_changes": sign_changes, "S_slope_100_3e4": l_s_slope, "env_M_slope_100_3e4": l_env_slope,
    "R_final": cp_out_leech[-1]["R"], "max_R_3e3_3e4": max_R_leech_dec,
    "M_final_arb": M_arb.str(20), "S_final_arb": S_arb.str(20),
    "f15_rel_err_1e4": err_leech_1e4, "max_arb_rel_rad": max_rel_rad_leech,
    "perron_r_51": r_51, "perron_r_1": r_1, "perron_sign_agree_51": f"{sign_agree_51}/{len(xs_cmp)}",
    "checkpoints": cp_out_leech,
}
results["H3_pass"] = h3_pass

# ==================== 5. H4: max R on [1e4, 1e5] ====================
h4_pass = results["lattices"]["A1^24"]["max_R_1e4_1e5"] > results["lattices"]["E8"]["max_R_1e4_1e5"]
results["H4_pass"] = h4_pass
results["elapsed_sec"] = round(time.time() - t_start, 2)

with open(os.path.join(OUT_DIR, "f22_results.json"), "w") as f:
    json.dump(results, f, indent=2)

print(f"\n=== SUMMARY (elapsed {results['elapsed_sec']}s) ===", flush=True)
print(f"  H0 controls: 5/5 passed (max Arb rel rad = {max_rel_rad_all:.2e})", flush=True)
print(f"  H1 (E8 env slope in [3.3,3.7] & R(1e6)<0.01): {h1_pass if 'h1_pass' in locals() else e8_h1}", flush=True)
print(f"  H2 (Leech sign_changes >= 10): {h2_pass} ({sign_changes})", flush=True)
print(f"  H3 (Perron 51-zero r > 0.5): {h3_pass} (r_51={r_51:.4f}, r_1={r_1:.4f})", flush=True)
print(f"  H4 (max R A1^24 > E8 on [1e4,1e5]): {h4_pass} ({results['lattices']['A1^24']['max_R_1e4_1e5']:.4e} vs {results['lattices']['E8']['max_R_1e4_1e5']:.4e})", flush=True)
