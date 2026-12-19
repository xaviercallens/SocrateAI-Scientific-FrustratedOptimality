"""F37: certified harmonic localisation of the rebel zeros of charged NaCl (see ../PREREG.md, tag prereg/F37).
Usage: python3 -I f37.py dry | hl1 <k0> <k1> | hl2 <k0> <k1> | controls     (venv-arb python-flint; exit 2 on a failed control)"""
import sys, os, json, time
from fractions import Fraction as Fr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, acb, ctx
ctx.prec = 400
T = 40; PI = arb.pi(); TAIL = 16 * (-PI * T / 2).exp()
T2 = Fr("9.0647202836"); DELTA = Fr(1, 10); SLO, SHI = Fr("1.55"), Fr("2.30")
MINSIDE = Fr(1, 2 ** 13); CAP = 1_500_000
def A(f): return arb(f.numerator) / arb(f.denominator)
def Zeval(s, planted=None):
    def f(t, an):
        lt = t.log(analytic=an); th = acb(0).modular_theta(acb(0, 1) * t); th2, th4 = th[1], th[3]
        return ((s - 1) * lt).exp() * (th4 ** 3 - 1) + ((acb(1) / 2 - s) * lt).exp() * th2 ** 3
    L = -1 / s + acb.integral(f, acb(1), acb(T)) + acb(0).union(acb(TAIL)) * acb(1, 1)
    z = L * (acb.pi() ** s) / s.gamma()
    if planted is not None: z = z + planted[0] * (acb(13) / 10) ** (-s)
    return z
def ball(r):  # r = (sig_lo, sig_hi, t_lo, t_hi) rationals
    return acb(A(r[0]).union(A(r[1])), A(r[2]).union(A(r[3])))
def band(k): return ((k - DELTA) * T2, (k + DELTA) * T2)
def gap(k): return ((k + DELTA) * T2, (k + 1 - DELTA) * T2)
def hl1(rect, planted=None, cap=CAP):
    """returns (leaves, area_certified Fraction, failed list, nodes)"""
    stack = [rect]; area = Fr(0); failed = []; nodes = 0; leaves = 0
    while stack:
        r = stack.pop(); nodes += 1
        if nodes > cap: failed.append(("CAP", r)); break
        z = Zeval(ball(r), planted)
        if not z.contains(acb(0)): area += (r[1] - r[0]) * (r[3] - r[2]); leaves += 1; continue
        w, h = r[1] - r[0], r[3] - r[2]
        if max(w, h) <= MINSIDE: failed.append(("LEAF", r)); continue
        if w >= h: m = (r[0] + r[1]) / 2; stack += [(r[0], m, r[2], r[3]), (m, r[1], r[2], r[3])]
        else: m = (r[2] + r[3]) / 2; stack += [(r[0], r[1], r[2], m), (r[0], r[1], m, r[3])]
    return leaves, area, failed, nodes
def seg_winding(p, q, depth=0):
    """argument change of Z along the segment p->q (rationals (sig,t)), certified; returns arb or None"""
    r = (min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]))
    z = Zeval(ball(r)); mid = z.mid(); rad = (z.real.rad() ** 2 + z.imag.rad() ** 2).sqrt()
    if not z.contains(acb(0)) and rad < abs(mid) / 2:
        a = Zeval(acb(A(p[0]), A(p[1]))); b = Zeval(acb(A(q[0]), A(q[1])))
        return (b / a).arg()
    if depth > 16: return None
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); x = seg_winding(p, m, depth + 1)
    if x is None: return None
    y = seg_winding(m, q, depth + 1)
    return None if y is None else x + y
def count_band(k):
    lo, hi = band(k); lo = -hi if k == 0 else lo
    c = [(SLO, lo), (SHI, lo), (SHI, hi), (SLO, hi), (SLO, lo)]; tot = arb(0)
    for p, q in zip(c, c[1:]):
        x = seg_winding(p, q)
        if x is None: return None
        tot += x
    return tot / (2 * PI)
def direct(s, R=45):  # independent path: cube sum |x|,|y|,|z| <= R plus Z3 tail (low precision)
    ctx.prec = 64; tot = acb(0)
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            for z in range(-R, R + 1):
                n = x * x + y * y + z * z
                if n: tot += (1 if (x + y + z) % 2 == 0 else -1) * acb(n) ** (-s)
    ctx.prec = 400; return tot
def main():
    mode = sys.argv[1]; G = Guard(); G.pi_check(PI)
    # C0 evaluator control (always): second code path at two points
    for s in (acb(3, 0), acb(3, 5)):
        zd = direct(s, 18); ze = Zeval(s); tailb = 4 * float(PI) / (2 * 3 - 3) / 18 ** 3 * 4
        G.control(f"C0_eval_{s.real}_{s.imag}", float(abs(zd - ze).mid()) < tailb, {"diff": float(abs(zd - ze).mid()), "tail": tailb})
    z0 = Zeval(acb(A(Fr("1.7520974460"))- A(Fr("1e-8")), A(Fr("9.4164571198"))) .union(acb(A(Fr("1.7520974460")) + A(Fr("1e-8")), A(Fr("9.4164571198"))))) if False else None
    if mode == "dry":
        r = (SLO, SHI, gap(0)[0], gap(0)[0] + Fr(1, 2))
        t0 = time.time(); lv, ar, fl, nd = hl1(r, cap=4000); print("dry gap0 slice nodes", nd, "leaves", lv, "failed", len(fl), "sec", time.time() - t0)
        t0 = time.time(); print("count B1 =", count_band(1), "sec", time.time() - t0)
    elif mode == "hl1":
        k0, k1 = int(sys.argv[2]), int(sys.argv[3]); out = {}
        for k in range(k0, k1 + 1):
            g = gap(k); r = (SLO, SHI, g[0], g[1]); t0 = time.time(); lv, ar, fl, nd = hl1(r)
            full = (r[1] - r[0]) * (r[3] - r[2])
            out[k] = {"gap": [str(g[0]), str(g[1])], "leaves": lv, "nodes": nd, "area_ok": ar == full, "failed": [(w, [str(x) for x in rr]) for w, rr in fl][:20], "n_failed": len(fl), "sec": time.time() - t0}
            print(k, json.dumps(out[k])[:300], flush=True)
        json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"hl1_{k0}_{k1}.json"), "w"), indent=1)
    elif mode == "hl2":
        k0, k1 = int(sys.argv[2]), int(sys.argv[3]); out = {}
        for k in range(k0, k1 + 1):
            t0 = time.time(); c = count_band(k); out[k] = {"count": None if c is None else c.str(10), "sec": time.time() - t0}; print(k, out[k], flush=True)
        json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"hl2_{k0}_{k1}.json"), "w"), indent=1)
    elif mode == "controls":
        s0 = acb(2, Fr(453, 100).numerator / Fr(453, 100).denominator) if False else acb(arb(2), arb("4.53"))
        eps = -(Zeval(s0)) * (acb(13) / 10) ** s0
        r = (Fr("1.9"), Fr("2.1"), Fr("4.4"), Fr("4.65"))
        lv, ar, fl, nd = hl1(r, planted=(eps,), cap=200000)
        G.control("C2_planted_zero_not_excluded", len(fl) >= 1 and all(abs(float(rr[0]) - 2) < 0.01 and abs(float(rr[2]) - 4.53) < 0.01 for _, rr in fl), {"failed": len(fl), "nodes": nd})
        c = count_band(1); G.control("C1_positive_B1_count_is_1", c is not None and (c - 1).abs_upper() < 0.2, str(c))
    G.require(); print("OK", mode)
main()
