"""PB, stage B (Arb) for ZnS with the prime 2 twisted. Method frozen in ADDENDUM_PB_ZNS2_2026-12-28.md (tag prereg/PINCE-PB-ZNS2).
F_chi(s) = sum_n b(n) chi(n) n^-s, chi(p) = -1 for p in T (2 in T), b(n) = [8|n] r3(n/4) - (1/2)[n = 3 mod 8] r3(n) (doubled coords).

Reduction (addendum section 2). W = Hecke weight of the odd primes of T (periodic mod q = prod of the odd primes), L = ord_q(4),
D = 1 - 4^(-L s):
  F_chi(s) = sum_{x in Z^3} Vt(|x|^2) (4|x|^2)^-s - (1/2) sum_{y in (2Z+1)^3} W(|y|^2) |y|^-2s,
  Vt(r) = [r odd] sum_{i<L} 4^(-(i+1)s) W(4^(i+2) r)/D - [r = 2 mod 4] sum_{i<L} 4^(-is) W(4^(i+1) r)/D,  Vt = 0 on 4 | r.
Theta.  Theta(t) = sum_{c mod 4q} Vh(c) th3(c/(2q) + 4it)^3 - (1/2) sum_{a mod q} Wh(a) th2(8a/q + 4it)^3,  Theta(oo) = Vt(0) = 0.
Polar term.  Theta(1/u) = C u^(3/2) + R(u),  C = sum_c Vh(c) G0(c)^3/(8q)^3 - (1/2) sum_a Wh(a) G(a;q)^3/(2q)^3.
Mellin.  pi^-s Gamma(s) F = sum_{n<=N} bt(n) (pi n)^-s Gamma(s, pi n t0) + int_{1/t0}^U u^(-s-1) R(u) du + C t0^(s-3/2)/(s-3/2) + tails,
  bt(4r) = r3(r) Vt(r), bt(n) = -(1/2) r3(n) W(n) on n = 3 mod 8.
Bounds.  th3(c/(2q) + 4i/u) has dual period 4q: c2 = pi/(64 q^2); each dual term <= sqrt(u)/2; E = sum_{m>=1} e^(-c2 u m^2):
  |R(u)| <= SA u^(3/2) E (3/4)(1 + 2E)^2,  SA = sum |Vh| + (1/2) sum |Wh|;  TAIL_U <= SA * 38/c2 * e^(-c2 U)  (c2 U >= 1);
  QERR: Gauss-Legendre, Trefethen ATAP Thm 19.3, rho = 4, exponent 2(GLn - 1), Bernstein ellipse Re z >= 0.4375 u1, |z| <= 2.5625 u1;
  TAIL_D: |bt(n)| <= Wmax * 54 n^(3/2), Wmax = max(max|Vt|, max|W|/2), same formula as pb_stageB.py.
Usage: python -I pb_stageB2.py <T as 2,3,17> <out.json> <s1> [<s2> ...]  options --t0, --U (default 160/c2), --gl, --prec, --dry
"""
import sys, json, time, math
from flint import arb, acb, ctx
ctx.prec = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--prec=")), 256))
T0 = time.time()
opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
argv = [a for a in sys.argv[1:] if not a.startswith("--")]
T, OUT = [int(p) for p in argv[0].split(",")], argv[1]
assert 2 in T and len(set(T)) == len(T)
TO = sorted(p for p in T if p != 2)
assert all(p % 2 == 1 and p > 2 and all(p % d for d in range(2, int(p ** .5) + 1)) for p in TO)
q = 1
for p in TO: q *= p
L = 1
while pow(4, L, q) != 1 % q: L += 1
M = 4 * q
PI = arb.pi(); I = acb(0, 1)


def leg(a: int, p: int) -> int:
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)


def e(x: acb) -> acb:
    return (2 * PI * I * x).exp()


def amax(a: arb, b: arb) -> arb:
    a, b = a.upper(), b.upper()
    return a if a > b else b


def r3_table(N: int) -> list:
    r3 = [0] * (N + 1); m = int(math.isqrt(N))
    for x in range(-m, m + 1):
        for y in range(-m, m + 1):
            for z in range(-m, m + 1):
                v = x * x + y * y + z * z
                if v <= N: r3[v] += 1
    return r3


