"""F15-N search, version 2 (tier X). One start = one random configuration (k points, density one), then
  stage A: float64 BFGS on log m at a = 16 (structure finder; search.local),
  stage B (for each target a in 16, 24, 40): snap fractional coordinates to rationals P/q, then precise-mode BFGS on
           log m over (B, d) with S computed from exact roots of unity plus float offsets d (nlib.m_norm_p);
           first with d = 0 and B free, then with B and d free; LLL and re-snap between cycles.
So each start gives one local minimum per target a. Results: one JSON line per start (resumable).
Start modes (cycle of 10): 5 "rand": random cell and points, stage A directly at a = 16; 3 "cont": random cell and
points, stage A = continuation in the scale from a0 to 16 in steps of factor 1.3, a0 in (2, 5, 8); 2 "dec": a random
decorated sublattice (k of the g cosets of a random index-g sublattice of a random fine lattice, g in k+1..2k; exact
rational points), no stage A; its stage B keeps the points fixed (d = 0) and optimises the cell only.
(it06: perturbed supercells abandoned; continuation alone lands in FCC almost always; decorated sets with free d
drifted to large denominators and cost 3-5 min per start.)
BFGS capped at 1000 iterations, 4 cycles per stage.
Usage: python search2.py k nstarts seed out.jsonl"""
import sys, json, os, time
import numpy as np
from scipy.optimize import minimize
from nlib import *
from search import local, random_start

A_TARGETS = (16.0, 24.0, 40.0)

def obj_p(x, k, a, P, q, enum, free_d):
    B = x[:9].reshape(3, 3)
    d = np.zeros((k, 3))
    if free_d:
        d[1:] = x[9:].reshape(k - 1, 3)
    else:
        d = obj_p.d0
    try:
        m, gB, gd = m_norm_p(B, P, q, d, a, enum=enum, grad=True)
    except np.linalg.LinAlgError:
        return 1e3, np.zeros_like(x)
    if not np.isfinite(m) or m <= 0:
        return 1e3, np.zeros_like(x)
    g = gB.ravel() / m
    if free_d:
        g = np.concatenate([g, gd[1:].ravel() / m])
    return np.log(m), g

def canon(B, P, q, d):
    """LLL the cell and carry P, d; wrap P mod q; point 0 at the origin."""
    k = len(P)
    B2, U = lll(B)
    Ui = np.round(np.linalg.inv(U)).astype(np.int64)
    P2 = P @ Ui; d2 = d @ Ui
    P2 = P2 - P2[0]; d2 = d2 - d2[0]
    P2 = np.mod(P2, q)
    if np.linalg.det(B2) < 0:
        B2 = -B2; P2 = np.mod(-P2, q); d2 = -d2
    return B2, P2, d2

def resnap(B, P, q, d):
    s = P / q + d
    s = s - s[0]; s = s - np.floor(s + 1e-12)
    P2, q2, d2 = snap(s)
    return P2, q2, d2

def polish(B, s, a, cycles=4, tol=1e-12, maxiter=1000, fix_d=False):
    k = len(s)
    B = normalise(B, k)
    P, q, d = snap(s)
    d = np.where(np.abs(d) < 5e-3, 0.0, d)     # snapped coordinates start exactly on their rational value
    # B only with the snapped part's offsets set to zero (keep offsets of unsnapped coordinates, i.e. P = 0 there)
    prev = None
    for c in range(cycles):
        free_d = c > 0 and not fix_d
        enum = terms(normalise(B, k), P / q + d, a, R2=cutoff2(a) + 0.6)
        if free_d:
            x0 = np.concatenate([B.ravel(), d[1:].ravel()])
        else:
            obj_p.d0 = d
            x0 = B.ravel().copy()
        r = minimize(obj_p, x0, args=(k, a, P, q, enum, free_d), jac=True, method="BFGS",
                     options=dict(maxiter=maxiter, gtol=1e-10))
        B = normalise(r.x[:9].reshape(3, 3), k)
        if free_d:
            d = np.vstack([np.zeros(3), r.x[9:].reshape(k - 1, 3)])
        B, P, d = canon(B, P, q, d)
        P, q, d = resnap(B, P, q, d)
        val = np.log(m_norm_p(B, P, q, d, a))
        if prev is not None and abs(val - prev) < tol * abs(val) and (free_d or fix_d) and c > 1:
            break
        prev = val
    return B, P, q, d, val

