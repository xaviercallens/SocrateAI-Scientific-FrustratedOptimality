import sys, numpy as np
exec(open("minsearch.py").read().split("rng = np.random")[0])
rng = np.random.default_rng(7); S = starts
TH = rng.uniform(-np.pi, np.pi, (S, len(pr))); m = np.zeros_like(TH); v = np.zeros_like(TH)
for it in range(1, 1501):
    E = W[None, :] * np.exp(-1j * (TH @ K.T)); Z = E.sum(1)
    G = 2 * (np.conj(Z)[:, None] * (-1j * E)).real @ K
    lr = 0.02 * (0.998 ** it)
    m = 0.9 * m + 0.1 * G; v = 0.999 * v + 0.001 * G * G
    TH -= lr * (m / (1 - 0.9 ** it)) / (np.sqrt(v / (1 - 0.999 ** it)) + 1e-12)
a = np.abs(Z); i = a.argmin()
print(kind, M, N, s, "terms", len(W), "Adam starts", S, "min|Z_S|", round(a[i], 6), "quantiles", np.round(np.quantile(a, [0.01, 0.1, 0.5]), 4))
