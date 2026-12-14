"""Lower bound sigma_low by Krawczyk (H3a): torus zero with z_p = 1 for p >= 5 (rule R1) and free (theta_2, theta_3).

Equation (real 2D): F(theta) = ell_2(sigma,theta_2) + ell_3(sigma,theta_3) - M5(sigma) = 0,
  M5 = sum_{p>=5} -log g_p(p^-sigma) = M - m_3 (enclosed exactly via the L-quotient, no prime truncation).
F = 0 <=> G_z(sigma) = 1 with z = (e^{i theta_2}, e^{i theta_3}, 1, 1, ...).
Krawczyk: K(X) = m - Y F(m) + (I - Y J(X))(X - m); K(X) inside interior of X => unique zero in X.
Usage: python -I lower_krawczyk.py [rule]   rule R1 (z_p = 1, p >= 5) or R2 (z_5 = -1, others 1; discarded variant)
"""
import sys, os, json, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, acb, ctx
import common as C
ctx.prec = 256
RADII = ["1e-%d" % k for k in range(1, 61)]
RULE = sys.argv[1] if len(sys.argv) > 1 else "R1"


def dlog_g(p, tp, x):
    P = arb(p) ** 11
    return -1 / (1 - x) - P / (1 - P * x) - (-tp + 2 * P * x) / (1 - tp * x + P * x * x)


def tailconst(sig, dlT=0):
    """log of the fixed tail T = prod_{p>=5} g_p(p^-sigma z_p). dlT: deliberate perturbation (negative controls only)."""
    s = arb(sig)
    M = C.M_of(s)
    m3 = -C.g_p(3, 252, arb(3) ** (-s)).log()
    M5 = M - m3
    if RULE == "R1":
        return acb(-M5 + dlT)
    # R2: z_5 = -1: replace -m_5 by log g_5(-5^-sigma)
    m5 = -C.g_p(5, 4830, arb(5) ** (-s)).log()
    l5m = C.g_p(5, 4830, -(arb(5) ** (-s))).log()
    return acb(-M5 + m5 + l5m)


def Fval(sig, t2, t3, lT):
    v = C.ell(2, -24, sig, t2) + C.ell(3, 252, sig, t3) + lT
    return v.real, v.imag


def Jac(sig, t2, t3):
    cols = []
    for p, tp, t in ((2, -24, t2), (3, 252, t3)):
        x = acb(arb(p) ** (-arb(sig))) * acb(0, arb(t)).exp()
        d = acb(0, 1) * x * dlog_g(p, tp, x)
        cols.append(d)
    return [[cols[0].real, cols[1].real], [cols[0].imag, cols[1].imag]]


def newton(sig, t2, t3, lT, it=200):
    t2, t3 = arb(t2), arb(t3)
    for _ in range(it):
        f1, f2 = Fval(sig, t2, t3, lT)
        J = Jac(sig, t2, t3)
        det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
        d2 = (J[1][1] * f1 - J[0][1] * f2) / det
        d3 = (-J[1][0] * f1 + J[0][0] * f2) / det
        t2 = arb((t2 - d2).mid()); t3 = arb((t3 - d3).mid())
        if abs(float(d2.mid())) + abs(float(d3.mid())) < 1e-70:
            break
    return t2, t3


def krawczyk(sig, m2, m3, r, lT):
    X2 = arb(m2, r); X3 = arb(m3, r)
    f1, f2 = Fval(sig, m2, m3, lT)
    Jm = Jac(sig, m2, m3)
    a, b, c, d = [float(v.mid()) for v in (Jm[0][0], Jm[0][1], Jm[1][0], Jm[1][1])]
    det = a * d - b * c
    if det == 0:
        return False
    Y = [[arb(d / det), arb(-b / det)], [arb(-c / det), arb(a / det)]]
    JX = Jac(sig, X2, X3)
    YF = [Y[0][0] * f1 + Y[0][1] * f2, Y[1][0] * f1 + Y[1][1] * f2]
    YJ = [[sum((Y[i][k] * JX[k][j] for k in range(2)), arb(0)) for j in range(2)] for i in range(2)]
    D = [X2 - m2, X3 - m3]
    R = [[(1 if i == j else 0) - YJ[i][j] for j in range(2)] for i in range(2)]
    K2 = m2 - YF[0] + R[0][0] * D[0] + R[0][1] * D[1]
    K3 = m3 - YF[1] + R[1][0] * D[0] + R[1][1] * D[1]
    return bool(X2.contains_interior(K2) and X3.contains_interior(K3))


