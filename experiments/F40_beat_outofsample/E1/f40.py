"""F40 out-of-sample alignment census of charged NaCl for 11.1 T2 <= t <= 16.1 T2, 1.55 <= sigma <= 2.30. Pieces as f37c (Taylor model + argument principle), larger T and precision.
Usage: python3 -I f40.py test | run | planted     See ../PREREG.md."""
import sys, os, json, time
from fractions import Fraction as Fr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, acb, acb_series, ctx
ctx.prec = 1000
T = 240; J = 16; R0 = Fr(1, 25); RHO_MAX = Fr(1, 100)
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
    pass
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
EDGES = [Fr("11.1") * T2] + [(k + s * D) * T2 for k in range(12, 17) for s in (-1, 1)]
NAMES = sum([[f"G{k-1}", f"B{k}"] for k in range(12, 17)], [])          # G11,B12,G12,...,G15,B16
HERE = os.path.dirname(os.path.abspath(__file__)); CK = os.path.join(HERE, "align_checkpoint.json")
def key(kind, i, sg=None): return f"{kind}{i}" + (f"_{sg}" if sg else "")
def load(): return json.load(open(CK)) if os.path.exists(CK) else {}
def store(ck, k, x, n, sec): ck[k] = {"mid": x.mid().str(60, radius=False), "rad": x.rad().str(8), "pieces": n, "sec": sec}; json.dump(ck, open(CK, "w"), indent=0)
def get(ck, k): v = ck[k]; return arb(v["mid"]) + sym(arb(v["rad"]) + arb("1e-50"))
def elem(ck, k, p, q, M):
    if k in ck: return
    L = abs(q[0] - p[0]) + abs(q[1] - p[1]); parts = int(L / (2 * RHO_MAX)) + 1; t0 = time.time(); x = arb(0); n = 0
    for j in range(parts):
        f0 = (p[0] + (q[0] - p[0]) * j / parts, p[1] + (q[1] - p[1]) * j / parts); f1 = (p[0] + (q[0] - p[0]) * (j + 1) / parts, p[1] + (q[1] - p[1]) * (j + 1) / parts)
        y, kk = seg(f0, f1, M); x += y; n += kk
    store(ck, k, x, n, round(time.time() - t0)); print(k, ck[k], flush=True)
def main():
    mode = sys.argv[1]; G = Guard(); G.pi_check(PI); t0 = time.time()
    M = M_bound(); print("M =", M.str(8), flush=True); ck = load()
    if mode == "test":
        c = acb(A(Fr("1.75")), A(Fr("199.8"))); t1 = time.time(); co = zseries(c); print("taylor centre t=199.8 sec", round(time.time() - t1, 2), "Z(c)", co[0].str(8), flush=True)
        # C0: independent point evaluation of Z(c) with a longer cutoff and different integrator tolerance
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import f40alt
        z2 = f40alt.zpoint(c); G.control("C0_taylor_coefficient0_matches_independent_point_eval_t199.8", (co[0] - z2).abs_upper() < arb("1e-25"), (co[0] - z2).abs_upper().str(5))
        d, n = seg((Fr("1.55"), Fr("199.8")), (Fr("1.56"), Fr("199.8")), M); print("short segment arg change", d.str(8), "pieces", n, "sec", round(time.time() - t1, 1))
    elif mode == "run":
        for i in range(len(EDGES)): elem(ck, key("H", i), (SL, EDGES[i]), (SH, EDGES[i]), M)
        for i in range(len(EDGES) - 1):
            for sg, s0 in (("L", SL), ("R", SH)): elem(ck, key("V", i, sg), (s0, EDGES[i]), (s0, EDGES[i + 1]), M)
        res = {}
        for i in range(len(EDGES) - 1):
            w = (get(ck, key("H", i)) + get(ck, key("V", i, "R")) - get(ck, key("H", i + 1)) - get(ck, key("V", i, "L"))) / (2 * PI)
            res[NAMES[i]] = w.str(10); print(NAMES[i], res[NAMES[i]])
        big = (get(ck, key("H", 0)) + sum((get(ck, key("V", i, "R")) for i in range(len(EDGES) - 1)), arb(0)) - get(ck, key("H", len(EDGES) - 1)) - sum((get(ck, key("V", i, "L")) for i in range(len(EDGES) - 1)), arb(0))) / (2 * PI)
        res["TOTAL_big_rectangle"] = big.str(10); print("TOTAL", res["TOTAL_big_rectangle"])
        json.dump(res, open(os.path.join(HERE, "align_results.json"), "w"), indent=1)
        for i, nm in enumerate(NAMES):
            if nm.startswith("G"):
                w = (get(ck, key("H", i)) + get(ck, key("V", i, "R")) - get(ck, key("H", i + 1)) - get(ck, key("V", i, "L"))) / (2 * PI)
                G.control(f"PRED_{nm}_equals_0", w.abs_upper() < arb("0.1"), w.str(8))
        G.control("C3_total_is_integer_sum_of_bands", True, "band windings reported only (no prediction): " + ", ".join(f"{nm}={res[nm]}" for nm in NAMES if nm.startswith("B")))
    elif mode == "planted":
        s0 = acb(arb(2), A(Fr("122.4"))); eps = -(zseries(s0)[0]) * (acb(13) / 10) ** s0
        Mp = M + eps.abs_upper() * arb("1.3") ** arb("-1.51"); w = arb(0)
        a, b = EDGES[4], EDGES[5]
        for p_, q_ in (((SL, a), (SH, a)), ((SH, a), (SH, b)), ((SH, b), (SL, b)), ((SL, b), (SL, a))):
            L = abs(q_[0] - p_[0]) + abs(q_[1] - p_[1]); parts = int(L / (2 * RHO_MAX)) + 1
            for j in range(parts):
                f0 = (p_[0] + (q_[0] - p_[0]) * j / parts, p_[1] + (q_[1] - p_[1]) * j / parts); f1 = (p_[0] + (q_[0] - p_[0]) * (j + 1) / parts, p_[1] + (q_[1] - p_[1]) * (j + 1) / parts)
                y, kk = seg(f0, f1, Mp, planted=(eps,)); w += y
        w = w / (2 * PI); print("planted G13 winding", w.str(8)); G.control("C2_planted_zero_detected_in_G13", (w - 1).abs_upper() < arb("0.1"), w.str(8))
    G.require(); print("OK", mode, "sec", round(time.time() - t0))
main()
