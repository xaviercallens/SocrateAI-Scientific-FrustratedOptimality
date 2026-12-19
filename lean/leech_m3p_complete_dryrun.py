"""lean/leech_m3p_complete_dryrun.py — dry run (margin and error budget) for a Lean completeness statement:

    every zero of LSeries leechCoeff in R = {sigma_a <= Re s <= 13.412, 0 <= Im s <= T}
    lies in one of the 51 closed disks of LeechZeros51.boxes.

Method measured here (exclusion cover; no argument principle in Mathlib): a quadtree of squares covering R.
A square is closed either because it lies inside a closed disk of `boxes` (`boxes_zero` already gives exactly
one zero there), or because |Z| is certified nonzero on its circumscribed disk B(c, rho) by one Lean ball value
Z(c) (same error model as LeechZeroGen: Euler-Maclaurin order 10 with cut N, tau cut Nt, tail 6/(25 Nt^5)) and
a derivative bound. Methods (Lean status in brackets):

  F1  : |Z(c)| - err > M1 rho, M1 = 259(1+D)D on Re >= 12 + 2/D   [norm_deriv_leech_le_gen exists]
  F2  : |Z(c)| - 5 err > |Z'(c)| rho + 2.5 M2 rho^2, M2 = 259(1+D)D^2 on Re >= 12 + 3/D, slope from a second
        value Z(c + rho) as in ZeroCert                            [norm_deriv2_leech_le_gen, norm_sub_sub_mul_le exist]
  F1d : F1 with M1 = 259 (1/delta^2 + 1/e), delta = Re - 12        [new lemma: direct Dirichlet bound, not written]
  F2d : F2 with M2 = 259 (2/delta^3 + 0.55)                        [new lemma, not written]
  OR2 : F2 with M2 = 2|Z''(c)| + 1, NOT rigorous: a floor for any second-order method with local bounds.
  BOX : one Lean ball evaluation with a BALL input s in B(c, rho) (first-order radius model, x2 for ball
        over-estimation): |Z(c)| - err > 2 K zeta(Re s) (S1 + EM-main derivative) rho, where
        S1 = sum_{n<N} log n n^{-(Re w)}                           [new Lean: ball-input powsGo/emBallN, not written]

All numbers are estimates of how many certificates Lean would need; nothing here is a proof.
Z is evaluated in float64 by Euler-Maclaurin of high order (cross-checked against python-flint Arb), the Lean
error radius err(N, Nt) is computed from the Lean formulas emNumG/emDenG and the tau tail, and the cells with the
smallest margins are re-checked in Arb at the end.

Run from the repo root (numpy + python-flint 0.9.0):
    python3 -I lean/leech_m3p_complete_dryrun.py --sigma 12.1,12.05,12.01 --T 1000 --methods F1,F2,F1d,F2d,BOX,OR2
"""
import argparse, json, math, os, re, sys, time
from fractions import Fraction as Fr
import numpy as np
from flint import acb, arb, ctx

HERE = os.path.dirname(os.path.abspath(__file__))
K = 65520 / 691
SIGMA_TOP = 13.412
FACT10 = math.factorial(10)

# ---------------------------------------------------------------- tau(n), n <= 200 (exact, q prod (1-q^n)^24)
def tau_table(M=200):
    c = [0] * (M + 1); c[0] = 1
    for n in range(1, M + 1):
        for _ in range(24):
            for k in range(M, n - 1, -1):
                c[k] -= c[k - n]
    return [0] + [c[n - 1] for n in range(1, M + 1)]
TAU = tau_table()
assert TAU[1] == 1 and TAU[2] == -24 and TAU[3] == 252 and TAU[12] == -370944

# ---------------------------------------------------------------- the 51 disks, read from the Lean file
def read_boxes():
    src = open(os.path.join(HERE, 'FrustratedOptimality', 'LeechZeros51.lean')).read()
    body = src[src.index('def boxes'):]
    body = body[body.index('['):body.index(']') + 1]
    tup = re.findall(r'\((\d+),\s*(\d+),\s*(\d+),\s*(\d+)\)', body)
    out = [tuple(int(x) for x in t) for t in tup]
    assert len(out) == 51
    return out