def attempt(sig, guess=None, dlT=0):
    """Float scan for a start, arb Newton, then Krawczyk with shrinking radii. Returns (ok, theta2, theta3)."""
    lT = tailconst(sig, dlT)
    sf = float(arb(sig).mid())
    # Tier X start: coarse grid on |F| (floats only used to pick a start)
    best = None
    lTf = complex(float(lT.real.mid()), float(lT.imag.mid()))
    import cmath
    def lf(p, tp, th):
        x = p ** (-sf) * cmath.exp(1j * th)
        return cmath.log((1 - x) * (1 - p ** 11 * x) / (1 - tp * x + p ** 11 * x * x))
    for i in range(400 if guess is None else 0):
        for j in range(1, 200):
            t2 = 2 * math.pi * i / 400; t3 = math.pi * j / 200
            v = abs(lf(2, -24, t2) + lf(3, 252, t3) + lTf)
            if best is None or v < best[0]:
                best = (v, t2, t3)
    if guess is None:
        t2, t3 = newton(sig, best[1], best[2], lT)
    else:
        t2, t3 = newton(sig, arb(guess[0]), arb(guess[1]), lT)
    # radii: every power of ten (the old list skipped 1e-16, 1e-17, ... and stalled at eps = 1e-27, see LOG "Corrections")
    for r in RADII:
        if krawczyk(sig, t2, t3, arb(r), lT):
            return True, t2, t3, r
    return False, t2, t3, None


if __name__ == "__main__":
    t0 = time.time()
    res = {"rule": RULE, "rows": []}
    for sc, expect in (("12.6864", True), ("13.5", False)):
        ok, t2, t3, r = attempt(arb(sc))
        print(f"control sigma = {sc}: Krawczyk {'succeeds' if ok else 'fails'} (expected {'success' if expect else 'failure'})", flush=True)
        res[f"control_{sc}"] = ok
        assert ok == expect, "CONTROL FAILED"
    # push sigma0 towards the fold: sigma0 = 12.926341700473371443327593664 - eps
    # default sneg = largest certified h<0 point at A3_NTAU=300000 (runs/upper_lemma_N300000.txt); defaults: A3_NTAU=300000, A3_SNEG below
    sneg = arb(os.environ.get("A3_SNEG", "12.926341700473371443327716103127603"))
    best = None
    EMAX = int(os.environ.get("A3_EMAX", "40"))
    for e in range(2, EMAX):
        sig = sneg - arb(10) ** (-e)
        sq = math.sqrt(10.0 ** (-e))
        # Tier X warm start from the fold asymptotics theta2 - pi ~ 1.556 sqrt(eps), theta3 ~ 2.405 sqrt(eps) (eps <= 1e-6)
        guess = (math.pi + 1.556 * sq, 2.405 * sq) if e >= 6 else None
        ok, t2, t3, r = attempt(sig, guess)
        print(f"sigma0 = sneg - 1e-{e}: {'certified' if ok else 'FAIL'}  theta2 = {t2.str(12, radius=False)} theta3 = {t3.str(12, radius=False)} box r = {r}  [{time.time()-t0:.0f}s]", flush=True)
        res["rows"].append({"eps_exp": e, "ok": ok, "theta2": t2.str(30, radius=False), "theta3": t3.str(30, radius=False), "r": r})
        if ok:
            best = sig.str(40, radius=False)
        else:
            break
    res["sigma_low"] = best
    print("best certified sigma_low (Krawczyk):", best)
    json.dump(res, open(f"lower_krawczyk_{RULE}_v2.json", "w"), indent=1)
