"""F45 stage B, FINE-PIECE RERUN (ADDENDUM_2026-12-22_stageB_fine.md; f45b.py with RHO_MAX = 1/100 and its own output directory, nothing else changed).
F45 stage B (ADDENDUM_2026-12-22_stageB.md): certified count on the boundary of W_X and one small box per stage-X zero.

Z_X(s) = sum_n a_X(n) n^-s in the integer coordinates of rust/zetascan (cscl: x2, all-even +1, all-odd -1; zns: x4, (2a,2b,2c) with
a+b+c even +1, those + (1,1,1) -1).  Lambda_X(s) = pi^-s Gamma(s) Z_X(s) = -1/s + K1(s) + I2(s), with theta_k(v) of nome exp(-pi v):
  K1(s) = 4^-s int_{1/4}^inf v^(1/2-s) G1(v) dv,   I2(s) = int_1^inf t^(s-1) G2(t) dt,
  cscl: G1 = th3^3 - th4^3,                 G2(t) = th3(4t)^3 - th2(4t)^3 - 1
  zns : G1 = (th3^3 + th2^3 - th4^3)/2,     G2(t) = (th3(4t)^3 + th4(4t)^3 - th2(4t)^3)/2 - 1
(theta series of the two point sets, split at t = 1, Jacobi inversion th3(4t) = (4t)^-1/2 th3(1/4t), th2 <-> th4 on 0 < t < 1).
Taylor coefficients at c: a_j = -(-1)^j / c^(j+1) + (1/j!) [ int (-log 4v)^j (4v)^-c v^1/2 G1 dv + int (log t)^j t^(c-1) G2 dt ],
integrals by acb.integral on [1/4, Tc1] and [1, Tc2] (both cut-offs >= t/2 + 30), plus explicit tail balls proved in TAIL_BOUNDS.md:
  real v >= 1:  0 <= th3^3 - th4^3 <= 14.2 e^(-pi v),  0 <= th2^3 <= 8.05 e^(-3 pi v/4)   =>  |G1| <= C1 e^(-a1 v)
                (cscl C1 = 14.2, a1 = pi; zns C1 = 7.3, a1 = 3 pi/4)
  real t >= 1:  |th3(4t)^3 - 1|, |th4(4t)^3 - 1| <= 6.01 e^(-4 pi t), th2(4t)^3 <= 8.05 e^(-3 pi t)  =>  |G2| <= C2 e^(-3 pi t)
                (cscl C2 = 8.4, zns C2 = 4.3)
  tail1_j <= C1 (log 4Tc)^j / j! * e^(-a1 Tc) / (8 (a1 - b)),  b = j / (Tc log 4Tc)       (sigma >= 3/2, concavity of j log log 4v)
  tail2_j <= C2 Tc^e (log Tc)^j / j! * e^(-3 pi Tc) / (3 pi - b2),  b2 = e/Tc + j/(Tc log Tc),  e >= sigma - 1   (concavity again)
Pieces, Cauchy remainder (M = zeta_Z3(1.51), valid on discs inside sigma >= 1.51 because |a_X(n)| <= r3(n)) and argument change
per piece are those of F40 (experiments/F40_beat_outofsample/E1/f40.py), with J = 24, R0 = 0.04, half-length <= 0.02.

Usage (python3 -I): f45b.py selftest | dry | plan | run SHARD NSHARDS | join      (dry = controls C3, C4, C5 then the cost projection)
Output directory: $F45B_OUT (default: B/out next to this file). No verdict is printed unless every control passed (Guard).
Checkpoints: one fsynced JSON line per element (a unit step of t, or one box) in shard_<i>_of_<n>.jsonl; `run` skips the elements
already stored, so the same command resumes after an interruption."""
import sys, os, json, time, math, hashlib, re
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "repro"))
from prereg_guard import Guard
import flint
from flint import arb, acb, acb_series, ctx

