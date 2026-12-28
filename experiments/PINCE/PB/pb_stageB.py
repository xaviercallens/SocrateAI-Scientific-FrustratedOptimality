"""PB, stage B (Arb). Certified values of a real twisted crystal series F_chi(s) = sum_n b(n) chi(n) n^-s, chi(p) = -1 for p in T
(odd primes), +1 elsewhere; Re s > 3/2. Method frozen in ADDENDUM_PB_B_2026-12-28.md (tag prereg/PINCE-PB-B).

Weight.  F_chi(s) = sum_n b(n) W(n) n^-s,  W(n) = prod_{p in T} l_p(n mod p),  l_p(r) = al + be [r = 0] + ga (-r/p),
  x = p^-2s, D = (1 - x)(1 - p x), al = 1 + 2x(p + 1 - p x)/D, be = -2/D, ga = -2x/D   (Hecke T(p^2) on theta^3, EVALUATOR.md).
  W(n) = sum_{a mod q} What(a) e(an/q), q = prod p, What(a) = prod_p lhat_p(a * ubar_p mod p) (CRT; u_p = q/p, ubar_p = u_p^-1 mod p).
Theta.  Theta_W(t) = sum_X c(X) W(|X|^2) e^{-pi t |X|^2} = sum_a What(a) Phi_a(t), with theta_3(tau) = sum_m e^{pi i m^2 tau}:
  nacl: X in Z^3, c = (-1)^{|X|^2}:                 Phi_a = th3(1 + 2a/q + i t)^3
  cscl: X in 2Z^3 (c = +1) u (2Z+1)^3 (c = -1):     Phi_a = th3(tau)^3 - th2(tau)^3, tau = 8a/q + 4 i t
  zns:  X in 2D3 (c = +1) u 2D3+(1,1,1) (c = -1):   Phi_a = (th3^3 + th4^3 - th2^3)/2 at the same tau
Mellin.  pi^-s Gamma(s) F(s) = int_0^oo t^(s-1) (Theta_W(t) - W(0)) dt, split at t0:
  t > t0 : sum_{n >= 1} W(n) b(n) (pi n)^-s Gamma(s, pi n t0)            (n <= N, tail TAIL_D)
  t < t0 : int_{1/t0}^U u^(-s-1) Theta_W(1/u) du - W(0) t0^s / s         (u > U: tail TAIL_U)
Tail bounds (Re s = sig > 3/2):
  TAIL_D: |b(n)| <= 2 (2 sqrt n + 1)^3 <= 54 n^(3/2) (n >= 1), Gamma(sig, y) <= 2 y^(sig-1) e^-y for y >= 2(sig - 1), so
          sum_{n > N} <= Wmax * 108 * pi^-1 t0^(sig-1) * sum_{n>N} n^(1/2) e^(-pi t0 n)
          <= Wmax * 108/pi * t0^(sig-1) * (N+1)^(1/2) e^(-pi t0 N) / (1 - e^(-pi t0) (1 + 1/N)^(1/2)) .
  TAIL_U: Poisson in each coordinate with period 2q (q odd), E(u) = sum_{k>=1} e^(-pi k^2 u/(4q^2)) <= 2 e^(-pi u/(4q^2))
          when pi u/(4q^2) >= 1.  nacl: the k = 0 Gauss term vanishes, |th3 sum| <= 2 sqrt(u) E, |Phi_a(1/u)| <= 8 u^(3/2) E^3.
          cscl: the k = 0 terms of the two cosets are equal (both are the Gauss sum G(a; q)) and cancel in th3^3 - th2^3,
          |Phi_a(1/u)| <= (3/2) u^(3/2) E (1 + 2E)^2.  With u^(1/2 - sig) <= 1 and E <= 2 e^(-c u), c = pi/(4q^2):
          TAIL_U <= sum_a |What(a)| * K * (1/c) e^(-c U),  K = 8*8 (nacl), (3/2)*2*25 (cscl).
          zns (ADDENDUM_PB_ZNS_2026-12-28.md, tag prereg/PINCE-PB-ZNS): Phi_a = (th3^3 + th4^3 - th2^3)/2; th4 = th3(tau + 1) has
          dual period 2q and a vanishing k = 0 Gauss term, so with E' built on c' = pi/(16 q^2) (E <= E'):
          |Phi_a(1/u)| <= u^(3/2) E' ((3/4)(1 + 2E')^2 + E'^2/2), K = 42, c replaced by c', default U = 160/c'.
Usage: python -I pb_stageB.py <crystal> <T as 11 or 3,5,11 or -> <out.json> <s1> [<s2> ...]   (s like 1.87 or 1.75+9.41i)
       options --t0=<float>, --U=<float> (default 160*4q^2/pi; 160*16q^2/pi = 160/c' for zns), --dry (controls only)
"""
import sys, json, time, math, os
from flint import arb, acb, ctx
ctx.prec = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--prec=")), 256))
T0 = time.time()
argv = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
X, Targ, OUT = argv[0], argv[1], argv[2]
T = [] if Targ == "-" else [int(p) for p in Targ.split(",")]
assert X in ("nacl", "cscl", "zns") and all(p % 2 == 1 and all(p % d for d in range(2, int(p ** .5) + 1)) for p in T)
q = 1
for p in T: q *= p
PI = arb.pi(); I = acb(0, 1)