def decorated_start(k, rng):
    """Random decorated sublattice: fine lattice L' (random shape), sublattice Lambda of index g (random HNF),
    g in k+1..2k, and a random k-subset T of L'/Lambda. Positions are exact rationals P/q (q = g's HNF diagonal lcm)."""
    g = int(rng.integers(k + 1, 2 * k + 1))
    H = hnf_list(g); Hm = H[rng.integers(len(H))]
    Bf = np.eye(3) + 0.25 * rng.standard_normal((3, 3))         # rows of L'
    B, s = supercell(Bf, Hm)                                      # all g cosets, fractional coords of the cell Hm Bf
    idx = np.sort(rng.choice(g, size=k, replace=False))
    s = s[idx]; s = s - s[0]; s = s - np.floor(s + 1e-12)
    return B, s, f"dec g={g}"

def descriptor(B, s, a):
    """Sorted distinct squared neighbour distances (first 4) and the shortest dual vector with |S|^2 > 1e-6 k^2."""
    k = len(s)
    (I, J, N), H = terms(B, s, a, R2=3.0)
    D = (s[J] - s[I] + N) @ B
    r2 = np.sort(np.einsum("pc,pc->p", D, D))
    X = H @ np.linalg.inv(B).T
    x2 = np.einsum("pc,pc->p", X, X)
    th = 2 * PI * (H @ s.T)
    S2 = np.cos(th).sum(1) ** 2 + np.sin(th).sum(1) ** 2
    vis = x2[S2 > 1e-6 * k * k]
    return dict(dmin2=float(r2[0]) if len(r2) else None, n_dmin=int(np.sum(r2 < r2[0] * (1 + 1e-6))) / k if len(r2) else None,
                qmin2=float(vis.min()) if len(vis) else None)

if __name__ == "__main__":
    k, n, seed, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    done = set()
    if os.path.exists(out):
        for line in open(out):
            done.add(json.loads(line)["start"])
    mm = {a: m_norm(LAT["mcc"], np.zeros((1, 3)), a) for a in A_TARGETS}
    A0 = (2.0, 5.0, 8.0)
    CYCLE = ["rand", "cont", "rand", "dec", "rand", "cont", "rand", "dec", "rand", "cont"]
    def ladder(a0):
        out = [a0]
        while out[-1] * 1.3 < 16.0:
            out.append(out[-1] * 1.3)
        return tuple(out) + (16.0,)
    order = range(n - 1, -1, -1) if (len(sys.argv) > 5 and sys.argv[5] == "rev") else range(n)   # rev: second worker
    for i in order:
        if i in done or (len(sys.argv) > 5 and os.path.exists(out) and i in {json.loads(l)['start'] for l in open(out)}):
            continue
        rng = np.random.default_rng([seed, k, i])
        kind = CYCLE[i % len(CYCLE)]
        a0 = A0[(i // len(CYCLE)) % len(A0)]
        if kind in ("cont", "rand"):
            B0, s0, _ = random_start(k, rng, "random")
            mode = f"cont{a0:g}" if kind == "cont" else "rand"
        else:
            B0, s0, mode = decorated_start(k, rng)
        t = time.time()
        rec = dict(start=i, k=k, mode=mode)
        try:
            BA, sA = B0, s0
            if kind in ("cont", "rand"):
                for aa in (ladder(a0) if kind == "cont" else (16.0,)):                # continuation in the scale a0, 1.3 a0, ..., 16
                    BA, sA, valA, cycA = local(BA, sA, aa)
                rec["stageA_gap16"] = float(np.exp(valA) / mm[16.0] - 1)
            else:                                    # decorated: exact rational start, no float stage A
                BA = normalise(BA, k)
            res = {}
            for a in A_TARGETS:
                B, P, q, d, val = polish(BA, sA, a, fix_d=(kind == "dec"))
                s = P / q + d
                res[str(a)] = dict(gap_rel=float(np.exp(val) / mm[a] - 1), logm=val, q=int(q),
                                   dmax=float(np.abs(d).max()), B=B.tolist(), P=P.tolist(), d=d.tolist(),
                                   **descriptor(B, s, a))
            rec["res"] = res
        except Exception as e:
            rec["error"] = repr(e)
        rec["secs"] = round(time.time() - t, 2)
        with open(out, "a") as f:
            f.write(json.dumps(rec) + "\n")
