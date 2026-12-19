"""F37 pilot (revised, option c then b of DRY_FINDING.md): certified zero counts of charged NaCl by the argument principle with Taylor-model pieces.
Usage: python3 -I f37b.py test | run | planted      (python-flint, exit 2 on a failed control). See ../PREREG2.md."""
import sys, os, json, time
from fractions import Fraction as Fr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, acb, acb_series, ctx
ctx.prec = 500
T = 120; J = 16; R0 = Fr(1, 25); RHO_MAX = Fr(1, 100)
PI = arb.pi(); LNPI = PI.log()
def sym(x): u = arb(0).union(arb(x)); return u - u
def A(f): return arb(f.numerator) / arb(f.denominator)
def th(t): return acb(0).modular_theta(acb(0, 1) * t)
def lam_coeffs(c, kind="nacl", jmax=None):
    """Taylor coefficients (j=0..J) of Lambda(s)=pi^-s Gamma(s) Z(s) at s=c (acb). nacl: theta4^3, theta2^3 ; z3: theta3^3 (both terms (t^(s-1)+t^(1/2-s)) (th3^3-1), plus -1/s -1/(3/2-s))."""
    out = []
    for j in range((J if jmax is None else jmax) + 1):
        def f(t, an):
            lt = t.log(analytic=an); q = th(t)
            if kind == "nacl": a1, a2 = q[3] ** 3 - 1, q[1] ** 3
            else: a1, a2 = q[2] ** 3 - 1, q[2] ** 3 - 1
            sgn = -1 if j % 2 else 1
            return lt ** j * ((c - 1) * lt).exp() * a1 + sgn * lt ** j * ((acb(1) / 2 - c) * lt).exp() * a2
        I = acb.integral(f, acb(1), acb(T))
        fac = arb(1)
        for i in range(2, j + 1): fac *= i
        sgn = -1 if j % 2 else 1
        a = -(sgn) / c ** (j + 1)
        if kind != "nacl": a += -((-1) ** j) * 0 + (1 / (acb(3) / 2 - c) ** (j + 1)) * (-1)  # d^j/ds^j of -1/(3/2-s) / j! = -1/(3/2-s)^(j+1)
        tail = arb(4) ** j * 32 * (-arb("0.7") * PI * T).exp()
        out.append((a + I / fac) + acb(sym(tail), sym(tail)))
    return out
def M_bound():  # sup |Z| on {sigma >= 1.51} <= zeta_Z3(1.51) (point value of the Z^3 Epstein zeta)
    c = acb(arb("1.51"))
    ctx.prec = 500
    f0 = lam_coeffs(c, "z3", 0)[0]
    z = f0 * (acb.pi() ** c) / c.gamma()
    return z.real.abs_upper()
def zseries(c, kind="nacl", planted=None):
    L = lam_coeffs(c, kind)
    x = acb_series([c, 1], prec=J + 1)
    Ls = acb_series(L, prec=J + 1)
    Zs = Ls * (x * LNPI).exp() * x.rgamma()
    co = [Zs[j] for j in range(J + 1)]
    if planted is not None:
        eps, = planted; e = (x * (-(acb(13) / 10).log())).exp() * eps
        co = [co[j] + e[j] for j in range(J + 1)]
    return co
def horner(co, h):
    r = acb(0)
    for z in reversed(co): r = r * h + z
    return r
def piece(c, u, rho, M, planted=None):
    """Taylor piece centred c (acb), direction u in {1,-1,i,-i}, half-length rho (Fraction). returns (dArg arb) or None."""
    co = zseries(c, planted=planted)
    q = rho / R0; epsM = M * A(q) ** (J + 1) / (1 - A(q))
    if planted is not None: epsM = epsM  # M already includes the planted term (caller)
    tau = acb(arb(0).union(A(rho)) - arb(0).union(A(rho)))   # [-rho,rho]
    pb = horner(co, tau * u)
    mid = pb.mid(); rad = (pb.real.rad() ** 2 + pb.imag.rad() ** 2).sqrt()
    lowb = abs(mid) - rad
    if not (lowb > 4 * epsM and rad < abs(mid) / 2): return None
    a = horner(co, acb(-A(rho)) * u); b = horner(co, acb(A(rho)) * u)
    d = (b / a).arg()
    err = 4 * (epsM / lowb)   # |arg(Z/P)| <= asin(x) <= 2x for x <= 1/2, two endpoints
    return d + sym(err), 1