def weights(s: acb):
    """W mod q (odd Hecke weight), Vt mod 4q, their DFTs, SA, Wmax."""
    Wq = []
    for r in range(q):
        v = acb(1)
        for p in TO:
            x = acb(p) ** (-2 * s); D = (1 - x) * (1 - p * x)
            al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
            v *= al + (be if r % p == 0 else 0) + ga * leg(-r, p)
        Wq.append(v)
    four = acb(4); D = 1 - four ** (-L * s)
    Vt = []
    for r in range(M):
        if r % 2 == 1: v = sum((four ** (-(i + 1) * s) * Wq[(pow(4, i + 2, q) * r) % q] for i in range(L)), acb(0)) / D
        elif r % 4 == 2: v = -sum((four ** (-i * s) * Wq[(pow(4, i + 1, q) * r) % q] for i in range(L)), acb(0)) / D
        else: v = acb(0)
        Vt.append(v)
    ex = [e(acb(k) / M) for k in range(M)]          # e(k/M), exact table
    Vh = [sum((Vt[r] * ex[(-c * r) % M] for r in range(M)), acb(0)) / M for c in range(M)]
    Wh = [sum((Wq[r] * ex[(-4 * a * r) % M] for r in range(q)), acb(0)) / q for a in range(q)]   # e(-ar/q) = e(-4ar/M)
    SA = sum((abs(v) for v in Vh), arb(0)).upper() + (sum((abs(v) for v in Wh), arb(0)) / 2).upper()
    Wmax = arb(0)
    for v in Vt: Wmax = amax(Wmax, abs(v))
    for v in Wq: Wmax = amax(Wmax, abs(v) / 2)
    return Wq, Vt, Vh, Wh, SA, Wmax


def polar_C(Vh: list, Wh: list) -> acb:
    G0 = [sum((e(acb(c * r * r % M) / M) for r in range(M)), acb(0)) for c in range(M)]
    Gq = [sum((e(acb(a * r * r % q) / q) for r in range(q)), acb(0)) for a in range(q)]
    return sum((Vh[c] * G0[c] ** 3 for c in range(M)), acb(0)) / (8 * q) ** 3 \
        - sum((Wh[a] * Gq[a] ** 3 for a in range(q)), acb(0)) / (2 * (2 * q) ** 3)


def polar_C_mean(Vt: list, Wq: list) -> acb:
    """C by the density (control C-polar): (1/8)[mean_{x mod 4q} Vt(|x|^2) - (1/2) mean_{y mod q} W(|y|^2)]."""
    cM = [0] * M
    for x in range(M):
        for y in range(M): cM[(x * x + y * y) % M] += 1
    c3 = [0] * M
    for a in range(M):
        if cM[a]:
            for z in range(M): c3[(a + z * z) % M] += cM[a]
    cq = [0] * q
    for x in range(q):
        for y in range(q):
            for z in range(q): cq[(x * x + y * y + z * z) % q] += 1
    return (sum((Vt[r] * c3[r] for r in range(M)), acb(0)) / M ** 3 - sum((Wq[r] * cq[r] for r in range(q)), acb(0)) / (2 * q ** 3)) / 8


def Theta(Vh: list, Wh: list, t: acb) -> acb:
    tot = acb(0)
    for c in range(M):
        tot += Vh[c] * acb(0).modular_theta(acb(c) / (2 * q) + 4 * I * t)[2] ** 3
    for a in range(q):
        tot -= Wh[a] * acb(0).modular_theta(acb(8 * a) / q + 4 * I * t)[1] ** 3 / 2
    return tot