# ---------------------------------------------------------------- float64 Z, Z', Z'' (vectorised)
B2K = [Fr(1, 6), Fr(-1, 30), Fr(1, 42), Fr(-1, 30), Fr(5, 66), Fr(-691, 2730), Fr(7, 6), Fr(-3617, 510),
       Fr(43867, 798), Fr(-174611, 330), Fr(854513, 138), Fr(-236364091, 2730), Fr(8553103, 6),
       Fr(-23749461029, 870), Fr(8615841276005, 14322)]
EMC = [float(B2K[j - 1] / math.factorial(2 * j)) for j in range(1, 16)]

def zeta_em(w, N):
    """zeta(w), zeta'(w) for a 1-d complex array w, Euler-Maclaurin with 15 corrections, cut N."""
    n = np.arange(1, N, dtype=np.float64)
    ln = np.log(n)
    P = np.exp(-np.outer(w, ln))                          # n^-w
    z = P.sum(axis=1); dz = -(P * ln).sum(axis=1)
    lN = math.log(N)
    NW = np.exp(-w * lN)                                  # N^-w
    z += N * NW / (w - 1) + NW / 2
    dz += -lN * N * NW / (w - 1) - N * NW / (w - 1) ** 2 - lN * NW / 2
    poch = w.copy(); dpoch = np.ones_like(w)              # poch(w, 1) and its derivative
    for j in range(1, 16):
        k = 2 * j - 1                                     # term B_{2j}/(2j)! poch(w, 2j-1) N^{-w-2j+1}
        f = EMC[j - 1] * NW / N ** k
        z += f * poch
        dz += f * (dpoch - lN * poch)
        # poch(w, k+2) = poch(w, k) (w+k)(w+k+1)
        a = (w + k) * (w + k + 1)
        dpoch = dpoch * a + poch * (2 * w + 2 * k + 1)
        poch = poch * a
    return z, dz

LN = np.log(np.arange(1, 201, dtype=np.float64))
TAUF = np.array(TAU[1:201], dtype=np.float64)

def Z_and_dZ(s):
    """Z(s), Z'(s) for Re s > 12 (complex array). Cut N chosen for ~1e-12 relative accuracy."""
    s = np.asarray(s, dtype=np.complex128)
    out_z = np.empty_like(s); out_d = np.empty_like(s)
    order = np.argsort(np.abs(s.imag))
    CH = 8192
    for i in range(0, len(s), CH):
        idx = order[i:i + CH]
        ss = s[idx]; w = ss - 11
        N = int(0.4 * np.abs(w).max() + 30)
        zw, dzw = zeta_em(w, N)
        Ps = np.exp(-np.outer(ss, LN[:60])); zs = Ps.sum(1); dzs = -(Ps * LN[:60]).sum(1)
        Pt = np.exp(-np.outer(ss, LN)) * TAUF; L = Pt.sum(1); dL = -(Pt * LN).sum(1)
        out_z[idx] = K * (zs * zw - L)
        out_d[idx] = K * (dzs * zw + zs * dzw - dL)
    return out_z, out_d

def Zfull(s, need2=False):
    z, d = Z_and_dZ(s)
    zs = None
    if need2:
        h = 1e-4
        _, dp = Z_and_dZ(s + h); _, dm = Z_and_dZ(s - h)
        zs = (dp - dm) / (2 * h)
    return z, d, zs

# ---------------------------------------------------------------- Arb reference (for cross-checks)
def Z_arb(s, prec=120):
    ctx.prec = prec
    tot = acb(0)
    for n in range(1, 201):
        if TAU[n]: tot += TAU[n] * acb(n) ** (-s)
    return arb(65520) / 691 * (s.zeta() * (s - 11).zeta() - tot)   # tail n > 200: < 1e-40 for Re s >= 12

# ---------------------------------------------------------------- Lean error model (LeechZeroGen)
def emNumG(M): return float(math.prod(M + i for i in range(10)) * 5)
def emDenG(N, e): return 66.0 * FACT10 * float(N) ** (10 + e) * (10 + e)
NGRID = list(range(30, 751, 10))                          # stepsAll covers n <= 750

def lean_err(sig, t, zs_abs, zw_abs, N, Nt):
    """Radius of the Lean ball for Z(sig + i t) (zBallN), without the 2^-100 rounding."""
    Mw = np.floor(np.abs(sig - 11) + np.abs(t)) + 1
    Ms = np.floor(np.abs(sig) + np.abs(t)) + 1
    num = lambda M: 5.0 * np.prod([M + i for i in range(10)], axis=0)   # emNumG, in float
    EB = num(Mw) / emDenG(N, 0)
    EA = num(Ms) / emDenG(N, 11)
    tail = 6 / (25 * Nt ** 5)
    return K * (zs_abs * EB + zw_abs * EA + EA * EB + tail)

