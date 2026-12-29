"""PB2, stage B: starting point of the certificate (floating point, NOT a certificate). Protocol: ADDENDUM_PB2_B_2026-12-29.md §3.
Zero of the truncated smoothed series F_N(sigma0, phi) (same F_N as x_complex.py, N = 200000) on the torus of T, found by
minimum-norm Gauss-Newton from the real start (all phases = pi), then the pair (p_i, p_j) with the smallest ||J^-1||_inf;
the other phases are rounded to 6 decimals and frozen. Usage: python -I pb2_start.py <T as 3,5,11> <sigma0> <out.json> [N]"""
import sys, json, itertools
import numpy as np
T = [int(p) for p in sys.argv[1].split(",")]; sig = float(sys.argv[2]); OUT = sys.argv[3]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 200000
n = np.arange(N + 1)
r1 = np.zeros(N + 1); k = np.arange(0, int(N ** .5) + 2); k = k[k * k <= N]
np.add.at(r1, k * k, np.where(k == 0, 1, 2))
L = 1 << int(np.ceil(np.log2(3 * (N + 1))))
r3 = np.rint(np.fft.irfft(np.fft.rfft(r1, L) ** 3, L)[:N + 1]).astype(np.int64)
b = (np.where(n % 2 == 0, 1, -1) * r3).astype(float); b[0] = 0
keep = np.nonzero(b)[0]; nk = keep.astype(float); bk = b[keep] * (1 - nk / N) ** 2
V = np.zeros((len(T), len(keep)))
for i, p in enumerate(T):
    m = keep.copy()
    while True:
        d = m % p == 0
        if not d.any(): break
        V[i] += d; m = np.where(d, m // p, m)
c = bk * np.exp(-sig * np.log(nk)); ref = np.abs(c).sum()
phi = np.full(len(T), np.pi)
for it in range(200):
    e = c * np.exp(1j * (phi @ V)); F = e.sum()
    if abs(F) < 1e-13 * ref: break
    J = (1j * V) @ e; A = np.vstack([J.real, J.imag]); r = np.array([F.real, F.imag])
    step = -A.T @ np.linalg.solve(A @ A.T, r); nr = np.linalg.norm(step)
    if nr > 0.5: step *= 0.5 / nr
    phi = phi + step
assert abs(F) < 1e-13 * ref, "no zero from the real start"
phi = (phi + np.pi) % (2 * np.pi) - np.pi
e = c * np.exp(1j * (phi @ V)); J = (1j * V) @ e
pairs = []
for i, j in itertools.combinations(range(len(T)), 2):
    M = np.array([[J[i].real, J[j].real], [J[i].imag, J[j].imag]])
    pairs.append((float(np.linalg.norm(np.linalg.inv(M), np.inf)), i, j))
pairs.sort(); beta, i, j = pairs[0]
phis = [f"{x:.6f}" for x in phi]
out = {"T": T, "sigma0": sig, "N": N, "iterations": it, "F_over_ref": float(abs(F) / ref), "phis": phis, "pair": [i, j],
       "beta_inf": beta, "phis_over_pi": [float(x / np.pi) for x in phi], "pairs_by_beta": [(round(x, 4), T[a], T[b2]) for x, a, b2 in pairs]}
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out))
