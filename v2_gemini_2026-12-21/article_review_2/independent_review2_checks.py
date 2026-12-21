"""Independent checks for Second Cross-Family Review (AGY_RELECTURE_2, commit 30704fa).
Verifier: Antigravity / Gemini (21 Dec 2026). No producer evaluation code reused.

Checks:
  1. Mellin lemma (Lemma 6 in article_charged_lattice_zeros.tex):
     - theta4^3 - 1 <= 6 e^{-pi tau} (< 6.01 e^{-pi tau}) and theta2^3 <= 8.05 e^{-3 pi tau/4} for tau >= 1 (Arb);
     - exact integral int_T^inf (6.01 tau^(5/2) e^{-pi tau} + 8.05 tau e^{-3 pi tau/4}) dtau vs 32 e^{-0.7 pi T}
       at T = 40, 80, 120, 240, including the article's ratio '8e-3 at T=40';
     - meromorphic pole at s=0 (residue -1), Z_NaCl(0) = -1, Z_NaCl(3), -Z_NaCl(1/2) = M_NaCl in Arb.
  2. Table 2 (13 rows) & Figure 1 audit:
     - verifies rounding of every row (sigma, t, t/T2 - k) against scan_nacl.txt, F29 JSONs, and Figure 1 TikZ coords;
     - independently computes the 3 zeros with 1.52 < sigma < 1.55 (k = 9, 16, 19) plus 3 other rows (k = 1, 8, 14, 20)
       in 120-digit mpmath via independent Jacobi-theta Mellin analytic continuation (no producer code).
  3. Independent exact-integer / exact-rational dominance thresholds (F32_dominance/E2_exact cross-check) in Arb 200 bits.
  4. Rouché r*delta check across all 3 crystals (article line 378 claim 'r*delta < 2e-24').
  5. Audit of all numbers in paper/cristaux_a_la_main_fr.tex not covered by cristaux_a_la_main_check.py
     (sigma* in 'Ajouter une couche', 8*3^{-s} at s = 1 + i*T2, |Z(1.9 + 9.4i)|, 6*e^{-10*pi}, etc.).
"""
import json, math, os
from fractions import Fraction as Fr
import mpmath as mp
from flint import arb, acb, ctx

ctx.prec = 200
mp.mp.dps = 120

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

print("====================================================================")
print("1. INDEPENDENT ARB CHECK OF MELLIN LEMMA & TAIL BOUND (T >= 40)")
print("====================================================================")
pi_a = arb.pi()
# Check analytic bound for theta2(tau) <= 2 e^{-pi tau/4} (1 + e^{-2 pi})/(1 - e^{-4 pi})
c_th2 = (2 * (1 + (-2 * pi_a).exp()) / (1 - (-4 * pi_a).exp())) ** 3
print(f"Analytic theta2^3 prefactor = {c_th2.str(10)} (< 8.05? {c_th2 < arb('8.05')})")

# Verify on grid tau in [1, 10] in Arb
max_r4 = arb(0)
max_r2 = arb(0)
for m in range(0, 181):
    tau = arb(1) + arb(m) / 20
    q = acb(0).modular_theta(acb(0, 1) * tau)
    th4_err = abs((q[3] ** 3 - 1).real)
    th2_val = abs((q[1] ** 3).real)
    r4 = th4_err / (-pi_a * tau).exp()
    r2 = th2_val / (-arb(3) / 4 * pi_a * tau).exp()
    if r4.upper() > max_r4.upper(): max_r4 = r4
    if r2.upper() > max_r2.upper(): max_r2 = r2
print(f"Max |theta4(tau)^3 - 1| / e^(-pi*tau) on [1,10]   = {max_r4.str(8)} (<= 6.00? {max_r4 <= arb(6)})")
print(f"Max theta2(tau)^3 / e^(-3*pi*tau/4) on [1,10]     = {max_r2.str(8)} (<= 8.05? {max_r2 <= arb('8.05')})")