J = 24; R0 = Fr(1, 25); RHO_MAX = Fr(1, 100); BOX = Fr(1, 100)   # FINE: RHO_MAX 1/50 -> 1/100 (q = 0.25), the only change from f45b.py
WIN = {"cscl": (Fr("1.55"), Fr("2.31"), Fr(200), Fr(500)), "zns": (Fr("1.55"), Fr("2.20"), Fr(200), Fr(360))}
M_DEC = "632.14354365"                   # zeta_Z3(1.51) <= 632.14354 + 3.65e-6 (F40 run output); |a_X(n)| <= r3(n) so |Z_X| <= M on Re s >= 1.51; rechecked by control M_bound
MARGIN_NATS = 115; EXTRA_BITS = 220; TOL_BITS = 80
C1 = {"cscl": "14.2", "zns": "7.3"}; A1 = {"cscl": Fr(1), "zns": Fr(3, 4)}; C2 = {"cscl": "8.4", "zns": "4.3"}
OUT = os.environ.get("F45B_OUT", os.path.join(HERE, "out_fine"))   # FINE: separate default directory, never mixed with B/out
XOUT = os.path.join(HERE, "..", "X", "x_output.txt")
C3REF = os.path.join(HERE, "C3_reference_values.txt")
GATE_HOURS = 72; CORES = 6


def sym(x): u = arb(0).union(arb(x)); return u - u
def A(f): return arb(f.numerator) / arb(f.denominator)
def th(v): return acb(0).modular_theta(acb(0, 1) * v)          # (theta1, theta2, theta3, theta4) at z = 0, nome exp(-pi v)
def nan(): return acb(arb("nan"), arb("nan"))
def prec_for(tmax): return int(math.pi * float(tmax) / (2 * math.log(2))) + EXTRA_BITS
def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()


def G1(kind, v):
    q = th(v)
    return q[2] ** 3 - q[3] ** 3 if kind == "cscl" else (q[2] ** 3 + q[1] ** 3 - q[3] ** 3) / 2
def G2(kind, t):
    q = th(4 * t)
    return q[2] ** 3 - q[1] ** 3 - 1 if kind == "cscl" else (q[2] ** 3 + q[3] ** 3 - q[1] ** 3) / 2 - 1
def bkey(z, an):
    return tuple(int(x) for pair in (z.real.mid().man_exp(), z.real.rad().man_exp(), z.imag.mid().man_exp(), z.imag.rad().man_exp()) for x in pair) + (bool(an),)


