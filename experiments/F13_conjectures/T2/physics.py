"""Physics link (Tier X): lattice ground state of the self-dual two-scale Gaussian in dimension d,
f_a(r^2) = e^{-pi a r^2} + a^{-d/2} e^{-pi r^2/a}. By Poisson summation, for covolume one,
E(L) = const + V_a(L), V_a(L) = sum_{x in L\0} e^{-pi a |x|^2} + sum_{y in L*\0} e^{-pi a |y|^2}.
We maximise F_a(L) = -(1/(pi a)) log V_a(L) (equivalent to minimising V_a; no underflow at a = 80):
F_a = m0 - (1/(pi a)) log sum exp(-pi a (q - m0)), m0 = min(N, N*); terms with pi a (q - m0) > T dropped.
Coordinates: Q = normalize(B B^T), B lower triangular, diag exp(p_0..p_{d-1}) (last fixed by det), off-diag p.
Usage: physics.py d a nrandom seed tag [seedfile.npy ...]
"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import minimize
from common import *

T = 40.0
M0_GUARD = 0.15


def F_a(Q, a):
    Qr, _ = pair_reduce(Q)
    P = np.linalg.inv(Qr)
    m1 = minimum(Qr)[0]
    m2 = minimum(P)[0]
    m0 = min(m1, m2)
    if m0 < M0_GUARD:  # memory guard (added 19:15 after an OOM at d=4 a=40 start 29): such lattices are far from
        return m0 - 1.0  # optimal (F_a <= m0 - log2/(pi a)); the short-vector list would have ~ (r/m0)^{d/2} entries
    r = m0 + T / (np.pi * a)
    s = 0.0
    for G in (Qr, P):
        _, nr = short_vectors(G, r)
        s += 2 * np.sum(np.exp(-np.pi * a * (nr - m0)))
    return m0 - np.log(s) / (np.pi * a)


def gram_from_params(p, d):
    B = np.zeros((d, d))
    B[np.diag_indices(d)] = np.exp(np.append(p[:d - 1], -np.sum(p[:d - 1])))
    B[np.tril_indices(d, -1)] = p[d - 1:]
    return B @ B.T


def params_from_gram(Q):
    d = Q.shape[0]
    L = np.linalg.cholesky(normalize(Q))
    return np.concatenate([np.log(np.diag(L))[:d - 1], L[np.tril_indices(d, -1)]])


def polish(Q0, a):
    d = Q0.shape[0]
    Q0, _ = pair_reduce(normalize(Q0))
    p0 = params_from_gram(Q0)
    def fun(p):
        # robustness: the line search may try extreme points; treat them as very high energy
        if not np.all(np.isfinite(p)) or np.max(np.abs(p)) > 12:
            return 10.0
        try:
            v = F_a(gram_from_params(p, d), a)
        except (OverflowError, np.linalg.LinAlgError, ValueError):
            return 10.0
        return -v if np.isfinite(v) else 10.0
    res = minimize(fun, p0, method="L-BFGS-B", options={"maxiter": 2000, "ftol": 1e-15, "gtol": 1e-12, "eps": 1e-8})
    Q = normalize(gram_from_params(res.x, d))
    return Q, -res.fun, res.nit


if __name__ == "__main__":
    d, a, nr, seed, tag = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    here = os.path.dirname(os.path.abspath(__file__))
    starts = []
    for fn in sys.argv[6:]:
        for Q in np.load(fn):
            starts.append(("seed:" + os.path.basename(fn), Q))
    rng = np.random.default_rng(seed)
    for i in range(nr):
        starts.append(("random", random_gram(d, rng)))
    txt, npy = f"{here}/runs/{tag}.txt", f"{here}/scratch/{tag}.npy"
    grams, done = [], 0
    if os.path.exists(txt) and os.path.exists(npy):  # resume (one npy save per start)
        lines = [l for l in open(txt) if not l.startswith("#")]
        grams = list(np.load(npy)); done = min(len(lines), len(grams)); grams = grams[:done]
        hdr = [l for l in open(txt) if l.startswith("#")]
        open(txt, "w").writelines(hdr[:1] + lines[:done])
    out = open(txt, "a")
    if done == 0:
        out.write(f"# d={d} a={a} starts={len(starts)}; columns: i origin F_a maxmin kiss(L) kiss(L*) nit sec\n")
    for i, (orig, Q0) in enumerate(starts):
        if i < done:
            continue
        t = time.time()
        Q, Fv, nit = polish(Q0, a)
        mm = maxmin_value(Q)
        out.write(f"{i} {orig} {Fv:.15f} {mm:.12f} {kissing(Q, 1e-4)[1]} {kissing(np.linalg.inv(Q), 1e-4)[1]} {nit} "
                  f"{time.time()-t:.1f}\n")
        out.flush()
        grams.append(Q)
        np.save(f"{here}/scratch/{tag}.npy", np.array(grams))
