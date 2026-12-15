"""U-lemma (FCC-frame transverse lemma), Arb (python-flint, 128 bits).  Tier B.
Lattice L = B D3 with metric M = B^T B, normalised so that M[2][2] = 1 (all functions below are scale-invariant):
  M = [[X, U1, U2], [U1, Y, U3], [U2, U3, 1]],  chamber 1 <= Y <= X (the cubic group reduces to it).
  p_i(M) = v_i^T M v_i (4 det M)^(-1/3),   v_i in {(0,1,1), (0,1,-1)}        (upper bounds of N(L), covolume one)
  q_j(M) = w_j^T M^-1 w_j (4 det M)^(1/3), w_j in (+-1,+-1,+-1)/2, 4 patterns  (upper bounds of N(L*))
  f_ij = q_j - ghat(p_i), g = arc function N -> N* (tau in [1, 2], decreasing, g'(NF) = 0), N1 = N(tau1), and
  ghat(N) = g(N1) + g'(N1)(N - N1) for N < N1, g(N) on [N1, NF], g(NF) for N > NF   (C1 and nonincreasing).
CLAIM U(Xmax, tau1, eta): with sigma^3 = (2+tau1)^3/(4 tau1) (i.e. p_i(X, Y, 0) >= N1 <=> (Y+1)^3 >= sigma^3 X Y),
for every (X, Y) with 1 <= Y <= X <= Xmax and (Y+1)^3 >= sigma^3 X Y, and every
U in [-eta, eta]^3 minus {0}, some (i, j) has f_ij(X, Y, U) < f_ij(X, Y, 0).  [f_ij(X, Y, 0) is the same for all i, j.]
Proof scheme: B&B over (X, Y) boxes; for each, the surface |d|_inf = 1 of U-directions is covered by boxes Wd such that
sup over the cone hull {(X, Y, s d): s in [0, eta], d in Wd} of grad_U f_ij . Wd < 0 for some (i, j)  (mean value theorem
along the segment from U = 0 to U = |U|_inf d).
Usage: ulemma.py Xmax tau1 eta [max w-box width]   (fractions)"""
import sys, time, json
from fractions import Fraction as Fr
from flint import arb, ctx
ctx.prec = 128
def A(q): q = Fr(q); return arb(q.numerator) / arb(q.denominator)
class Du:  # forward-mode AD in (U1, U2, U3) over arb
    __slots__ = ('v', 'd')
    def __init__(s, v, d=None): s.v = v; s.d = d if d is not None else [arb(0)] * 3
    def __add__(s, o): o = o if isinstance(o, Du) else Du(o); return Du(s.v + o.v, [a + b for a, b in zip(s.d, o.d)])
    __radd__ = __add__
    def __sub__(s, o): o = o if isinstance(o, Du) else Du(o); return Du(s.v - o.v, [a - b for a, b in zip(s.d, o.d)])
    def __rsub__(s, o): return Du(o) - s
    def __mul__(s, o):
        o = o if isinstance(o, Du) else Du(o); return Du(s.v * o.v, [s.v * b + o.v * a for a, b in zip(s.d, o.d)])
    __rmul__ = __mul__
    def powr(s, r):  # s^r, s > 0, r arb
        val = s.v ** r; dv = r * s.v ** (r - 1); return Du(val, [dv * a for a in s.d])
WS = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]  # times 1/2
VS = [(0, 1, 1), (0, 1, -1)]
if __name__ == '__main__' and len(sys.argv) > 5 and sys.argv[5] == 'FAULT':   # planted fault: one dual and one primal vector only
    WS = WS[:1]; VS = VS[:1]; MAXDEP, MINW = 8, Fr(1, 64)