STATS = {"evals": 0, "hits": 0}
def lam_coeffs(kind, c, tmax, jmax=None):
    """Taylor coefficients j = 0..J of Lambda_X at s = c (acb), as balls. tmax (float) only sets the cut-offs; any cut-off is rigorous."""
    assert c.real > arb("1.5") and c.real < arb(8)
    e2 = arb((c.real - 1).upper())                          # t^(sigma-1) <= t^e2 for t >= 1
    PI = arb.pi(); LN4 = arb(4).log(); nj = J if jmax is None else jmax
    a1 = A(A1[kind]) * PI; a2 = 3 * PI
    need = math.pi * float(tmax) / 2 + MARGIN_NATS
    floor_tc = math.ceil(float(tmax) / 2 + 30)                 # instruction: cut at Tc >= t/2 + 30 (both integrals)
    Tc1 = max(8, floor_tc, math.ceil(need / (float(A1[kind]) * math.pi))); Tc2 = max(8, floor_tc, math.ceil(need / (3 * math.pi)))
    tol = arb(2) ** (-(ctx.prec - TOL_BITS)); BAD = object(); k1, k2 = {}, {}
    def node1(v, an):
        k = bkey(v, an); r = k1.get(k)
        if r is None:
            STATS["evals"] += 1
            if not (v.real > 0): r = BAD
            else:
                lv = v.log(analytic=an); L = LN4 + lv
                r = (-L, (lv / 2 - c * L).exp() * G1(kind, v))
            k1[k] = r
        else: STATS["hits"] += 1
        return r
    def node2(t, an):
        k = bkey(t, an); r = k2.get(k)
        if r is None:
            STATS["evals"] += 1
            if not (t.real > 0): r = BAD
            else:
                lt = t.log(analytic=an); r = (lt, ((c - 1) * lt).exp() * G2(kind, t))
            k2[k] = r
        else: STATS["hits"] += 1
        return r
    out = []; fac = arb(1); L4 = (arb(4) * Tc1).log(); LT = arb(Tc2).log(); c1b = arb(C1[kind]); c2b = arb(C2[kind])
    for j in range(nj + 1):
        if j > 1: fac *= j
        def f1(v, an):
            r = node1(v, an)
            return nan() if r is BAD else r[0] ** j * r[1]
        def f2(t, an):
            r = node2(t, an)
            return nan() if r is BAD else r[0] ** j * r[1]
        I1 = acb.integral(f1, acb(1) / 4, acb(Tc1), abs_tol=tol, rel_tol=tol)
        I2 = acb.integral(f2, acb(1), acb(Tc2), abs_tol=tol, rel_tol=tol)
        b = arb(j) / (Tc1 * L4); b2 = e2 / Tc2 + arb(j) / (Tc2 * LT)
        assert a1 - b > 1 and a2 - b2 > 1
        t1 = c1b * L4 ** j / fac * (-a1 * Tc1).exp() / (8 * (a1 - b))
        t2 = c2b * arb(Tc2) ** e2 * LT ** j / fac * (-a2 * Tc2).exp() / (a2 - b2)
        tail = t1 + t2
        out.append(-((-1) ** j) / c ** (j + 1) + (I1 + I2) / fac + acb(sym(tail), sym(tail)))
    return out


def zseries(kind, c, tmax, factor=None):
    L = lam_coeffs(kind, c, tmax)
    x = acb_series([c, 1], prec=J + 1)
    Zs = acb_series(L, prec=J + 1) * (x * arb.pi().log()).exp() * x.rgamma()
    if factor is not None: Zs = Zs * factor(x)
    return [Zs[j] for j in range(J + 1)]
def zvalue(kind, c, tmax):
    """Z_X(c) alone (coefficient 0 only)."""
    return lam_coeffs(kind, c, tmax, jmax=0)[0] * arb.pi() ** c * c.rgamma()
def horner(co, h):
    r = acb(0)
    for z in reversed(co): r = r * h + z
    return r
def piece(kind, c, u, rho, M, tmax, factor=None):
    """Taylor piece centred c, direction u in {1,-1,i,-i}, half-length rho. Returns the argument change (arb) or None. As f40.piece."""
    co = zseries(kind, c, tmax, factor)
    q = rho / R0; epsM = M * A(q) ** (J + 1) / (1 - A(q))
    tau = acb(arb(0).union(A(rho)) - arb(0).union(A(rho)))
    pb = horner(co, tau * u)
    mid = pb.mid(); rad = (pb.real.rad() ** 2 + pb.imag.rad() ** 2).sqrt()
    lowb = abs(mid) - rad
    if not (lowb > 4 * epsM and rad < abs(mid) / 2): return None
    a = horner(co, acb(-A(rho)) * u); b = horner(co, acb(A(rho)) * u)
    return (b / a).arg() + sym(4 * (epsM / lowb))