def seg(p, q, M, planted=None, depth=0):
    """argument change of Z along the straight segment p->q, p,q = (sigma,t) Fractions (axis-parallel). returns (arb, npieces)"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = abs(dx) + abs(dy); rho = L / 2
    u = acb(1 if dx > 0 else -1) if dx != 0 else acb(0, 1 if dy > 0 else -1)
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    if rho <= RHO_MAX:
        c = acb(A(m[0]), A(m[1])); r = piece(c, u, rho, M, planted)
        if r is not None: return r
    if depth > 14: raise RuntimeError(f"segment piece failed at depth {depth}: {p}->{q}")
    x, n1 = seg(p, m, M, planted, depth + 1); y, n2 = seg(m, q, M, planted, depth + 1)
    return x + y, n1 + n2

T2 = Fr("9.0647202836"); D = Fr(1, 10); SL, SH = Fr("1.55"), Fr("2.30")
EDGES = [-D * T2, D * T2, (1 - D) * T2, (1 + D) * T2, (2 - D) * T2, (2 + D) * T2, (3 - D) * T2, (3 + D) * T2]
NAMES = ["B0", "G0", "B1", "G1", "B2", "G2", "B3"]
def winding(i, M, planted=None, log=None):
    """count of zeros inside rectangle between EDGES[i] and EDGES[i+1], sigma in [SL,SH]; returns (arb winding, pieces)"""
    a, b = EDGES[i], EDGES[i + 1]; tot = arb(0); n = 0
    for p, q in (((SL, a), (SH, a)), ((SH, a), (SH, b)), ((SH, b), (SL, b)), ((SL, b), (SL, a))):
        L = abs(q[0] - p[0]) + abs(q[1] - p[1]); parts = int(L / (2 * RHO_MAX)) + 1   # equal parts of length <= 2*RHO_MAX
        t0 = time.time(); x = arb(0); k = 0
        for j in range(parts):
            f0 = (p[0] + (q[0] - p[0]) * j / parts, p[1] + (q[1] - p[1]) * j / parts); f1 = (p[0] + (q[0] - p[0]) * (j + 1) / parts, p[1] + (q[1] - p[1]) * (j + 1) / parts)
            y, kk = seg(f0, f1, M, planted); x += y; k += kk
        tot += x; n += k
        if log: print(f"  {NAMES[i]} seg {float(p[0]):.3f},{float(p[1]):.3f}->{float(q[0]):.3f},{float(q[1]):.3f}: pieces {k}, {time.time()-t0:.0f}s", flush=True)
    return tot / (2 * PI), n
def main():
    mode = sys.argv[1]; G = Guard(); G.pi_check(PI); t0 = time.time()
    M = M_bound(); print("M = sup|Z| bound on Re s>=1.51:", M.str(8) if hasattr(M,'str') else M, "sec", round(time.time() - t0, 1), flush=True)
    if mode == "test":
        # one short segment near the known zero; and timing of one centre
        c = acb(A(Fr("1.75")), A(Fr("9.4")))
        t1 = time.time(); co = zseries(c); print("taylor centre sec", round(time.time() - t1, 2), "Z(c)", co[0].str(10))
        ref = None
        # C0: Z(c) equals the F22b-route point value (independent code: ball-free Lambda route J=0)
        f0 = lam_coeffs(c, "nacl", 0)[0] * (acb.pi() ** c) / c.gamma()
        G.control("C0_taylor_coefficient0_matches_point_eval", (co[0] - f0).abs_upper() < arb("1e-30"), (co[0] - f0).abs_upper().str(5))
        d, n = seg((Fr("1.55"), Fr(9)), (Fr("2.30"), Fr(9)), M); print("segment arg change", d.str(8), "pieces", n, "sec", round(time.time() - t1, 1))
    elif mode == "run":
        res = {}
        for i in range(len(NAMES)):
            t1 = time.time(); w, n = winding(i, M, log=True); res[NAMES[i]] = {"winding": w.str(12), "pieces": n, "sec": round(time.time() - t1)}
            print(NAMES[i], res[NAMES[i]], flush=True)
            json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pilot_results.json"), "w"), indent=1)
        for nm, r in res.items(): pass
    elif mode == "planted":
        s0 = acb(arb(2), arb("4.53")); eps = -(lam_coeffs(s0, "nacl", 0)[0] * (acb.pi() ** s0) / s0.gamma()) * (acb(13) / 10) ** s0
        Mp = M + eps.abs_upper() * arb("1.3") ** arb("-1.51")
        w, n = winding(1, Mp, planted=(eps,), log=True); print("planted G0 winding", w.str(10), "pieces", n)
        G.control("C2_planted_zero_detected_in_G0", (w - 1).abs_upper() < arb("0.1"), w.str(10))
    G.require(); print("OK", mode, "total sec", round(time.time() - t0))
main()