def choose_N(sig, t, zabs, frac=0.02):
    """Smallest (N, Nt) in the Lean grid with err <= frac |Z(c)|; vectorised. zeta(s) ~ 1, |zeta(w)| <= 1/(Re w-1)+1."""
    zs_abs = np.full_like(sig, 1.0 + 2.0 ** (12 - sig) * 3)
    zw_abs = 1.0 / (sig - 12) + 1.0
    Nsel = np.full(sig.shape, -1); Ntsel = np.full(sig.shape, 30); err = np.full(sig.shape, np.inf)
    for Nt in (30, 100):
        todo = Nsel < 0
        for N in NGRID:
            if N < Nt or not todo.any(): continue
            e = lean_err(sig[todo], t[todo], zs_abs[todo], zw_abs[todo], N, Nt)
            ok = e <= frac * zabs[todo]
            ii = np.where(todo)[0][ok]
            Nsel[ii] = N; Ntsel[ii] = Nt; err[ii] = e[ok]
            todo[ii] = False
    bad = Nsel < 0                                        # not reachable with N <= 750: use N = 750, Nt = 100
    if bad.any():
        err[bad] = lean_err(sig[bad], t[bad], zs_abs[bad], zw_abs[bad], 750, 100)
        Nsel[bad] = 750; Ntsel[bad] = 100
    return Nsel, Ntsel, err

# ---------------------------------------------------------------- derivative bounds and criteria
def Dmin(delta, k):
    """smallest integer D >= 1 with 12 + k/D <= 12 + delta (delta > 0)."""
    return np.maximum(1, np.ceil(k / delta - 1e-12))

_AGRID = np.arange(1.0, 2.6, 0.0005)
def _s1_table():
    tab = np.zeros((len(_AGRID), len(NGRID)))
    for j, N in enumerate(NGRID):
        n = np.arange(2, N, dtype=np.float64); ln = np.log(n)
        tab[:, j] = (ln[None, :] * np.exp(-np.outer(_AGRID, ln))).sum(1)
    return tab