def seg(kind, p, q, M, tmax, factor=None, depth=0):
    """Argument change of Z_X (times factor) along the axis-parallel segment p -> q. Returns (arb, pieces)."""
    dx, dy = q[0] - p[0], q[1] - p[1]; rho = (abs(dx) + abs(dy)) / 2
    u = acb(1 if dx > 0 else -1) if dx != 0 else acb(0, 1 if dy > 0 else -1)
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    if rho <= RHO_MAX:
        r = piece(kind, acb(A(m[0]), A(m[1])), u, rho, M, tmax, factor)
        if r is not None: return r, 1
    if depth > 14: raise RuntimeError(f"piece failed at depth {depth}: {p} -> {q}")
    x, n1 = seg(kind, p, m, M, tmax, factor, depth + 1); y, n2 = seg(kind, m, q, M, tmax, factor, depth + 1)
    return x + y, n1 + n2
def polyline(kind, pts, M, factor=None):
    """Argument change along consecutive axis-parallel segments pts[0] -> pts[1] -> ... Sets the working precision from the largest t."""
    tmax = float(max(p[1] for p in pts) + R0); old = ctx.prec; ctx.prec = prec_for(tmax); total = arb(0); n = 0
    try:
        for p, q in zip(pts, pts[1:]):
            L = abs(q[0] - p[0]) + abs(q[1] - p[1]); parts = int(L / (2 * RHO_MAX)) + 1
            for j in range(parts):
                f0 = (p[0] + (q[0] - p[0]) * j / parts, p[1] + (q[1] - p[1]) * j / parts)
                f1 = (p[0] + (q[0] - p[0]) * (j + 1) / parts, p[1] + (q[1] - p[1]) * (j + 1) / parts)
                y, k = seg(kind, f0, f1, M, tmax, factor); total += y; n += k
        return total.mid().str(60, radius=False), (total.rad() + arb("1e-50")).str(8), n, ctx.prec
    finally:
        ctx.prec = old
def box_pts(s0, t0, h=BOX): return [(s0 - h, t0 - h), (s0 + h, t0 - h), (s0 + h, t0 + h), (s0 - h, t0 + h), (s0 - h, t0 - h)]
def ball(mid, rad): return arb(mid) + sym(arb(rad))
def winding(mid, rad):
    ctx.prec = max(ctx.prec, 300); return ball(mid, rad) / (2 * arb.pi())


def stage_x_zeros():
    """Stage-X zeros as exact rationals of the printed decimals in ../X/x_output.txt."""
    z = {"cscl": [], "zns": []}; cur = None
    for line in open(XOUT):
        m = re.match(r"== (cscl|zns) ", line)
        if m: cur = m.group(1)
        m = re.match(r"\s+zero ([0-9.]+) \+ ([0-9.]+)i", line)
        if m and cur: z[cur].append((Fr(m.group(1)), Fr(m.group(2))))
    return z
def tasks():
    """(key, kind, points) for every element: window boundary counter-clockwise in unit steps of t, then one box per stage-X zero."""
    out = []; Z = stage_x_zeros()
    for kind in ("zns", "cscl"):
        sl, sh, t0, t1 = WIN[kind]; n = int(t1 - t0)
        out.append((f"{kind}:bottom", kind, [(sl, t0), (sh, t0)]))
        for k in range(n): out.append((f"{kind}:right:{k}", kind, [(sh, t0 + k), (sh, t0 + k + 1)]))
        out.append((f"{kind}:top", kind, [(sh, t1), (sl, t1)]))
        for k in range(n): out.append((f"{kind}:left:{k}", kind, [(sl, t0 + k + 1), (sl, t0 + k)]))
        for i, (s0, tz) in enumerate(Z[kind]): out.append((f"{kind}:box:{i}", kind, box_pts(s0, tz)))
    return out
def shard_of(all_tasks, nshards):
    """Deal the elements to shards by decreasing t so that every shard gets the same mix of costs. Returns {key: shard}."""
    order = sorted(range(len(all_tasks)), key=lambda i: (-max(p[1] for p in all_tasks[i][2]), all_tasks[i][0]))
    return {all_tasks[i][0]: r % nshards for r, i in enumerate(order)}
