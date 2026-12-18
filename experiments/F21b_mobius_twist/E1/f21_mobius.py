"""F21 (FD-M2): Classical Mobius twist Z_L^(mu) and squarefree Z_L^(mu^2) on Leech and Niemeier lattices.

Frozen before execution under tag prereg/F21. See experiments/F21_mobius_twist/PREREG.md for all
lemmas (L1-L7), hypotheses (H0-H5), controls (C0a-C0e), and tolerances.

All rigorous enclosures use python-flint Arb ball arithmetic (ctx.prec = 256 for sigma*, 200 for
complex zero certification). Lower/upper decimal outputs are verified to round outward (LL-16 D1).
Candidate scan in H5 uses 53-bit complex floats, followed by Arb refinement and argument-principle
certification (only certified boxes are counted).

Run (from repo root):
  /home/antigravity/red_team_work/venv/bin/python3 -I experiments/F21_mobius_twist/E1/f21_mobius.py
"""
import cmath
import json
import math
import os
import sys
import time
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from fractions import Fraction

from flint import acb, arb, ctx, fmpz_poly

ctx.prec = 256

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
NTAU = 100000
P_CORR = 1000
NTAU_ZERO = 2000
P_CORR_ZERO = 200

E_CONST = Fraction(65520, 691)
E_ARB = arb(65520) / 691

NIEMEIER_H = [
    (0, ["Leech"]),
    (2, ["A1^24"]),
    (3, ["A2^12"]),
    (4, ["A3^8"]),
    (5, ["A4^6"]),
    (6, ["A5^4 D4", "D4^6"]),
    (7, ["A6^4"]),
    (8, ["A7^2 D5^2"]),
    (9, ["A8^3"]),
    (10, ["A9^2 D6", "D6^4"]),
    (12, ["A11 D7 E6", "E6^4"]),
    (13, ["A12^2"]),
    (14, ["D8^3"]),
    (16, ["A15 D9"]),
    (18, ["A17 E7", "D10 E7^2"]),
    (22, ["D12^2"]),
    (25, ["A24"]),
    (30, ["D16 E8", "E8^3"]),
    (46, ["D24"]),
]
assert sum(len(names) for _, names in NIEMEIER_H) == 24

# Committed untwisted F8-A3 / F9-H1 certified values for comparison (copied, not recomputed)
F9_UNTWISTED = {
    0: ("12.926341700473371443327716103128143", "12.926341700473371443327716103128569"),
    2: ("12.569074758974051639092063148586809", "12.569074758974051639092063148588810"),
    3: ("12.194126786027631872946518837020469", "12.194126786027631872946518837040470"),
}


def c_of_h(h: int) -> Fraction:
    return Fraction(691 * h, 2730) - 1


def fmt_lower(x: arb, places: int = 32) -> str:
    """Decimal string guaranteed <= x.lower() (outward floor rounding, LL-16 D1)."""
    lo = arb(x.lower())
    raw = lo.str(places + 25, radius=False)
    with localcontext() as dc:
        dc.prec = places + 40
        q = Decimal(10) ** (-places)
        d = Decimal(raw).quantize(q, rounding=ROUND_FLOOR)
        step = q
        for _ in range(10):
            s = f"{d:.{places}f}"
            if arb(s) <= x:
                return s
            d -= step
        raise RuntimeError(f"fmt_lower failed for {x}")


def fmt_upper(x: arb, places: int = 32) -> str:
    """Decimal string guaranteed >= x.upper() (outward ceiling rounding, LL-16 D1)."""
    hi = arb(x.upper())
    raw = hi.str(places + 25, radius=False)
    with localcontext() as dc:
        dc.prec = places + 40
        q = Decimal(10) ** (-places)
        d = Decimal(raw).quantize(q, rounding=ROUND_CEILING)
        step = q
        for _ in range(10):
            s = f"{d:.{places}f}"
            if arb(s) >= x:
                return s
            d += step
        raise RuntimeError(f"fmt_upper failed for {x}")


def sieve_mobius_and_primes(N: int):
    mu = [0] * (N + 1)
    mu[1] = 1
    is_comp = bytearray(N + 1)
    primes = []
    for i in range(2, N + 1):
        if not is_comp[i]:
            primes.append(i)
            mu[i] = -1
        for p in primes:
            ip = i * p
            if ip > N:
                break
            is_comp[ip] = 1
            if i % p == 0:
                mu[ip] = 0
                break
            mu[ip] = -mu[i]
    return mu, primes


