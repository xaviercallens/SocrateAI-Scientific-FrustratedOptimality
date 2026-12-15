"""it10a: representatives in Omega of the arc lattice BCT(tau), tau = (c/a)^2 in [1, 2] (float exploration)."""
import numpy as np, itertools, sys
def reps(tau, tol=1e-9):
    pts = []
    for x, y, z in itertools.product(range(-3, 4), repeat=3):
        for off in (0, .5):
            p = np.array([x + off, y + off, z + off])
            if p @ p > 0 and p[0] ** 2 + p[1] ** 2 + tau * p[2] ** 2 <= 3.01: pts.append(p)
    pts = np.array(pts); W = np.array([1, 1, tau]); nrm = (pts ** 2 * W).sum(1); N0 = nrm.min(); out = set()
    for v1 in pts[nrm < N0 + tol]:
        for v2 in pts:
            t2 = (v1 * W) @ v2 / N0
            if not (-tol <= t2 <= .5 + tol): continue
            a = (v2 * W) @ v2 / N0 - t2 * t2
            for v3 in pts:
                if abs(abs(np.linalg.det([v1, v2, v3])) - .5) > 1e-9: continue
                t3 = (v1 * W) @ v3 / N0
                if not (-tol <= t3 <= .5 + tol): continue
                b = (v3 * W) @ v3 / N0 - t3 * t3; c = (v2 * W) @ v3 / N0 - t2 * t3
                if b < a - tol or abs(c) > a / 2 + tol: continue
                out.add(tuple(np.round([t2, t3, a, b, c], 7)))
    return sorted(out)
for tau in [1.0, 1.05, 1.2, 2 ** .5, 1.6, 1.8, 1.95, 1.999, 2.0]:
    R = reps(tau); print(f'tau = {tau:.4f}: {len(R)} reps'); [print('   ', r) for r in R]
    # closed form guess: t2 = t3 = tau/(2+tau), a = b = 4(1+tau)/(2+tau)^2, c = -4 tau/(2+tau)^2  (checked below)
    g = (tau / (2 + tau), tau / (2 + tau), 4 * (1 + tau) / (2 + tau) ** 2, 4 * (1 + tau) / (2 + tau) ** 2, -4 / (2 + tau) ** 2 * tau)
    print('    guess', tuple(np.round(g, 7)))