def read_records(path):
    """Records of a checkpoint file. A line cut by a pre-emption (invalid JSON) is ignored: its element is simply computed again."""
    out = []
    for line in open(path):
        try: out.append(json.loads(line))
        except json.JSONDecodeError: print("ignored a truncated checkpoint line in", os.path.basename(path), flush=True)
    return out
def header():
    return {"f45b_sha256": sha(os.path.abspath(__file__)), "x_output_sha256": sha(XOUT), "python_flint": flint.__version__,
            "J": J, "R0": str(R0), "RHO_MAX": str(RHO_MAX), "BOX": str(BOX), "M": M_DEC}


def lattice_shells(kind, nmax):
    """a_X(n) for n <= nmax by direct enumeration of the integer points (independent of the theta formulas)."""
    a = {}; r = int(math.isqrt(nmax)) + 1
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            for z in range(-r, r + 1):
                n = x * x + y * y + z * z
                if n == 0 or n > nmax: continue
                ev = (x % 2 == 0 and y % 2 == 0 and z % 2 == 0); od = (x % 2 and y % 2 and z % 2)
                if kind == "cscl": w = 1 if ev else (-1 if od else 0)
                else: w = 1 if (ev and (x + y + z) % 4 == 0) else (-1 if (od and (x + y + z) % 4 == 3) else 0)
                if w: a[n] = a.get(n, 0) + w
    return a
def z3_upper():
    """Upper bound of zeta_Z3(1.51) from pi^-s Gamma(s) zeta_Z3(s) = -1/s - 1/(3/2-s) + int_1^inf (t^(s-1) + t^(1/2-s)) (th3^3 - 1) dt."""
    s = arb("1.51"); T = 60
    def f(t, an):
        if not (t.real > 0): return nan()
        lt = t.log(analytic=an); return (((s - 1) * lt).exp() + ((arb(1) / 2 - s) * lt).exp()) * (th(t)[2] ** 3 - 1)
    I = acb.integral(f, acb(1), acb(T)).real
    tail = arb("6.6") * arb(T) * (-arb.pi() * T).exp()       # th3^3 - 1 <= 6.6 e^(-pi t), t^(s-1) + t^(1/2-s) <= 2 t, crude and tiny
    lam = -1 / s - 1 / (arb(3) / 2 - s) + I + sym(tail)
    return (lam * arb.pi() ** s / s.gamma()).upper()


