"""Iterations 7-8 [B]: certified brackets from the hull.
(7) Upper: Lemma H [C]: if for some phi,  U(sigma_c, phi) := sum_{p<PCUT} Hup_p + sum_{p>=PCUT} m_p(sigma_c) < Re(e^{-i phi} w_0)
    and S(sigma_c) < 3 pi, then L (c > 0) has no zero with Re s >= sigma_c.  (H_p(sigma,phi) non-increasing in sigma: maximum
    principle for the harmonic function Re(e^{-i phi} l_p(x)) on |x| <= p^-sigma; m_p non-increasing.)
    Hup_p: Arb branch-and-bound upper bound of max_theta Re(e^{-i phi} l_p), mean-value form.
(8) Lower: Krawczyk existence of a torus point with Lambda = w_0: free (theta_2, theta_3); primes 5 <= p < PCUT (60 in the recorded run) at the float
    maximisers of direction phi*; PCUT <= p < 20000 at theta_t = phi* + pi; p > 20000 at theta_t, enclosed as
    -e^{i theta_t} T + ball(2 eps), T = sum_{p>20000} m_p, eps >= sum_{p>20000} sum_{k>=2} c_{p,k} p^{-k sigma}.
Usage: python -I it7_hullB.py upper|lower|controls
"""
import json, time, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h1lib import *
from it6_hullX import Hp_float, PX
NS = 60000
PBIG = [p for p in PRIMES if p >= 200]
PLAST = PRIMES[-1]

def dlog_g(p, tp, x):
    P = arb(p) ** 11
    return -1 / (1 - x) - P / (1 - P * x) - (-tp + 2 * P * x) / (1 - tp * x + P * x * x)

def f_and_df(p, sig, phi, th):
    x = acb(arb(p) ** (-arb(sig))) * acb(0, arb(th)).exp()
    e = acb(0, -arb(phi)).exp()
    return (e * C.g_p(p, TAU[p], x).log()).real, (e * acb(0, 1) * x * dlog_g(p, TAU[p], x)).real

def Hup(p, sig, phi, tol=1e-11):
    """Certified upper bound of max_theta Re(e^{-i phi} l_p(p^-sig e^{i theta})) over theta in [0, 6.2832] (covers a period)."""
    n0 = 16; top = arb("6.2832"); w0 = top / n0
    items = [(w0 * i + w0 / 2, w0 / 2) for i in range(n0)]
    L = None; vals = []
    for mid, r in items:
        fm, _ = f_and_df(p, sig, phi, mid); vals.append(fm)
        lo = float(fm.lower()); L = lo if L is None or lo > L else L
    best = None; stack = list(zip(items, vals)); n = 0
    while stack:
        (mid, r), fm = stack.pop(); n += 1
        assert n < 200000
        _, dI = f_and_df(p, sig, phi, arb(mid.mid(), float(r.upper()) * 1.0000001))
        ub = fm + abs(dI) * r
        ubf = float(ub.upper())
        if ubf <= L + tol:
            best = ubf if best is None or ubf > best else best
            continue
        r2 = r / 2
        for m2 in (mid - r2, mid + r2):
            m2 = arb(m2.mid()); f2, _ = f_and_df(p, sig, phi, m2)
            lo = float(f2.lower()); L = max(L, lo)
            stack.append(((m2, arb(float(r2.upper()) * 1.0000001)), f2))
    return arb(best), n

def certify_upper(h, sig_c, phi, c=None):
    c = c_of(h) if c is None else c
    re = -(arb(abs(c.numerator)) / arb(c.denominator)).log(); im = arb(0) if c < 0 else arb.pi()
    phi = arb(phi)
    rhs = re * phi.cos() + im * phi.sin()                 # Re(e^{-i phi} w)
    S = S_of(sig_c, NS)
    tot = arb(0); msum = arb(0)
    for p in PX:
        u, n = Hup(p, sig_c, phi); tot += u; msum += m_p(p, sig_c)
    U = tot + (S - msum)
    return bool(U < rhs) and bool(S < 3 * arb.pi()), U, rhs, S