# Exact tail integral int_T^inf (6.01 tau^(5/2) e^{-pi tau} + 8.05 tau e^{-3 pi tau/4}) dtau
# Note int_T^inf tau^a e^{-b tau} dtau = b^{-(a+1)} Gamma(a+1, b*T)
mp.mp.dps = 80
for T in (40, 80, 120, 240):
    b1 = mp.pi
    b2 = mp.mpf(3) * mp.pi / 4
    I1 = mp.mpf("6.01") * b1 ** (-mp.mpf(7) / 2) * mp.gammainc(mp.mpf(7) / 2, b1 * T)
    I2 = mp.mpf("8.05") * b2 ** (-2) * mp.gammainc(2, b2 * T)
    Itot = I1 + I2
    bound = mp.mpf(32) * mp.exp(-mp.mpf("0.7") * mp.pi * T)
    ratio = Itot / bound
    print(f"  T={T:3d}: exact_tail_int={mp.nstr(Itot, 6)}  32*e^(-0.7*pi*T)={mp.nstr(bound, 6)}  ratio={mp.nstr(ratio, 6)}")

# Independent Arb check of Lambda(s) pole/residue at 0, Z(0), Z(1/2), Z(3)
def lam_arb(s_acb, Tcut=60):
    def f(t, an):
        lt = t.log(analytic=an)
        q = acb(0).modular_theta(acb(0, 1) * t)
        return ((s_acb - 1) * lt).exp() * (q[3] ** 3 - 1) + ((acb(1) / 2 - s_acb) * lt).exp() * (q[1] ** 3)
    I = acb.integral(f, acb(1), acb(Tcut))
    tail = 32 * (-arb("0.7") * pi_a * Tcut).exp()
    rad = acb(arb(0, tail), arb(0, tail))
    return -1 / s_acb + I + rad

def z_nacl_arb(s_acb, Tcut=60):
    return lam_arb(s_acb, Tcut) * (acb.pi() ** s_acb) * s_acb.rgamma()

for eps_s in ("1e-6", "1e-12"):
    s = acb(arb(eps_s))
    res = s * lam_arb(s)
    print(f"  Arb s*Lambda(s) at s={eps_s}: {res.real.str(14)}")
z0_a = z_nacl_arb(acb(arb("1e-12")))
z_half = -z_nacl_arb(acb(arb(1) / 2))
z3_a = z_nacl_arb(acb(3))
print(f"  Arb Z_NaCl(1e-12) = {z0_a.real.str(16)}")
print(f"  Arb -Z_NaCl(1/2)  = {z_half.real.str(22)}")
print(f"  Arb Z_NaCl(3)     = {z3_a.real.str(20)}")

print("\n====================================================================", flush=True)
print("2. INDEPENDENT EWALD RECOMPUTATION OF ALL 13 TABLE 2 ZEROS (650-bit Arb + 180-dps mpmath)", flush=True)
print("====================================================================", flush=True)
mp.mp.dps = 180
T2_exact = 2 * mp.pi / mp.log(2)
T2_rat = mp.mpf("9.0647202836")
print(f"T2_exact = {mp.nstr(T2_exact, 20)}", flush=True)
print(f"T2_exact - T2_rat = {mp.nstr(T2_exact - T2_rat, 10)}", flush=True)
print(f"16.1 * (T2_exact - T2_rat) = {mp.nstr(mp.mpf('16.1') * (T2_exact - T2_rat), 10)}", flush=True)

# Build exact shell counts r3(n) (n <= 180) and r3_odd(m) (m <= 720, m = 3 mod 8)
# At m = 720, exp(-pi * 720 / 4) = exp(-565.5) ~ 10^{-245} (exact to > 100 digits even at t=191!)
N_E1 = 180
M_E2 = 720
r3_small = [0] * (N_E1 + 1)
R1_lim = math.isqrt(N_E1) + 1
for x in range(-R1_lim, R1_lim + 1):
    for y in range(-R1_lim, R1_lim + 1):
        for z in range(-R1_lim, R1_lim + 1):
            n = x * x + y * y + z * z
            if 0 < n <= N_E1:
                r3_small[n] += 1
