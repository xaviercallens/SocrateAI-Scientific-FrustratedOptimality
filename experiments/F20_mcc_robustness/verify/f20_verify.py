"""F20 round 1 -- INDEPENDENT verifier recomputation (does not import arbtheta.py, hess.py or f20_e1.py).

Method (mpmath, mp.dps = 70):
  * Lattices given by explicit Cartesian basis matrices B (columns).  BCT(A, C): points (sqrt(A) i, sqrt(A) j, sqrt(C) k),
    (i,j,k) in Z^3 u (Z+1/2)^3  ->  basis sqrt(A) e1, sqrt(A) e2, (sqrt(A)/2, sqrt(A)/2, sqrt(C)/2).
    FCC = BCT(2^(1/3), 2*2^(1/3)), BCC = BCT(2^(2/3), 2^(2/3)), mcc = BCT(sqrt2, 2); all covolume 1 (checked).
  * Dual lattice from the dual basis B^{-T} (isoduality of mcc and FCC* = BCC are NOT assumed, they are checked).
  * theta_L(c) - 1 = sum over explicit lattice vectors x != 0 with |x|^2 <= R^2, pi*c*R^2 = 330 (see tail bound below).
  * T_c(L) = theta_L(c) + theta_{L*}(c);  D(c) = T_c(FCC) - T_c(mcc);  scale(c) = T_c(mcc) - 2.
  * Second derivatives of t -> T_c(exp(tE) L) at t = 0, (exp(tE)L)* = exp(-tE) L*, for
       E1 = diag(1,1,-2)/sqrt6 (Bain), E2 = diag(1,-1,0)/sqrt2, E3 = (e1e2^T+e2e1^T)/sqrt2, E4 = (e1e3^T+e3e1^T)/sqrt2
    (z = tetragonal c-axis) computed TWO ways: (i) central finite differences of the lattice sum, step h = 1e-15,
    deformed vectors recomputed from exp(tE) (diagonal E: exact exponentials; off-diagonal E: mpmath expm);
    (ii) the closed form sum e^{-pi c q} [ (2 pi c x^T E x)^2 - 4 pi c x^T E^2 x ].  First derivatives also reported.
  * Tail bound: for |x| > R the number of lattice points with |x| < r is <= (4/3) pi (r + diam P)^3 (covolume 1, P the
    fundamental parallelepiped), so the tail of sum |x|^4 (2 pi c)^2 ... e^{-pi c |x|^2} is bounded by
    sum_{k>=0} 4 pi (R+k+1+d)^2 * poly(R+k+1) * e^{-pi c (R+k)^2}; evaluated below, must be < 1e-120.
Usage: python3 -I f20_verify.py <producer e1_results.json> [mutant]
mutant in {none, swapBCC, bccOnly, noDual, signflip}, or largeA (exploratory g(c), c up to 400): deliberately altered variants used to show the comparison catches
errors (swapBCC = BCC in place of FCC in D; it is NOT an error since T(BCC) = T(FCC) for a self-dual energy, and must
therefore NOT be caught).
"""
import sys, json, itertools, math
import mpmath as mp

mp.mp.dps = 70
PROD = json.load(open(sys.argv[1]))
MUT = sys.argv[2] if len(sys.argv) > 2 else "none"
A_GRID = ["10.8", "11", "12", "13", "16", "20", "24", "30"]
B_GRID = ["1", "1.25", "1.5", "2", "3", "4", "5", "6", "8", "9", "9.5", "9.8", "10", "10.5", "10.7"]
QCUT = mp.mpf(330)             # pi*c*R^2
H = mp.mpf(10) ** -15
Q0 = mp.mpf(0)                 # R^2 = Q0 + QCUT/(pi c); Q0 = 2 in largeA mode so the first shells are always included


def bct_basis(A, C):
    sA, sC = mp.sqrt(A), mp.sqrt(C)
    return mp.matrix([[sA, 0, sA / 2], [0, sA, sA / 2], [0, 0, sC / 2]])


LAT = {"FCC": bct_basis(mp.cbrt(2), 2 * mp.cbrt(2)),
       "BCC": bct_basis(mp.cbrt(4), mp.cbrt(4)),
       "mcc": bct_basis(mp.sqrt(2), mp.mpf(2))}
