#!/usr/bin/env python3
"""WENG6 in ball arithmetic (Arb through python-flint). Written with AI assistance (Claude Code).

Object (PREREG_WENG6.md): F_a(s) = integral over r in [a, sqrt2/a] of Lambda_r(s) dr/r, Lambda_r the completed Epstein zeta
function of the body-centred tetragonal lattice of covolume 1 and axial ratio r.

Method. theta_r(tau) = th3(al tau)^2 th3(al r^2 tau) + th2(al tau)^2 th2(al r^2 tau), al = (2/r)^(2/3) (one-dimensional theta
series; the lattice is the points (i + k/2, j + k/2, r k/2) scaled by sqrt(al)). The dual of BCT(r) is BCT(sqrt2/r), so the
average Theta_a over the symmetric window is its own dual and, on the rotated ray tau = x e^{i phi}, phi = pi/2 - delta,
  F_a(s) = e^{i phi s} B(s),
  B(s) = A(s) + e^{-3 i phi/2} conj(A(3/2 - conj s)) + m (e^{-3 i phi/2}/(s - 3/2) - 1/s),
  A(s) = integral_0^UMAX e^{sU} (Theta_a(e^{U + i phi}) - m) dU,   m = log(sqrt2/a^2)
(the formula of weng1b.py of the archive). The U integral is one Gauss-Legendre rule with NQ nodes; the r integral is a
composite Gauss-Legendre rule in log r whose panels end at the grid values of a, so every a of the grid uses the same nodes.
On a vertical line s = sigma + i t_j, t_j = t0 + j h, A is a matrix product (powers of e^{i h U_k}) done inside Arb.

What is rigorous and what is not: the balls bound rounding only. The two quadratures are not bounded; they are tested by a
second setting (other precision, NQ, delta, panel orders). Zero counts come from sampled sign changes and a sampled winding
number: they are not certified.

Usage: weng6_arb.py <config.json> <out_prefix>"""
import sys, json, math, time, array
from flint import arb, acb, acb_mat, ctx

J0 = 64


class Setup:
    def __init__(self, c):
        ctx.prec = c["prec"]
        self.c = c
        self.NQ = c["NQ"]
        self.pi = arb.pi()
        self.delta = arb(c["delta_num"]) / c["delta_den"]
        self.phi = self.pi / 2 - self.delta
        self.UMAX = arb(c["xmax"]).log()
        xs, ws = gauss(self.NQ)
        self.U = [self.UMAX / 2 * (x + 1) for x in xs]
        self.WU = [self.UMAX / 2 * w for w in ws]
        eiphi = acb(0, self.phi).exp()
        self.PT = [self.pi * u.exp() * eiphi for u in self.U]          # pi * tau_k
        self.retau = [float((u.exp() * self.delta.sin()).mid()) for u in self.U]


def gauss(n):
    xs, ws = [], []
    for i in range(n):
        x, w = arb.legendre_p_root(n, i, weight=True)
        xs.append(x); ws.append(w)
    return xs, ws


def th3(e4, re):
    """th3(z) = sum over n of q^(n^2), q = exp(-pi z) = e4^4; re = Re z (float), for the number of terms."""
    q = e4 * e4; q = q * q
    n = int(math.sqrt((ctx.prec + 24) * 0.6932 / (math.pi * re))) + 2
    s = acb(0); term = q; step = q * q * q; q2 = q * q
    for _ in range(n):
        s += term; term = term * step; step = step * q2
    return 1 + 2 * s


def th2(e4, re):
    """th2(z) = sum over n of q^((n+1/2)^2) = 2 q^(1/4) sum_{n>=0} q^(n(n+1))."""
    q = e4 * e4; q = q * q
    n = int(math.sqrt((ctx.prec + 24) * 0.6932 / (math.pi * re))) + 2
    s = acb(0); term = acb(1); q2 = q * q; step = q2
    for _ in range(n):
        s += term; term = term * step; step = step * q2
    return 2 * e4 * s