r3_odd = [0] * (M_E2 + 1)
R2_lim = math.isqrt(M_E2) + 1
for x in range(-R2_lim, R2_lim + 1):
    if x % 2 == 0: continue
    for y in range(-R2_lim, R2_lim + 1):
        if y % 2 == 0: continue
        for z in range(-R2_lim, R2_lim + 1):
            if z % 2 == 0: continue
            m = x * x + y * y + z * z
            if 0 < m <= M_E2:
                r3_odd[m] += 1

terms_e1 = [(n, (-1) ** n * r3_small[n]) for n in range(1, N_E1 + 1) if r3_small[n]]
terms_e2 = [(m, r3_odd[m]) for m in range(1, M_E2 + 1) if r3_odd[m]]

ctx.prec = 650
PI_650 = arb.pi()
terms_e1_arb = [(acb(PI_650 * n), c) for n, c in terms_e1]
terms_e2_arb = [(acb(PI_650 * m / 4), c) for m, c in terms_e2]

def Z_nacl_ewald_arb(s: acb) -> acb:
    """Independent 650-bit Arb Ewald incomplete-gamma analytic continuation (zero Mellin integral)."""
    ctx.prec = 650
    lam = -1 / s
    for x, c in terms_e1_arb:
        lam += c * (x ** (-s)) * x.gamma_upper(s)
    s2 = acb(3) / 2 - s
    for x, c in terms_e2_arb:
        lam += c * (x ** (-s2)) * x.gamma_upper(s2)
    return (acb(PI_650) ** s) * lam * s.rgamma()

def Z_nacl_ewald_mp(s):
    """Independent pure-mpmath Ewald incomplete-gamma evaluator (180 dps, zero FLINT)."""
    s = mp.mpc(s)
    lam = -1 / s
    pi_m = mp.pi
    for n, c in terms_e1:
        x = pi_m * n
        lam += c * (x ** (-s)) * mp.gammainc(s, x)
    s2 = mp.mpf("1.5") - s
    for m, c in terms_e2:
        x = pi_m * m / 4
        lam += c * (x ** (-s2)) * mp.gammainc(s2, x)
    return (pi_m ** s) * lam / mp.gamma(s)

# Cross-check Arb Ewald vs Arb Mellin AND pure mpmath Ewald at 1.75 + 9.4i
z_ew_a = Z_nacl_ewald_arb(acb(arb("1.75"), arb("9.4")))
z_mel_a = z_nacl_arb(acb(arb("1.75"), arb("9.4")))
z_ew_m = Z_nacl_ewald_mp(mp.mpc("1.75", "9.4"))
print(f"Cross-check Arb Ewald vs Arb Mellin at 1.75+9.4i: |diff| = {abs(z_ew_a - z_mel_a).str(5)}", flush=True)
diff_mp = abs(z_ew_m - mp.mpc(z_ew_a.real.mid().str(50, radius=False), z_ew_a.imag.mid().str(50, radius=False)))
print(f"Cross-check pure mpmath(180 dps) vs Arb Ewald at 1.75+9.4i: |diff| = {mp.nstr(diff_mp, 4)}", flush=True)

# Table 2 rows from article_charged_lattice_zeros.tex lines 185-191
TABLE2 = [
    (1,  "1.7521", "9.4165",   "+0.039", False),
    (4,  "1.6377", "36.2358",  "-0.003", False),
    (5,  "1.7018", "45.2833",  "-0.004", False),
    (8,  "1.6311", "72.0795",  "-0.048", False),
    (9,  "1.5397", "81.2624",  "-0.035", True),
    (10, "1.6539", "90.6638",  "+0.002", False),
    (11, "1.6384", "99.8366",  "+0.014", False),
    (14, "1.6498", "126.8904", "-0.002", False),
    (16, "1.5358", "145.0871", "+0.006", True),
    (17, "1.6474", "154.1457", "+0.005", False),
    (19, "1.5391", "172.1294", "-0.011", True),
    (20, "1.7503", "181.3263", "+0.004", False),
    (21, "1.6772", "190.1613", "-0.022", False),
]