for nm, B in LAT.items():
    assert abs(mp.det(B) - 1) < mp.mpf(10) ** -60, nm


def dual(B):
    return (B ** -1).T


VEC_CACHE = {}


def vectors(B, R2, key):
    """All x = B n != 0 with |x|^2 <= R2 (explicit enumeration of n in a box that provably contains them)."""
    k = (key, float(R2))
    if k in VEC_CACHE:
        return VEC_CACHE[k]
    Bf = [[float(B[i, j]) for j in range(3)] for i in range(3)]
    Binv = B ** -1
    fro = float(mp.sqrt(sum(Binv[i, j] ** 2 for i in range(3) for j in range(3))))   # Frobenius >= operator 2-norm
    N = int(math.ceil(fro * math.sqrt(float(R2)))) + 1   # |n| <= ||B^-1|| |x|
    lim = float(R2) * 1.05                                # 5% margin, float only for selection
    out = []
    for n in itertools.product(range(-N, N + 1), repeat=3):
        if n == (0, 0, 0):
            continue
        x = [sum(Bf[i][j] * n[j] for j in range(3)) for i in range(3)]
        if x[0] * x[0] + x[1] * x[1] + x[2] * x[2] <= lim:
            v = B * mp.matrix([n[0], n[1], n[2]])
            out.append((v[0], v[1], v[2]))
    VEC_CACHE[k] = out
    return out


def theta_m1(vecs, c, G=None):
    """sum_{x != 0} exp(-pi c |G x|^2) (G = deformation matrix or None)."""
    s = mp.mpf(0)
    pc = mp.pi * c
    for v in vecs:
        if G is None:
            q = v[0] ** 2 + v[1] ** 2 + v[2] ** 2
        else:
            w = (G[0, 0] * v[0] + G[0, 1] * v[1] + G[0, 2] * v[2], G[1, 0] * v[0] + G[1, 1] * v[1] + G[1, 2] * v[2],
                 G[2, 0] * v[0] + G[2, 1] * v[1] + G[2, 2] * v[2])
            q = w[0] ** 2 + w[1] ** 2 + w[2] ** 2
        s += mp.exp(-pc * q)
    return s


def closed_d1_d2(vecs, c, E):
    pc = mp.pi * c
    d1 = d2 = mp.mpf(0)
    E2 = E * E
    for v in vecs:
        x = mp.matrix([v[0], v[1], v[2]])
        q = (x.T * x)[0]
        xEx = (x.T * E * x)[0]
        xE2x = (x.T * E2 * x)[0]
        w = mp.exp(-pc * q)
        d1 += -2 * pc * xEx * w
        d2 += ((2 * pc * xEx) ** 2 - 4 * pc * xE2x) * w
    return d1, d2


s6, s2 = mp.sqrt(6), mp.sqrt(2)
EDIR = {"Bain": mp.diag([1 / s6, 1 / s6, -2 / s6]), "x2-y2": mp.diag([1 / s2, -1 / s2, 0]),
        "xy": mp.matrix([[0, 1 / s2, 0], [1 / s2, 0, 0], [0, 0, 0]]),
        "xz": mp.matrix([[0, 0, 1 / s2], [0, 0, 0], [1 / s2, 0, 0]])}


def tail_bound(B, c, R2):
    d = sum(mp.sqrt(sum(B[i, j] ** 2 for i in range(3))) for j in range(3))        # diam of fundamental parallelepiped <= sum |b_i|
    R = mp.sqrt(R2)
    tot = mp.mpf(0)
    for k in range(0, 400):
        r = R + k
        poly = 1 + (2 * mp.pi * c * (r + 1) ** 2) ** 2 + 4 * mp.pi * c * (r + 1) ** 2   # >= |(2pc xEx)^2 - 4pc xE^2x|
        tot += mp.mpf(4) / 3 * mp.pi * (r + 1 + d) ** 3 * poly * mp.exp(-mp.pi * c * r ** 2)
    return tot


RES = {}