def controls(G, full=True):
    """Controls of the addendum (C3, C4, C5) and checks of this file's own formulas. full=False: the cheap ones only."""
    ctx.prec = 300; G.pi_check(arb.pi()); M = arb(M_DEC)
    zu = z3_upper(); G.control("M_bound_zeta_Z3_1.51_below_M", zu < M and zu > arb("632.14"), zu.str(12))
    for kind in ("cscl", "zns"):                                   # tail constants at sample points (sanity, the proof is in the docstring)
        ok = True; ctx.prec = 1500                                 # th3(4t)^3 - 1 at t = 40 is 2^-725: needs the bits
        for v in ("1", "1.5", "3", "10", "40"):
            v = arb(v); ok &= bool(abs(G1(kind, acb(v))) < arb(C1[kind]) * (-A(A1[kind]) * arb.pi() * v).exp())
            ok &= bool(abs(G2(kind, acb(v))) < arb(C2[kind]) * (-3 * arb.pi() * v).exp())
        ctx.prec = 300; G.control(f"tail_constants_{kind}", ok)
    exp_sh = {"cscl": {3: -8, 4: 6, 8: 12}, "zns": {3: -4, 4: 0, 8: 12, 11: -12}}
    for kind in ("cscl", "zns"):                                   # theta-Mellin formulas against the lattice sum, away from the windows
        N = 2000; a = lattice_shells(kind, N); s = acb(5, 2)
        G.control(f"shells_{kind}", all(a.get(n, 0) == w for n, w in exp_sh[kind].items()), {n: a.get(n, 0) for n in exp_sh[kind]})
        part = acb(0)
        for n, w in a.items(): part += w * (-s * arb(n).log()).exp()
        tailb = arb(5) * 4 * arb.pi() / 3 * arb("1.0613") * arb(N) ** arb("-3.5") / arb("3.5")
        d = (zvalue(kind, s, 2.0) - part).abs_upper()
        G.control(f"lattice_sum_{kind}_s=5+2i", d < tailb + arb("1e-25"), {"diff": d.str(5), "tail_bound": tailb.str(5)})
    if not full: return M
    refs = [l.split() for l in open(C3REF) if l.strip() and not l.startswith("#")]
    for kind, sg, t, ref in refs:                                  # C3: Taylor value Z(c) against zetascan (N = 4e5), tolerance 1e-3
        ctx.prec = prec_for(float(t) + 0.04); c = acb(A(Fr(sg)), A(Fr(t)))     # the centre must be built at the working precision
        v = abs(zseries(kind, c, float(t) + 0.04)[0]); d = (v - arb(ref)).abs_upper(); ctx.prec = 300
        G.control(f"C3_{kind}_{sg}+{t}i", d < arb("1e-3"), {"abs_Z": v.str(8), "zetascan": ref, "diff": d.str(3)})
    mid, rad, n, _ = polyline("cscl", box_pts(Fr("1.8549"), Fr("45.3097")), M); w = winding(mid, rad)
    G.control("C4_box_F22c_cscl_zero_winding_1", (w - 1).abs_upper() < arb("0.1"), {"winding": w.str(8), "pieces": n})
    s0 = (Fr("1.80"), Fr("46.0")); mid, rad, n, _ = polyline("cscl", box_pts(*s0), M); w0 = winding(mid, rad)
    G.control("C4_box_1.80+46.0i_winding_0", w0.abs_upper() < arb("0.1"), {"winding": w0.str(8), "pieces": n})
    # C5 (as F40 C2b): g(s) = Z(s) (s - s0)/(s - s1), s0 the centre of the empty box, s1 = s0 + 1 outside every Taylor disc of that box.
    z0 = acb(A(s0[0]), A(s0[1])); z1 = z0 + 1
    K = (arb(A(2 * (BOX + R0) ** 2)).sqrt()) / A(1 - BOX - R0)       # sup |(s-s0)/(s-s1)| on the R0-neighbourhood of the box
    mid, rad, n, _ = polyline("cscl", box_pts(*s0), M * K, factor=lambda x: (x - z0) / (x - z1)); w1 = winding(mid, rad)
    G.control("C5_planted_zero_winding_g_minus_Z_equals_1", (w1 - w0 - 1).abs_upper() < arb("0.1"), {"winding_g": w1.str(8), "factor_bound": K.str(6)})
    return M


def probe(M):
    """Cost of one Taylor piece at three heights per crystal, projected to the whole run (estimate, single core and CORES cores)."""
    res = {"per_piece_sec": {}, "note": "estimate from pieces timed at three heights per crystal"}
    tot = 0.0
    for kind in ("zns", "cscl"):
        sl, sh, t0, t1 = WIN[kind]; hs = [float(t0) + 0.5, float(t0 + t1) / 2, float(t1) - 0.5]; secs = []
        for h in hs:
            p = (sl, Fr(h).limit_denominator(1000)); q = (sl, p[1] + 2 * RHO_MAX); STATS.update(evals=0, hits=0); t = time.time()
            mid, rad, n, prec = polyline(kind, [p, q], M); dt = time.time() - t
            secs.append(dt / n); res["per_piece_sec"][f"{kind}@{h:g}"] = {"sec": round(dt / n, 1), "pieces": n, "prec": prec, "evals": STATS["evals"], "cache_hits": STATS["hits"]}
            print(kind, h, res["per_piece_sec"][f"{kind}@{h:g}"], flush=True)
        per = (secs[0] + 4 * secs[1] + secs[2]) / 6                      # Simpson mean over the height
        pieces = sum(int((abs(q_[0] - p_[0]) + abs(q_[1] - p_[1])) / (2 * RHO_MAX)) + 1 for k_, kd_, pts_ in tasks() if kd_ == kind and ":box:" not in k_ for p_, q_ in zip(pts_, pts_[1:]))
        res[kind] = {"pieces_boundary": round(pieces), "mean_sec_per_piece": round(per, 1), "core_hours": round(pieces * per / 3600, 1)}
        tot += pieces * per / 3600
    res["boxes_core_hours_estimate"] = round(0.03 * tot, 1); tot *= 1.03
    res["total_core_hours"] = round(tot, 1); res["wall_hours_on_%d_cores" % CORES] = round(tot / CORES * 1.1, 1)
    res["gate_hours"] = GATE_HOURS; res["gate"] = "PASS" if tot / CORES * 1.1 <= GATE_HOURS else "DEFERRED (projected wall-clock above the 72 h gate)"
    print(json.dumps(res, indent=1)); return res


