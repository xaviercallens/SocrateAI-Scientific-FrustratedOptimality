"""Far-zone branch and bound over normalised reduced Gram matrices (g11 = 1), float producer (Tier X).
Leaves are re-checked with Arb by cert_far.py.
box coordinates: (g22, g33, g12, g13, g23).  codes: 1 infeasible (not reduced), 2 far criterion (<= 8 pairs),
3 inside the near zone of an mcc chart.
usage: far_bb.py a0 Ztau Zperp out.npz [maxbox]
"""
import sys, os, math, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *

CM = (6 / math.pi) ** 2          # Minkowski's second theorem: g11 g22 g33 <= CM det

def vec_list(n):
    out = []
    for z in itertools.product(range(-n, n + 1), repeat=3):
        if z == (0, 0, 0): continue
        nz = [c for c in z if c != 0]
        if nz[0] < 0: continue
        if math.gcd(math.gcd(abs(z[0]), abs(z[1])), abs(z[2])) != 1: continue
        out.append(z)
    return np.array(out, dtype=float)

def charts():
    """all bases of mcc made of minimal vectors whose normalised Gram has g12, g13 >= 0."""
    mv = [y for z, y in min_vectors(B0)]
    out = []
    for i, j, k in itertools.permutations(range(8), 3):
        Bp = np.array([mv[i], mv[j], mv[k]])
        if abs(abs(np.linalg.det(Bp)) - 1) > 1e-9: continue
        G = Bp @ Bp.T / N0
        if G[0, 1] < -1e-12 or G[0, 2] < -1e-12: continue
        out.append((Bp, np.array([G[1, 1], G[2, 2], G[0, 1], G[0, 2], G[1, 2]])))
    return out

class IV:
    __slots__ = ("lo", "hi")
    def __init__(s, lo, hi): s.lo, s.hi = lo, hi
    def __add__(s, o):
        if not isinstance(o, IV): return IV(s.lo + o, s.hi + o)
        return IV(s.lo + o.lo, s.hi + o.hi)
    def __sub__(s, o):
        if not isinstance(o, IV): return IV(s.lo - o, s.hi - o)
        return IV(s.lo - o.hi, s.hi - o.lo)
    def __mul__(s, o):
        if not isinstance(o, IV):
            return IV(s.lo * o, s.hi * o) if o >= 0 else IV(s.hi * o, s.lo * o)
        a, b, c, d = s.lo * o.lo, s.lo * o.hi, s.hi * o.lo, s.hi * o.hi
        return IV(np.minimum(np.minimum(a, b), np.minimum(c, d)), np.maximum(np.maximum(a, b), np.maximum(c, d)))
    def sq(s):
        a, b = s.lo ** 2, s.hi ** 2
        return IV(np.where((s.lo <= 0) & (s.hi >= 0), 0.0, np.minimum(a, b)), np.maximum(a, b))

def gram_quantities(lo, hi):
    g22, g33, g12, g13, g23 = (IV(lo[:, i], hi[:, i]) for i in range(5))
    D = g22 * g33 + g12 * g13 * g23 * 2.0 - g23.sq() - g22 * g13.sq() - g33 * g12.sq()
    A = {(0, 0): g22 * g33 - g23.sq(), (1, 1): g33 - g13.sq(), (2, 2): g22 - g12.sq(),
         (0, 1): g13 * g23 - g12 * g33, (0, 2): g12 * g23 - g13 * g22, (1, 2): g12 * g13 - g23}
    return (g22, g33, g12, g13, g23), D, A

def coeffs(VP, VD):
    PC = VP[:, 0] ** 2
    PL = np.stack([VP[:, 1] ** 2, VP[:, 2] ** 2, 2 * VP[:, 0] * VP[:, 1], 2 * VP[:, 0] * VP[:, 2], 2 * VP[:, 1] * VP[:, 2]], axis=1)
    m = len(VD); w1, w2, w3 = VD[:, 0], VD[:, 1], VD[:, 2]
    DA = np.zeros((m, 5)); DB = np.zeros((m, 5, 5))      # order (g22, g33, g12, g13, g23)
    DA[:, 0] = w3 ** 2; DB[:, 0, 1] = w1 ** 2; DB[:, 0, 3] = -2 * w1 * w3
    DA[:, 1] = w2 ** 2; DB[:, 1, 0] = w1 ** 2; DB[:, 1, 2] = -2 * w1 * w2
    DB[:, 2, 2] = -2 * w3 ** 2; DB[:, 2, 1] = -2 * w1 * w2; DB[:, 2, 4] = 2 * w1 * w3; DB[:, 2, 3] = 2 * w2 * w3
    DB[:, 3, 3] = -2 * w2 ** 2; DB[:, 3, 4] = 2 * w1 * w2; DB[:, 3, 0] = -2 * w1 * w3; DB[:, 3, 2] = 2 * w2 * w3
    DA[:, 4] = -2 * w2 * w3; DB[:, 4, 4] = -2 * w1 ** 2; DB[:, 4, 3] = 2 * w1 * w2; DB[:, 4, 2] = 2 * w1 * w3
    return (PC, PL), (DA, DB)

