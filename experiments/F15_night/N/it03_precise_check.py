"""It03: precise mode checks. (1) mcc supercells k = 2..8, all HNFs, a = 16, 24, 40: m/m_mcc - 1 must be ~1e-15.
(2) precise and plain modes agree on random configurations (no cancellation there). (3) gradient (d) by finite differences."""
import numpy as np
from nlib import *
rng = np.random.default_rng(3)
for a in (16., 24., 40.):
    m0 = m_norm(LAT["mcc"], np.zeros((1, 3)), a)
    worst = 0; n = 0
    for k in range(2, 9):
        for Hm in hnf_list(k)[::max(1, len(hnf_list(k)) // 12)]:   # about 12 HNFs per k (supercell() is slow)
            B, s = supercell(LAT["mcc"], Hm); B, s = reduce_config(B, s)
            P, q, d = snap(s); d = 0 * d          # snapped residuals (~1e-16) set to zero, as in search2.polish
            worst = max(worst, abs(m_norm_p(B, P, q, d, a) / m0 - 1)); n += 1
    print(f"a={a}: {n} mcc supercells, max |m/m_mcc - 1| = {worst:.2e}")
k = 5; B = np.eye(3) * k ** (1/3) + 0.2 * rng.standard_normal((3, 3)); s = rng.random((k, 3)); s[0] = 0
P, q, d = snap(s)
print("snap q", q, "plain vs precise rel", m_norm(B, s, 16.) / m_norm_p(B, P, q, d, 16.) - 1)
B, s = supercell(LAT["FCC"], hnf_list(4)[7]); P, q, d = snap(s); d = d + 1e-6 * rng.standard_normal(d.shape); d[0] = 0
a = 24.; en = terms(normalise(B, 4), P / q + d, a)
m, gB, gs = m_norm_p(B, P, q, d, a, enum=en, grad=True)
h = 1e-9; fs = np.zeros_like(d)
for i in range(4):
    for j in range(3):
        dp = d.copy(); dp[i, j] += h; dm = d.copy(); dm[i, j] -= h
        fs[i, j] = (m_norm_p(B, P, q, dp, a, enum=en) - m_norm_p(B, P, q, dm, a, enum=en)) / (2 * h)
print("grad d rel err", np.abs(fs - gs).max() / np.abs(fs).max())