def scale_data(cs):
    c = mp.mpf(cs)
    R2 = Q0 + QCUT / (mp.pi * c)
    out = {"c": cs}
    T = {}
    for nm in ("FCC", "BCC", "mcc"):
        B = LAT[nm]
        vL = vectors(B, R2, nm)
        vD = vectors(dual(B), R2, nm + "*")
        tL, tD = theta_m1(vL, c), theta_m1(vD, c)
        if MUT == "noDual":
            tD = tL
        T[nm] = (tL, tD)
    out["theta_m1"] = {k: (mp.nstr(v[0], 20), mp.nstr(v[1], 20)) for k, v in T.items()}
    other = "BCC" if MUT == "swapBCC" else "FCC"
    D = (T[other][0] + T[other][1]) - (T["mcc"][0] + T["mcc"][1])
    if MUT == "bccOnly":            # wrong: 2 theta_BCC - 2 theta_mcc (forgets that FCC* = BCC enters with FCC)
        D = 2 * T["BCC"][0] - 2 * T["mcc"][0]
    if MUT == "signflip":
        D = -D
    out["D"] = D
    out["scale"] = T["mcc"][0] + T["mcc"][1]
    out["isodual_mcc"] = mp.nstr((T["mcc"][0] - T["mcc"][1]) / T["mcc"][0], 5)
    out["FCCdual_eq_BCC"] = mp.nstr((T["FCC"][1] - T["BCC"][0]) / T["BCC"][0], 5)
    # Hessian diagonal entries at mcc
    B = LAT["mcc"]
    vL, vD = vectors(B, R2, "mcc"), vectors(dual(B), R2, "mcc*")
    out["tail_bound"] = max(tail_bound(LAT[n], c, R2) for n in LAT) + max(tail_bound(dual(LAT[n]), c, R2) for n in LAT)
    hfd, hcf, g1 = {}, {}, {}
    for nm, E in EDIR.items():
        def Tt(t):
            G, Gi = mp.expm(t * E), mp.expm(-t * E)
            a = theta_m1(vL, c, G)
            b = theta_m1(vD, c, Gi) if MUT != "noDual" else a
            return a + b
        f0 = out["scale"] if MUT != "noDual" else 2 * T["mcc"][0]
        hfd[nm] = (Tt(H) - 2 * f0 + Tt(-H)) / H ** 2
        d1L, d2L = closed_d1_d2(vL, c, E)
        d1D, d2D = closed_d1_d2(vD, c, -E)
        if MUT == "noDual":
            d1D, d2D = d1L, d2L
        hcf[nm] = d2L + d2D
        g1[nm] = d1L + d1D
    if MUT == "signflip":
        hfd = {k: -v for k, v in hfd.items()}; hcf = {k: -v for k, v in hcf.items()}
    out["h_fd"], out["h_cf"], out["grad"] = hfd, hcf, g1
    return out