def theta_point(r, pt, retau):
    """theta_r(tau) for pi*tau = pt and Re tau = retau; r an arb."""
    al = (arb(2) / r) ** (arb(2) / 3); c1 = al; c2 = al * r * r
    f1 = float(c1.mid()); f2 = float(c2.mid())
    e1 = (-(c1 / 4) * pt).exp(); e2 = (-(c2 / 4) * pt).exp()
    a3 = th3(e1, f1 * retau); a2 = th2(e1, f1 * retau)
    return a3 * a3 * th3(e2, f2 * retau) + a2 * a2 * th2(e2, f2 * retau)


def theta_vec(S, r):
    return [theta_point(r, S.PT[k], S.retau[k]) for k in range(S.NQ)]


def build_family(S, agrid, q, nsub, ncen, log=print):
    """Returns G: list over the grid of vectors (Theta_a(tau_k) - m_a), and the masses m_a. agrid: ascending list of arb."""
    NQ = S.NQ; t0 = time.time()
    sq2 = arb(2).sqrt()
    xq, wq = gauss(q)
    panels = []
    for p in range(len(agrid) - 1):
        lo, hi = agrid[p].log(), agrid[p + 1].log(); half = (hi - lo) / 2
        acc = [acb(0)] * NQ
        for x, w in zip(xq, wq):
            r = (lo + half * (x + 1)).exp(); wt = half * w
            v1 = theta_vec(S, r); v2 = theta_vec(S, sq2 / r)
            acc = [acc[k] + wt * (v1[k] + v2[k]) for k in range(NQ)]
        panels.append(acc)
        if p % 10 == 0: log(f"  panel {p}/{len(agrid) - 1}  {time.time() - t0:.0f} s")
    lo = agrid[-1].log(); hi = (sq2 / agrid[-1]).log(); width = (hi - lo) / nsub
    xc, wc = gauss(ncen); cen = [acb(0)] * NQ
    for sp in range(nsub):
        l0 = lo + width * sp
        for x, w in zip(xc, wc):
            r = (l0 + width / 2 * (x + 1)).exp(); wt = width / 2 * w
            v = theta_vec(S, r)
            cen = [cen[k] + wt * v[k] for k in range(NQ)]
        log(f"  central sub-panel {sp + 1}/{nsub}  {time.time() - t0:.0f} s")
    masses = [arb(2).log() / 2 - 2 * a.log() for a in agrid]
    G = [None] * len(agrid); run = cen
    for j in range(len(agrid) - 1, -1, -1):
        if j < len(agrid) - 1: run = [run[k] + panels[j][k] for k in range(NQ)]
        G[j] = [run[k] - masses[j] for k in range(NQ)]
    return G, masses


def c0_matrix(S, G):
    ncol = len(G)
    return acb_mat(S.NQ, ncol, [S.WU[k] * G[j][k] for k in range(S.NQ) for j in range(ncol)])


def scan(S, C0, sigma, t0, h, nsteps):
    """Yields (j, row) with row[col] = A(sigma + i (t0 + j h)) for j = 0..nsteps-1. sigma, t0, h: arb."""
    NQ = S.NQ; ncol = C0.ncols()
    z = [acb(0, h * u).exp() for u in S.U]
    rows = [[acb(1)] * NQ]
    for _ in range(J0 - 1): rows.append([rows[-1][k] * z[k] for k in range(NQ)])
    zJ = [rows[-1][k] * z[k] for k in range(NQ)]
    P = acb_mat(J0, NQ, [x for r in rows for x in r]); del rows
    e0 = [acb(sigma * u, t0 * u).exp() for u in S.U]
    V = acb_mat(NQ, ncol, [C0[k, j] * e0[k] for k in range(NQ) for j in range(ncol)])
    j = 0
    while j < nsteps:
        Sm = P * V
        for i in range(min(J0, nsteps - j)):
            yield j + i, [Sm[i, col] for col in range(ncol)]
        j += J0
        if j < nsteps:
            V = acb_mat(NQ, ncol, [V[k, col] * zJ[k] for k in range(NQ) for col in range(ncol)])


def A_direct(S, C0, s):
    """Row of A(s) over all columns, s an acb."""
    e = acb_mat(1, S.NQ, [(s * u).exp() for u in S.U])
    R = e * C0
    return [R[0, j] for j in range(C0.ncols())]


