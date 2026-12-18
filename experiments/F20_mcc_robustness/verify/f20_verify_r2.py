"""F20 round 2 -- INDEPENDENT verifier recomputation (does not import arbtheta.py, hess.py, f20_e2.py or f20_e2b.py).

Method (mpmath, mp.dps = 70), same conventions as verify/f20_verify.py (round 1) but a fresh, faster implementation:
  * Explicit Cartesian bases (columns): BCT(A, C) -> sqrt(A) e1, sqrt(A) e2, (sqrt(A)/2, sqrt(A)/2, sqrt(C)/2);
    FCC = BCT(2^(1/3), 2*2^(1/3)), mcc = BCT(sqrt2, 2); covolume 1 checked.  Duals from B^{-T} (isoduality of mcc and
    FCC* = BCC are NOT assumed: the dual sums are computed from the dual bases).
  * T_c(L) = theta_L(c) + theta_{L*}(c);  D(c) = T_c(FCC) - T_c(mcc).
  * Diagonal Hessian entries at mcc for the 5 Frobenius-orthonormal traceless directions E (Bain, x2-y2, xy, xz, yz):
    d^2/dt^2 [theta_{exp(tE)L}(c) + theta_{exp(-tE)L*}(c)] at t = 0 = sum_x e^{-pi c q} [(2 pi c xEx)^2 - 4 pi c xE^2x]
    (closed form), summed over L and L*.  The Bain entry is also checked by a central finite difference of the
    deformed lattice sums (C3).
  * Lattice vectors enumerated once in an index box that provably contains |x|^2 <= QMAX, grouped in shells (equal q
    to 1e-50), and for scale c only the shells with q <= 2 + 330/(pi c) are used.  Tail bound (as in round 1):
    #{|x| < r} <= (4/3) pi (r + diam P)^3, weight polynomial bounded; printed relative to |D| and |h_Bain|.
  * R(a, b) = D(a) h_b / (D(b) h_a), h = Bain entry.  g(c) = D(c)/h_Bain(c); for h_a > 0, D(b) < 0, h_b < 0:
    R(a, b) = g(a)/g(b) and R - 1 has the sign of g(a) - g(b).
Usage: python3 -I f20_verify_r2.py <producer e2b_results.json> [mutant]
mutant in {none, noDual, x2y2AsBain, normMismatch, swapBCC}: deliberately altered variants used to show that the
comparison catches errors (swapBCC = BCC instead of FCC in D, which is NOT an error for a self-dual energy and must
NOT be caught).
"""
import sys, json, itertools, math, time, bisect
import mpmath as mp

mp.mp.dps = 70
PROD = json.load(open(sys.argv[1]))
MUT = sys.argv[2] if len(sys.argv) > 2 else "none"
QCUT = mp.mpf(330)
t0 = time.time()


def bct(A, C):
    sA, sC = mp.sqrt(A), mp.sqrt(C)
    return mp.matrix([[sA, 0, sA / 2], [0, sA, sA / 2], [0, 0, sC / 2]])


BASES = {"FCC": bct(mp.cbrt(2), 2 * mp.cbrt(2)), "BCC": bct(mp.cbrt(4), mp.cbrt(4)), "mcc": bct(mp.sqrt(2), mp.mpf(2))}
for k in list(BASES):
    assert abs(mp.det(BASES[k]) - 1) < mp.mpf(10) ** -60
    BASES[k + "*"] = (BASES[k] ** -1).T
s6, s2 = mp.sqrt(6), mp.sqrt(2)
EDIR = {"Bain": mp.diag([1 / s6, 1 / s6, -2 / s6]), "x2-y2": mp.diag([1 / s2, -1 / s2, 0]),
        "xy": mp.matrix([[0, 1 / s2, 0], [1 / s2, 0, 0], [0, 0, 0]]),
        "xz": mp.matrix([[0, 0, 1 / s2], [0, 0, 0], [1 / s2, 0, 0]]),
        "yz": mp.matrix([[0, 0, 0], [0, 0, 1 / s2], [0, 1 / s2, 0]])}