_CACHE = {}
def evaluate(lo, hi, t0, eps0, VP, VD, CH, Zbox, scale):
    if len(VD) not in _CACHE: _CACHE[len(VD)] = coeffs(VP, VD)
    PRIMAL, DUAL = _CACHE[len(VD)]
    n = len(lo)
    (g22, g33, g12, g13, g23), D, A = gram_quantities(lo, hi)
    code = np.zeros(n, dtype=np.int8)
    # infeasibility (necessary conditions for a Minkowski-reduced form with g11 = 1, g12, g13 >= 0)
    inf = (g33.hi < g22.lo) | (np.minimum(np.abs(g23.lo), np.abs(g23.hi)) * np.where((g23.lo <= 0) & (g23.hi >= 0), 0, 1) > g22.hi / 2)
    inf |= g22.lo * g33.lo > CM * D.hi
    for s1 in (1, -1):
        for s2 in (1, -1):
            m3 = g22 + g13 * (2.0 * s1) + g23 * (2.0 * s2) + g12 * (2.0 * s1 * s2) + 1.0
            inf |= m3.hi < 0
    code[inf] = 1
    # mean-value forms (centre c, half-widths dl): det lower bound and upper bounds of the squared norms
    c = (lo + hi) / 2; dl = (hi - lo) / 2
    amax = lambda iv: np.maximum(np.abs(iv.lo), np.abs(iv.hi))
    Dc = c[:, 0] * c[:, 1] + 2 * c[:, 2] * c[:, 3] * c[:, 4] - c[:, 4] ** 2 - c[:, 0] * c[:, 3] ** 2 - c[:, 1] * c[:, 2] ** 2
    Dlo_mv = Dc - (amax(A[(1, 1)]) * dl[:, 0] + amax(A[(2, 2)]) * dl[:, 1] + 2 * amax(A[(0, 1)]) * dl[:, 2]
                   + 2 * amax(A[(0, 2)]) * dl[:, 3] + 2 * amax(A[(1, 2)]) * dl[:, 4])
    Dlo_best = np.maximum(D.lo, Dlo_mv) * (1 - 1e-13)
    ok = (Dlo_best > 1e-6) & (code == 0)
    Dlo = np.where(ok, Dlo_best, 1.0)
    PC, PL = PRIMAL                                # primal numerators are affine in the box coordinates
    qp = (PC[None, :] + c @ PL.T + dl @ np.abs(PL).T) / np.cbrt(Dlo)[:, None]
    DA, DB = DUAL                                  # gradient of the dual numerator: DA (m,5) + DB (m,5,5) . g
    w1, w2, w3 = VD[:, 0][None, :], VD[:, 1][None, :], VD[:, 2][None, :]
    g22c, g33c, g12c, g13c, g23c = (c[:, i][:, None] for i in range(5))
    Pc = (w1 ** 2 * (g22c * g33c - g23c ** 2) + w2 ** 2 * (g33c - g13c ** 2) + w3 ** 2 * (g22c - g12c ** 2)
          + 2 * w1 * w2 * (g13c * g23c - g12c * g33c) + 2 * w1 * w3 * (g12c * g23c - g13c * g22c) + 2 * w2 * w3 * (g12c * g13c - g23c))
    gsup = np.abs(DA[None, :, :] + np.einsum('mij,nj->nmi', DB, c)) + np.einsum('mij,nj->nmi', np.abs(DB), dl)
    qd = (Pc + np.einsum('nmi,ni->nm', gsup, dl)) * (1 + 1e-13) / (np.cbrt(Dlo) ** 2)[:, None]
    q = np.concatenate([qp, qd], axis=1)
    q8 = np.sort(q, axis=1)[:, :8]
    val = np.exp(t0 * (N0 - q8)).sum(axis=1) / 8
    code[ok & (val > (1 + eps0) * (1 + 1e-9))] = 2
    # near-zone charts
    und = np.where(ok & (code == 0))[0]
    if len(und):
        cu = (lo[und] + hi[und]) / 2; r = (hi[und] - lo[und]) / 2
        for Bp, g0 in CH:
            near = np.abs(cu - g0).max(axis=1) < 0.2
            if not near.any(): continue
            ii = np.where(near)[0]
            C = np.linalg.inv(Bp)
            def sym(v, diag1):
                G = np.zeros((len(v), 3, 3))
                G[:, 0, 0] = diag1; G[:, 1, 1] = v[:, 0]; G[:, 2, 2] = v[:, 1]
                G[:, 0, 1] = G[:, 1, 0] = v[:, 2]; G[:, 0, 2] = G[:, 2, 0] = v[:, 3]; G[:, 1, 2] = G[:, 2, 1] = v[:, 4]
                return G
            Kc = N0 * np.einsum('ia,nab,jb->nij', C, sym(cu[ii], 1.0), C) - np.eye(3)
            Kr = N0 * np.einsum('ia,nab,jb->nij', np.abs(C), sym(r[ii], 0.0), np.abs(C))
            Ka = np.abs(Kc) + Kr
            k = np.sqrt((Ka ** 2).sum(axis=(1, 2)))
            good = k < 0.5
            rem = k ** 2 / (2 * (1 - np.minimum(k, 0.5)))
            Tm = np.abs(2 * Kc[:, 2, 2] - Kc[:, 0, 0] - Kc[:, 1, 1]) / 3 + (2 * Kr[:, 2, 2] + Kr[:, 0, 0] + Kr[:, 1, 1]) / 3 + rem
            Dm = np.abs(Kc[:, 0, 0] - Kc[:, 1, 1]) + Kr[:, 0, 0] + Kr[:, 1, 1] + 2 * rem
            um = Ka[:, 0, 1] + rem; vm = Ka[:, 0, 2] + rem; wm = Ka[:, 1, 2] + rem
            zmax = t0 * np.stack([Tm, Dm, um, vm, wm], axis=1) * scale
            inside = good & (zmax <= Zbox * (1 - 1e-9)).all(axis=1)
            code[und[ii[inside]]] = 3
    return code