else: MAXDEP, MINW = 14, Fr(1, 4096)
# arc: N(tau) = (2+tau) (16 tau)^(-1/3), N*(tau) = Garc^(1/3); g'(N) = N*(tau-2)(2+tau)/(N (tau+1)(2 tau-2))
third = A(Fr(1, 3))
def Ntau(t): return (2 + t) * (16 * t) ** (-third)
def Nstau(t): return ((t + 1) ** 3 / (4 * t * t)) ** third
def gprime_tau(t): return Nstau(t) * (t - 2) * (2 + t) / (Ntau(t) * (t + 1) * (2 * t - 2))
NGRID = 4096
TAU1 = Fr(sys.argv[2]) if __name__ == '__main__' else Fr(5, 4)
TG = [A(TAU1 + (2 - TAU1) * Fr(k, NGRID)) for k in range(NGRID + 1)]
NG = [Ntau(t) for t in TG]          # increasing in tau on [1, 2]
NF = NG[-1]
def tau_bracket(plo, phi):
    """indices k0 <= k1 with tau*(p) in [TG[k0], TG[k1]] for all p in [plo, phi] (N increasing). If plo may be below
    N(TG[1]), k0 = 0 (the linear extension below N1 has slope g'(tau1), contained in cell 1), and k1 = None when phi < NF
    (ghat_prime then brackets the upper end separately)."""
    if not (NG[1] < plo): return 0, (NGRID if not (phi < NF) else None)   # p may be below N(TG[1]): see ghat_prime
    lo, hi = 1, NGRID                # largest k with NG[k] < plo (certain)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if NG[m] < plo: lo = m
        else: hi = m
    k0 = lo
    if not (phi < NF): return k0, NGRID
    lo, hi = k0, NGRID               # smallest k with NG[k] > phi (certain)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if NG[m] > phi: hi = m
        else: lo = m
    return k0, hi
# g' enclosure on each grid cell [TG[k], TG[k+1]], k = 0 .. NGRID-1 (grid on [tau1, 2]), then sparse tables for range
# min of lower ends and range max of upper ends (exact arb endpoints, so comparisons are exact).
_GL = [None] + [gprime_tau(TG[k].union(TG[k + 1])).lower() for k in range(0, NGRID)]
_GU = [None] + [gprime_tau(TG[k].union(TG[k + 1])).upper() for k in range(0, NGRID)]
def _table(vals, better):
    lev = [vals[:]]; j = 1
    while 2 ** j <= len(vals):
        prev = lev[-1]; h = 2 ** (j - 1)
        lev.append([prev[i] if better(prev[i], prev[i + h]) else prev[i + h] for i in range(len(vals) - 2 ** j + 1)]); j += 1
    return lev
_TL = _table(_GL[1:], lambda a, b: a < b); _TU = _table(_GU[1:], lambda a, b: a > b)
def _query(lev, i, j, better):  # cells i..j inclusive, 1-based cell index
    i -= 1; j -= 1; k = (j - i + 1).bit_length() - 1; a, b = lev[k][i], lev[k][j - 2 ** k + 1]
    return a if better(a, b) else b
def ghat_prime(p):
    """enclosure of ghat'(N) for N in the ball p (ghat' = g' on [N(1), NF], 0 above, continuous)."""
    k0, k1 = tau_bracket(p.lower(), p.upper())
    if k1 is None:                    # p-range reaches below N(TG[1]): the upper end must still be bracketed
        lo_, hi_ = 0, NGRID
        while hi_ - lo_ > 1:
            m = (lo_ + hi_) // 2
            if NG[m] > p.upper(): hi_ = m
            else: lo_ = m
        k1 = max(hi_, 1)
    # cells are 1-based: cell c = [TG[c-1], TG[c]]; tau* in [TG[k0], TG[k1]] -> cells k0+1 .. k1; cell 1 contains tau1,
    # whose g'(tau1) is also the slope of the linear extension below N1
    lo = _query(_TL, k0 + 1, k1, lambda a, b: a < b); hi = _query(_TU, k0 + 1, k1, lambda a, b: a > b)
    gp = lo.union(hi)
    if k1 == NGRID: gp = gp.union(arb(0))
    return gp