def leg(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)

def parse_s(z):
    z = z.replace(" ", "")
    if "i" not in z: return acb(arb(z))
    k = max(z.rfind("+"), z.rfind("-"))
    return acb(arb(z[:k]), arb(z[k:-1]))

# ---------- coefficients b(n), exact integers ----------
def r3_table(N):
    sq = {}
    m = 0
    while m * m <= N:
        sq[m * m] = 1 if m == 0 else 2; m += 1
    r2 = [0] * (N + 1)
    for a, ca in sq.items():
        for b_, cb in sq.items():
            if a + b_ <= N: r2[a + b_] += ca * cb
    r3 = [0] * (N + 1)
    for a, ca in sq.items():
        for n in range(0, N + 1 - a): r3[a + n] += ca * r2[n]
    return r3

def b_table(N):
    r3 = r3_table(N)
    if X == "nacl": return [(-1) ** n * r3[n] for n in range(N + 1)]
    if X == "zns":   # doubled coords: 2 D3 (c = +1) u (2 D3 + (1,1,1)) (c = -1); r3 is even on n = 3 mod 8
        return [(r3[n // 4] if n % 8 == 0 else 0) - (r3[n] // 2 if n % 8 == 3 else 0) for n in range(N + 1)]
    return [(r3[n // 4] if n % 4 == 0 else 0) - (r3[n] if n % 8 == 3 else 0) for n in range(N + 1)]

# ---------- weights ----------
def coeffs(p, s):
    x = acb(p) ** (-2 * s); D = (1 - x) * (1 - p * x)
    if os.environ.get("PB_MUTANT") == "nofactor2":   # C-mut2 of the addendum: must fail C-direct
        return 1 + x * (p + 1 - p * x) / D, -1 / D, -x / D
    return 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D

def make_weight(s):
    L = {}
    for p in T:
        al, be, ga = coeffs(p, s)
        lp = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
        lh = [sum((lp[r] * (-2 * PI * I * acb(bb * r) / p).exp() for r in range(p)), acb(0)) / p for bb in range(p)]
        ubar = pow(q // p, -1, p)
        L[p] = (lp, lh, ubar)
    def W(n):
        v = acb(1)
        for p in T: v *= L[p][0][n % p]
        return v
    What = []
    for a in range(q):
        v = acb(1)
        for p in T: v *= L[p][1][(a * L[p][2]) % p]
        What.append(v)
    Wmax = arb(1)
    for p in T: Wmax *= amax_list([abs(v) for v in L[p][0]])
    sum_abs_What = arb(1)
    for p in T: sum_abs_What *= sum((abs(v) for v in L[p][1]), arb(0)).upper()
    return W, What, Wmax, sum_abs_What

def Phi(a, t):
    if X == "nacl":
        th = acb(0).modular_theta(1 + acb(2 * a) / q + I * t)
        return th[2] ** 3
    th = acb(0).modular_theta(acb(8 * a) / q + 4 * I * t)
    if X == "zns": return (th[2] ** 3 + th[3] ** 3 - th[1] ** 3) / 2
    return th[2] ** 3 - th[1] ** 3

def Theta(What, t):
    return sum((What[a] * Phi(a, t) for a in range(q)), acb(0))

def _partial(args):
    s_str, lo, hi, nodes_str = args
    s = acb(arb(s_str[0]), arb(s_str[1])); What = make_weight(s)[1]
    nodes = [(acb(arb(a), arb(b)), acb(arb(c), arb(d))) for a, b, c, d in nodes_str]
    tot = acb(0)
    for a in range(lo, hi):
        tot += What[a] * sum((wf * Phi(a, t) for t, wf in nodes), acb(0))
    return tot.real.str(90, radius=True), tot.imag.str(90, radius=True)

def small_sum(s, What, nodes):
    """sum_a What(a) sum_nodes wf * Phi_a(t), split over a-ranges in worker processes (--jobs=k) when q is large."""
    jobs = int(opt.get("jobs", 1))
    if jobs == 1 or q < 200:
        return sum((What[a] * sum((wf * Phi(a, t) for t, wf in nodes), acb(0)) for a in range(q)), acb(0))
    import multiprocessing as mp
    S = (s.real.str(90, radius=True), s.imag.str(90, radius=True))
    ns = [(t.real.str(90, radius=True), t.imag.str(90, radius=True), w.real.str(90, radius=True), w.imag.str(90, radius=True)) for t, w in nodes]
    cuts = [q * k // (4 * jobs) for k in range(4 * jobs + 1)]
    with mp.get_context("fork").Pool(jobs) as pool:
        parts = pool.map(_partial, [(S, cuts[k], cuts[k + 1], ns) for k in range(4 * jobs)])
    return sum((acb(arb(r), arb(i)) for r, i in parts), acb(0))

def amax(a, b):
    """Upper bound of max(a, b) for two balls."""
    a, b = a.upper(), b.upper()
    return a if a > b else b


def amax_list(xs):
    """Upper bound of the max of a list of balls (28 Dec, V2 agy B3-F1: Python max() on overlapping balls is not one)."""
    m = arb(0)
    for x in xs: m = amax(m, x)
    return m

# ---------- the series ----------
def F(s, t0, U, b, log):
    s = acb(s); sig = s.real.lower(); sigU = s.real.upper()
    assert sig > arb(1.5), "Re s must exceed 3/2"
    W, What, Wmax, SAW = make_weight(s)
    t0 = arb(t0); N = len(b) - 1
    # t > t0
    direct = acb(0)
    for n in range(1, N + 1):
        if b[n] == 0: continue
        y = PI * n * t0
        direct += W(n) * b[n] * (PI * n) ** (-s) * acb(y).gamma_upper(s)
    e = (-PI * t0).exp()
    assert t0 > 0 and (PI * N * t0) > 2 * (sigU - 1)
    ratio = e * (1 + arb(1) / N).sqrt(); assert ratio < 1
    TAIL_D = Wmax * 108 / PI * amax(t0 ** (sig - 1), t0 ** (sigU - 1)) * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)
    # t < t0, u = 1/t in [1/t0, U]
    c = PI / (4 * q * q)
    if X == "zns": c = c / 4   # theta_4 has period 2q in the dual variable (ADDENDUM_PB_ZNS 2): c' = pi/(16 q^2)
    U_exact = repr(float(U)); U = arb(U_exact); assert c * U >= 1
    # Gauss-Legendre on [u, 2u] with the a-priori bound of Trefethen (ATAP, Thm 19.3):
    # |I - I_n| <= (64/15) M rho^(-2n) / (rho^2 - 1) * (half length), M = sup of |f| on the Bernstein ellipse E_rho, where I_n
    # has n + 1 nodes: with GLn nodes, n = GLn - 1 (fixed 28 Dec after V2 agy F1; the first version used n = GLn, 16 times too small).
    # On E_rho (rho = 4) around [u, 2u]: Re z >= 0.4375 u, |z| <= 2.5625 u.  For Re z > 0 the Poisson bounds above hold with
    # |z| in place of u and E(Re z) <= min(sqrt(pi/(c Re z))/2, e^(-c Re z)/(1 - e^(-3 c Re z))).
    RHO = arb(4); GLn = int(opt.get("gl", 40)); GL = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]
    phase = (abs(s.imag) * PI / 2).exp()
    def Ebound(x):
        a1 = (PI / (c * x)).sqrt() / 2
        den = 1 - (-3 * c * x).exp()   # a2 only when its denominator is positive (28 Dec, V2 agy B4-F1)
        if not den > 0: return a1
        a2 = (-c * x).exp() / den
        return a2 if (a2.is_finite() and a2 < a1) else a1
    def Mbound(u1, u2):
        rez = arb(u1) * arb("0.4375"); absz = arb(u2) * arb("1.28125")
        E = Ebound(rez)
        if X == "nacl": phi = 8 * absz ** arb(1.5) * E ** 3
        elif X == "cscl": phi = arb(1.5) * absz ** arb(1.5) * E * (1 + 2 * E) ** 2
        else: phi = absz ** arb(1.5) * E * (arb("0.75") * (1 + 2 * E) ** 2 + E ** 2 / 2)
        return amax(rez ** (-sig - 1), rez ** (-sigU - 1)) * phase * SAW * phi
    nodes = []; u1 = 1 / t0; nseg = 0; QERR = arb(0)
    while u1 < U:
        u2 = min(u1 * 2, U); h = (u2 - u1) / 2; m = (u2 + u1) / 2
        for xk, wk in GL:
            u = m + h * xk
            nodes.append((1 / acb(u), h * wk * (-(s + 1) * acb(u).log()).exp()))
        QERR += arb(64) / 15 * Mbound(u1, u2) * RHO ** (-2 * (GLn - 1)) / (RHO ** 2 - 1) * h
        u1 = u2; nseg += 1
    small = small_sum(s, What, nodes)
    QERR = QERR.upper(); small += acb(arb(0, QERR), arb(0, QERR))
    K = arb({"nacl": 64, "cscl": 75, "zns": 42}[X])
    TAIL_U = SAW * K / c * (-c * U).exp()
    lam = direct + small - W(0) * t0 ** s / s
    tail = (TAIL_D + TAIL_U).upper()
    lam += acb(arb(0, tail), arb(0, tail))
    val = lam * PI ** s * s.rgamma()
    log.update({"t0": str(t0), "N": N, "U": U.str(5), "U_exact": U_exact, "segments": nseg, "TAIL_D": TAIL_D.str(20),
                "TAIL_U": TAIL_U.str(20), "Wmax": Wmax.str(8), "sum_abs_What": SAW.str(8), "QERR": QERR.str(20), "GLn": GLn})
    return val

def main():
    sl = [parse_s(z) for z in argv[3:]]
    t0 = float(opt.get("t0", 1.0)); U = float(opt.get("U", 160 * (16 if X == "zns" else 4) * q * q / math.pi))
    N = int(220 / (math.pi * t0)) + 2
    b = b_table(N)
    res = {"crystal": X, "T": T, "q": q, "prec": ctx.prec, "controls": {}, "values": []}
    # C-fourier: W(n) from the CRT Fourier coefficients equals the direct product
    s = acb(3); W, What, _, _ = make_weight(s)
    worst = arb(0)
    for n in list(range(0, min(q, 40))) + [q + 1, 7 * q + 3]:
        v = sum((What[a] * (2 * PI * I * acb(a * n) / q).exp() for a in range(q)), acb(0))
        worst = max(worst, abs(v - W(n)).upper())
    res["controls"]["C-fourier"] = {"max_abs_diff": worst.str(5), "ok": bool(worst < arb(2) ** (30 - ctx.prec))}
    print("C-fourier", res["controls"]["C-fourier"], f"[{time.time() - T0:.0f}s]", flush=True)
    if "dry" in opt:
        json.dump(res, open(OUT, "w"), indent=1); return
    for s in sl:
        log = {}; t1 = time.time()
        v = F(s, t0, U, b, log)
        row = {"s": [s.real.str(30), s.imag.str(30)], "value_re": v.real.str(25, radius=True), "value_im": v.imag.str(25, radius=True),
               "sign_re": (1 if v.real > 0 else (-1 if v.real < 0 else 0)), "seconds": round(time.time() - t1, 1), **log}
        res["values"].append(row); print(json.dumps(row), flush=True)
        json.dump(res, open(OUT, "w"), indent=1)
    print(f"total {time.time() - T0:.0f}s")

main()
