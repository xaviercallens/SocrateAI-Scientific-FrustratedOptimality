"""Near-zone branch and bound in z-coordinates (float producer, Tier X; leaves are re-checked with Arb by cert_near.py).

z = (tau, d, alpha, beta, gamma) = t0 * (p T, (sqrt2/4) D, r u, q v, q w),  S = S_from(T, D, u, v, w),  t0 = pi a0.
Claim per leaf box: for every z in the box,  (1/8) sum_k exp(f_k(z)) > 1 + loss(z)   [tangent or zeroth-order test]
or  max_k |X_k(z)| <= xi  [centre lemma].   f_k(z) = X_k.z - (phi_b/t0) |z.M_k|^2, phi_b = phi(sigma_up(box)).
usage: near_bb.py a0 Ztau Zperp xi out.npz
"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *

def setup():
    F = forms_matrix()
    p = (2 - S2) / 4; r = S2 / 2; q = 2 ** -0.25
    scale = np.array([p, S2 / 4, r, q, q])
    Xz = F / scale
    E = [S_from(*np.eye(5)[k]) for k in range(5)]
    M = np.array([[E[i] @ y / scale[i] for i in range(5)] for y in YP + ZD])   # (8,5,3)
    return Xz, M, scale

def phi(s):
    s = np.maximum(s, 1e-9)
    return np.where(s < 1e-4, 0.5 + s / 6 + 1e-9, (np.exp(s) - 1 - s) / s ** 2)

def Ttilde(a, B=B0):
    t = math.pi * a
    return 2 * sum(r2 * math.exp(-t * (r2 - N0)) for r2, _, _ in shell_vectors(B, 16.01, n=6) if r2 > N0 + 1e-9)

FRO = None
def evaluate(lo, hi, t0, Xz, M, cl, xi):
    """returns code per box: 1 centre, 2 tangent, 3 zeroth, 0 undecided"""
    c = (lo + hi) / 2; dl = (hi - lo) / 2
    amax = np.maximum(np.abs(lo), np.abs(hi))
    p = (2 - S2) / 4
    # sigma upper bound: |T| + ||S_perp||_F   (in S units)
    sig = (amax[:, 0] / p + np.sqrt(4 * amax[:, 1] ** 2 + 4 * amax[:, 2] ** 2 + 2 * S2 * (amax[:, 3] ** 2 + amax[:, 4] ** 2))) / t0
    ph = phi(sig) * (1 + 1e-12)
    fro2 = 1.5 * amax[:, 0] ** 2 / p ** 2 + 4 * amax[:, 1] ** 2 + 4 * amax[:, 2] ** 2 + 2 * S2 * (amax[:, 3] ** 2 + amax[:, 4] ** 2)
    rhs = 1 + cl * ph * fro2
    Xc = c @ Xz.T                               # (n,8)
    Xr = dl @ np.abs(Xz).T                      # (n,8)
    code = np.zeros(len(lo), dtype=np.int8)
    code[(np.abs(Xc) + Xr).max(axis=1) <= xi] = 1
    cM = np.einsum('ni,kij->nkj', c, M)         # (n,8,3)
    nM = np.linalg.norm(M, axis=2)              # (8,5)
    rM = dl @ nM.T                              # (n,8)  >= |(z-c).M_k|
    q = ph[:, None] / t0
    fc = Xc - q * (cM ** 2).sum(axis=2)
    w = np.exp(fc) / 8
    grad = np.einsum('nk,ki->ni', w, Xz) - 2 * np.einsum('nk,nkj,kij->ni', w * q, cM, M)
    LB = w.sum(axis=1) - (np.abs(grad) * dl).sum(axis=1) - (w * q * rM ** 2).sum(axis=1)
    code[(code == 0) & (LB > rhs * (1 + 1e-9))] = 2
    flo = Xc - Xr - q * (np.linalg.norm(cM, axis=2) + rM) ** 2
    LB0 = np.exp(flo).sum(axis=1) / 8
    code[(code == 0) & (LB0 > rhs * (1 + 1e-9))] = 3
    return code

def main():
    a0 = float(sys.argv[1]); Zt = float(sys.argv[2]); Zp = float(sys.argv[3]); xi = float(sys.argv[4]); out = sys.argv[5]
    maxbox = int(float(sys.argv[6])) if len(sys.argv) > 6 else 30_000_000
    t0 = math.pi * a0
    Xz, M, scale = setup()
    cl = Ttilde(a0) / (16 * t0)
    lo = np.array([[-Zt, 0.0, -Zp, 0.0, 0.0]]); hi = np.array([[Zt, Zp, Zp, Zp, Zp]])
    leaves_lo, leaves_hi, leaves_code = [], [], []
    tot, it, t_start = 0, 0, time.time()
    while len(lo):
        it += 1
        code = np.concatenate([evaluate(lo[i:i + 200000], hi[i:i + 200000], t0, Xz, M, cl, xi) for i in range(0, len(lo), 200000)])
        done = code > 0
        leaves_lo.append(lo[done]); leaves_hi.append(hi[done]); leaves_code.append(code[done])
        tot += done.sum()
        lo, hi = lo[~done], hi[~done]
        if len(lo) == 0: break
        if tot + len(lo) > maxbox:
            print("ABORT: too many boxes", tot, len(lo)); break
        j = np.argmax(hi - lo, axis=1); idx = np.arange(len(lo))
        mid = (lo[idx, j] + hi[idx, j]) / 2
        lo2, hi2 = lo.copy(), hi.copy()
        hi[idx, j] = mid; lo2[idx, j] = mid
        lo = np.concatenate([lo, lo2]); hi = np.concatenate([hi, hi2])
        if it % 5 == 0: print(f"round {it}: leaves {tot}, open {len(lo)}, min width {np.min(hi - lo):.2e}, {time.time() - t_start:.0f}s", flush=True)
    L = np.concatenate(leaves_lo); H = np.concatenate(leaves_hi); C = np.concatenate(leaves_code)
    print(f"a0={a0} Ztau={Zt} Zperp={Zp} xi={xi}: leaves={len(L)} (centre {np.sum(C == 1)}, tangent {np.sum(C == 2)}, zeroth {np.sum(C == 3)}), open={len(lo)}, time {time.time() - t_start:.0f}s")
    np.savez_compressed(out, lo=L, hi=H, code=C, a0=a0, Zt=Zt, Zp=Zp, xi=xi, open=len(lo))

if __name__ == "__main__":
    main()