def assemble(S, s, As, Ac, m):
    """e^{i phi Re s} B(s): As = A(s), Ac = A(3/2 - conj s). Differs from F_a(s) by the positive factor e^{-phi Im s}."""
    rot = acb(0, -3 * S.phi / 2).exp()
    B = As + rot * Ac.conjugate() + m * (rot / (s - arb(3) / 2) - 1 / s)
    return acb(0, S.phi * s.real).exp() * B


def f_line(S, t, A, m):
    """Real value on the critical line: 2 Re(e^{3 i phi/4} (A - m/s)), s = 3/4 + i t."""
    s = acb(arb(3) / 4, t)
    return 2 * (acb(0, 3 * S.phi / 4).exp() * (A - m / s)).real


def unwrap(args):
    """Total change of argument along a list of phases, and the largest single step."""
    tot = 0.0; big = 0.0
    for x, y in zip(args, args[1:]):
        d = (y - x + math.pi) % (2 * math.pi) - math.pi
        tot += d; big = max(big, abs(d))
    return tot, big


def count_line(f, lo_idx, hi_idx):
    """Sign changes of the list f between indices lo_idx and hi_idx (inclusive), and the candidate avoided crossings."""
    on = 0; cand = []
    for j in range(lo_idx, hi_idx):
        if (f[j] > 0) != (f[j + 1] > 0): on += 1
    for j in range(lo_idx + 1, hi_idx):
        a, b, c = f[j - 1], f[j], f[j + 1]
        if (a > 0) == (b > 0) == (c > 0) and abs(b) < abs(a) and abs(b) <= abs(c): cand.append(j)
    return on, cand


