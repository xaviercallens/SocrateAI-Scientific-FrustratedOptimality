"""reps.py -- float enumeration of the Gram parameters p = (g11,g22,g12,g13,g23) of mcc that satisfy the root-box
domain conditions (tolerance 1e-9).  Output reps.json (float; the exact identification is redone in Arb in local.py)."""
import itertools, json, numpy as np
h = 2 ** 0.25 / 2; k = 2 ** 0.5 / 2
B = np.array([[h, h, -h], [h, -h, h], [k, k, k]])          # columns v1, v2, v3
G0 = B.T @ B
R = 3
vecs = [np.array(z) for z in itertools.product(range(-R, R + 1), repeat=3) if any(z)]
vecs = [z for z in vecs if z @ G0 @ z <= 2.8]
tol = 1e-9
reps = {}
for u1, u2, u3 in itertools.permutations(vecs, 3):
    U = np.array([u1, u2, u3]).T
    if abs(round(np.linalg.det(U))) != 1:
        continue
    G = U.T @ G0 @ U
    s = [1, 1, 1]
    if G[0, 1] < -tol: s[1] = -1
    if s[1] * G[0, 2] < -tol: s[2] = -1
    S = np.diag(s); G = S @ G @ S; U = U @ S
    g11, g22, g33, g12, g13, g23 = G[0, 0], G[1, 1], G[2, 2], G[0, 1], G[0, 2], G[1, 2]
    ok = (1.1640625 - tol <= g11 <= 1.54296875 + tol and g11 - tol <= g22 <= 1.78125 + tol and g22 - tol <= g33
          and -tol <= g12 and -tol <= g13 and 2 * g12 <= g11 + tol and 2 * g13 <= g11 + tol and 2 * abs(g23) <= g22 + tol
          and all(g11 + g22 + 2 * (a * g13 + b * g23 + a * b * g12) >= -tol for a in (1, -1) for b in (1, -1)))
    if ok:
        key = tuple(np.round([g11, g22, g12, g13, g23], 9))
        reps.setdefault(key, U.tolist())
for kk, U in sorted(reps.items()):
    print(kk, U)
print(len(reps), 'representatives')
json.dump([dict(p=list(kk), U=U) for kk, U in sorted(reps.items())], open('reps.json', 'w'), indent=1)