def enumerate_shells(B, QMAX, with_dirs, sign):
    Binv = B ** -1
    fro = float(mp.sqrt(sum(Binv[i, j] ** 2 for i in range(3) for j in range(3))))
    N = int(math.ceil(fro * math.sqrt(float(QMAX)))) + 1
    Bf = [[float(B[i, j]) for j in range(3)] for i in range(3)]
    shells = {}
    for n in itertools.product(range(-N, N + 1), repeat=3):
        if n == (0, 0, 0):
            continue
        xf = [sum(Bf[i][j] * n[j] for j in range(3)) for i in range(3)]
        if xf[0] ** 2 + xf[1] ** 2 + xf[2] ** 2 > float(QMAX) * 1.02:
            continue
        x = B * mp.matrix(list(n))
        q = x[0] ** 2 + x[1] ** 2 + x[2] ** 2
        key = mp.nstr(q, 50)
        s = shells.setdefault(key, {"q": q, "n": 0, "w1": {k: mp.mpf(0) for k in EDIR}, "w2": {k: mp.mpf(0) for k in EDIR}})
        s["n"] += 1
        if with_dirs:
            for k, E in EDIR.items():
                Es = sign * E
                xEx = (x.T * Es * x)[0]
                xE2x = (x.T * Es * Es * x)[0]
                s["w1"][k] += 4 * xEx ** 2           # (2 xEx)^2
                s["w2"][k] += 4 * xE2x
    return sorted(shells.values(), key=lambda s: s["q"])


QMAX = 2 + QCUT / (mp.pi * 1)          # enough for every c >= 1
SH = {}
for nm in ("FCC", "FCC*", "BCC", "BCC*"):
    SH[nm] = enumerate_shells(BASES[nm], QMAX, False, 1)
SH["mcc"] = enumerate_shells(BASES["mcc"], QMAX, True, 1)
SH["mcc*"] = enumerate_shells(BASES["mcc*"], QMAX, True, -1)     # (exp(tE)L)* = exp(-tE) L*
QF = {k: [float(x["q"]) for x in v] for k, v in SH.items()}


def upto(nm, c):
    """shells of nm with q <= 2 + 330/(pi c) (float cut with a 1e-9 margin: only adds shells)."""
    return SH[nm][:bisect.bisect_right(QF[nm], float(2 + QCUT / (mp.pi * c)) * (1 + 1e-9))]


print("shells:", {k: len(v) for k, v in SH.items()}, f"[{time.time()-t0:.0f}s]", flush=True)
print("min norms^2:", {k: mp.nstr(v[0]["q"], 8) for k, v in SH.items()}, flush=True)


def theta_m1(nm, c):
    pc = mp.pi * c
    return mp.fsum(s["n"] * mp.exp(-pc * s["q"]) for s in upto(nm, c))


def hdiag(c):
    pc = mp.pi * c
    out = {}
    for k in EDIR:
        tot = mp.mpf(0)
        for nm in ("mcc", "mcc*"):
            if MUT == "noDual" and nm == "mcc*":
                continue
            tot += mp.fsum(mp.exp(-pc * s["q"]) * (pc ** 2 * s["w1"][k] - pc * s["w2"][k]) for s in upto(nm, c))
        if MUT == "noDual":
            tot *= 2
        out[k] = tot
    return out


def Dfun(c):
    other = "BCC" if MUT == "swapBCC" else "FCC"
    if MUT == "noDual":
        return 2 * theta_m1(other, c) - 2 * theta_m1("mcc", c)
    return theta_m1(other, c) + theta_m1(other + "*", c) - theta_m1("mcc", c) - theta_m1("mcc*", c)


CACHE = {}


def data(c):
    c = mp.mpf(c)
    k = mp.nstr(c, 30)
    if k not in CACHE:
        CACHE[k] = (Dfun(c), hdiag(c))
    return CACHE[k]


def hB(c, role):
    h = data(c)[1]["Bain"]
    if MUT == "x2y2AsBain" and role == "a":
        h = data(c)[1]["x2-y2"]
    if MUT == "normMismatch" and role == "a":
        h = 6 * h                          # Bain direction diag(1,1,-2) not divided by sqrt6 (second derivative x6)
    return h


def R(a, b):
    Da, Db = data(a)[0], data(b)[0]
    return Da * hB(b, "b") / (Db * hB(a, "a"))


def tail_rel(c):
    """Round-1 tail bound for the theta and Hessian sums at scale c, relative to min(|D(c)|, |h_Bain(c)|)."""
    c = mp.mpf(c)
    R2 = 2 + QCUT / (mp.pi * c)
    worst = mp.mpf(0)
    for nm in ("FCC", "FCC*", "mcc", "mcc*"):
        B = BASES[nm]
        d = sum(mp.sqrt(sum(B[i, j] ** 2 for i in range(3))) for j in range(3))
        Rr = mp.sqrt(R2)
        tot = mp.mpf(0)
        for k in range(0, 400):
            r = Rr + k
            poly = 1 + (2 * mp.pi * c * (r + 1) ** 2) ** 2 + 4 * mp.pi * c * (r + 1) ** 2
            tot += mp.mpf(4) / 3 * mp.pi * (r + 1 + d) ** 3 * poly * mp.exp(-mp.pi * c * r ** 2)
        worst = max(worst, tot)
    D, h = data(c)
    return worst / min(abs(D), abs(h["Bain"]))