def F(s: acb, t0f: float, Uf: float, r3: list, log: dict) -> acb:
    sig, sigU = s.real.lower(), s.real.upper()
    assert sig > arb(1.5)
    Wq, Vt, Vh, Wh, SA, Wmax = weights(s)
    C = polar_C(Vh, Wh)
    t0 = arb(t0f); N = int(220 / (math.pi * t0f)) + 2
    direct = acb(0)
    for n in range(1, N + 1):
        if n % 4 == 0: c_ = r3[n // 4] * Vt[(n // 4) % M]
        elif n % 8 == 3: c_ = -r3[n] * Wq[n % q] / 2
        else: continue
        direct += c_ * (PI * n) ** (-s) * acb(PI * n * t0).gamma_upper(s)
    ee = (-PI * t0).exp()
    assert (PI * N * t0) > 2 * (sigU - 1)
    ratio = ee * (1 + arb(1) / N).sqrt(); assert ratio < 1
    TAIL_D = Wmax * 108 / PI * amax(t0 ** (sig - 1), t0 ** (sigU - 1)) * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)
    c2 = PI / (64 * q * q)
    U_exact = repr(float(Uf)); U = arb(U_exact); assert c2 * U >= 1
    RHO = arb(4); GLn = int(opt.get("gl", 40)); GL = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]
    phase = (abs(s.imag) * PI / 2).exp()

    def Ebound(x: arb) -> arb:
        a1 = (PI / (c2 * x)).sqrt() / 2
        den = 1 - (-3 * c2 * x).exp()
        if not den > 0: return a1
        a2 = (-c2 * x).exp() / den
        return a2 if (a2.is_finite() and a2 < a1) else a1

    small = acb(0); QERR = arb(0); u1 = 1 / t0; nseg = 0
    while u1 < U:
        u2 = min(u1 * 2, U); h = (u2 - u1) / 2; m = (u2 + u1) / 2
        for xk, wk in GL:
            u = m + h * xk
            small += h * wk * (-(s + 1) * acb(u).log()).exp() * (Theta(Vh, Wh, 1 / acb(u)) - C * acb(u) ** arb(1.5))
        rez = m - arb(17) / 8 * h; absz = m + arb(17) / 8 * h
        E = Ebound(rez)
        Mb = amax(rez ** (-sig - 1), rez ** (-sigU - 1)) * phase * SA * absz ** arb(1.5) * E * arb("0.75") * (1 + 2 * E) ** 2
        QERR += arb(64) / 15 * Mb * RHO ** (-2 * (GLn - 1)) / (RHO ** 2 - 1) * h
        u1 = u2; nseg += 1
    QERR = QERR.upper(); small += acb(arb(0, QERR), arb(0, QERR))
    TAIL_U = SA * 38 / c2 * (-c2 * U).exp()
    lam = direct + small + C * t0 ** (s - arb(1.5)) / (s - arb(1.5))
    tail = (TAIL_D + TAIL_U).upper()
    lam += acb(arb(0, tail), arb(0, tail))
    val = lam * PI ** s * s.rgamma()
    log.update({"t0": str(t0), "N": N, "U": U.str(5), "U_exact": U_exact, "segments": nseg, "TAIL_D": TAIL_D.str(20),
                "TAIL_U": TAIL_U.str(20), "Wmax": Wmax.str(8), "sum_abs_What": SA.str(8), "QERR": QERR.str(20), "GLn": GLn,
                "L": L, "C_polar_re": C.real.str(40, radius=True), "C_polar_im": C.imag.str(40, radius=True)})
    return val


def main() -> None:
    sl = [acb(arb(z)) for z in argv[2:]]
    t0f = float(opt.get("t0", 1.0)); c2f = math.pi / (64 * q * q); Uf = float(opt.get("U", 160 / c2f))
    r3 = r3_table(int(220 / (math.pi * t0f)) + 4)
    res = {"crystal": "zns", "T": T, "q": q, "prec": ctx.prec, "controls": {}, "values": []}
    s = acb(3); Wq, Vt, Vh, Wh, _, _ = weights(s)
    worst = arb(0)
    for r in range(M):
        v = sum((Vh[c] * e(acb(c * r % M) / M) for c in range(M)), acb(0))
        worst = amax(worst, abs(v - Vt[r]))
    for r in range(q):
        v = sum((Wh[a] * e(acb(a * r % q) / q) for a in range(q)), acb(0))
        worst = amax(worst, abs(v - Wq[r]))
    res["controls"]["C-fourier"] = {"max_abs_diff": worst.str(5), "ok": bool(worst < arb(2) ** (30 - ctx.prec))}
    print("C-fourier", res["controls"]["C-fourier"], f"[{time.time() - T0:.0f}s]", flush=True)
    for sv in sl:   # C-polar: Gauss sums against the density
        Wq, Vt, Vh, Wh, _, _ = weights(sv)
        Cg, Cm = polar_C(Vh, Wh), polar_C_mean(Vt, Wq)
        print("C-polar", sv.real.str(6), "gauss", Cg.real.str(20), "mean", Cm.real.str(20), "overlap", Cg.overlaps(Cm), flush=True)
        res["controls"].setdefault("C-polar", []).append({"s": sv.real.str(10), "gauss": Cg.real.str(25, radius=True),
                                                          "mean": Cm.real.str(25, radius=True), "ok": bool(Cg.overlaps(Cm))})
    if "dry" in opt:
        json.dump(res, open(OUT, "w"), indent=1); return
    for sv in sl:
        log = {}; t1 = time.time()
        v = F(sv, t0f, Uf, r3, log)
        row = {"s": [sv.real.str(30), sv.imag.str(30)], "value_re": v.real.str(25, radius=True), "value_im": v.imag.str(25, radius=True),
               "sign_re": (1 if v.real > 0 else (-1 if v.real < 0 else 0)), "seconds": round(time.time() - t1, 1), **log}
        res["values"].append(row); print(json.dumps(row), flush=True)
        json.dump(res, open(OUT, "w"), indent=1)
    print(f"total {time.time() - T0:.0f}s")


if __name__ == "__main__":
    main()
