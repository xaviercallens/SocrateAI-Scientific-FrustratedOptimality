"""It01: validate nlib against F12-H3 Arb values (k = 1), supercell invariance (k = 2..8), gradient by finite differences."""
import numpy as np, time
from nlib import *
ARB = {"mcc": 7.127862971225914612907561e-26, "FCC": 8.5669713648808339075e-26}
a = 16.0
for nm, ref in ARB.items():
    v = m_norm(LAT[nm], np.zeros((1, 3)), a)
    print(f"k=1 {nm}: m={v:.16e} ref={ref:.16e} rel={(v-ref)/ref:.2e}")
rng = np.random.default_rng(1)
for a in (16., 24., 40.):
    m0 = m_norm(LAT["mcc"], np.zeros((1, 3)), a)
    worst = 0
    for k in range(2, 9):
        for Hm in hnf_list(k)[:5]:
            B, s = supercell(LAT["mcc"], Hm)
            B, s = reduce_config(B, s)
            worst = max(worst, abs(m_norm(B, s, a) / m0 - 1))
    print(f"a={a}: m_mcc={m0:.6e}  supercell max rel dev={worst:.2e}")
# gradient check
a = 16.0
k = 4
B = np.eye(3) * k ** (1/3) + 0.2 * rng.standard_normal((3, 3)); s = rng.random((k, 3)); s[0] = 0
m, gB, gs = m_norm(B, s, a, grad=True)
en = terms(normalise(B, k), s, a, R2=4.0)
m, gB, gs = m_norm(B, s, a, enum=en, grad=True)
h = 1e-6
fd = np.zeros((3, 3))
for i in range(3):
    for j in range(3):
        Bp = B.copy(); Bp[i, j] += h; Bm = B.copy(); Bm[i, j] -= h
        fd[i, j] = (m_norm(Bp, s, a, enum=en) - m_norm(Bm, s, a, enum=en)) / (2 * h)
fs = np.zeros_like(s)
for i in range(k):
    for j in range(3):
        sp = s.copy(); sp[i, j] += h; sm = s.copy(); sm[i, j] -= h
        fs[i, j] = (m_norm(B, sp, a, enum=en) - m_norm(B, sm, a, enum=en)) / (2 * h)
print("grad B rel err", np.abs(fd - gB).max() / np.abs(fd).max(), " grad s rel err", np.abs(fs - gs).max() / np.abs(fs).max())
t = time.time()
for _ in range(50): m_norm(B, s, a, grad=True)
print("time per eval+grad (k=4, incl enum) ms", (time.time() - t) / 50 * 1e3)
k = 8; B = np.eye(3) * 2.0; s = rng.random((k, 3)); s[0] = 0
en = terms(B, s, a); t = time.time()
for _ in range(50): m_norm(B, s, a, enum=en, grad=True)
print("time per eval+grad (k=8, fixed enum) ms", (time.time() - t) / 50 * 1e3, "nterms", len(en[0][0]), len(en[1]))