B7 = ["1", "2", "3", "6", "9", "9.5", "9.8"]
fail = []

# 0. b data: Bain the only negative diagonal entry, D(b) < 0
print("\n== b data", flush=True)
for b in B7:
    D, h = data(b)
    ok = D < 0 and h["Bain"] < 0 and all(h[k] > 0 for k in EDIR if k != "Bain")
    print(f"b={b:>4}: D={mp.nstr(D, 10)} h: " + " ".join(f"{k}={mp.nstr(v, 8)}" for k, v in h.items())
          + f"  -> Bain only negative & D<0: {ok}", flush=True)
    if not ok:
        fail.append(f"b data {b}")

# 1. C1 and Part A
print("\n== C1 / Part A (producer values from E2/e2_output.txt)", flush=True)
PA = {("30", "1"): "0.827339029022298", ("50", "1"): "1.026477634", ("60", "1"): "1.232263465",
      ("60", "3"): "1.205714594", ("100", "9"): "1.958845672", ("40", "1"): "0.8966190414", ("100", "9.8"): "0.2563328753"}
for (a, b), pv in PA.items():
    r = R(a, b)
    Da, ha = data(a)
    pd = Da > 0 and all(v > 0 for v in ha.values())
    dev = abs(r / mp.mpf(pv) - 1)
    tol = mp.mpf(10) ** -(len(pv.split(".")[1]) - 1)
    print(f"({a},{b}): R = {mp.nstr(r, 16)}  producer {pv}  rel.dev {mp.nstr(dev, 3)}  H_a PD & D(a)>0: {pd}  "
          f"verdict {'R>=1' if r >= 1 else 'R<1'}", flush=True)
    if dev > tol or not pd:
        fail.append(f"PartA {a},{b}")

# 2. crossover a*(b) by bisection (to 1e-12), compared with the producer's B1 brackets
print("\n== a*(b), own bisection on [30, 200]", flush=True)
br = {r["b"]: r for r in PROD["B1"]}
astar = {}
for b in B7:
    lo, hi = mp.mpf(30), mp.mpf(200)
    if not (R(lo, b) < 1 < R(hi, b)):
        print(f"b={b}: no sign change at 30/200"); fail.append(f"a* {b}"); continue
    while hi - lo > mp.mpf(10) ** -12:
        m = (lo + hi) / 2
        if R(m, b) < 1:
            lo = m
        else:
            hi = m
    astar[b] = (lo + hi) / 2
    plo, phi = mp.mpf(br[b]["a_lo_dec"]), mp.mpf(br[b]["a_hi_dec"])
    inside = plo < astar[b] < phi
    print(f"b={b:>4}: a* = {mp.nstr(astar[b], 14)}  producer [{br[b]['a_lo_dec']}, {br[b]['a_hi_dec']}]  inside: {inside}"
          f"  (distances {mp.nstr(astar[b] - plo, 3)}, {mp.nstr(phi - astar[b], 3)})", flush=True)
    if not inside:
        fail.append(f"a* {b}")
    CACHE.clear()

# 3. C3 at (60, 1)
print("\n== C3 at (60, 1)", flush=True)
D60, h60 = data(60); D1, h1 = data(1)
dFB = D60 / (-D1); dloc = hB(60, "a") / (-hB(1, "b")); delta = (dFB + dloc) / 2
sec_cf = h60["Bain"] + delta * h1["Bain"]
Dtot = D60 + delta * D1


def Tdef(c, t):          # T_c of exp(tE_Bain) mcc (dual deformed by exp(-tE)), from the deformed shells
    pc = mp.pi * c
    G = mp.diag([mp.exp(t / s6), mp.exp(t / s6), mp.exp(-2 * t / s6)])
    tot = mp.mpf(0)
    for nm, Gm in (("mcc", G), ("mcc*", G ** -1)):
        B = Gm * BASES[nm]
        Bf = [[float(B[i, j]) for j in range(3)] for i in range(3)]
        N = 12
        for n in itertools.product(range(-N, N + 1), repeat=3):
            if n == (0, 0, 0):
                continue
            xf = [sum(Bf[i][j] * n[j] for j in range(3)) for i in range(3)]
            if xf[0] ** 2 + xf[1] ** 2 + xf[2] ** 2 > 30:      # e^{-pi*60*30} negligible
                continue
            x = B * mp.matrix(list(n))
            tot += mp.exp(-pc * (x[0] ** 2 + x[1] ** 2 + x[2] ** 2))
    return tot