def main():
    cs_all = A_GRID + B_GRID
    for cs in cs_all:
        RES[cs] = scale_data(cs)
        r = RES[cs]
        print(f"c={cs:>5}: D={mp.nstr(r['D'], 12)} scale={mp.nstr(r['scale'], 10)} "
              + " ".join(f"{k}:{mp.nstr(r['h_fd'][k] / r['scale'], 9)}" for k in EDIR)
              + f" |fd-cf|rel={mp.nstr(max(abs(r['h_fd'][k] - r['h_cf'][k]) / abs(r['h_cf'][k]) for k in EDIR), 3)}"
              + f" |grad|/scale={mp.nstr(max(abs(v) for v in r['grad'].values()) / r['scale'], 3)}"
              + f" tail<={mp.nstr(r['tail_bound'], 3)} mcc*-mcc rel={r['isodual_mcc']} FCC*-BCC rel={r['FCCdual_eq_BCC']}",
              flush=True)
    # grid comparison
    prod = {(g["a"], g["b"]): g for g in PROD["grid"]}
    worst = {"dFB": 0.0, "dloc": 0.0, "ratio": 0.0, "norm": 0.0}
    verdict_mismatch = 0
    rows = []
    for a in A_GRID:
        for b in B_GRID:
            ra, rb = RES[a], RES[b]
            dFB = ra["D"] / (-rb["D"])
            hb = rb["h_fd"]["Bain"]
            neg = [k for k in EDIR if rb["h_fd"][k] < 0]
            dloc = min((ra["h_fd"][k] / (-rb["h_fd"][k]) for k in neg), default=mp.inf)
            ratio = dFB / dloc if dloc != mp.inf else mp.mpf(0)
            normd = dFB * rb["scale"] / ra["scale"]
            holds = dFB < dloc and dFB > 0
            p = prod[(a, b)]
            pdFB = mp.mpf(p["delta_FB_lo"])          # float midpoint (the 8-digit string would cap agreement at ~1e-8)
            pdloc = mp.mpf(p["delta_loc_lo"]) if p["delta_loc_lo"] != float("inf") else mp.inf
            e1 = float(abs(dFB / pdFB - 1))
            e2 = 0.0 if (dloc == mp.inf and pdloc == mp.inf) else (float(abs(dloc / pdloc - 1)) if pdloc != mp.inf and dloc != mp.inf else float("inf"))
            e3 = float(abs(ratio - p["ratio_FB_over_loc"])) if p["ratio_FB_over_loc"] else float(abs(ratio))
            e4 = float(abs(normd / p["delta_FB_normalised"] - 1))
            worst["dFB"] = max(worst["dFB"], e1); worst["dloc"] = max(worst["dloc"], e2)
            worst["ratio"] = max(worst["ratio"], e3); worst["norm"] = max(worst["norm"], e4)
            if holds != (p["verdict"] == "H-meta holds"):
                verdict_mismatch += 1
            rows.append((a, b, dFB, dloc, ratio, normd, neg, holds, e1, e2))
    for (a, b, dFB, dloc, ratio, normd, neg, holds, e1, e2) in rows:
        if (a, b) in {("10.8", "1"), ("12", "3"), ("30", "1"), ("30", "9.8"), ("11", "10.7"), ("16", "6"), ("10.8", "9.8"),
                      ("12", "1"), ("20", "9.5"), ("24", "10"), ("13", "8"), ("30", "10.7")}:
            print(f"a={a:>5} b={b:>5}: dFB={mp.nstr(dFB, 10)} dloc={mp.nstr(dloc, 10)} neg={neg} ratio={mp.nstr(ratio, 8)}"
                  f" norm={mp.nstr(normd, 8)} H-meta={'holds' if holds else 'FAILS'}  rel.dev vs producer: dFB {e1:.1e} dloc {e2:.1e}")
    print("WORST relative deviation vs producer (120 points):", {k: f"{v:.2e}" for k, v in worst.items()})
    print("verdict mismatches vs producer:", verdict_mismatch)
    held = sum(1 for r in rows if r[7])
    fin = [r for r in rows if r[3] != mp.inf]
    print(f"H-meta holds at {held}/120; max ratio over finite dloc = {mp.nstr(max(r[4] for r in fin), 10)} at "
          f"{max(fin, key=lambda r: r[4])[:2]}")
    nn = [abs(r[5]) for r in rows]; aa = [abs(r[2]) for r in rows]
    print(f"abs spread dFB = {mp.nstr(max(aa) / min(aa), 6)}; normalised spread = {mp.nstr(max(nn) / min(nn), 6)} "
          f"(min {mp.nstr(min(nn), 6)} at {rows[nn.index(min(nn))][:2]}, max {mp.nstr(max(nn), 6)} at {rows[nn.index(max(nn))][:2]})")
    # Bain sign check
    for b in B_GRID:
        hb = RES[b]["h_fd"]
        print(f"b={b:>5}: Bain h_b/scale = {mp.nstr(hb['Bain'] / RES[b]['scale'], 8)}; other entries > 0: "
              f"{all(hb[k] > 0 for k in EDIR if k != 'Bain')}")
    # factorisation g(c) = D(c)/h_Bain(c)
    g = {c: RES[c]["D"] / RES[c]["h_fd"]["Bain"] for c in cs_all}
    fe = 0.0
    for (a, b, dFB, dloc, ratio, *_r) in fin:
        fe = max(fe, float(abs(ratio / (g[a] / g[b]) - 1)))
    print("factorisation ratio = g(a)/g(b): max rel dev", f"{fe:.2e}")
    print("g(a):", {a: mp.nstr(g[a], 8) for a in A_GRID})
    print("g(b), b<a_h:", {b: mp.nstr(g[b], 8) for b in B_GRID if RES[b]['h_fd']['Bain'] < 0})
    # rank-1 test on the PRODUCER's own table: ratio[a][b] * ratio[a0][b0] == ratio[a][b0] * ratio[a0][b]
    P = {(r["a"], r["b"]): r["ratio_FB_over_loc"] for r in PROD["grid"]}
    bf = [b for b in B_GRID if P[("12", b)] > 0]
    rk = max(abs(P[(a, b)] * P[("12", "1")] / (P[(a, "1")] * P[("12", b)]) - 1) for a in A_GRID for b in bf)
    print("producer table rank-1 test, max |r(a,b) r(12,1)/(r(a,1) r(12,b)) - 1| =", f"{rk:.2e}")
    # truncation stability: recompute a=30 and b=1 with 50% larger cutoff
    global QCUT
    q0 = QCUT; QCUT = q0 * mp.mpf("1.5")
    for cs in ("1", "30"):
        r2 = scale_data(cs)
        print(f"cutoff x1.5 at c={cs}: rel change D {mp.nstr(abs(r2['D'] / RES[cs]['D'] - 1), 3)}, "
              f"Bain {mp.nstr(abs(r2['h_fd']['Bain'] / RES[cs]['h_fd']['Bain'] - 1), 3)}")
    QCUT = q0