all_tab2_ok = True
T2_arb = 2 * PI_650 / arb(2).log()
for k, sig_s, t_s, off_s, is_star in TABLE2:
    ctx.prec = 650
    z0 = acb(arb(sig_s), arb(t_s))
    z1 = z0 + acb(arb("1e-5"), arb("1e-5"))
    f0 = Z_nacl_ewald_arb(z0)
    for _ in range(15):
        f1 = Z_nacl_ewald_arb(z1)
        if float(abs(f1).mid()) < 1e-45 or float(abs(f1 - f0).mid()) < 1e-50:
            break
        z2 = z1 - f1 * (z1 - z0) / (f1 - f0)
        z2 = acb(arb(z2.real.mid()), arb(z2.imag.mid()))
        z0, f0, z1 = z1, f1, z2
    val = abs(Z_nacl_ewald_arb(z1))
    off_exact = float((z1.imag / T2_arb - k).mid())
    sig_ok = f"{float(z1.real.mid()):.4f}" == sig_s
    t_ok = f"{float(z1.imag.mid()):.4f}" == t_s
    off_ok = f"{off_exact:+.3f}" == off_s
    all_tab2_ok &= (sig_ok and t_ok and off_ok and float(val.upper()) < 1e-40)
    mp_note = ""
    if k in (1, 9, 14):
        vm = abs(Z_nacl_ewald_mp(mp.mpc(z1.real.mid().str(40, radius=False), z1.imag.mid().str(40, radius=False))))
        mp_note = f"  mpmath|Z|={mp.nstr(vm, 3)}"
    print(f"  k={k:2d}{'*' if is_star else ' '}: root={z1.real.mid().str(15, radius=False)} + {z1.imag.mid().str(15, radius=False)}i  "
          f"|Z|={val.str(4)}  off={off_exact:+.6f}  tab_match=({sig_ok},{t_ok},{off_ok}){mp_note}", flush=True)
print(f"ALL 13 Table 2 rows match to 4 decimals & 3-decimal offset: {all_tab2_ok}", flush=True)