def run(shard, nshards):
    os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, f"shard_{shard}_of_{nshards}.jsonl"); hd = header(); done = {}
    if os.path.exists(path) and os.path.getsize(path) > 0:
        recs = read_records(path)
        assert recs and recs[0].get("header") == hd, "checkpoint written by another version (or without header): refuse to mix"
        for r in recs[1:]:
            if r.get("status") == "ok": done[r["key"]] = r
        if not open(path, "rb").read().endswith(b"\n"):                  # last line cut: start the next record on a new line
            with open(path, "a") as f: f.write("\n")
    else:
        with open(path, "w") as f: f.write(json.dumps({"header": hd}) + "\n"); f.flush(); os.fsync(f.fileno())
    all_t = tasks(); own = shard_of(all_t, nshards); mine = [t for t in all_t if own[t[0]] == shard]
    mine.sort(key=lambda t: (-max(p[1] for p in t[2]), t[0])); M = arb(M_DEC); t00 = time.time()
    print(f"shard {shard}/{nshards}: {len(mine)} elements, {len(done)} already done", flush=True)
    for key, kind, pts in mine:
        if key in done: continue
        t = time.time()
        try:
            mid, rad, n, prec = polyline(kind, pts, M); rec = {"key": key, "status": "ok", "mid": mid, "rad": rad, "pieces": n, "prec": prec, "sec": round(time.time() - t)}
        except Exception as e:                                             # recorded, never hidden: join then gives no verdict
            rec = {"key": key, "status": "failed", "error": f"{type(e).__name__}: {e}"[:300], "sec": round(time.time() - t)}
        with open(path, "a") as f: f.write(json.dumps(rec) + "\n"); f.flush(); os.fsync(f.fileno())
        print(key, rec["status"], rec.get("pieces"), rec["sec"], "s  total", round(time.time() - t00), flush=True)
    print(f"shard {shard}/{nshards} finished", flush=True)


