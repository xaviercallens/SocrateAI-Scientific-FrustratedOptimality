"""F15-N search (tier X): multistart local minimisation of log m over k-point periodic configurations at density one.
Usage: python search.py a k nstarts seed out.jsonl     (appends one JSON line per start; resumes: skips done starts)
Parameters: cell rows B (9, unnormalised; |det| rescaled to k inside m_norm) and s_1..s_{k-1} (s_0 = 0).
Each start: up to 6 cycles of (enumerate terms with a margin, BFGS on log m, LLL-reduce, wrap); every other block of
10 starts first runs the same at a = 4, 8, 16, 24 (those below the target a): continuation in the scale."""
import sys, json, os, time
import numpy as np
from scipy.optimize import minimize
from nlib import *

def objective(x, k, a, enum):
    B = x[:9].reshape(3, 3)
    s = np.vstack([np.zeros(3), x[9:].reshape(k - 1, 3)])
    try:
        m, gB, gs = m_norm(B, s, a, enum=enum, grad=True)
    except np.linalg.LinAlgError:
        return 1e3, np.zeros_like(x)
    if not np.isfinite(m) or m <= 0:
        return 1e3, np.zeros_like(x)
    g = np.concatenate([gB.ravel(), gs[1:].ravel()]) / m
    return np.log(m), g

def local(B, s, a, cycles=4, tol=1e-12, maxiter=1000):
    k = len(s)
    B = normalise(B, k)
    B, s = reduce_config(B, s)
    prev = None
    for c in range(cycles):
        enum = terms(B, s, a, R2=cutoff2(a) + 0.6)
        x0 = np.concatenate([B.ravel(), s[1:].ravel()])
        r = minimize(objective, x0, args=(k, a, enum), jac=True, method="BFGS",
                     options=dict(maxiter=maxiter, gtol=1e-10))
        B = normalise(r.x[:9].reshape(3, 3), k)
        s = np.vstack([np.zeros(3), r.x[9:].reshape(k - 1, 3)])
        B, s = reduce_config(B, s)
        val = np.log(m_norm(B, s, a))          # fresh enumeration
        if prev is not None and abs(val - prev) < tol * max(1.0, abs(val)):
            break
        prev = val
    return B, s, val, c + 1

def random_start(k, rng, mode):
    if mode == "random":
        G = rng.standard_normal((3, 3)) * 0.35 + np.eye(3)
        B = G * k ** (1 / 3)
        s = rng.random((k, 3)); s[0] = 0
        return B, s, mode
    lat = mode
    Bl = LAT[lat]
    H = hnf_list(k); Hm = H[rng.integers(len(H))]
    B, s = supercell(Bl, Hm)
    amp = rng.choice([0.02, 0.05, 0.1])
    B = B + amp * 0.3 * rng.standard_normal((3, 3))
    s = s + amp * rng.standard_normal(s.shape) / np.linalg.norm(B, axis=1)
    s[0] = 0
    return B, s, f"{lat}+{amp}"

if __name__ == "__main__":
    a, k, n, seed, out = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    done = set()
    if os.path.exists(out):
        for line in open(out):
            done.add(json.loads(line)["start"])
    m_mcc = m_norm(LAT["mcc"], np.zeros((1, 3)), a)
    modes = ["random"] * 6 + ["mcc", "FCC", "BCC", "random"]
    for i in range(n):
        rng = np.random.default_rng([seed, k, int(a), i])
        B0, s0, mode = random_start(k, rng, modes[i % len(modes)])
        if i in done:
            continue
        t = time.time()
        cont = (i // len(modes)) % 2 == 1          # every other block of starts: continuation in a
        ladder = [x for x in (4.0, 8.0, 16.0, 24.0) if x < a] + [a] if cont else [a]
        try:
            B, s = B0, s0
            for aa in ladder:
                B, s, val, cyc = local(B, s, aa)
        except Exception as e:
            rec = dict(start=i, a=a, k=k, mode=mode, error=repr(e))
        else:
            rec = dict(start=i, a=a, k=k, mode=mode, ladder=ladder, logm=val, gap_rel=float(np.exp(val) / m_mcc - 1),
                       cycles=cyc, secs=round(time.time() - t, 2), B=B.tolist(), s=s.tolist())
        with open(out, "a") as f:
            f.write(json.dumps(rec) + "\n")
