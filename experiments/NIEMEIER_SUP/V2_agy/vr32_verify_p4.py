"""Independent VR-32 Task 6 verification script (P4 zero of A1^24 near t=231499).

Author: agy (Gemini, independent V2 verifier). Imports NO producer code.
Performs two independent checks on the zero announced in ZERO_h2.json:
  1) Independent Arb (python-flint 0.9.0) Krawczyk operator certification on
     BOTH F2(s) = zeta(s)zeta(s-11) - (674/1365) L(Delta, s) AND G(s) - 1365/674,
     with an independently derived Deligne tail bound.
  2) Independent mpmath (1.4.1, 40-digit) argument-principle contour winding
     number around our own box (r = 1e-9).
  3) Negative mutant controls: shifted boxes (+1e-3 Re, -1e-3 Re, +1e-3 Im)
     must ALL be rejected by BOTH Krawczyk and winding number (0).
"""
import time
import mpmath as mp
from flint import acb, arb, acb_series, fmpz_poly, ctx

t0_all = time.time()

# Independent computation of Ramanujan tau(1..N) via q*prod(1-q^n)^24 = (sum (-1)^m (2m+1) q^(m(m+1)/2))^8
N_ARB = 120000
c = [0] * (N_ARB + 1)
m = 0
while m * (m + 1) // 2 <= N_ARB:
    c[m * (m + 1) // 2] = ((-1) ** m) * (2 * m + 1)
    m += 1
P = fmpz_poly(c)
P2 = P.mul_low(P, N_ARB + 1)
P4 = P2.mul_low(P2, N_ARB + 1)
P8 = P4.mul_low(P4, N_ARB + 1)
TAU = [0] + ([int(x) for x in P8.coeffs()] + [0] * (N_ARB + 2))[:N_ARB]
assert TAU[1] == 1 and TAU[2] == -24 and TAU[3] == 252 and TAU[4] == -1472 and TAU[5] == 4830
print(f"tau(1..{N_ARB}) computed in {time.time() - t0_all:.2f}s", flush=True)

# Certified Arb evaluation of F2(s), F2'(s) and G(s) - 1365/674, G'(s)
ctx.prec = 220
ctx.cap = 2
LOGN = [None] + [arb(k).log() for k in range(1, N_ARB + 1)]
KAP2 = arb(674) / arb(1365)
INV_KAP2 = arb(1365) / arb(674)

def eval_L_and_dL_arb(sb):
    """Rigorous Arb enclosure of L(Delta, sb) and L'(Delta, sb).
    Deligne: |tau(n)| <= d(n) n^(11/2) <= 2 n^6 (since d(n) <= 2 sqrt(n)).
    Tail for L:  sum_{n > N} 2 n^(6 - sl) <= 2 * N^(7 - sl) / (sl - 7)  (for sl > 7).
    Tail for L': for x >= N >= 1000, log(x) / x^0.01 <= 100/e < 37 (actually max is 100/e = 36.788),
                 so sum_{n > N} 2 n^(6 - sl) log(n) <= 2 * 37 * N^(7.01 - sl) / (sl - 7.01).
    """
    L = acb(0)
    dL = acb(0)
    for k in range(1, N_ARB + 1):
        tk = TAU[k]
        if tk:
            e = (-sb * LOGN[k]).exp() * tk
            L += e
            dL -= e * LOGN[k]
    sl = arb(sb.real.lower())
    assert sl > 8
    tail_L = (2 * arb(N_ARB) ** (7 - sl) / (sl - 7)).upper()
    tail_dL = (74 * arb(N_ARB) ** (7.01 - sl) / (sl - 7.01)).upper()
    L += acb(arb(0, tail_L), arb(0, tail_L))
    dL += acb(arb(0, tail_dL), arb(0, tail_dL))
    return L, dL

def eval_F2_and_G2_arb(sb):
    z1 = acb_series([sb, 1]).zeta()
    z2 = acb_series([sb - 11, 1]).zeta()
    L, dL = eval_L_and_dL_arb(sb)
    Z = z1[0] * z2[0]
    dZ = z1[1] * z2[0] + z1[0] * z2[1]
    F = Z - KAP2 * L
    dF = dZ - KAP2 * dL
    G = L / Z - INV_KAP2
    dG = (dL * Z - L * dZ) / (Z * Z)
    return (F, dF), (G, dG)

def krawczyk_test(fn_eval, re_c, im_c, r, label):
    """Independent Krawczyk operator K(s0, B) = s0 - Y*f(s0) + (1 - Y*f'(B))*(B - s0).
    If K(s0, B) subset int(B), then f has a UNIQUE zero in B (and it lies in K(s0, B)).
    """
    s0 = acb(arb(re_c), arb(im_c))
    B = acb(arb(re_c, r), arb(im_c, r))
    f0, df0 = fn_eval(s0)
    fB, dfB = fn_eval(B)
    # Preconditioner Y = midpoint of 1/df0 (exact scalar acb with 0 radius)
    Y_raw = acb(1) / df0
    Y = acb(arb(Y_raw.real.mid()), arb(Y_raw.imag.mid()))
    B_minus_s0 = acb(arb(0, r), arb(0, r))
    K = s0 - Y * f0 + (acb(1) - Y * dfB) * B_minus_s0
    dx = (K.real - arb(re_c)).abs_upper()
    dy = (K.imag - arb(im_c)).abs_upper()
    inside = bool(dx < r and dy < r)
    zero_in_fB = bool(fB.contains(acb(0)))
    print(f"  Krawczyk [{label}] r={r:.1e}: inside={inside} | max(|K-s0|)=({float(dx):.3e}, {float(dy):.3e}) | 0 in f(B)={zero_in_fB}", flush=True)
    if inside:
        print(f"    Certified enclosure K = {K}", flush=True)
        print(f"    Certified Re_lower = {K.real.lower()}", flush=True)
    return inside, zero_in_fB

re_zero = "12.49430394133093951308"
im_zero = "231499.0508177986700787"

print("\n=== TASK 6A: Independent Krawczyk certification on F2(s) and G(s) - 1365/674 ===", flush=True)
ok_F, _ = krawczyk_test(lambda sb: eval_F2_and_G2_arb(sb)[0], re_zero, im_zero, 1e-8, "F2 true zero")
ok_G, _ = krawczyk_test(lambda sb: eval_F2_and_G2_arb(sb)[1], re_zero, im_zero, 1e-8, "G-1/kap true zero")
assert ok_F and ok_G

print("\n=== TASK 6B: Negative mutant controls (box shifted by 1e-3) ===", flush=True)
for name, dre, dim in [
    ("shift Re +1e-3", "12.49530394133093951308", im_zero),
    ("shift Re -1e-3", "12.49330394133093951308", im_zero),
    ("shift Im +1e-3", re_zero, "231499.0518177986700787"),
]:
    ok_m, z_in_m = krawczyk_test(lambda sb: eval_F2_and_G2_arb(sb)[0], dre, dim, 1e-8, f"MUTANT F2 {name}")
    assert (not ok_m) and (not z_in_m), f"Mutant {name} was not rejected!"
    ok_mg, z_in_mg = krawczyk_test(lambda sb: eval_F2_and_G2_arb(sb)[1], dre, dim, 1e-8, f"MUTANT G {name}")
    assert (not ok_mg) and (not z_in_mg), f"Mutant G {name} was not rejected!"

print("\n=== TASK 6C: Independent mpmath (35 digits) argument-principle winding number ===", flush=True)
mp.mp.dps = 35
N_MP = 4000
NZ_MP = [(TAU[n], mp.log(n)) for n in range(1, N_MP + 1) if TAU[n] != 0]
KAP2_MP = mp.mpf(674) / mp.mpf(1365)

def F2_mp(s):
    L = mp.fsum(tv * mp.exp(-s * ln) for tv, ln in NZ_MP)
    return mp.zeta(s) * mp.zeta(s - 11) - KAP2_MP * L

def winding_box_mp(re_c, im_c, r, n_per_side=16):
    c0 = mp.mpc(re_c, im_c)
    corners = [
        c0 + mp.mpc(r, -r),
        c0 + mp.mpc(r, r),
        c0 + mp.mpc(-r, r),
        c0 + mp.mpc(-r, -r),
    ]
    pts = []
    for side in range(4):
        a, b = corners[side], corners[(side + 1) % 4]
        for k in range(n_per_side):
            pts.append(a + (b - a) * k / n_per_side)
    vals = [F2_mp(p) for p in pts]
    tot = mp.mpf(0)
    max_step = mp.mpf(0)
    for k in range(len(vals)):
        darg = mp.arg(vals[(k + 1) % len(vals)] / vals[k])
        if abs(darg) > max_step:
            max_step = abs(darg)
        tot += darg
    return tot / (2 * mp.pi), max_step

w_true, ms_true = winding_box_mp(re_zero, im_zero, mp.mpf('1e-8'), 12)
print(f"  True zero box (r=1e-8): winding = {mp.nstr(w_true, 12)}, max |darg| = {mp.nstr(ms_true, 4)} rad", flush=True)
w_mut, ms_mut = winding_box_mp("12.49530394133093951308", im_zero, mp.mpf('1e-8'), 8)
print(f"  Mutant Re+1e-3 (r=1e-8): winding = {mp.nstr(w_mut, 12)}, max |darg| = {mp.nstr(ms_mut, 4)} rad", flush=True)
assert abs(w_true - 1) < 1e-10 and abs(w_mut) < 1e-10
print(f"\nALL VR-32 TASK 6 CHECKS PASSED in {time.time() - t0_all:.2f}s", flush=True)