_S1 = None
def box_slope(sig, t, rho, N):
    """first-order growth of the Lean ball radius per unit input radius (BOX method), at the left edge."""
    global _S1
    if _S1 is None: _S1 = _s1_table()
    aw = sig - rho - 11                                   # Re w at the left edge of the disk
    ia = np.clip(np.floor((aw - 1.0) / 0.0005).astype(int), 0, len(_AGRID) - 1)   # rounding down: larger sum
    jn = np.clip(((N - 30) // 10).astype(int), 0, len(NGRID) - 1)
    S1 = _S1[ia, jn]
    wm1 = np.abs((sig - 11 - 1) + 1j * t) - rho           # |w - 1| lower bound on the disk
    NN = N.astype(float); NW = NN ** (1 - aw)
    em = np.log(NN) * NW / wm1 + NW / wm1 ** 2 + np.log(NN) * NN ** (-aw) / 2
    zs = 1.0 + 3 * 2.0 ** (12 - (sig - rho))
    return 2 * K * zs * (S1 + em)

def check(method, sig, t, rho, z, dz, d2z, err, N=None):
    """margin = available / needed (> SAFETY means the disk B(c, rho) is certified zero-free)."""
    delta = sig - rho - 12
    za = np.abs(z)
    with np.errstate(divide='ignore', invalid='ignore'):
        if method == 'F1':
            D = Dmin(delta, 2); M1 = 259 * (1 + D) * D
            return (za - err) / (M1 * rho)
        if method == 'F1d':
            M1 = 259 * (1 / delta ** 2 + 1 / math.e)
            return (za - err) / (M1 * rho)
        if method == 'BOX':
            return (za - err) / (box_slope(sig, t, rho, N) * rho)
        if method == 'F2':
            D = Dmin(delta, 3); M2 = 259 * (1 + D) * D * D
        elif method == 'F2d':
            M2 = 259 * (2 / delta ** 3 + 0.55)
        elif method == 'OR2':
            M2 = 2 * np.abs(d2z) + 1
        else:
            raise ValueError(method)
        return (za - 5 * err) / (np.abs(dz) * rho + 2.5 * M2 * rho ** 2)

def solve_rho(method, sig, t, z, dz, d2z, err, safety, N=None):
    """largest rho (geometric search) with margin >= safety at centre c; used for extrapolation only."""
    lo = np.zeros_like(sig); hi = np.full_like(sig, 0.5 * (sig - 12))
    for _ in range(60):
        mid = np.sqrt(np.maximum(lo, 1e-300) * hi) if True else 0.5 * (lo + hi)
        mid = np.where(lo == 0, hi * 1e-3, mid)
        m = check(method, sig, t, mid, z, dz, d2z, err, N)
        ok = np.nan_to_num(m, nan=-1) >= safety
        lo = np.where(ok, mid, lo); hi = np.where(ok, hi, mid)
        if np.all((hi / np.maximum(lo, 1e-300)) < 1.01): break
    return lo

# ---------------------------------------------------------------- Lean cost model, fitted on the M3' build
def fit_cost():
    """t_file = c0 + c1 * zeros + b * sum(N^2 over points): fitted on lean/LEECH_M3P_LOG.md (wall time per
    file) and the N of each certificate read from LeechZeros51_*.lean. Returns (params, table, residuals)."""
    log = open(os.path.join(HERE, 'LEECH_M3P_LOG.md')).read()
    times = dict(re.findall(r'\| `(LeechZeros51_\w+)` \| [^|]* \| (\d+) \|', log))
    rows = []
    for name, sec in times.items():
        src = open(os.path.join(HERE, 'FrustratedOptimality', name + '.lean')).read()
        Ns = [int(x) for x in re.findall(r'N := (\d+), Nt := \d+', src)]
        rows.append((name, int(sec), Ns))
    A = np.array([[1.0, len(Ns), 2 * sum(n * n for n in Ns)] for _, _, Ns in rows])
    y = np.array([s for _, s, _ in rows], dtype=float)
    p, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ p
    return p, rows, res

# ---------------------------------------------------------------- quadtree
def in_disk(sig, t, h, disks):
    """square [sig-h, sig+h] x [t-h, t+h] inside one closed disk (farthest corner within radius)."""
    inside = np.zeros(sig.shape, dtype=bool)
    for (cx, cy, r) in disks:
        near = np.abs(t - cy) < r + 2 * h
        if not near.any(): continue
        dx = np.abs(sig[near] - cx) + h[near]; dy = np.abs(t[near] - cy) + h[near]
        inside[near] |= dx * dx + dy * dy <= r * r * (1 - 1e-9)
    return inside

def run(method, sigma_a, T, disks, cap, safety, maxdepth, Tsub):
    h0 = 1 / 32                                            # initial squares of side 1/16: 100 and 1000 are grid lines
    ncol = math.ceil((SIGMA_TOP - sigma_a) / (2 * h0))
    nrow = math.ceil(T / (2 * h0))
    I, J = np.meshgrid(np.arange(ncol), np.arange(nrow), indexing='ij')
    sig = sigma_a + h0 * (2 * I.ravel() + 1); t = h0 * (2 * J.ravel() + 1)
    h = np.full(sig.shape, h0)
    leaves = dict(excl=0, disk=0, extrap=0.0, unresolved=0)
    sub = dict(excl=0, extrap=0.0, cost=0.0)              # part with t <= Tsub
    cost_pts = []                                        # N of each certified value (1 per F1 box, 2 per F2 box)
    cost_pts_sub = []
    minmargin = (np.inf, None)
    minZ = (np.inf, None)                                # smallest |Z(c)| among certified squares
    worst = []
    pts_per_box = 1 if method in ('F1', 'F1d', 'BOX') else 2
    depth = 0; evals = 0
    while len(sig):
        rho = h * math.sqrt(2)
        dsk = in_disk(sig, t, h, disks)
        leaves['disk'] += int(dsk.sum())
        sig, t, h, rho = sig[~dsk], t[~dsk], h[~dsk], rho[~dsk]
        if not len(sig): break
        z, dz, d2z = Zfull(sig + 1j * t, need2=(method == 'OR2'))
        evals += len(sig)
        N, Nt, err = choose_N(sig, t, np.abs(z))
        m = check(method, sig, t, rho, z, dz, d2z, err, N)
        m = np.nan_to_num(m, nan=-1.0, neginf=-1.0)
        ok = (m >= safety) & (sig - rho > 12)
        if ok.any():
            k = int(ok.sum()); leaves['excl'] += k
            sub['excl'] += int((ok & (t + h <= Tsub + 1e-12)).sum())
            cost_pts.append(np.repeat(N[ok], pts_per_box))
            cost_pts_sub.append(np.repeat(N[ok & (t + h <= Tsub + 1e-12)], pts_per_box))
            zi = np.argmin(np.where(ok, np.abs(z), np.inf))
            if np.abs(z[zi]) < minZ[0]: minZ = (float(np.abs(z[zi])), (float(sig[zi]), float(t[zi]), float(h[zi]), int(N[zi])))
            mi = np.argmin(np.where(ok, m, np.inf))
            if m[mi] < minmargin[0]: minmargin = (float(m[mi]), (float(sig[mi]), float(t[mi]), float(h[mi]), int(N[mi])))
            # keep the 30 smallest margins for the Arb re-check
            cand = np.where(ok)[0]; cand = cand[np.argsort(m[cand])[:30]]
            worst += [(float(m[i]), float(sig[i]), float(t[i]), float(rho[i]), int(N[i]), int(Nt[i])) for i in cand]
            worst = sorted(worst)[:30]
        fail = ~ok
        nf = int(fail.sum())
        if nf == 0: break
        if 4 * nf > cap or depth >= maxdepth:
            # extrapolate: area / (2 rho*^2) squares per failing cell, rho* the largest admissible radius at c
            rs = solve_rho(method, sig[fail], t[fail], z[fail], dz[fail], None if d2z is None else d2z[fail],
                           err[fail], safety, N[fail])
            area = (2 * h[fail]) ** 2
            with np.errstate(divide='ignore'):
                est = np.where(rs > 0, np.maximum(1.0, area / (2 * rs ** 2)), np.inf)
            leaves['extrap'] += float(est.sum())
            leaves['unresolved'] += int(np.isinf(est).sum())
            subm = t[fail] + h[fail] <= Tsub + 1e-12
            sub['extrap'] += float(est[subm].sum())
            # cost of extrapolated squares: same N as the parent centre
            sub['extrap_cost_N'] = [(float(e), int(n)) for e, n in zip(est[subm], N[fail][subm]) if np.isfinite(e)]
            leaves['extrap_cost_pts'] = leaves.get('extrap_cost_pts', 0.0) + float(np.sum(np.where(np.isinf(est), 0, est * pts_per_box)))
            leaves['extrap_cost_N'] = leaves.get('extrap_cost_N', []) + [(float(e), int(n)) for e, n in zip(est, N[fail]) if np.isfinite(e)]
            leaves['stopped_depth'] = depth
            break
        # split failing cells into 4
        s2, t2, h2 = sig[fail], t[fail], h[fail] / 2
        sig = np.concatenate([s2 - h2, s2 + h2, s2 - h2, s2 + h2])
        t = np.concatenate([t2 - h2, t2 - h2, t2 + h2, t2 + h2])
        h = np.concatenate([h2] * 4)
        depth += 1
    Npts = np.concatenate(cost_pts) if cost_pts else np.zeros(0, dtype=int)
    sub['Npts'] = np.concatenate(cost_pts_sub) if cost_pts_sub else np.zeros(0, dtype=int)
    return dict(method=method, sigma_a=sigma_a, T=T, leaves=leaves, sub=sub, depth=depth, evals=evals,
                minmargin=minmargin, minZ=minZ, worst=worst, Npts=Npts)

def arb_recheck(method, worst, safety):
    """recompute |Z(c)| in Arb (120 bits) and the same Lean-model criterion at the smallest-margin squares."""
    out = []
    for (m, sig, t, rho, N, Nt) in worst:
        s = acb(arb(sig), arb(t))
        za = Z_arb(s)
        zf, dzf, d2f = Zfull(np.array([sig + 1j * t]), need2=(method == 'OR2'))
        zabs = float(abs(za).upper())
        rel = abs(zabs - abs(zf[0])) / zabs
        e = lean_err(np.array([sig]), np.array([t]), np.array([1.0 + 2.0 ** (12 - sig) * 3]),
                     np.array([1 / (sig - 12) + 1]), N, Nt)
        zlow = float(abs(za).lower())
        m2 = check(method, np.array([sig]), np.array([t]), np.array([rho]), np.array([zlow]), dzf, d2f, e,
                   np.array([N]))[0]
        out.append((m, float(m2), rel))
    return out

def annulus_check(disks, sigmas):
    """Near each disk the cover must certify |Z| > 0 just outside the disk, where |Z| ~ |Z'(z0)| (r0 - |z0 - c0|).
    Compare with the Lean error radius at N = 750 (largest N of stepsAll), Nt = 100."""
    ctx.prec = 200
    print('[annulus] k  Re c0  Im c0  r0  |Z\'(z0)|  gap=r0-|z0-c0|  |Z|_edge  err(N=750)  edge/(5 err)  N needed (5err <= edge/2)')
    rows = []
    for k, (cx, cy, r0) in enumerate(disks):
        if cx < min(sigmas): continue
        s = acb(arb(cx), arb(cy))
        for _ in range(6):
            h = arb(10) ** -40
            v = Z_arb(s, 200); dv = (Z_arb(s + h, 200) - v) / h
            s = (s - v / dv).mid()                        # midpoint Newton (the ball radius would blow up)
        z0 = complex(float(s.real.mid()), float(s.imag.mid()))
        dz = float(abs(dv).mid())
        gap = r0 - abs(z0 - complex(cx, cy))
        edge = dz * gap
        zs = np.array([1.0 + 2.0 ** (12 - cx) * 3]); zw = np.array([1 / (cx - 12) + 1])
        e750 = float(lean_err(np.array([cx]), np.array([cy]), zs, zw, 750, 100)[0])
        Nneed = None
        for N in range(750, 20001, 50):
            if 5 * float(lean_err(np.array([cx]), np.array([cy]), zs, zw, N, 100)[0]) <= edge / 2: Nneed = N; break
        rows.append((k, cx, cy, r0, dz, gap, edge, e750, edge / (5 * e750), Nneed))
        print(f'[annulus] {k:2d} {cx:.4f} {cy:8.3f} {r0:.1e} {dz:9.3f} {gap:.2e} {edge:.2e} {e750:.2e} {edge / (5 * e750):9.2f} {Nneed}', flush=True)
    return rows

def boundary_run(method, sigma_a, T, safety, maxdepth=40):
    """1-d cover of the boundary of R by disks centred on it (what an argument-principle / winding-number proof
    would need: Z != 0 on each disk, and arg Z varies by < pi/2 on it since |Z(s) - Z(c)| < |Z(c)|)."""
    h0 = 1 / 32
    segs = []
    nL = math.ceil(T / (2 * h0)); nB = math.ceil((SIGMA_TOP - sigma_a) / (2 * h0))
    hB = (SIGMA_TOP - sigma_a) / (2 * nB)
    for side in ('left', 'right', 'bottom', 'top'):
        if side in ('left', 'right'):
            sg = sigma_a if side == 'left' else SIGMA_TOP
            segs.append((np.full(nL, sg), h0 * (2 * np.arange(nL) + 1), np.full(nL, h0)))
        else:
            tt = 0.0 if side == 'bottom' else T
            segs.append((sigma_a + hB * (2 * np.arange(nB) + 1), np.full(nB, tt), np.full(nB, hB)))
    sig = np.concatenate([s[0] for s in segs]); t = np.concatenate([s[1] for s in segs])
    h = np.concatenate([s[2] for s in segs])
    vertical = np.concatenate([np.ones(nL, bool), np.ones(nL, bool), np.zeros(nB, bool), np.zeros(nB, bool)])
    certified = 0; Ns = []; depth = 0; unresolved = 0
    while len(sig):
        z, dz, d2z = Zfull(sig + 1j * t, need2=(method == 'OR2'))
        N, Nt, err = choose_N(sig, t, np.abs(z))
        m = np.nan_to_num(check(method, sig, t, h, z, dz, d2z, err, N), nan=-1.0, neginf=-1.0)
        ok = (m >= safety) & (sig - h > 12)
        certified += int(ok.sum()); Ns.append(np.repeat(N[ok], 1 if method in ('F1', 'F1d', 'BOX') else 2))
        fail = ~ok
        if not fail.any(): break
        if depth >= maxdepth:
            unresolved = int(fail.sum()); break
        s2, t2, h2, v2 = sig[fail], t[fail], h[fail] / 2, vertical[fail]
        sig = np.concatenate([np.where(v2, s2, s2 - h2), np.where(v2, s2, s2 + h2)])
        t = np.concatenate([np.where(v2, t2 - h2, t2), np.where(v2, t2 + h2, t2)])
        h = np.concatenate([h2, h2]); vertical = np.concatenate([v2, v2])
        depth += 1
    return certified, (np.concatenate(Ns) if Ns else np.zeros(0)), depth, unresolved

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sigma', default='12.1,12.05,12.01')
    ap.add_argument('--T', type=float, default=1000.0)
    ap.add_argument('--Tsub', type=float, default=100.0)
    ap.add_argument('--methods', default='F1,F2,F1d,F2d,BOX,OR2')
    ap.add_argument('--cap', type=float, default=3e6, help='max squares in one quadtree level before extrapolating')
    ap.add_argument('--safety', type=float, default=1.1, help='required margin (available/needed)')
    ap.add_argument('--maxdepth', type=int, default=40)
    ap.add_argument('--out', default='/mnt/data/xdev-cache/m3p-complete/dryrun.json')
    ap.add_argument('--annulus-only', action='store_true', help='only the check near the 51 disks (fast)')
    ap.add_argument('--boundary-only', action='store_true', help='only the 1-d cover of the boundary of R (fast)')
    a = ap.parse_args()
    if a.boundary_only:
        p, _, _ = fit_cost()
        for sa in [float(x) for x in a.sigma.split(',')]:
            for TT in sorted({a.Tsub, a.T}):
                for meth in a.methods.split(','):
                    n, Ns, dep, unr = boundary_run(meth, sa, TT, a.safety)
                    sec = float(p[2] * np.sum(Ns.astype(float) ** 2) + (p[1] / 2 + p[0] / 100) * len(Ns))
                    print(f'[boundary] sigma_a={sa} T={TT:g} {meth:4s} disks={n} values={len(Ns)} depth={dep} '
                          f'unresolved={unr} N p50/max={np.percentile(Ns, 50) if len(Ns) else 0:.0f}/{Ns.max() if len(Ns) else 0} '
                          f'Lean ~{sec:.3e} s = {sec / 86400:.3g} CPU-days', flush=True)
        return
    if a.annulus_only:
        boxes = read_boxes()
        annulus_check([(A / D, B / D, 1 / Rd) for (A, B, D, Rd) in boxes], [float(x) for x in a.sigma.split(',')])
        return
    t0 = time.time()
    print(f'# leech_m3p_complete_dryrun  numpy {np.__version__}  safety {a.safety}  cap {a.cap:.0e}', flush=True)

    # 1. float64 Z against Arb
    rng = np.random.default_rng(20261217)
    pts = [complex(rng.uniform(12.01, 13.412), rng.uniform(0.5, a.T)) for _ in range(40)]
    zf, _, _ = Zfull(np.array(pts))
    worst = 0.0
    for p, v in zip(pts, zf):
        r = Z_arb(acb(p.real, p.imag))
        worst = max(worst, abs(complex(float(r.real.mid()), float(r.imag.mid())) - v) / max(abs(v), 1e-300))
    print(f'[check] float64 EM vs Arb at 40 random points of [12.01,13.412]x[0.5,{a.T:g}]: max rel diff {worst:.1e}', flush=True)

    # 2. the 51 disks and the uniqueness already proved
    boxes = read_boxes()
    disks = [(A / D, B / D, 1 / Rd) for (A, B, D, Rd) in boxes]
    print(f'[disks] 51 disks read from LeechZeros51.lean; radii {min(d[2] for d in disks):.1e} .. {max(d[2] for d in disks):.1e}; '
          f'boxes_zero gives exactly one zero in each CLOSED disk (unique form already used)', flush=True)
    for sa in [float(x) for x in a.sigma.split(',')]:
        inR = [i for i, d in enumerate(disks) if d[0] >= sa and d[1] <= a.T]
        inR100 = [i for i in inR if disks[i][1] <= a.Tsub]
        cross = [i for i, d in enumerate(disks) if d[0] - d[2] < sa < d[0] + d[2]]
        print(f'[disks] sigma_a={sa}: {len(inR)} disk centres in R (T={a.T:g}), {len(inR100)} with Im <= {a.Tsub:g}; '
              f'disks crossing Re s = sigma_a: {cross}', flush=True)

    # 3. Lean cost model
    p, rows, res = fit_cost()
    print(f'[cost] fit on {len(rows)} M3p files: t_file = {p[0]:.1f} + {p[1]:.2f} * zeros + {p[2]:.3e} * sum N^2 over values; '
          f'max |residual| {np.abs(res).max():.0f} s', flush=True)
    for (name, sec, Ns), r in zip(rows, res):
        print(f'   {name:20s} {sec:4d} s  N={Ns}  residual {r:+.0f}')
    def cost_of(Ns):  # seconds for certified values with these N; per-file overhead p[0] amortised (one file / 50 boxes)
        Ns = np.asarray(Ns, dtype=float)
        return float(p[2] * np.sum(Ns ** 2) + p[1] / 2 * len(Ns) + p[0] / 100 * len(Ns))

    # 4. quadtrees
    results = []
    for sa in [float(x) for x in a.sigma.split(',')]:
        for meth in a.methods.split(','):
            t1 = time.time()
            r = run(meth, sa, a.T, disks, a.cap, a.safety, a.maxdepth, a.Tsub)
            L = r['leaves']
            c_res = cost_of(r['Npts'])
            c_ext = sum(e * (2 if meth not in ('F1', 'F1d', 'BOX') else 1) * (p[2] * n * n + p[1] / 2 + p[0] / 100)
                        for e, n in L.get('extrap_cost_N', []))
            tot_boxes = L['excl'] + L['extrap']
            ppb = 2 if meth not in ('F1', 'F1d', 'BOX') else 1
            c_sub = cost_of(r['sub']['Npts']) + sum(e * ppb * (p[2] * n * n + p[1] / 2 + p[0] / 100)
                                                    for e, n in r['sub'].get('extrap_cost_N', []))
            mm = r['minmargin']
            Nhist = np.percentile(r['Npts'], [50, 90, 100]) if len(r['Npts']) else [0, 0, 0]
            rec = dict(method=meth, sigma_a=sa, T=a.T, boxes_certified_in_tree=L['excl'], boxes_extrapolated=L['extrap'],
                       unresolved=L['unresolved'], disk_leaves=L['disk'], boxes_total=tot_boxes,
                       boxes_T100=r['sub']['excl'] + r['sub']['extrap'], depth=r['depth'], evals=r['evals'],
                       stopped_depth=L.get('stopped_depth'), lean_seconds=c_res + c_ext, lean_seconds_T100=c_sub,
                       values_per_box=ppb,
                       min_margin=mm[0], min_margin_at=mm[1], min_absZ=r['minZ'][0], min_absZ_at=r['minZ'][1], N_p50_p90_max=[float(x) for x in Nhist],
                       secs=time.time() - t1)
            if r['worst'] and meth != 'OR2':
                chk = arb_recheck(meth, r['worst'][:10], a.safety)
                rec['arb_recheck_min_margin'] = min(c[1] for c in chk)
                rec['arb_recheck_max_rel'] = max(c[2] for c in chk)
            results.append(rec)
            json.dump(dict(cost_fit=list(map(float, p)), results=results), open(a.out, 'w'), indent=1, default=float)
            print(f"[run] sigma_a={sa} {meth:4s} boxes={tot_boxes:.3e} (tree {L['excl']}, extrap {L['extrap']:.3e}, "
                  f"unresolved {L['unresolved']}) T<={a.Tsub:g}: {rec['boxes_T100']:.3e} (~{c_sub / 86400:.3g} CPU-days)  disk-leaves {L['disk']}  "
                  f"depth {r['depth']}  min margin {mm[0]:.3f} at {mm[1]}  min|Z(c)| {r['minZ'][0]:.3e} at {r['minZ'][1]}  N p50/p90/max {rec['N_p50_p90_max']}  "
                  f"Lean ~{rec['lean_seconds']:.3e} s = {rec['lean_seconds'] / 86400:.3g} CPU-days  "
                  f"arb-recheck min margin {rec.get('arb_recheck_min_margin', float('nan')):.3f} "
                  f"rel {rec.get('arb_recheck_max_rel', float('nan')):.1e}  ({rec['secs']:.0f} s)", flush=True)
    json.dump(dict(cost_fit=list(map(float, p)), results=results), open(a.out, 'w'), indent=1, default=float)
    print(f'# done in {time.time() - t0:.0f} s; json: {a.out}', flush=True)

if __name__ == '__main__':
    main()