def main():
    c = json.load(open(sys.argv[1])); out = sys.argv[2]
    logf = open(out + "_log.txt", "a")
    def log(*a):
        line = " ".join(str(x) for x in a); print(line, flush=True); logf.write(line + "\n"); logf.flush()
    log("config", json.dumps(c))
    T0 = time.time(); S = Setup(c)
    agrid_q = sorted(set(c["a_millis"]))                                   # a = n/100000 exactly, plus optional 2^(-1/2)
    agrid = [(arb(n) / 100000, f"{n / 100000:.5f}") for n in agrid_q]
    if c.get("with_inv_sqrt2"): agrid.append((1 / arb(2).sqrt(), "2^(-1/2)"))
    agrid.sort(key=lambda t: float(t[0].mid()))
    names = [n for _, n in agrid]; avals = [a for a, _ in agrid]; ncol = len(avals)
    log(f"setup {time.time() - T0:.0f} s; {ncol} values of a from {names[0]} to {names[-1]}")
    G, masses = build_family(S, avals, c["q_panel"], c["n_sub"], c["n_central"], log)
    C0 = c0_matrix(S, G); del G
    log(f"family built {time.time() - T0:.0f} s")
    heights = c["heights"]; Tmax = max(heights); one = arb(1)
    h = arb(1) / c["line_steps_per_unit"]; hs = arb(1) / c["side_steps_per_unit"]
    # ---- horizontal segments at t = 1 and at each height (sigma from 3/4 to 3)
    nh = c["n_horizontal"]; horiz = {}
    for t in [1] + heights:
        ph = [[] for _ in range(ncol)]
        for i in range(nh + 1):
            sg = arb(3) / 4 + arb(9) / 4 * i / nh
            s = acb(sg, t); sc = acb(arb(3) / 2 - sg, t)
            As = A_direct(S, C0, s); Ac = A_direct(S, C0, sc)
            for j in range(ncol):
                v = assemble(S, s, As[j], Ac[j], masses[j])
                ph[j].append(math.atan2(float(v.imag.mid()), float(v.real.mid())))
        horiz[t] = ph
        log(f"horizontal t = {t} done {time.time() - T0:.0f} s")
    # ---- right side sigma = 3, with sigma = -3/2 for the reflected term
    ns = (Tmax - 1) * c["side_steps_per_unit"] + 1
    side = [array.array("d") for _ in range(ncol)]
    g1 = scan(S, C0, arb(3), one, hs, ns); g2 = scan(S, C0, arb(-3) / 2, one, hs, ns)
    for (j, r1), (_, r2) in zip(g1, g2):
        s = acb(3, one + hs * j)
        for col in range(ncol):
            v = assemble(S, s, r1[col], r2[col], masses[col])
            side[col].append(math.atan2(float(v.imag.mid()), float(v.real.mid())))
        if j % (50 * J0) == 0: log(f"side j = {j}/{ns} {time.time() - T0:.0f} s")
    log(f"side done {time.time() - T0:.0f} s")
    # ---- critical line
    nl = (Tmax - 1) * c["line_steps_per_unit"] + 1
    line = [array.array("d") for _ in range(ncol)]; unsure = [0] * ncol; maximag = 0.0
    e34 = acb(0, 3 * S.phi / 4).exp()
    for j, row in scan(S, C0, arb(3) / 4, one, h, nl):
        s = acb(arb(3) / 4, one + h * j); inv = 1 / s
        for col in range(ncol):
            w = e34 * (row[col] - masses[col] * inv); v = 2 * w.real
            if v.contains(0): unsure[col] += 1
            line[col].append(float(v.mid()))
        if j % (50 * J0) == 0: log(f"line j = {j}/{nl} {time.time() - T0:.0f} s")
    log(f"line done {time.time() - T0:.0f} s")
    with open(out + "_line.bin", "wb") as fb:
        for col in range(ncol): line[col].tofile(fb)
    # ---- counts
    R = {"config": c, "a": names, "heights": heights, "columns": []}
    lspu = c["line_steps_per_unit"]; sspu = c["side_steps_per_unit"]
    for col in range(ncol):
        entry = {"a": names[col], "unsure_sign_points": unsure[col], "windows": {}}
        b0, bb0 = unwrap(horiz[1][col])
        for T in heights:
            sd, bs = unwrap(side[col][: (T - 1) * sspu + 1])
            tp, bt = unwrap(horiz[T][col])
            half = b0 + sd - tp                       # up the right side, then back along the top
            total = half / math.pi
            hi = (T - 1) * lspu
            on, cand = count_line(line[col], 0, hi)
            # refine each candidate avoided crossing: parabola through three points, one direct evaluation at its vertex
            extra = 0; firstoff = None
            for jc in cand:
                a_, b_, c_ = line[col][jc - 1], line[col][jc], line[col][jc + 1]
                den = a_ - 2 * b_ + c_
                x = 0.5 * (a_ - c_) / den if den != 0 else 0.0
                vert = b_ - 0.125 * (a_ - c_) ** 2 / den if den != 0 else b_
                if abs(vert) < 0.5 * abs(b_) or (vert > 0) != (b_ > 0):
                    t = one + h * jc + h * arb(x)
                    Av = A_direct_col(S, C0, col, acb(arb(3) / 4, t))
                    val = f_line(S, t, Av, masses[col])
                    if not val.contains(0) and (float(val.mid()) > 0) != (b_ > 0): extra += 2; continue
                if firstoff is None: firstoff = 1 + jc / lspu
            entry["windows"][str(T)] = {"total_raw": round(total, 4), "total": round(total), "on_line_grid": on, "on_line": on + extra,
                                        "off_line": round(total) - on - extra, "candidates": len(cand), "recovered_pairs": extra // 2,
                                        "first_avoided_crossing": firstoff, "max_arg_step": round(max(bb0, bs, bt), 3)}
        R["columns"].append(entry)
        w = entry["windows"]
        log(names[col], " ".join(f"T={T}: {w[str(T)]['total']}/{w[str(T)]['on_line']}/{w[str(T)]['off_line']}" for T in heights),
            "(total/on line/off line)  raw", [w[str(T)]["total_raw"] for T in heights])
    # samples of log|Lambda| on the line for the comparison of settings
    R["samples"] = {str(t): [line[col][(t - 1) * lspu] for col in range(ncol)] for t in c.get("sample_heights", []) if t <= Tmax}
    R["phi"] = float(S.phi.mid()); R["seconds"] = round(time.time() - T0)
    json.dump(R, open(out + "_result.json", "w"), indent=1)
    log(f"done {time.time() - T0:.0f} s")


def A_direct_col(S, C0, col, s):
    acc = acb(0)
    for k in range(S.NQ): acc += (s * S.U[k]).exp() * C0[k, col]
    return acc


if __name__ == "__main__":
    main()
