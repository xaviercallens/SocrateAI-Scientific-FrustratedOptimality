"""PB2, stage X (floating point, NOT a certificate). Protocol frozen in ADDENDUM_PB2_X_2026-12-28.md (tag prereg/PINCE-PB2-X).
sigma_C(N) = largest sigma in [1.75, 2.40] where F_N(sigma, phi) = sum_{n<=N} b(n) (1 - n/N)^2 n^-sigma exp(i sum_p phi_p v_p(n))
vanishes at some phi on the torus of the 12 first primes (others chi(p) = 1). Minimum-norm Gauss-Newton on (Re F, Im F) from 64
random starts (fixed seed) and from the best real configuration; zero declared when |F| < 1e-12 |F|_ref. Scan step 0.01, then
bisection to 1e-4. A lower heuristic estimate only. Usage: python -I x_complex.py nacl|cscl|zns|a2 [N]"""
import sys, time, json
import numpy as np
X = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 200000
T0 = time.time()
n = np.arange(N + 1)
if X == "a2":
    chi3 = np.array([0, 1, -1]); r = np.zeros(N + 1, dtype=np.int64)
    for d in range(1, N + 1): r[d::d] += chi3[d % 3]
    b = 6 * r
else:
    r1 = np.zeros(N + 1); k = np.arange(0, int(N ** .5) + 2); k = k[k * k <= N]
    np.add.at(r1, k * k, np.where(k == 0, 1, 2))
    L = 1 << int(np.ceil(np.log2(3 * (N + 1))))
    r3 = np.rint(np.fft.irfft(np.fft.rfft(r1, L) ** 3, L)[:N + 1]).astype(np.int64)
    if X == "nacl": b = np.where(n % 2 == 0, 1, -1) * r3
    elif X == "cscl":
        q = np.zeros(N + 1, dtype=np.int64); q[::4] = r3[: N // 4 + 1]; b = q - np.where(n % 8 == 3, r3, 0)
    elif X == "zns":
        q = np.zeros(N + 1, dtype=np.int64); q[::4] = r3[: N // 4 + 1]; q[n % 8 != 0] = 0; b = q - np.where(n % 8 == 3, r3 // 2, 0)
b = b.astype(float); b[0] = 0
keep = np.nonzero(b)[0]; nk = keep.astype(float); bk = b[keep] * (1 - nk / N) ** 2
P = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
V = np.zeros((len(P), len(keep)))
for i, p in enumerate(P):
    m = keep.copy()
    while True:
        d = m % p == 0
        if not d.any(): break
        V[i] += d; m = np.where(d, m // p, m)
logn = np.log(nk)
BEST_REAL = {"nacl": [3, 5, 11, 17, 29], "cscl": [7, 11, 17, 19, 23, 31], "zns": [2, 3, 17], "a2": []}[X]
phi_real = np.array([np.pi if p in BEST_REAL else 0.0 for p in P])
rng = np.random.default_rng(20261228)
STARTS = [phi_real] + [rng.uniform(-np.pi, np.pi, len(P)) for _ in range(64)]

def zero_at(sig, warm=None):
    c = bk * np.exp(-sig * logn); ref = np.abs(c).sum()
    for phi0 in ([warm] if warm is not None else []) + STARTS:
        phi = phi0.copy()
        for it in range(60):
            e = c * np.exp(1j * (phi @ V))
            F = e.sum()
            if abs(F) < 1e-12 * ref: return phi
            J = (1j * V) @ e                      # dF/dphi_p
            A = np.vstack([J.real, J.imag]); r = np.array([F.real, F.imag])
            try: step = -A.T @ np.linalg.solve(A @ A.T, r)
            except np.linalg.LinAlgError: break
            nrm = np.linalg.norm(step)
            if nrm > 0.5: step *= 0.5 / nrm
            phi = phi + step
    return None

LO = float(sys.argv[3]) if len(sys.argv) > 3 else 1.75   # A2 control of the protocol: python -I x_complex.py a2 100000 1.05
grid = np.round(np.arange(LO, 2.4001, 0.01), 4)
last, warm = None, None
for sig in grid:
    z = zero_at(sig, warm)
    if z is not None: last, warm = sig, z
    elif last is not None and sig > last + 0.03: break
    if X == "a2" and z is not None: print(f"a2: zero found at sigma = {sig}", flush=True)
out = {"crystal": X, "N": N, "primes": P}
if last is None:
    print(f"{X} N={N}: no zero found on [{LO}, 2.40]"); out["sigma_C"] = None
else:
    lo, hi, wl = last, last + 0.01, warm
    while hi - lo > 1e-4:
        mid = (lo + hi) / 2; z = zero_at(mid, wl)
        if z is not None: lo, wl = mid, z
        else: hi = mid
    ph = (wl + np.pi) % (2 * np.pi) - np.pi
    print(f"{X} N={N}: sigma_C >= {lo:.4f} (no zero found at {hi:.4f}); phases/pi at the zero:", " ".join(f"{p}:{x / np.pi:+.3f}" for p, x in zip(P, ph)))
    out.update({"sigma_C": lo, "phases_over_pi": [float(x / np.pi) for x in ph]})
print(f"seconds {time.time() - T0:.0f}", flush=True)
json.dump(out, open(f"x_complex_{X}_{N}" + ("" if LO == 1.75 else f"_lo{LO}") + ".json", "w"), indent=1)