# ---------------- Krawczyk ----------------
def rest_const(sig, phi_f, thetas):
    sig = arb(sig); tht = arb(phi_f) + arb.pi()
    R = acb(0); msum = m_p(2, sig) + m_p(3, sig)
    for p in PRIMES[2:]:
        th = arb(thetas[p]) if p in thetas else tht
        R += C.ell(p, TAU[p], sig, th); msum += m_p(p, sig)
    T = S_of(sig, NS) - msum                                # sum_{p > PLAST} m_p, enclosure
    u = sig - 11; P = arb(PLAST)
    eps = (1 + P ** arb("-5.5")) ** 2 / (2 * (1 - P ** (-u))) * P ** (1 - 2 * u) / (2 * u - 1)
    ball = arb(0, (2 * eps).upper())
    R += -acb(0, tht).exp() * acb(T) + acb(ball, ball)
    return R, T, eps

def Fval(sig, t2, t3, K):
    v = C.ell(2, -24, sig, t2) + C.ell(3, 252, sig, t3) + K
    return v.real, v.imag

def Jac(sig, t2, t3):
    cols = []
    for p, t in ((2, t2), (3, t3)):
        x = acb(arb(p) ** (-arb(sig))) * acb(0, arb(t)).exp()
        cols.append(acb(0, 1) * x * dlog_g(p, TAU[p], x))
    return [[cols[0].real, cols[1].real], [cols[0].imag, cols[1].imag]]

def krawczyk(sig, m2, m3, r, K):
    X2 = arb(m2, r); X3 = arb(m3, r)
    f1, f2 = Fval(sig, m2, m3, K)
    Jm = Jac(sig, m2, m3)
    a, b, c, d = [float(v.mid()) for v in (Jm[0][0], Jm[0][1], Jm[1][0], Jm[1][1])]
    det = a * d - b * c
    if det == 0: return False
    Y = [[arb(d / det), arb(-b / det)], [arb(-c / det), arb(a / det)]]
    JX = Jac(sig, X2, X3)
    YF = [Y[0][0] * f1 + Y[0][1] * f2, Y[1][0] * f1 + Y[1][1] * f2]
    YJ = [[sum((Y[i][k] * JX[k][j] for k in range(2)), arb(0)) for j in range(2)] for i in range(2)]
    D = [X2 - m2, X3 - m3]
    Rm = [[(1 if i == j else 0) - YJ[i][j] for j in range(2)] for i in range(2)]
    K2 = m2 - YF[0] + Rm[0][0] * D[0] + Rm[0][1] * D[1]
    K3 = m3 - YF[1] + Rm[1][0] * D[0] + Rm[1][1] * D[1]
    return bool(X2.contains_interior(K2) and X3.contains_interior(K3))

def exist(h, sig, phi_f, c=None, shift=0.0):
    """Try to certify a torus point with Lambda_sigma(z) = w_0 (+ shift, for negative controls). Returns (ok, t2, t3, r)."""
    c = c_of(h) if c is None else c
    sf = float(arb(sig).mid())
    thetas = {p: Hp_float(p, sf, phi_f)[0] for p in PX if p >= 5}
    t2s = Hp_float(2, sf, phi_f)[0]; t3s = Hp_float(3, sf, phi_f)[0]
    R, T, eps = rest_const(sig, phi_f, thetas)
    wre = -(arb(abs(c.numerator)) / arb(c.denominator)).log() + arb(shift); wim = arb(0) if c < 0 else arb.pi()
    K = R - acb(wre, wim)
    Kf = complex(float(K.real.mid()), float(K.imag.mid()))
    best = None; n = 160
    for i in range(n + 1):
        a2 = t2s - 0.8 + 1.6 * i / n; v2 = lf(2, sf, a2) + Kf
        for j in range(n + 1):
            a3 = t3s - 0.8 + 1.6 * j / n
            v = abs(v2 + lf(3, sf, a3))
            if best is None or v < best[0]: best = (v, a2, a3)
    t2, t3 = arb(best[1]), arb(best[2])
    for _ in range(60):
        f1, f2 = Fval(sig, t2, t3, acb(K.real.mid(), K.imag.mid()))
        J = Jac(sig, t2, t3); det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
        if float(abs(det).mid()) == 0: break
        d2 = (J[1][1] * f1 - J[0][1] * f2) / det; d3 = (-J[1][0] * f1 + J[0][0] * f2) / det
        t2 = arb((t2 - d2).mid()); t3 = arb((t3 - d3).mid())
        if abs(float(d2.mid())) + abs(float(d3.mid())) < 1e-40: break
    for r in ["1e-2", "3e-3", "1e-3", "3e-4", "1e-4", "3e-5", "1e-5", "3e-6", "1e-6", "1e-7", "1e-8"]:
        if krawczyk(sig, t2, t3, arb(r), K):
            return True, t2, t3, r, eps
    return False, t2, t3, None, eps

