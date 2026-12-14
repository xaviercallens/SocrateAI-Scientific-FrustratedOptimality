"""H3: weight-k analogue of F8-A3, in the shifted variable u = s - (k-1).

Model k in {12,16,18,20,22,26}: Z = c_k (zeta(s) zeta(s-k+1) - L(Delta_k, s)), Delta_k = Delta * E_{k-12} (normalised
eigenform, cusp space one-dimensional).  G = L(Delta_k,s)/(zeta(s)zeta(s-k+1)) = prod_p g_p(X_p), X_p = p^-u z_p,
  g_p(X) = (1 - e_p X)(1 - X) / (1 - tau_k(p) e_p X + e_p X^2),  e_p = p^-(k-1).
Model 'inf': e_p = 0, g_p(X) = 1 - X, G = 1/zeta(u); G = 1 <=> zeta(u) = 1.
Everything certified is Arb (python-flint), 256 bit.  Usage: python -I zk.py K [fast]
"""
import sys, os, json, time, math, cmath
from flint import arb, acb, fmpz_poly, ctx
ctx.prec = 256
KARG = sys.argv[1] if len(sys.argv) > 1 else "16"
INF = (KARG == "inf")
K = None if INF else int(KARG)
NDEF = {12: 40000, 16: 8000, 18: 4000, 20: 2000, 22: 1500, 26: 1000}
N = 0 if INF else int(os.environ.get("H3_N", NDEF[K]))
U_L = arb("1.8")       # Lemma P2 / Lemma E are proved for u >= U_L
U_TOP = arb("2.45")    # range-to-infinity starts here
TAU2_PERTURB = int(os.environ.get("H3_TAU2_PERTURB", "0"))   # negative control only


def sigma_list(j, n):
    s = [0] * (n + 1)
    for d in range(1, n + 1):
        dj = d ** j
        for m in range(d, n + 1, d):
            s[m] += dj
    return s


