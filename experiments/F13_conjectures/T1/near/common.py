"""F12-H4 common float definitions (Tier X helpers; certified versions are in the cert_*.py files)."""
import itertools, math
import numpy as np

S2 = math.sqrt(2.0)
N0 = (1 + S2) / 2            # minimal norm of mcc and of mcc*
A_ = 2 ** 0.25               # a  (a^2 = sqrt2)
C_ = S2                      # c  (c^2 = 2)
# mcc = BCT(sqrt2, 2): basis rows
B0 = np.array([[A_, 0, 0], [0, A_, 0], [A_ / 2, A_ / 2, C_ / 2]])
B0d = np.linalg.inv(B0).T    # dual basis rows

def shell_vectors(B, rmax2, n=4):
    out = []
    for z in itertools.product(range(-n, n + 1), repeat=3):
        if z == (0, 0, 0):
            continue
        y = np.array(z) @ B
        r2 = float(y @ y)
        if r2 <= rmax2:
            out.append((r2, z, y))
    out.sort(key=lambda t: t[0])
    return out

def min_vectors(B):
    sv = shell_vectors(B, N0 + 1e-9)
    return [(z, y) for (r2, z, y) in sv]

def S_from(T, D, u, v, w):
    return np.array([[(T + D) / 2, u, v], [u, (T - D) / 2, w], [v, w, -T]])

# the 8 linear forms x_k(S): primal x = -y^T S y, dual x = + z^T S z (one vector per +- pair)
def half(vs):
    seen, out = set(), []
    for z, y in vs:
        if tuple(-np.array(z)) in seen:
            continue
        seen.add(tuple(z)); out.append((z, y))
    return out

YP = [y for z, y in half(min_vectors(B0))]
ZD = [y for z, y in half(min_vectors(B0d))]

def forms_matrix():
    """rows: 8 forms, columns: coordinates (T, D, u, v, w)."""
    rows = []
    for k in range(5):
        e = [0] * 5; e[k] = 1
        S = S_from(*e)
        rows.append([-(y @ S @ y) for y in YP] + [(z @ S @ z) for z in ZD])
    return np.array(rows).T