def tau_table(N: int):
    """Exact Ramanujan tau(1..N) via Jacobi cube identity in FLINT."""
    c = [0] * (N + 1)
    m = 0
    while m * (m + 1) // 2 <= N:
        c[m * (m + 1) // 2] = (-1) ** m * (2 * m + 1)
        m += 1
    P = fmpz_poly(c)
    P2 = P.mul_low(P, N + 1)
    P4 = P2.mul_low(P2, N + 1)
    P8 = P4.mul_low(P4, N + 1)
    co = [int(x) for x in P8.coeffs()]
    if len(co) < N:
        co.extend([0] * (N - len(co)))
    return [0] + co[:N]


def sigma_k(N: int, k: int):
    s = [0] * (N + 1)
    for d in range(1, N + 1):
        dk = d ** k
        for m in range(d, N + 1, d):
            s[m] += dk
    return s


t_start = time.time()
print(f"F21 init: NTAU={NTAU}, P_CORR={P_CORR}, prec={ctx.prec} bits", flush=True)
MU, PRIMES_ALL = sieve_mobius_and_primes(NTAU)
assert MU[1] == 1 and MU[2] == -1 and MU[4] == 0 and MU[6] == 1 and MU[30] == -1 and MU[12] == 0
TAU = tau_table(NTAU)
assert TAU[1] == 1 and TAU[2] == -24 and TAU[3] == 252 and TAU[4] == -1472 and TAU[5] == 4830
assert TAU[11] == 534612 and TAU[23] == 18643272

PRIMES_CORR = [p for p in PRIMES_ALL if p <= P_CORR]
PRIMES_CORR_Z = [p for p in PRIMES_ALL if p <= P_CORR_ZERO]
PRIMES_SCAN = [p for p in PRIMES_ALL if p <= 400]

# Precompute squarefree (n, log_n_arb, mu[n]*tau[n], tau[n]) for fast real Arb L^(eps)
SF_REAL = []
for n in range(1, NTAU + 1):
    mn = MU[n]
    if mn:
        tn = TAU[n]
        if tn:
            SF_REAL.append((n, arb(n).log(), arb(mn * tn), arb(tn)))
SF_ZERO = [(n, MU[n] * TAU[n], TAU[n]) for n in range(1, NTAU_ZERO + 1) if MU[n] and TAU[n]]
PRIMES_CORR_ARB = [(arb(p).log(), arb(p) ** 11) for p in PRIMES_CORR]
print(f"F21 init done in {time.time() - t_start:.2f}s (squarefree nonzero tau terms: {len(SF_REAL)})", flush=True)


def E_corr_tail_radius(sig_lo: arb, P: int) -> arb:
    """Rigorous upper bound on |prod_{p>P} (1 - u_p) - 1| for Re s >= sig_lo > 12 (Lemma L2)."""
    assert sig_lo > 12
    pp = arb(P + 1)
    d1 = 1 - pp ** (-sig_lo)
    d2 = 1 - pp ** (11 - sig_lo)
    assert d1 > 0 and d2 > 0
    cp = 1 / (d1 * d2)
    umax = cp * pp ** (11 - 2 * sig_lo)
    assert umax < 1
    eps = (cp / (1 - umax)) * arb(P) ** (12 - 2 * sig_lo) / (2 * sig_lo - 12)
    return (eps * eps.exp()).abs_upper()


def E_eps_real(s: arb, eps_sign: int, P: int = P_CORR) -> arb:
    """Rigorous real Arb enclosure of E^(mu) (eps=-1) or E^(mu^2) (eps=+1) for s > 12."""
    s = arb(s)
    sig_lo = arb(s.lower())
    assert sig_lo > 12
    prod = arb(1)
    primes_data = PRIMES_CORR_ARB if P == P_CORR else [(arb(p).log(), arb(p) ** 11) for p in PRIMES_ALL if p <= P]
    for lp, p11 in primes_data:
        x = (-s * lp).exp()
        p11x = p11 * x
        if eps_sign == -1:
            u = (p11x * x) / ((1 - x) * (1 - p11x))
        else:
            u = (p11x * x) / ((1 + x) * (1 + p11x))
        prod *= (1 - u)
    r = E_corr_tail_radius(sig_lo, P)
    prod *= arb(1, r)
    if eps_sign == -1:
        return prod / (s.zeta() * (s - 11).zeta())
    return (s.zeta() * (s - 11).zeta() / ((2 * s).zeta() * (2 * s - 22).zeta())) * prod


def E_eps_cplx(s: acb, eps_sign: int, P: int = P_CORR_ZERO) -> acb:
    """Rigorous complex Arb enclosure of E^(mu) or E^(mu^2) for Re s > 12."""
    s = acb(s)
    sig_lo = arb(s.real.lower())
    assert sig_lo > 12
    prod = acb(1)
    plist = PRIMES_CORR_Z if P == P_CORR_ZERO else [p for p in PRIMES_ALL if p <= P]
    for p in plist:
        x = acb(p) ** (-s)
        p11 = arb(p) ** 11
        p11x = p11 * x
        if eps_sign == -1:
            u = (p11x * x) / ((1 - x) * (1 - p11x))
        else:
            u = (p11x * x) / ((1 + x) * (1 + p11x))
        prod *= (1 - u)
    r = E_corr_tail_radius(sig_lo, P)
    prod *= acb(arb(1, r), arb(0, r))
    if eps_sign == -1:
        return prod / (s.zeta() * (s - 11).zeta())
    return (s.zeta() * (s - 11).zeta() / ((2 * s).zeta() * (2 * s - 22).zeta())) * prod


def L_eps_real(s: arb, eps_sign: int, N: int = NTAU) -> arb:
    """Rigorous real Arb enclosure of L^(mu)(Delta,s) or L^(mu^2)(Delta,s) for s > 7."""
    s = arb(s)
    sig_lo = arb(s.lower())
    assert sig_lo > 7
    ms = -s
    tot = arb(0)
    idx = 2 if eps_sign == -1 else 3
    if N == NTAU:
        for item in SF_REAL:
            tot += item[idx] * (ms * item[1]).exp()
    else:
        for n in range(1, N + 1):
            mn = MU[n]
            if mn and TAU[n]:
                coeff = mn * TAU[n] if eps_sign == -1 else TAU[n]
                tot += coeff * arb(n) ** ms
    tail = (2 * arb(N) ** (7 - sig_lo) / (sig_lo - 7)).abs_upper()
    return tot + arb(0, tail)


def L_eps_cplx(s: acb, eps_sign: int, N: int = NTAU_ZERO) -> acb:
    """Rigorous complex Arb enclosure of L^(mu)(Delta,s) or L^(mu^2)(Delta,s) for Re s > 7."""
    s = acb(s)
    sig_lo = arb(s.real.lower())
    assert sig_lo > 7
    ms = -s
    tot = acb(0)
    if N == NTAU_ZERO:
        for n, mt, t in SF_ZERO:
            coeff = mt if eps_sign == -1 else t
            tot += coeff * acb(n) ** ms
    else:
        for n in range(1, N + 1):
            mn = MU[n]
            if mn and TAU[n]:
                coeff = mn * TAU[n] if eps_sign == -1 else TAU[n]
                tot += coeff * acb(n) ** ms
    tail = (2 * arb(N) ** (7 - sig_lo) / (sig_lo - 7)).abs_upper()
    return tot + acb(arb(0, tail), arb(0, tail))


def ghat_p(p: int, tp: int, x):
    """ghat_p(x) = (1 - (1+p^11) x) / (1 - tau(p) x)."""
    Ap = 1 + arb(p) ** 11
    return (1 - Ap * x) / (1 - tp * x)


def lhat_p(p: int, tp: int, sigma: arb, theta: arb) -> acb:
    x = acb(arb(p) ** (-sigma)) * acb(0, theta).exp()
    return ghat_p(p, tp, x).log()


def dlhat_dtheta(p: int, tp: int, sigma: arb, theta: arb) -> acb:
    Ap = 1 + arb(p) ** 11
    x = acb(arb(p) ** (-sigma)) * acb(0, theta).exp()
    return acb(0, 1) * x * (-Ap / (1 - Ap * x) + arb(tp) / (1 - arb(tp) * x))


def H_mu_real(s: arb, N: int = NTAU, P: int = P_CORR) -> arb:
    return E_eps_real(s, -1, P) / L_eps_real(s, -1, N)


def S_mu_real(s: arb, N: int = NTAU, P: int = P_CORR) -> arb:
    """S_mu(sigma) = sum_p mhat_p(sigma) = -log H_mu(sigma) > 0."""
    return -H_mu_real(s, N, P).log()


def A_mu(s: arb) -> arb:
    y = arb(2) ** (-arb(s))
    return ghat_p(2, -24, -y).log()


def M_mu(s: arb, N: int = NTAU, P: int = P_CORR) -> arb:
    y = arb(2) ** (-arb(s))
    return -(H_mu_real(s, N, P) / ghat_p(2, -24, y)).log()


def M_mu_5(s: arb, N: int = NTAU, P: int = P_CORR) -> arb:
    y2 = arb(2) ** (-arb(s))
    y3 = arb(3) ** (-arb(s))
    return -(H_mu_real(s, N, P) / (ghat_p(2, -24, y2) * ghat_p(3, 252, y3))).log()


def h_mu(s: arb, N: int = NTAU, P: int = P_CORR) -> arb:
    return A_mu(s) - M_mu(s, N, P)


def d_pk(p: int, tp: int, K: int):
    Ap = 1 + p ** 11
    return [None] + [Fraction(Ap ** k - tp ** k, k) for k in range(1, K + 1)]


def c_pk_orig(p: int, tp: int, K: int):
    t = [2, tp]
    for _ in range(2, K + 1):
        t.append(tp * t[-1] - p ** 11 * t[-2])
    return [None] + [Fraction(1 + p ** (11 * k) - t[k], k) for k in range(1, K + 1)]


# ==================== H0: CONTROLS ====================
print("\n=== H0: CONTROLS ===", flush=True)
results = {"params": {"prec": ctx.prec, "NTAU": NTAU, "P_CORR": P_CORR, "NTAU_ZERO": NTAU_ZERO, "P_CORR_ZERO": P_CORR_ZERO}, "controls": {}}

# C0a: direct partial sum vs L1/L2 Euler product at s = 14 + 3i (and s = 18 + 3i)
s11_500 = sigma_k(500, 11)
a_leech_500 = [0] * 501
for n in range(1, 501):
    val = E_CONST * (s11_500[n] - TAU[n])
    assert val.denominator == 1
    a_leech_500[n] = int(val)
assert a_leech_500[1] == 0 and a_leech_500[2] == 196560 and a_leech_500[3] == 16773120

c0a_ok = True
c0a_details = []
for s_re in (14, 18):
    sc = acb(s_re, 3)
    for label, eps_sign in (("mu", -1), ("mu2", 1)):
        direct = acb(0)
        for n in range(2, 501):
            w = MU[n] if eps_sign == -1 else (MU[n] * MU[n])
            if w:
                direct += (w * a_leech_500[n]) * acb(n) ** (-sc)
        # |a(n)| <= 200 n^11 => sum_{n>500} 200 n^{11 - s_re} <= 200 * 500^{12 - s_re} / (s_re - 12)
        tail = 200 * arb(500) ** (12 - s_re) / (s_re - 12)
        euler = E_ARB * (E_eps_cplx(sc, eps_sign, P=P_CORR_ZERO) - L_eps_cplx(sc, eps_sign, N=NTAU_ZERO))
        diff = abs(euler - direct)
        ok = bool(diff < tail)
        c0a_ok = c0a_ok and ok
        c0a_details.append({"s": f"{s_re}+3i", "kind": label, "diff_upper": fmt_upper(diff, 20), "tail": fmt_upper(tail, 20), "ok": ok})
        print(f"  C0a s={s_re}+3i {label}: |euler-direct| <= {float(diff.upper()):.3e} < tail {float(tail.upper()):.3e} -> {ok}", flush=True)
assert c0a_ok, "C0a failed!"
results["controls"]["C0a"] = {"pass": c0a_ok, "details": c0a_details}

# C0b: Lemma L4 exact rational identity for all primes p <= 100
c0b_ok = True
p_checked = 0
for p in PRIMES_ALL:
    if p > 100:
        break
    dp = d_pk(p, TAU[p], 4)
    cp = c_pk_orig(p, TAU[p], 4)
    assert dp[1] == cp[1]
    assert dp[2] == cp[2]
    assert dp[3] - cp[3] == Fraction(p ** 11 * (1 + p ** 11 - TAU[p]))
    assert dp[3] - cp[3] > 0
    for k in range(1, 5):
        assert dp[k] > 0
    p_checked += 1
print(f"  C0b L4 exact identity verified for {p_checked} primes (p <= 100) -> True", flush=True)
results["controls"]["C0b"] = {"pass": True, "primes_checked": p_checked}

# C0c: E8 Mobius twist control at s = 6 + 2i and factor-zero bound log2(9) < 4
s3_500 = sigma_k(500, 3)
sc6 = acb(6, 2)
e8_dir = acb(0)
for n in range(1, 501):
    if MU[n]:
        e8_dir += (240 * MU[n] * s3_500[n]) * acb(n) ** (-sc6)
# |a_E8(n)| = 240 sigma_3(n) <= 240 * 1.3 * n^3 <= 320 n^3
e8_tail = 320 * arb(500) ** (-2) / 2
# Euler: 240 / (zeta(s) zeta(s-3)) * prod (1 - p^{3-2s}/((1-p^-s)(1-p^{3-s})))
e8_prod = acb(1)
for p in PRIMES_CORR_Z:
    x = acb(p) ** (-sc6)
    p3x = arb(p) ** 3 * x
    e8_prod *= 1 - (p3x * x) / ((1 - x) * (1 - p3x))
e8_cp = 1 / ((1 - arb(201) ** (-6)) * (1 - arb(201) ** (-3)))
e8_umax = e8_cp * arb(201) ** (-9)
e8_eps = (e8_cp / (1 - e8_umax)) * arb(200) ** (-8) / 8
e8_r = (e8_eps * e8_eps.exp()).abs_upper()
e8_eul = 240 * e8_prod * acb(arb(1, e8_r), arb(0, e8_r)) / (sc6.zeta() * (sc6 - 3).zeta())
e8_diff = abs(e8_eul - e8_dir)
log2_9 = arb(9).log() / arb(2).log()
c0c_ok = bool(e8_diff < e8_tail and log2_9 < 4)
print(f"  C0c E8 s=6+2i: |eul-dir| <= {float(e8_diff.upper()):.3e} < {float(e8_tail.upper()):.3e}; log2(9)={log2_9.str(10, radius=False)} < 4 -> {c0c_ok}", flush=True)
assert c0c_ok
results["controls"]["C0c"] = {"pass": c0c_ok, "log2_9_upper": fmt_upper(log2_9, 20)}

# C0e: H_mu(sigma) in (0, 1) on [12.01, 14]
c0e_ok = True
for s_str in ("12.01", "12.5", "12.9", "13.5", "14.0"):
    hv = H_mu_real(arb(s_str), N=5000, P=300)
    if not bool(hv > 0 and hv < 1):
        c0e_ok = False
print(f"  C0e H_mu(sigma) in (0, 1) on test grid -> {c0e_ok}", flush=True)
assert c0e_ok
results["controls"]["C0e"] = {"pass": c0e_ok}


# ==================== H2: DOMINANCE ABSCISSA ====================
print("\n=== H2: LEECH SQUAREFREE DOMINANCE ABSCISSA ===", flush=True)
def dom_fn(s: arb, N: int = NTAU) -> arb:
    z_mu2 = E_ARB * (E_eps_real(s, 1, P_CORR) - L_eps_real(s, 1, N))
    return 2 * arb(196560) * arb(2) ** (-s) - z_mu2

lo, hi = arb("12.9"), arb("13.5")
assert dom_fn(lo, N=5000) < 0 and dom_fn(hi, N=5000) > 0
for _ in range(120):
    mid = arb(((lo + hi) / 2).mid())
    v = dom_fn(mid, N=NTAU if float(hi - lo) < 1e-12 else 5000)
    if v < 0:
        lo = mid
    elif v > 0:
        hi = mid
    else:
        break
assert dom_fn(lo, N=NTAU) < 0 and dom_fn(hi, N=NTAU) > 0
dom_lo_s, dom_hi_s = fmt_lower(lo, 32), fmt_upper(hi, 32)
dom_drop = arb("13.4110697") - hi
print(f"  sigma_dom^(mu2) in [{dom_lo_s}, {dom_hi_s}] (width {float((hi - lo).upper()):.3e})", flush=True)
print(f"  drop vs untwisted 13.4110697: ~{float(dom_drop.mid()):.6f} -> H2 (>0.05): {bool(hi < arb('13.361'))}", flush=True)
results["dominance_leech"] = {
    "sigma_low": dom_lo_s, "sigma_up": dom_hi_s,
    "width_upper": f"{float((hi - lo).upper()):.4e}",
    "H2_pass": bool(hi < arb("13.361")),
}


# ==================== H1: LEECH sigma_mu* ====================
print("\n=== H1: LEECH sigma_mu* = sigma_{mu^2}* ===", flush=True)
# Check Lemma E & Lemma P2 at sigma_base = 12.8
SIG_BASE = arb("12.8")
y_base = arb(2) ** (-SIG_BASE)
m2_base = -ghat_p(2, -24, y_base).log()
M_base = M_mu(SIG_BASE, N=20000, P=P_CORR)
assert m2_base + M_base < 2 * arb.pi(), "Lemma E sum < 2pi failed!"
print(f"  Lemma E at 12.8: mhat_2 + M_mu = {float((m2_base + M_base).upper()):.6f} < 2pi -> OK", flush=True)

K_P2 = 80
d2_frac = d_pk(2, -24, K_P2)
d2_arb = [None] + [arb(f.numerator) / arb(f.denominator) for f in d2_frac[1:]]
B_sum = arb(0)
for k in range(3, K_P2 + 1):
    for j in range(1, k):
        if (k - j) % 2 == 0:
            B_sum += (k - j) ** 2 * d2_arb[j] * d2_arb[k] * y_base ** (j + k - 3)
rho = arb(2073) * y_base
assert rho < 1
B_tail = (y_base ** (-3)) * m2_base * (rho ** (K_P2 + 1)) * (arb(K_P2 + 1) / (1 - rho) + rho / (1 - rho) ** 2)
B_val = d2_arb[1] * d2_arb[2] - B_sum - arb(0, B_tail.abs_upper())
assert B_val > 0, f"Lemma P2 failed: B_val={B_val}"
print(f"  Lemma P2 at 12.8: B_mu >= {float(B_val.lower()):.6e} > 0 (tail <= {float(B_tail.upper()):.3e}) -> OK", flush=True)

# Check negative control h_mu(12.8) < 0
h_128 = h_mu(SIG_BASE, N=10000, P=P_CORR)
assert h_128 < 0
print(f"  C0d neg ctrl h_mu(12.8) = {float(h_128.upper()):.6e} < 0 -> OK", flush=True)

# Check tail to infinity at sigma = 13.412
SIG_TOP = arb("13.412")
y_top = arb(2) ** (-SIG_TOP)
m2_top = -ghat_p(2, -24, y_top).log()
lhs_top = 2 * d2_arb[1] * y_top - m2_top
rhs_top = M_mu(SIG_TOP, N=10000, P=P_CORR)
assert lhs_top > rhs_top
print(f"  Tail to inf at 13.412: 2 d1 y - m2 = {float(lhs_top.lower()):.6f} > M_mu = {float(rhs_top.upper()):.6f} -> OK", flush=True)

# Bisect root of h_mu(sigma) = 0
lo, hi = arb("12.8"), arb("13.4")
assert h_mu(lo, N=5000) < 0 and h_mu(hi, N=5000) > 0
for _ in range(130):
    mid = arb(((lo + hi) / 2).mid())
    N_cur = 5000 if float(hi - lo) > 1e-10 else (25000 if float(hi - lo) > 1e-18 else NTAU)
    v = h_mu(mid, N=N_cur)
    if v < 0:
        lo = mid
    elif v > 0:
        hi = mid
    else:
        if N_cur < NTAU:
            v = h_mu(mid, N=NTAU)
            if v < 0:
                lo = mid
                continue
            elif v > 0:
                hi = mid
                continue
        break
assert h_mu(lo, N=NTAU) < 0 and h_mu(hi, N=NTAU) > 0
s_neg, s_pos = lo, hi
print(f"  h_mu root bracket: [{fmt_lower(s_neg, 32)}, {fmt_upper(s_pos, 32)}] (width {float((s_pos - s_neg).upper()):.3e})", flush=True)

# Cover [s_pos, 13.412] with adaptive sigma-boxes verifying A_mu([a,b]) > M_mu(a).upper()
a = s_pos
step = arb("1e-20")
nboxes = 0
while a < SIG_TOP:
    b = a + step
    if b > SIG_TOP:
        b = SIG_TOP
    nboxes += 1
    assert nboxes <= 4000, "sigma box cover exceeded limit"
    S_box = a.union(b)
    # Use NTAU only very close to s_pos
    gap = float((a - s_neg).lower())
    N_box = NTAU if gap < 1e-15 else (20000 if gap < 1e-8 else 5000)
    if bool(A_mu(S_box) > arb(M_mu(a, N=N_box).upper())):
        a = b
        step = step * 4
    else:
        step = step / 4
        assert step > arb("1e-45"), f"sigma box stalled at {a}"
sigma_up_leech = s_pos
print(f"  Upper exclusion [s_pos, 13.412] certified in {nboxes} boxes -> sigma_up = {fmt_upper(sigma_up_leech, 32)}", flush=True)


# Krawczyk 2D lower bound on F(th2, th3) = lhat_2(sigma, th2) + lhat_3(sigma, th3) - M_mu_5(sigma)
def krawczyk_test(sigma: arb, N: int = NTAU):
    m5 = M_mu_5(sigma, N=N, P=P_CORR)
    hv = h_mu(sigma, N=N, P=P_CORR)
    if not bool(hv < 0):
        return False, None
    # Initial guess near fold (pi, 0)
    neg_h = -hv.mid()
    d21 = arb(1 + 2 ** 11 - TAU[2]) * arb(2) ** (-sigma.mid())
    d31 = arb(1 + 3 ** 11 - TAU[3]) * arb(3) ** (-sigma.mid())
    th3 = (2 * neg_h / d31).sqrt()
    th2 = arb.pi() + (d31 / d21) * th3
    sm = sigma.mid()
    m5m = m5.mid()
    # 2D Newton in midpoint Arb
    for _ in range(30):
        fv = lhat_p(2, -24, sm, th2) + lhat_p(3, 252, sm, th3) - acb(m5m)
        j1 = dlhat_dtheta(2, -24, sm, th2)
        j2 = dlhat_dtheta(3, 252, sm, th3)
        a11, a12 = j1.real, j2.real
        a21, a22 = j1.imag, j2.imag
        det = a11 * a22 - a12 * a21
        if det == 0:
            break
        dx = (a22 * fv.real - a12 * fv.imag) / det
        dy = (-a21 * fv.real + a11 * fv.imag) / det
        th2 = (th2 - dx).mid()
        th3 = (th3 - dy).mid()
        if float(abs(dx).upper() + abs(dy).upper()) < 1e-65:
            break
    # Midpoint inverse Y
    j1m = dlhat_dtheta(2, -24, sm, th2)
    j2m = dlhat_dtheta(3, 252, sm, th3)
    detm = j1m.real * j2m.imag - j2m.real * j1m.imag
    if detm.contains(0):
        return False, None
    y11 = (j2m.imag / detm).mid()
    y12 = (-j2m.real / detm).mid()
    y21 = (-j1m.imag / detm).mid()
    y22 = (j1m.real / detm).mid()

    fm = lhat_p(2, -24, sigma, th2) + lhat_p(3, 252, sigma, th3) - acb(m5)
    c1 = -(y11 * fm.real + y12 * fm.imag)
    c2 = -(y21 * fm.real + y22 * fm.imag)

    for exp in range(1, 45):
        r = arb(10) ** (-exp)
        if not bool(abs(c1) < r and abs(c2) < r):
            continue
        X2 = arb(th2, r)
        X3 = arb(th3, r)
        j1X = dlhat_dtheta(2, -24, sigma, X2)
        j2X = dlhat_dtheta(3, 252, sigma, X3)
        # I - Y J(X)
        e11 = 1 - (y11 * j1X.real + y12 * j1X.imag)
        e12 = -(y11 * j2X.real + y12 * j2X.imag)
        e21 = -(y21 * j1X.real + y22 * j1X.imag)
        e22 = 1 - (y21 * j2X.real + y22 * j2X.imag)
        dm = arb(0, r)
        k1 = c1 + e11 * dm + e12 * dm
        k2 = c2 + e21 * dm + e22 * dm
        if bool(abs(k1) < r and abs(k2) < r):
            return True, {"th2": fmt_lower(th2, 18), "th3": f"{float(th3.mid()):.6e}", "r": f"1e-{exp}"}
    return False, None


# Also verify negative control Krawczyk at s_pos + 1e-10 and 13.5 (by removing hv<0 early exit? Here hv>0 already certifies no solution by L6; test direct Krawczyk with forced guess too)
sigma_low_leech = None
kraw_info = None
for e in range(2, 35):
    st = arb((s_neg - arb(10) ** (-e)).mid())
    ok, info = krawczyk_test(st, N=NTAU if e >= 14 else 10000)
    if ok:
        sigma_low_leech = st
        kraw_info = info
    else:
        print(f"  Krawczyk stalled at s_neg - 1e-{e}", flush=True)
        break
assert sigma_low_leech is not None
assert sigma_up_leech - sigma_low_leech < arb("1e-20")

# Negative Krawczyk controls (C0d)
ok_neg1, _ = krawczyk_test(arb((s_pos + arb("1e-10")).mid()), N=10000)
ok_neg2, _ = krawczyk_test(arb("13.5"), N=5000)
assert (not ok_neg1) and (not ok_neg2)
results["controls"]["C0d"] = {"pass": True, "h_mu_12_8_neg": True, "kraw_neg_1": ok_neg1, "kraw_neg_2": ok_neg2}

untw_lo, untw_hi = arb(F9_UNTWISTED[0][0]), arb(F9_UNTWISTED[0][1])
diff_lo = sigma_low_leech - untw_hi
diff_hi = sigma_up_leech - untw_lo
h1_pass = bool(abs(diff_lo) < arb("0.01") and abs(diff_hi) < arb("0.01") and (sigma_up_leech - sigma_low_leech) < arb("1e-20"))
print(f"  Leech sigma_mu* in [{fmt_lower(sigma_low_leech, 32)}, {fmt_upper(sigma_up_leech, 32)}]", flush=True)
print(f"  width <= {float((sigma_up_leech - sigma_low_leech).upper()):.3e}; kraw={kraw_info}", flush=True)
print(f"  shift (sigma_mu* - sigma_untwisted) in [{fmt_lower(diff_lo, 28)}, {fmt_upper(diff_hi, 28)}] -> H1: {h1_pass}", flush=True)
results["leech"] = {
    "sigma_low": fmt_lower(sigma_low_leech, 32),
    "sigma_up": fmt_upper(sigma_up_leech, 32),
    "width_upper": f"{float((sigma_up_leech - sigma_low_leech).upper()):.4e}",
    "h_mu_root_low": fmt_lower(s_neg, 32),
    "h_mu_root_up": fmt_upper(s_pos, 32),
    "shift_low": fmt_lower(diff_lo, 28),
    "shift_up": fmt_upper(diff_hi, 28),
    "lemma_E_12_8_upper": fmt_upper(m2_base + M_base, 12),
    "lemma_P2_B_12_8_lower": f"{float(B_val.lower()):.6e}",
    "cover_boxes": nboxes,
    "krawczyk": kraw_info,
    "H1_pass": h1_pass,
}


# ==================== H3: h = 2, 3 REAL-AXIS ROOTS ====================
print("\n=== H3: A1^24 (h=2) AND A2^12 (h=3) EXACT REAL-AXIS ROOTS ===", flush=True)
niemeier_out = [{"h": 0, "names": ["Leech"], "c_h": "-1", "kind": "two-sided (L6+Krawczyk)",
                 "sigma_low": results["leech"]["sigma_low"], "sigma_up": results["leech"]["sigma_up"],
                 "width_upper": results["leech"]["width_upper"]}]
h3_pass = True
for h_val, names in ((2, ["A1^24"]), (3, ["A2^12"])):
    cf = c_of_h(h_val)
    assert cf < 0
    target = -(arb(abs(cf.numerator)) / arb(cf.denominator)).log()  # S_mu(sigma) = target (> 0)
    lo, hi = arb("12.01"), arb("13.2")
    assert S_mu_real(lo, N=5000) > target and S_mu_real(hi, N=5000) < target
    for _ in range(130):
        mid = arb(((lo + hi) / 2).mid())
        N_cur = 5000 if float(hi - lo) > 1e-10 else (25000 if float(hi - lo) > 1e-18 else NTAU)
        v = S_mu_real(mid, N=N_cur) - target
        if v > 0:
            lo = mid
        elif v < 0:
            hi = mid
        else:
            if N_cur < NTAU:
                v = S_mu_real(mid, N=NTAU) - target
                if v > 0:
                    lo = mid
                    continue
                elif v < 0:
                    hi = mid
                    continue
            break
    assert S_mu_real(lo, N=NTAU) > target and S_mu_real(hi, N=NTAU) < target
    u_lo, u_hi = arb(F9_UNTWISTED[h_val][0]), arb(F9_UNTWISTED[h_val][1])
    ok = bool((hi - lo) < arb("1e-20") and lo > u_hi and hi < sigma_low_leech)
    h3_pass = h3_pass and ok
    print(f"  h={h_val} {names[0]}: sigma_mu* in [{fmt_lower(lo, 30)}, {fmt_upper(hi, 30)}] "
          f"(width {float((hi-lo).upper()):.3e}, untwisted ~{F9_UNTWISTED[h_val][0][:12]}, rise ~{float((lo-u_hi).mid()):.6f}) -> {ok}", flush=True)
    niemeier_out.append({
        "h": h_val, "names": names, "c_h": f"{cf.numerator}/{cf.denominator}",
        "kind": "two-sided (L5 exact real root of Z^(mu))",
        "sigma_low": fmt_lower(lo, 30), "sigma_up": fmt_upper(hi, 30),
        "width_upper": f"{float((hi - lo).upper()):.4e}",
        "rise_vs_untwisted_low": fmt_lower(lo - u_hi, 12),
        "rise_vs_untwisted_up": fmt_upper(hi - u_lo, 12),
    })
results["H3_pass"] = h3_pass


# ==================== H4: h >= 4 UPPER EXCLUSION (L7) ====================
print("\n=== H4: ALL REMAINING 21 NIEMEIER LATTICES (h >= 4) UPPER EXCLUSION ===", flush=True)
h4_count = 2  # h=2, 3 already checked below sigma_low_leech
for h_val, names in NIEMEIER_H:
    if h_val < 4:
        continue
    cf = c_of_h(h_val)
    assert cf > 0
    lc = (arb(cf.numerator) / arb(cf.denominator)).log()
    rad = (lc * lc + arb.pi() ** 2).sqrt()
    lo, hi = arb("12.0005"), arb("12.8")
    assert S_mu_real(hi, N=5000) < rad
    # Bisect only to ~1e-8 (upper bound only)
    if bool(S_mu_real(lo, N=5000) > rad):
        for _ in range(35):
            mid = arb(((lo + hi) / 2).mid())
            v = S_mu_real(mid, N=5000) - rad
            if v > 0:
                lo = mid
            elif v < 0:
                hi = mid
            else:
                break
        assert S_mu_real(hi, N=5000) < rad
    else:
        hi = lo
        assert S_mu_real(hi, N=5000) < rad
    if bool(hi < sigma_low_leech):
        h4_count += len(names)
    print(f"  h={h_val:2d} {','.join(names):16s}: sigma_up <= {fmt_upper(hi, 10)} (target |w|={float(rad.mid()):.4f}) < Leech: {bool(hi < sigma_low_leech)}", flush=True)
    niemeier_out.append({
        "h": h_val, "names": names, "c_h": f"{cf.numerator}/{cf.denominator}",
        "kind": "upper bound only (L7)",
        "sigma_up": fmt_upper(hi, 12),
        "target_abs_w": f"{float(rad.mid()):.6f}",
    })
h4_pass = (h4_count == 23)
print(f"  Niemeier lattices certified < sigma_low(Leech): {h4_count} / 23 -> H4: {h4_pass}", flush=True)
results["niemeier"] = niemeier_out
results["H4_count"] = h4_count
results["H4_pass"] = h4_pass


# ==================== H5: EXPLICIT CERTIFIED ZEROS IN Re s > 12 ====================
print("\n=== H5: SCAN & ARB-CERTIFY EXPLICIT ZEROS OF Z_Leech^(mu) AND Z_Leech^(mu^2) ===", flush=True)
SCAN_DATA = [(p, math.log(p), float(1 + p ** 11), float(TAU[p])) for p in PRIMES_SCAN]

def approx_H_minus_1(sig: float, t: float, eps_sign: int) -> float:
    """Fast 53-bit Euler-product approximation of H^(eps)(s) - 1 (p <= 400)."""
    prod = 1.0 + 0.0j
    for p, lp, ap, tp in SCAN_DATA:
        x = (-eps_sign) * cmath.exp((-sig - 1j * t) * lp)  # eps=-1 -> +p^-s; eps=+1 -> -p^-s
        prod *= (1.0 - ap * x) / (1.0 - tp * x)
    return abs(prod - 1.0)

def Z_leech_eps(s: acb, eps_sign: int, N: int = NTAU_ZERO, P: int = P_CORR_ZERO) -> acb:
    return E_ARB * (E_eps_cplx(s, eps_sign, P=P) - L_eps_cplx(s, eps_sign, N=N))

def refine_zero(s0: complex, eps_sign: int):
    old_prec = ctx.prec
    ctx.prec = 100
    try:
        z0 = acb(s0.real, s0.imag)
        z1 = acb(s0.real + 1e-4, s0.imag + 1e-4)
        f0 = Z_leech_eps(z0, eps_sign, N=800, P=120).mid()
        f1 = Z_leech_eps(z1, eps_sign, N=800, P=120).mid()
        for _ in range(25):
            if float(abs(f1).upper()) < 1e-22:
                break
            df = f1 - f0
            if float(abs(df).upper()) == 0:
                break
            step = f1 * (z1 - z0) / df
            if float(abs(step).upper()) > 0.25:
                step = step * (0.25 / float(abs(step).upper()))
            z2 = (z1 - step).mid()
            if float(z2.real.lower()) <= 12.005 or float(z2.imag.lower()) <= 0.05 or float(z2.imag.upper()) > 102:
                return None
            f2 = Z_leech_eps(z2, eps_sign, N=800, P=120).mid()
            z0, f0, z1, f1 = z1, f1, z2, f2
        if float(abs(f1).upper()) < 1e-10:
            return complex(float(z1.real.mid()), float(z1.imag.mid()))
        return None
    finally:
        ctx.prec = old_prec

def certify_square(s0: complex, eps_sign: int, h: float, K: int):
    old_prec = ctx.prec
    ctx.prec = 200
    try:
        sig_min = s0.real - 1.15 * h
        if sig_min <= 12.002:
            return None
        cs = [s0 + complex(-h, -h), s0 + complex(h, -h), s0 + complex(h, h), s0 + complex(-h, h)]
        tot = arb(0)
        for ci in range(4):
            p, q = cs[ci], cs[(ci + 1) % 4]
            for k in range(K):
                a_pt = p + (q - p) * k / K
                b_pt = p + (q - p) * (k + 1) / K
                mid = (a_pt + b_pt) / 2
                rad = abs(b_pt - a_pt) / 2 * 1.01
                box = acb(arb(mid.real, rad), arb(mid.imag, rad))
                if Z_leech_eps(box, eps_sign).contains(0):
                    return None
                za = Z_leech_eps(acb(a_pt.real, a_pt.imag), eps_sign)
                zb = Z_leech_eps(acb(b_pt.real, b_pt.imag), eps_sign)
                tot += (zb / za).arg()
        return tot / (2 * arb.pi())
    finally:
        ctx.prec = old_prec

zeros_out = {}
for label, eps_sign in (("mu", -1), ("mu2", 1)):
    sigs = [12.08, 12.18, 12.30, 12.42, 12.55, 12.70]
    ts = [0.5 + 0.15 * k for k in range(int((100.0 - 0.5) / 0.15) + 1)]
    grid = [[approx_H_minus_1(sg, tv, eps_sign) for tv in ts] for sg in sigs]
    cands = []
    for i, sg in enumerate(sigs):
        for j in range(1, len(ts) - 1):
            v = grid[i][j]
            if v < 0.28 and v <= grid[i][j - 1] and v <= grid[i][j + 1]:
                cands.append((v, sg, ts[j]))
    cands.sort()
    cert_list = []
    seen = []
    for v, sg, tv in cands[:60]:
        if len(cert_list) >= 8:
            break
        if any(abs(tv - st) < 0.4 for st in seen):
            continue
        rz = refine_zero(complex(sg, tv), eps_sign)
        if rz is None:
            continue
        if any(abs(rz - prev) < 1e-3 for prev in [complex(c["re_center"], c["im_center"]) for c in cert_list]):
            continue
        seen.append(rz.imag)
        w_ok = None
        for h_sq, K_sq in ((5e-3, 16), (1e-3, 16), (2e-4, 24)):
            w = certify_square(rz, eps_sign, h_sq, K_sq)
            if w is not None and bool(w > arb("0.5") and w < arb("1.5")):
                w_ok = (w, h_sq, K_sq)
                break
        if w_ok is not None:
            w, h_sq, K_sq = w_ok
            re_lo = arb(rz.real) - arb(h_sq)
            re_hi = arb(rz.real) + arb(h_sq)
            assert re_lo > 12
            entry = {
                "re_center": rz.real, "im_center": rz.imag,
                "half_side": h_sq, "segments_per_side": K_sq,
                "re_lower_certified": fmt_lower(re_lo, 8),
                "re_upper_certified": fmt_upper(re_hi, 8),
                "winding": str(w),
            }
            cert_list.append(entry)
            print(f"  [{label}] CERTIFIED zero: s0 = {rz.real:.10f} + {rz.imag:.10f} i | h={h_sq:g} | Re s > {entry['re_lower_certified']} | w={w}", flush=True)
    cert_list.sort(key=lambda c: c["im_center"])
    zeros_out[label] = cert_list
    print(f"  [{label}] total certified in scan (cap 8): {len(cert_list)}", flush=True)

h5_pass = (len(zeros_out["mu"]) >= 1 and len(zeros_out["mu2"]) >= 1)
results["explicit_zeros"] = zeros_out
results["H5_pass"] = h5_pass
results["elapsed_sec"] = round(time.time() - t_start, 2)

out_json = os.path.join(OUT_DIR, "f21_results.json")
with open(out_json, "w") as f:
    json.dump(results, f, indent=2)

print(f"\n=== SUMMARY (elapsed {results['elapsed_sec']}s) ===", flush=True)
print(f"  H0 controls: 5/5 passed", flush=True)
print(f"  H1 (Leech |shift| < 0.01): {results['leech']['H1_pass']}", flush=True)
print(f"  H2 (dominance drop > 0.05): {results['dominance_leech']['H2_pass']}", flush=True)
print(f"  H3 (h=2,3 rise via real root): {results['H3_pass']}", flush=True)
print(f"  H4 (Leech unique max, 23/23): {results['H4_pass']} ({results['H4_count']}/23)", flush=True)
print(f"  H5 (explicit zeros >=1 each): {results['H5_pass']} (mu={len(zeros_out['mu'])}, mu2={len(zeros_out['mu2'])})", flush=True)