def eps_of(a):
    t = math.pi * a
    return sum(math.exp(-t * (r2 - N0)) for r2, _, _ in shell_vectors(B0, 16.01, n=6) if r2 > N0 + 1e-9) / 8

def main():
    a0 = float(sys.argv[1]); Zt = float(sys.argv[2]); Zp = float(sys.argv[3]); out = sys.argv[4]
    maxbox = int(float(sys.argv[5])) if len(sys.argv) > 5 else 20_000_000
    t0 = math.pi * a0; eps0 = eps_of(a0)
    gam0 = math.log(8 * (1 + eps0)) / t0
    Dmax = (N0 - gam0) ** -3
    # root box: dyadic bounds containing every reduced form with det <= Dmax
    up = lambda x: math.ceil(x * 64) / 64
    R22, R33 = up(math.sqrt(CM * Dmax)), up(CM * Dmax)
    lo = np.array([[1.0, 1.0, 0.0, 0.0, -R22 / 2]]); hi = np.array([[R22, R33, 0.5, 0.5, R22 / 2]])
    print(f"a0={a0} eps0={eps0:.3e} gamma0={gam0:.5f} Dmax={Dmax:.5f} root hi={hi[0]}")
    VP, VD = vec_list(1), vec_list(2)
    CH = charts(); print("charts:", len(CH))
    p = (2 - S2) / 4; scale = np.array([p, S2 / 4, S2 / 2, 2 ** -0.25, 2 ** -0.25]); Zbox = np.array([Zt, Zp, Zp, Zp, Zp])
    Ll, Lh, Lc = [], [], []
    tot, it, ts = 0, 0, time.time()
    wts = (hi - lo)[0]
    while len(lo):
        it += 1
        code = np.concatenate([evaluate(lo[i:i + 100000], hi[i:i + 100000], t0, eps0, VP, VP, CH, Zbox, scale) for i in range(0, len(lo), 100000)])
        u = np.where(code == 0)[0]            # second stage: longer list of dual vectors, undecided boxes only
        if len(u):
            code[u] = np.concatenate([evaluate(lo[u[i:i + 100000]], hi[u[i:i + 100000]], t0, eps0, VP, VD, CH, Zbox, scale) for i in range(0, len(u), 100000)])
        done = code > 0
        Ll.append(lo[done]); Lh.append(hi[done]); Lc.append(code[done]); tot += done.sum()
        lo, hi = lo[~done], hi[~done]
        if len(lo) == 0: break
        if tot + len(lo) > maxbox: print("ABORT: too many boxes", tot, len(lo)); break
        j = np.argmax(hi - lo, axis=1); idx = np.arange(len(lo))
        mid = (lo[idx, j] + hi[idx, j]) / 2
        lo2, hi2 = lo.copy(), hi.copy(); hi[idx, j] = mid; lo2[idx, j] = mid
        lo = np.concatenate([lo, lo2]); hi = np.concatenate([hi, hi2])
        if it % 5 == 0: print(f"round {it}: leaves {tot}, open {len(lo)}, min width {np.min(hi - lo):.2e}, {time.time() - ts:.0f}s", flush=True)
    L = np.concatenate(Ll); H = np.concatenate(Lh); C = np.concatenate(Lc)
    print(f"a0={a0}: leaves={len(L)} (infeasible {np.sum(C == 1)}, far {np.sum(C == 2)}, near-chart {np.sum(C == 3)}), open={len(lo)}, time {time.time() - ts:.0f}s")
    if len(lo): print("sample open boxes:\n", ((lo + hi) / 2)[:5], "\n widths", (hi - lo)[:2])
    np.savez_compressed(out, lo=L, hi=H, code=C, a0=a0, Zt=Zt, Zp=Zp, root_lo=np.array([1.0, 1.0, 0.0, 0.0, -R22 / 2]), root_hi=np.array([R22, R33, 0.5, 0.5, R22 / 2]), open=len(lo))

if __name__ == "__main__":
    main()