def grads(X, Y, U):
    """for the box (X, Y, U) (arb balls): list over (i, j) of the U-gradient enclosure of f_ij; None if ghat' fails"""
    u1, u2, u3 = [Du(U[k], [arb(1) if m == k else arb(0) for m in range(3)]) for k in range(3)]
    det = X * Y + 2 * u1 * u2 * u3 - X * u3 * u3 - Y * u2 * u2 - u1 * u1
    adj = {(0, 0): Y - u3 * u3, (1, 1): X - u2 * u2, (2, 2): X * Y - u1 * u1,
           (0, 1): u2 * u3 - u1, (0, 2): u1 * u3 - Y * u2, (1, 2): u1 * u2 - X * u3}
    four = arb(4)
    dm23 = (det * four).powr(-2 * third); dp13 = (det * four).powr(-third)
    M = {(0, 0): Du(X), (1, 1): Du(Y), (2, 2): Du(arb(1)), (0, 1): u1, (0, 2): u2, (1, 2): u3}
    out = []
    ps = []
    for v in VS:
        qf = Du(arb(0))
        for a in range(3):
            for b in range(a, 3):
                if v[a] and v[b]: qf = qf + (v[a] * v[b] * (1 if a == b else 2)) * M[(a, b)]
        ps.append(qf * dp13)
    qs = []
    for w in WS:
        qf = Du(arb(0))
        for a in range(3):
            for b in range(a, 3):
                qf = qf + (w[a] * w[b] * (1 if a == b else 2)) * adj[(a, b)]
        # w/2: factor 1/4; M^-1 = adj/det; q = (w^T adj w)/(4 det) (4 det)^(1/3) = (w^T adj w) (4 det)^(-2/3)
        qs.append(qf * dm23)
    for p in ps:
        gp = ghat_prime(p.v)
        if gp is None: continue       # this i is not usable on this box (p may leave the arc range); try the other
        for q in qs:
            out.append([q.d[k] - gp * p.d[k] for k in range(3)])
    return out
def certify_wbox(Xb, Yb, eta, maxdepth=None):
    maxdepth = maxdepth or MAXDEP
    """direction cover for one (X, Y) box; returns number of direction boxes, or None on failure"""
    nW = 0
    for i in range(3):
        for sg in (-1, 1):
            stack = [(tuple((Fr(sg), Fr(sg)) if j == i else (Fr(-1), Fr(1)) for j in range(3)), 0)]
            while stack:
                W, dep = stack.pop(); Wa = [A(l).union(A(h)) for l, h in W]
                U = [A(0).union(eta) * w for w in Wa]
                G = grads(Xb, Yb, U); ok = False
                for g in G:
                        if (g[0] * Wa[0] + g[1] * Wa[1] + g[2] * Wa[2]) < 0: ok = True; break
                if ok: nW += 1; continue
                if dep >= maxdepth: return None
                wd = [h - l for l, h in W]; j = wd.index(max(wd)); mid = (W[j][0] + W[j][1]) / 2
                stack.append((W[:j] + ((W[j][0], mid),) + W[j + 1:], dep + 1)); stack.append((W[:j] + ((mid, W[j][1]),) + W[j + 1:], dep + 1))
    return nW
if __name__ == '__main__':
    Xmax, tau1, eta_fr = Fr(sys.argv[1]), Fr(sys.argv[2]), Fr(sys.argv[3]); eta = A(eta_fr)
    sig3 = A((2 + tau1) ** 3 / (4 * tau1))
    maxw = Fr(sys.argv[4]) if len(sys.argv) > 4 else Fr(1, 16)
    t0 = time.time(); stack = [((Fr(1), Xmax), (Fr(1), Xmax))]; nbox = nskip = ndir = 0; worst_dir = 0; fails = []
    while stack:
        (xl, xh), (yl, yh) = stack.pop()
        if yl > xh: nskip += 1; continue                       # outside the chamber Y <= X
        Xb, Yb = A(xl).union(A(xh)), A(yl).union(A(yh))
        if (A(yh) + 1) ** 3 < sig3 * A(xl) * A(yl): nskip += 1; continue   # outside (Y+1)^3 >= sigma^3 X Y
        r = None
        if max(xh - xl, yh - yl) <= maxw: r = certify_wbox(Xb, Yb, eta)
        if r is not None:
            nbox += 1; ndir += r; worst_dir = max(worst_dir, r); continue
        if max(xh - xl, yh - yl) < MINW:
            fails.append((float(xl), float(xh), float(yl), float(yh))); print('FAIL at', fails[-1], flush=True); break
        if xh - xl >= yh - yl:
            m = (xl + xh) / 2; stack += [((xl, m), (yl, yh)), ((m, xh), (yl, yh))]
        else:
            m = (yl + yh) / 2; stack += [((xl, xh), (yl, m)), ((xl, xh), (m, yh))]
    res = dict(Xmax=str(Xmax), tau1=str(tau1), eta=str(eta_fr), wboxes=nbox, skipped=nskip, direction_boxes=ndir,
               max_dir_per_wbox=worst_dir, time_s=round(time.time() - t0, 1), status='FAILED' if fails else 'CERTIFIED')
    print(json.dumps(res))