def large_a():
    """Exploratory (not preregistered): g(c) = D(c)/h_Bain(c) for large c, to see whether sup g(a) < g(1)."""
    global Q0
    Q0 = mp.mpf(2)
    for cs in ("30", "40", "60", "100", "200", "400"):
        r = scale_data(cs)
        print(f"c={cs:>4}: D/scale={mp.nstr(r['D'] / r['scale'], 10)} Bain/scale={mp.nstr(r['h_fd']['Bain'] / r['scale'], 10)} "
              f"g={mp.nstr(r['D'] / r['h_fd']['Bain'], 12)} tail<={mp.nstr(r['tail_bound'], 3)} scale={mp.nstr(r['scale'], 5)}",
              flush=True)


def crossing():
    """Exploratory (not preregistered): bisect a* with g(a*) = g(1), i.e. delta_FB/delta_loc = 1 at (a*, b=1), and
    evaluate H-meta directly (delta_FB vs delta_loc, no use of the factorisation) at (60, 1), (60, 3), (100, 9)."""
    global Q0
    Q0 = mp.mpf(2)
    g = lambda cs: (lambda r: r["D"] / r["h_fd"]["Bain"])(scale_data(cs))
    g1 = g("1")
    lo_, hi_ = mp.mpf(40), mp.mpf(60)
    for _ in range(18):
        mid = (lo_ + hi_) / 2
        if g(mp.nstr(mid, 15)) < g1:
            lo_ = mid
        else:
            hi_ = mid
    print(f"g(1) = {mp.nstr(g1, 12)};  g(a) = g(1) at a* in [{mp.nstr(lo_, 8)}, {mp.nstr(hi_, 8)}]", flush=True)
    for a, b in (("40", "1"), ("50", "1"), ("60", "1"), ("60", "3"), ("100", "9"), ("100", "9.8")):
        ra, rb = scale_data(a), scale_data(b)
        dFB = ra["D"] / (-rb["D"])
        neg = [k for k in EDIR if rb["h_fd"][k] < 0]
        dloc = min(ra["h_fd"][k] / (-rb["h_fd"][k]) for k in neg)
        print(f"a={a:>4} b={b:>4}: dFB={mp.nstr(dFB, 10)} dloc={mp.nstr(dloc, 10)} ({neg}) ratio={mp.nstr(dFB / dloc, 8)} "
              f"-> H-meta {'holds' if dFB < dloc else 'FAILS'}; h_a all > 0: {all(v > 0 for v in ra['h_fd'].values())}, "
              f"D(a) > 0: {ra['D'] > 0}", flush=True)


if __name__ == "__main__":
    if MUT == "largeA":
        large_a()
    elif MUT == "crossing":
        crossing()
    else:
        main()