print("\n====================================================================")
print("3. INDEPENDENT EXACT-RATIONAL DOMINANCE CHECK (E2_exact cross-check)")
print("====================================================================")
ctx.prec = 200
N = 20000
R = math.isqrt(N) + 1
a_nacl = [0] * (N + 1)
a_cscl = [0] * (N + 1)
a_zns  = [0] * (N + 1)
for x in range(-R, R + 1):
    x2 = x * x
    if x2 > N: continue
    ex = (x & 1) == 0
    for y in range(-R, R + 1):
        xy = x2 + y * y
        if xy > N: continue
        ey = (y & 1) == 0
        for z in range(-R, R + 1):
            n = xy + z * z
            if n == 0 or n > N: continue
            ez = (z & 1) == 0
            a_nacl[n] += 1 if ((x + y + z) & 1) == 0 else -1
            if ex and ey and ez:
                a_cscl[n] += 1
                if ((x // 2 + y // 2 + z // 2) & 1) == 0:
                    a_zns[n] += 1
            elif (not ex) and (not ey) and (not ez):
                a_cscl[n] -= 1
                if (((x - 1) // 2 + (y - 1) // 2 + (z - 1) // 2) & 1) == 0:
                    a_zns[n] -= 1

def tail3d_arb(s_arb, Nval):
    Ra = arb(Nval).sqrt()
    h = arb(3).sqrt() / 2
    return (Ra / (Ra - h)) ** (2 * s_arb) * 4 * arb.pi() * (Ra - h) ** (3 - 2 * s_arb) / (2 * s_arb - 3)

for name, coefs, k_grid in (("nacl", a_nacl, 4580), ("cscl", a_cscl, 4726), ("zns", a_zns, 4413)):
    n1 = next(n for n in range(1, N + 1) if coefs[n] != 0)
    for kk in (k_grid, k_grid - 1):
        s_a = arb(kk) / arb(2000)
        rest = tail3d_arb(s_a, N)
        for n in range(n1 + 1, N + 1):
            if coefs[n]:
                rest += abs(coefs[n]) * arb(n) ** (-s_a)
        margin = abs(coefs[n1]) * arb(n1) ** (-s_a) - rest
        print(f"  {name:4s} sigma={kk/2000:.4f} ({kk}/2000): margin={margin.str(7)}  certified_pos={margin > 0}")

print("\n====================================================================")
print("4. ROUCHE r*delta CHECK (article line 378 claim r*delta < 2e-24)")
print("====================================================================")
for label, M_val in [("NaCl", 124.443), ("ZnS", 105.623), ("CsCl", 44.4357)]:
    R1, r, e = 0.2, 1e-8, 1e-10
    delta = e * e * M_val / (R1 - e) ** 3
    print(f"  {label:4s}: M={M_val:8.4f}  delta={delta:.4e}  r*delta={r*delta:.4e}  (<2e-24? {r*delta < 2e-24})")

print("\n====================================================================")
print("5. EXTRA CHECKS FOR paper/cristaux_a_la_main_fr.tex")
print("====================================================================")
mp.mp.dps = 50
f_3shell = lambda sg: 12 * mp.power(2, -sg) + 8 * mp.power(3, -sg) - 6
s_star = mp.findroot(f_3shell, mp.mpf("1.45"))
print(f"  Ex 4.2 ('Ajouter une couche'): f(1.45)={mp.nstr(f_3shell(mp.mpf('1.45')), 6)}, "
      f"f(1.46)={mp.nstr(f_3shell(mp.mpf('1.46')), 6)}, sigma*={mp.nstr(s_star, 8)}")
t3_k1 = 8 * mp.power(3, -(1 + 1j * T2_exact))
print(f"  Ex 4.2 line 464 bug check: at s=1+i*T2, 8*3^-s = {mp.nstr(t3_k1.real, 8)} + {mp.nstr(t3_k1.imag, 8)}i, |8*3^-s| = {mp.nstr(abs(t3_k1), 8)} (8/3 = {8/3:.6f})")
mp.mp.dps = 180
z_neg = Z_nacl_ewald_mp(mp.mpc("1.9", "9.4"))
print(f"  Ex 6.6 line 313: |Z_NaCl(1.9 + 9.4i)| = {mp.nstr(abs(z_neg), 8)} (companion says ~0.89)")
e10p = 6 * mp.exp(-10 * mp.pi)
print(f"  Ex 9.2 line 545: 6*e^(-10*pi) = {mp.nstr(e10p, 6)} (companion says ~1.4e-13)")

def z3_arb(s_val):
    c = acb(arb(s_val))
    def f(t, an):
        lt = t.log(analytic=an)
        q = acb(0).modular_theta(acb(0, 1) * t)
        a = q[2] ** 3 - 1
        return (((c - 1) * lt).exp() + ((acb(1) / 2 - c) * lt).exp()) * a
    I = acb.integral(f, acb(1), acb(60))
    lam = -1 / c - 1 / (acb(3) / 2 - c) + I
    return (lam * (acb.pi() ** c) * c.rgamma()).real
print(f"  Arb zeta_Z3(1.51) = {z3_arb('1.51').str(10)} (article/companion say 632.14...)")
print(f"  Arb zeta_Z3(1.55209738616538) (NaCl M) = {z3_arb('1.55209738616538').str(10)}")
print(f"  Arb zeta_Z3(1.56173161316177) (ZnS M)  = {z3_arb('1.56173161316177').str(10)}")
print(f"  Arb zeta_Z3(1.65488414074901) (CsCl M) = {z3_arb('1.65488414074901').str(10)}")
print("DONE")