if __name__ == "__main__":
    mode = sys.argv[1]; t0 = time.time()
    rows = json.load(open("it6_hullX.json"))
    if mode == "upper":
        out = []
        for r in rows:
            h = r["h"]; got = None
            if os.environ.get("H1_TAG") and h < 4: continue
            for mg in os.environ.get("H1_LADDER", "1e-6,3e-6,1e-5,3e-5,1e-4,3e-4,1e-3,3e-3,1e-2").split(","):
                sc = arb(repr(r["sigma_hull_X"])) + arb(mg)
                ok, U, rhs, S = certify_upper(h, sc, r["phi_opt"])
                if ok: got = (sc, mg, U, rhs); break
            print(f"h={h:2d}: hull upper bound sigma* <= {got[0].str(12, radius=False) if got else None} (margin {got[1] if got else None} over Tier X root; U = {got[2].str(10, radius=False) if got else ''} < {got[3].str(10, radius=False) if got else ''})  [{time.time()-t0:.0f}s]", flush=True)
            out.append(dict(h=h, sigma_up=got[0].str(15, radius=False) if got else None, margin=got[1] if got else None))
        json.dump(out, open("it7_upper%s.json" % os.environ.get("H1_TAG", ""), "w"), indent=1)
    elif mode == "lower":
        out = []
        for r in rows:
            h = r["h"]; got = None
            for dl in ("1e-6", "3e-6", "1e-5", "3e-5", "1e-4", "3e-4", "1e-3"):
                sl = arb(repr(r["sigma_hull_X"])) - arb(dl)
                ok, t2, t3, rad, eps = exist(h, sl, r["phi_opt"])
                if ok: got = (sl, dl, t2, t3, rad); break
            print(f"h={h:2d}: Krawczyk existence at sigma = {got[0].str(12, radius=False) if got else None} (Tier X root - {got[1] if got else None}), theta2 = {got[2].str(8, radius=False) if got else ''}, theta3 = {got[3].str(8, radius=False) if got else ''}, r = {got[4] if got else ''}; eps = {float(eps.upper()):.2e}  [{time.time()-t0:.0f}s]", flush=True)
            out.append(dict(h=h, sigma_low=got[0].str(15, radius=False) if got else None, delta=got[1] if got else None,
                            theta2=got[2].str(15, radius=False) if got else None, theta3=got[3].str(15, radius=False) if got else None, r=got[4] if got else None))
        json.dump(out, open("it8_lower.json", "w"), indent=1)
    elif mode == "controls":
        up = {r["h"]: r["sigma_up"] for r in json.load(open("it7_upper.json"))}
        low = {r["h"]: r for r in json.load(open("it8_lower.json"))}
        res = []
        for r in rows:
            h = r["h"]
            if h not in (2, 3, 4, 9, 46): continue
            # negative: existence above the certified upper bound must fail
            ok_neg = exist(h, arb(up[h]), r["phi_opt"])[0]
            # negative: target moved outwards by 0.05 along the real axis direction of the hull normal: must fail at sigma_low
            sh = 0.05 if h <= 3 else -0.05 * (1 if r["w"][0] < 0 else -1)
            ok_shift = exist(h, arb(low[h]["sigma_low"]), r["phi_opt"], shift=sh)[0]
            # positive: re-run at sigma_low - 1e-3 (deeper inside)
            ok_pos = exist(h, arb(low[h]["sigma_low"]) - arb("1e-3"), r["phi_opt"])[0]
            # upper-bound negative control: certification must fail just below the Krawczyk point
            ok_upneg = certify_upper(h, arb(low[h]["sigma_low"]), r["phi_opt"])[0]
            print(f"h={h:2d}: Krawczyk at sigma_up: {'certified (BAD)' if ok_neg else 'fails (expected)'}; with |w| pushed outwards by 0.05: {'certified (BAD)' if ok_shift else 'fails (expected)'}; "
                  f"at sigma_low - 1e-3: {'certified (expected)' if ok_pos else 'FAILS'}; hull exclusion at sigma_low: {'certified (BAD)' if ok_upneg else 'fails (expected)'}  [{time.time()-t0:.0f}s]", flush=True)
            res.append(dict(h=h, neg_above=ok_neg, neg_shift=ok_shift, pos_inside=ok_pos, upper_at_low=ok_upneg))
            assert not ok_neg and not ok_upneg
        json.dump(res, open("it9_controls.json", "w"), indent=1)