hh = mp.mpf(10) ** -20
f = lambda t: Tdef(60, t) + delta * Tdef(1, t)
mp.mp.dps = 110
sec_fd = (f(hh) - 2 * f(mp.mpf(0)) + f(-hh)) / hh ** 2
mp.mp.dps = 70
pc3 = PROD["controls"]["C3"]
print(f"delta_loc = {mp.nstr(dloc, 12)} (producer {pc3['delta_loc']}), delta_FB = {mp.nstr(dFB, 12)} (producer {pc3['delta_FB']})")
print(f"Bain 2nd derivative: closed form {mp.nstr(sec_cf, 10)}, finite difference {mp.nstr(sec_fd, 10)} "
      f"(producer {pc3['bain_second_derivative']})")
print(f"D_total = {mp.nstr(Dtot, 10)} (producer {pc3['D_total']});  C3 ok: {sec_cf < 0 and sec_fd < 0 and Dtot > 0}", flush=True)
if not (sec_cf < 0 and sec_fd < 0 and Dtot > 0):
    fail.append("C3")
for nm, mine, pv in (("dloc", dloc, pc3["delta_loc"]), ("dFB", dFB, pc3["delta_FB"]), ("sec", sec_cf, pc3["bain_second_derivative"]),
                     ("Dtot", Dtot, pc3["D_total"])):
    pmid = mp.mpf(pv.strip("[").split("+/-")[0])
    d = abs(mine / pmid - 1)
    print(f"  {nm}: rel.dev {mp.nstr(d, 3)}")
    if d > mp.mpf(10) ** -6:
        fail.append(f"C3 {nm}")

# 4. fine grid a = 11, 11.05, ..., 200: h_a PD, D(a) > 0, monotonicity of g, sign changes of R - 1 for all 7 b
print("\n== fine grid a = 11 + 0.05 k, k = 0..3780", flush=True)
gb = {b: data(b)[0] / hB(b, "b") for b in B7}
prev = None; nonmono = []; minpd = mp.inf; notpd = []
sgn = {b: [] for b in B7}
gridpts = [mp.mpf(11) + mp.mpf(k) / 20 for k in range(3781)]
for a in gridpts:
    Da, ha = data(a)
    rel = min(v for v in ha.values()) / (Da if Da > 0 else 1)
    if not (Da > 0 and all(v > 0 for v in ha.values())):
        notpd.append(float(a))
    g = Da / hB(a, "a")
    if prev is not None and not g > prev:
        nonmono.append(float(a))
    prev = g
    for b in B7:
        sgn[b].append(1 if g > gb[b] else -1)
    CACHE.pop(mp.nstr(a, 30), None)
print(f"points with H_a not PD or D(a) <= 0: {len(notpd)} {notpd[:5]}")
print(f"g(a) = D(a)/h_Bain(a) strictly increasing along the grid: {not nonmono} (violations {len(nonmono)} {nonmono[:5]})")
for b in B7:
    ch = [float(gridpts[i + 1]) for i in range(len(gridpts) - 1) if sgn[b][i] != sgn[b][i + 1]]
    print(f"b={b:>4}: R<1 at {sgn[b].count(-1)}, R>1 at {sgn[b].count(1)}, sign changes (right point) {ch}")
    if len(ch) != 1:
        fail.append(f"finegrid {b}")
    pb = [r for r in PROD["B2"] if r["b"] == b][0]
    # compare with the producer's 0.5-grid counts: points of the 0.5 grid are every 10th point of the fine grid
    coarse = sgn[b][::10]
    if (coarse.count(-1), coarse.count(1)) != (pb["n_minus"], pb["n_plus"]):
        fail.append(f"B2 counts {b}")
        print(f"   0.5-subgrid counts {coarse.count(-1)}/{coarse.count(1)} vs producer {pb['n_minus']}/{pb['n_plus']}  MISMATCH")
    else:
        print(f"   0.5-subgrid counts {coarse.count(-1)}/{coarse.count(1)} = producer")

# 5. non-Bain diagonal entries at a = 200 and tail bounds
print("\n== a = 200: all diagonal entries", flush=True)
D200, h200 = data(200)
print("D(200) =", mp.nstr(D200, 10), " " + " ".join(f"{k}={mp.nstr(v, 10)}" for k, v in h200.items()))
if not all(v > 0 for v in h200.values()):
    fail.append("PD at 200")
for c in ("1", "11", "60", "200"):
    print(f"tail bound / min(|D|, |h_Bain|) at c={c}: {mp.nstr(tail_rel(c), 3)}")

print(f"\nMUTANT={MUT}  FAILED CHECKS: {fail if fail else 'none'}  [{time.time()-t0:.0f}s]")