def join():
    G = Guard(); ctx.prec = 300; G.pi_check(arb.pi()); hd = header(); recs = {}; files = sorted(f for f in os.listdir(OUT) if f.startswith("shard_") and f.endswith(".jsonl"))
    for fn in files:
        for r in read_records(os.path.join(OUT, fn)):
            if "header" in r: G.control(f"header_{fn}", r["header"] == hd)
            elif r.get("status") == "ok": recs[r["key"]] = r
            else: print("FAILED element", r)
    all_t = tasks(); missing = [k for k, _, _ in all_t if k not in recs]
    G.control("all_elements_present", not missing, {"elements": len(all_t), "missing": missing[:8], "n_missing": len(missing)})
    G.require()
    Z = stage_x_zeros(); res = {"header": hd, "pieces": sum(r["pieces"] for r in recs.values()), "core_hours": round(sum(r["sec"] for r in recs.values()) / 3600, 1)}
    PI = arb.pi(); T = {"cscl": 2 * PI / (arb(4) / 3).log(), "zns": 2 * PI / (arb(8) / 3).log()}
    for kind in ("zns", "cscl"):
        sl, sh, t0, t1 = WIN[kind]; zs = Z[kind]; tot = arb(0)
        for k, kd, _ in all_t:
            if kd == kind and ":box:" not in k: tot += ball(recs[k]["mid"], recs[k]["rad"])
        w = tot / (2 * PI); boxes = []; inside = True; disjoint = True
        for i, (s0, tz) in enumerate(zs):
            inside &= (sl < s0 - BOX and s0 + BOX < sh and t0 < tz - BOX and tz + BOX < t1)
            for s1, tz1 in zs[:i]: disjoint &= (abs(s0 - s1) > 2 * BOX or abs(tz - tz1) > 2 * BOX)
            wb = ball(recs[f"{kind}:box:{i}"]["mid"], recs[f"{kind}:box:{i}"]["rad"]) / (2 * PI)
            lo, hi = (A(tz - BOX) / T[kind]), (A(tz + BOX) / T[kind]); k = round(float(tz) / float(T[kind].mid()))
            olo, ohi = lo - k, hi - k; inb = bool(olo > arb("-0.1")) and bool(ohi < arb("0.1")); outb = bool(olo > arb("0.1")) or bool(ohi < arb("-0.1"))
            near = not ((bool(olo > arb("-0.098")) and bool(ohi < arb("0.098"))) or bool(olo > arb("0.102")) or bool(ohi < arb("-0.102")))
            boxes.append({"zero": [str(s0), str(tz)], "winding": wb.str(8), "winding_is_1": bool((wb - 1).abs_upper() < arb("0.1")),
                          "offset_interval": [olo.str(8), ohi.str(8)], "band": "in" if inb else ("out" if outb else "undetermined"), "near_band_edge_reported": near})
        G.control(f"{kind}_boxes_inside_window_and_disjoint", inside and disjoint)
        res[kind] = {"window_winding": w.str(10), "stage_X_zeros": len(zs), "count_equals_stage_X": bool((w - len(zs)).abs_upper() < arb("0.1")),
                     "all_boxes_winding_1": all(b["winding_is_1"] for b in boxes), "in_band": sum(b["band"] == "in" for b in boxes), "boxes": boxes}
        res[kind]["certified"] = res[kind]["count_equals_stage_X"] and res[kind]["all_boxes_winding_1"]
    G.require()
    res["verdict"] = {k: ("stage-X zero list certified complete in W_X (one zero per box)" if res[k]["certified"] else "NOT certified: see window_winding and boxes") for k in ("zns", "cscl")}
    json.dump(res, open(os.path.join(OUT, "f45b_results.json"), "w"), indent=1); print(json.dumps({k: res[k] for k in ("verdict", "pieces", "core_hours")}, indent=1))
    for kind in ("zns", "cscl"): print(kind, "window winding", res[kind]["window_winding"], "zeros", res[kind]["stage_X_zeros"], "boxes ok", res[kind]["all_boxes_winding_1"], "in band", res[kind]["in_band"])


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""; t0 = time.time()
    if mode == "selftest":
        G = Guard(); controls(G, full=False); G.require()
    elif mode == "dry":
        G = Guard(); M = controls(G, full=True); G.require(); probe(M)
    elif mode == "plan":
        all_t = tasks(); own = shard_of(all_t, CORES); print(json.dumps({"elements": len(all_t), "per_shard": [sum(1 for k in own.values() if k == i) for i in range(CORES)], "header": header()}, indent=1))
    elif mode == "run": run(int(sys.argv[2]), int(sys.argv[3]))
    elif mode == "join": join()
    else: print(__doc__); sys.exit(1)
    print("OK", mode, "sec", round(time.time() - t0))


if __name__ == "__main__":
    main()