def delta_poly(n):
    c = [0] * (n + 1)
    m = 0
    while m * (m + 1) // 2 <= n:
        c[m * (m + 1) // 2] = (-1) ** m * (2 * m + 1)
        m += 1
    P = fmpz_poly(c)
    for _ in range(3):
        P = P.mul_low(P, n + 1)
    return P      # coefficient of q^(m) is tau(m+1)


EIS = {4: (240, 3), 6: (-504, 5), 8: (480, 7), 10: (-264, 9), 14: (-24, 13)}


def tau_k_list(k, n):
    D = delta_poly(n)
    if k > 12:
        c, j = EIS[k - 12]
        sg = sigma_list(j, n)
        E = fmpz_poly([1] + [c * sg[m] for m in range(1, n + 1)])
        D = D.mul_low(E, n + 1)
    co = [int(x) for x in D.coeffs()] + [0] * (n + 2)
    return [0] + co[:n]


if not INF:
    TAU = tau_k_list(K, N)
    KNOWN = {12: (-24, 252), 16: (216, -3348), 20: (456, 50652)}
    assert TAU[1] == 1
    if K in KNOWN:
        assert (TAU[2], TAU[3]) == KNOWN[K], (TAU[2], TAU[3])
    # Hecke relations (independent of memory): eigenform of weight K
    assert TAU[6] == TAU[2] * TAU[3] and TAU[4] == TAU[2] ** 2 - 2 ** (K - 1)
    assert TAU[9] == TAU[3] ** 2 - 3 ** (K - 1) and TAU[10] == TAU[2] * TAU[5] and TAU[15] == TAU[3] * TAU[5]
    # Deligne at small primes (sanity of the sign claim c_{p,j} > 0)
    for p in (2, 3, 5, 7, 11, 13):
        assert TAU[p] ** 2 <= 4 * p ** (K - 1)
    TAU[2] += TAU2_PERTURB
else:
    TAU = None


def eps_p(p):
    return arb(0) if INF else arb(p) ** (-(K - 1))


def tau_p(p):
    return 0 if INF else TAU[p]


def g_p(p, X):
    e = eps_p(p)
    return (1 - e * X) * (1 - X) / (1 - tau_p(p) * e * X + e * X * X)


def dlog_g(p, X):
    e = eps_p(p)
    t = tau_p(p)
    return -e / (1 - e * X) - 1 / (1 - X) - (-t * e + 2 * e * X) / (1 - t * e * X + e * X * X)


def L_cusp(u):
    """Enclosure of L(Delta_k, k-1+u), u real arb (ball allowed)."""
    s = arb(u) + (K - 1)
    tot = arb(0)
    for n in range(1, N + 1):
        if TAU[n]:
            tot += TAU[n] * arb(n) ** (-s)
    # Deligne: |tau_k(n)| <= d(n) n^((k-1)/2) <= 2 n^(k/2);  sum_{n>N} 2 n^(k/2-s) <= 2 N^(k/2+1-s)/(s-k/2-1)
    sl = arb(s.lower())
    h = arb(K) / 2 + 1
    tail = 2 * arb(N) ** (h - sl) / (sl - h)
    return tot + arb(0, tail.upper())


def G_real(u):
    u = arb(u)
    if INF:
        return 1 / u.zeta()
    return L_cusp(u) / ((u + (K - 1)).zeta() * u.zeta())


def A_of(u):
    return g_p(2, -(arb(2) ** (-arb(u)))).log()


def M_of(u):
    u = arb(u)
    return -(G_real(u) / g_p(2, arb(2) ** (-u))).log()


def h_of(u):
    return A_of(u) - M_of(u)


def ell(p, u, theta):
    X = acb(arb(p) ** (-arb(u))) * acb(0, arb(theta)).exp()
    return g_p(p, X).log()


# ---------------- Lemma P2 analogue ----------------
KT = 60


def Cj_list():
    """C_j = c_{2,j} / 2^((k-1) j) = (1 + e^j - e^j t_j)/j, t_j = alpha^j + beta^j (exact integers)."""
    if INF:
        return [None] + [arb(1) / j for j in range(1, KT + 1)]
    t = [2, TAU[2]]
    for j in range(2, KT + 1):
        t.append(TAU[2] * t[-1] - 2 ** (K - 1) * t[-2])
    out = [None]
    for j in range(1, KT + 1):
        num = 1 + 2 ** ((K - 1) * j) - t[j]
        assert num > 0
        out.append(arb(num) / (arb(2) ** ((K - 1) * j) * j))
    return out


def B_lower(u):
    Y = arb(2) ** (-arb(u))
    c = Cj_list()
    S = arb(0)
    for j in range(1, KT + 1):
        for k in range(j + 2, KT + 1, 2):
            S += (k - j) ** 2 * c[j] * c[k] * Y ** (j + k - 3)
    e = eps_p(2)
    R = 1 + e + 2 * e.sqrt()
    rho = R * Y
    assert rho < 1
    m2 = -g_p(2, Y).log()
    tail = m2 * (KT + 1) * rho ** (KT + 1) / ((1 - rho) ** 2 * Y ** 3)
    return c[1] * c[2] - S - tail


# ---------------- exclusion ----------------
def root_bracket(lo, hi, tol):
    lo, hi = arb(lo), arb(hi)
    assert h_of(lo) < 0 and h_of(hi) > 0
    while (hi - lo) > arb(tol):
        m = arb(((lo + hi) / 2).mid())
        v = h_of(m)
        if v < 0:
            lo = m
        elif v > 0:
            hi = m
        else:
            break
    return lo, hi


def cover(lo, top, maxboxes=3000):
    a = arb(lo); d = arb("1e-3"); n = 0
    while a < top:
        b = a + d
        if b > top:
            b = top
        n += 1
        if n > maxboxes:
            return False, n
        S = a.union(b)
        if bool(A_of(S) > arb(M_of(a).upper())):
            a = b; d = d * 2
        else:
            d = d / 4
            if d < arb("1e-40"):
                return False, n
    return True, n


def tail_infinity(u0):
    """2 C_1 Y0 - m_2(Y0) > M(u0)  =>  A > M for all u >= u0 (same monotonicity argument as F8-A3)."""
    u0 = arb(u0); Y0 = arb(2) ** (-u0)
    c1 = Cj_list()[1]
    m2 = -g_p(2, Y0).log()
    lhs = 2 * c1 * Y0 - m2
    M = M_of(u0)
    return bool(lhs > M.upper()), lhs, M


# ---------------- existence (Krawczyk, z_p = 1 for p >= 5) ----------------
def tailconst(u, dlT=0):
    u = arb(u)
    m3 = -g_p(3, arb(3) ** (-u)).log()
    return acb(-(M_of(u) - m3) + dlT)


def Fval(u, t2, t3, lT):
    v = ell(2, u, t2) + ell(3, u, t3) + lT
    return v.real, v.imag


def Jac(u, t2, t3):
    cols = []
    for p, t in ((2, t2), (3, t3)):
        X = acb(arb(p) ** (-arb(u))) * acb(0, arb(t)).exp()
        cols.append(acb(0, 1) * X * dlog_g(p, X))
    return [[cols[0].real, cols[1].real], [cols[0].imag, cols[1].imag]]


def newton(u, t2, t3, lT, it=200):
    t2, t3 = arb(t2), arb(t3)
    for _ in range(it):
        f1, f2 = Fval(u, t2, t3, lT)
        J = Jac(u, t2, t3)
        det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
        d2 = (J[1][1] * f1 - J[0][1] * f2) / det
        d3 = (-J[1][0] * f1 + J[0][0] * f2) / det
        t2 = arb((t2 - d2).mid()); t3 = arb((t3 - d3).mid())
        if abs(float(d2.mid())) + abs(float(d3.mid())) < 1e-70:
            break
    return t2, t3


def krawczyk(u, m2, m3, r, lT):
    X2 = arb(m2, r); X3 = arb(m3, r)
    f1, f2 = Fval(u, m2, m3, lT)
    Jm = Jac(u, m2, m3)
    a, b, c, d = [float(v.mid()) for v in (Jm[0][0], Jm[0][1], Jm[1][0], Jm[1][1])]
    det = a * d - b * c
    if det == 0 or det != det:
        return False
    Y = [[arb(d / det), arb(-b / det)], [arb(-c / det), arb(a / det)]]
    JX = Jac(u, X2, X3)
    YF = [Y[0][0] * f1 + Y[0][1] * f2, Y[1][0] * f1 + Y[1][1] * f2]
    YJ = [[sum((Y[i][k] * JX[k][j] for k in range(2)), arb(0)) for j in range(2)] for i in range(2)]
    D = [X2 - m2, X3 - m3]
    R = [[(1 if i == j else 0) - YJ[i][j] for j in range(2)] for i in range(2)]
    K2 = m2 - YF[0] + R[0][0] * D[0] + R[0][1] * D[1]
    K3 = m3 - YF[1] + R[1][0] * D[0] + R[1][1] * D[1]
    return bool(X2.contains_interior(K2) and X3.contains_interior(K3))


RADII = ["1e-%d" % k for k in range(1, 61)]


def attempt(u, guess=None, dlT=0):
    lT = tailconst(u, dlT)
    if guess is None:
        uf = float(arb(u).mid())
        lTf = complex(float(lT.real.mid()), 0.0)
        e2 = 0.0 if INF else 2.0 ** (-(K - 1)); e3 = 0.0 if INF else 3.0 ** (-(K - 1))
        def lf(p, e, tp, th):
            X = p ** (-uf) * cmath.exp(1j * th)
            return cmath.log((1 - e * X) * (1 - X) / (1 - tp * e * X + e * X * X))
        best = None
        for i in range(400):
            for j in range(1, 200):
                t2 = 2 * math.pi * i / 400; t3 = math.pi * j / 200
                v = abs(lf(2, e2, tau_p(2), t2) + lf(3, e3, tau_p(3), t3) + lTf)
                if best is None or v < best[0]:
                    best = (v, t2, t3)
        guess = (best[1], best[2])
    t2, t3 = newton(u, arb(guess[0]), arb(guess[1]), lT)
    for r in RADII:
        if krawczyk(u, t2, t3, arb(r), lT):
            return True, t2, t3, r
    return False, t2, t3, None


def main():
    t0 = time.time()
    res = {"k": KARG, "N": N, "prec": ctx.prec, "tau2_perturb": TAU2_PERTURB}
    if not INF:
        res["tau_2_3_5"] = [TAU[2], TAU[3], TAU[5]]
        print(f"k = {K}: tau_k(2,3,5) = {TAU[2]}, {TAU[3]}, {TAU[5]}  N = {N}; Hecke checks passed", flush=True)
    # P2
    rows = []
    for uc in ("1.2", "1.5", "1.6", "1.8", "1.9"):
        try:
            b = B_lower(uc); ok = bool(b > 0)
            rows.append({"u": uc, "B_lower": b.str(12), "certified_pos": ok, "certified_neg": bool(b.upper() < 0)})
        except AssertionError:
            rows.append({"u": uc, "B_lower": "rho>=1", "certified_pos": False, "certified_neg": False})
        print("P2 analogue:", rows[-1], flush=True)
    res["P2"] = rows
    res["P2_at_UL"] = rows[3]["certified_pos"]
    if not res["P2_at_UL"]:
        print("KILL (a): Lemma P2 analogue fails at u = 1.8"); json.dump(res, open(f"zk_{KARG}.json", "w"), indent=1); return
    # branch condition
    m2 = -g_p(2, arb(2) ** (-U_L)).log(); MM = M_of(U_L)
    res["branch_m2_plus_M_at_UL"] = (m2 + MM).str(12); assert m2 + MM < 2 * arb.pi()
    print("m_2 + M at u = 1.8:", (m2 + MM).str(12), "< 2 pi", flush=True)
    # negative control of the criterion: A < M at u = 1.8
    a18 = A_of(U_L)
    res["A_lt_M_at_1.8"] = bool(a18.upper() < MM.lower())
    print(f"control: A(1.8) = {a18.str(12)}, M(1.8) = {MM.str(12)}, A < M certified: {res['A_lt_M_at_1.8']}", flush=True)
    # root bracket
    uneg, upos = root_bracket(U_L, U_TOP, "1e-26")
    res["u_neg"] = uneg.str(40, radius=False); res["u_pos"] = upos.str(40, radius=False)
    print(f"h < 0 at u = {res['u_neg']}\nh > 0 at u = {res['u_pos']}   [{time.time()-t0:.0f}s]", flush=True)
    ok, nb = cover(upos, U_TOP)
    res["cover_ok"] = ok; res["cover_boxes"] = nb
    print(f"h > 0 certified on [u_pos, 2.45]: {ok} ({nb} boxes)  [{time.time()-t0:.0f}s]", flush=True)
    okT, lhs, M = tail_infinity(U_TOP)
    res["tail_infinity_ok"] = okT; res["tail_lhs"] = lhs.str(12); res["tail_M"] = M.str(12)
    print(f"range to infinity at 2.45: 2 C1 Y - m2 = {lhs.str(12)} > M = {M.str(12)}: {okT}", flush=True)
    okN, lhsN, MN = tail_infinity(arb("1.8"))
    res["tail_infinity_neg_control_1.8_fails"] = (not okN)
    print(f"negative control, same test at 1.8: holds = {okN} (expected False)", flush=True)
    res["u_up"] = arb(upos.upper()).str(40, radius=False) if (ok and okT) else None
    # existence
    EMAX = int(os.environ.get("H3_EMAX", "23"))
    guess = None; best = None; krows = []
    for e in range(2, EMAX + 1):
        u = uneg - arb(10) ** (-e)
        okK, t2, t3, r = attempt(u, guess)
        krows.append({"e": e, "ok": okK, "theta2": t2.str(20, radius=False), "theta3": t3.str(20, radius=False), "r": r})
        print(f"Krawczyk at u_neg - 1e-{e}: {'certified' if okK else 'FAIL'} theta2 = {t2.str(12, radius=False)} theta3 = {t3.str(12, radius=False)} r = {r} [{time.time()-t0:.0f}s]", flush=True)
        if not okK:
            break
        best = u; s10 = math.sqrt(10.0)
        guess = (math.pi + (float(t2.mid()) - math.pi) / s10, float(t3.mid()) / s10)
        last = (t2, t3, e)
    res["krawczyk"] = krows
    res["u_low"] = arb(best.lower()).str(40, radius=False) if best is not None else None
    # controls for Krawczyk
    ctr = []
    if best is not None:
        t2, t3, e = last
        g = (float(t2.mid()), float(t3.mid()))
        for name, uu, dl, expect in (
                ("positive: u_low again", best, 0, True),
                ("negative: u_low, tail constant + 1e-6", best, arb("1e-6"), False),
                ("negative: u_low, tail constant + 1e-12", best, arb("1e-12"), False),
                ("negative: u_pos + 1e-6", upos + arb("1e-6"), 0, False),
                ("negative: u_pos + 1e-12", upos + arb("1e-12"), 0, False),
                ("negative: u = 2.5 (grid start)", arb("2.5"), 0, False)):
            okc = attempt(uu, None if "grid" in name else g, dl)[0]
            ctr.append({"name": name, "ok": okc, "expected": expect})
            print(f"control {name}: {'succeeds' if okc else 'fails'} (expected {'success' if expect else 'failure'})", flush=True)
    res["controls"] = ctr
    res["controls_all_as_expected"] = all(c["ok"] == c["expected"] for c in ctr)
    res["seconds"] = time.time() - t0
    json.dump(res, open(f"zk_{KARG}{'_perturbed' if TAU2_PERTURB else ''}.json", "w"), indent=1)
    print("u_low =", res["u_low"], "\nu_up  =", res["u_up"], f"\n[{time.time()-t0:.0f}s]")


if __name__ == "__main__":
    main()
