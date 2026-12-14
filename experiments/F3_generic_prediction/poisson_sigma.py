"""F3 (partie 1) : loi limite de sigma_L / n pour un réseau aléatoire (Strömbergsson–Södergren, arXiv:1305.1333, Thm 1).

sigma{T_j} = l'unique sigma > 1/2 tel que T_1^{-2 sigma} = sum_{j>=2} T_j^{-2 sigma},
(T_j) = points d'un processus de Poisson d'intensité 1/2 sur ]0, oo[ (écarts exponentiels de moyenne 2).
Simulation Monte-Carlo, graine fixée. Reste de la somme (j > J) remplacé par son espérance
(1/2) * int_{T_J}^oo t^{-2 sigma} dt = T_J^{1-2 sigma} / (2 (2 sigma - 1)) (approximation).
Résultat de nature Tier C : limite n -> oo, simulation finie.
"""
import numpy as np, json, sys
rng = np.random.default_rng(20261214)
TR, J = 6000, 4000
T = np.cumsum(rng.exponential(2.0, size=(TR, J)), axis=1)
T1 = T[:, :1]
R = T1 / T[:, 1:]                                  # (T1/Tj) < 1
TJ = T[:, -1:]
def g(sig):                                         # sum_{j>=2} (T1/Tj)^{2 sig} + tail - 1
    s = sig[:, None]
    body = (R ** (2*s)).sum(axis=1)
    tail = (T1[:, 0] ** (2*sig)) * (TJ[:, 0] ** (1 - 2*sig)) / (2*(2*sig - 1))
    return body + tail - 1.0
lo = np.full(TR, 0.5 + 1e-6); hi = np.full(TR, 6.0)
for _ in range(60):
    mid = (lo + hi) / 2
    pos = g(mid) > 0                                # somme encore > 1 : racine plus à droite
    lo = np.where(pos, mid, lo); hi = np.where(pos, hi, mid)
sig = (lo + hi) / 2
q = [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.99]
print("essais", TR, " J", J, " graine 20261214")
print("quantiles de sigma{T_j} :", {str(p): round(float(np.quantile(sig, p)), 4) for p in q})
print("moyenne", round(float(sig.mean()), 4), " écart-type", round(float(sig.std()), 4))
res = {"trials": TR, "J": J, "quantiles": {str(p): float(np.quantile(sig, p)) for p in q}, "mean": float(sig.mean())}
for name, val in (("Leech borne haute certifiée 13.412/24", 13.412/24), ("Leech plus grand Re rho certifié 12.696/24", 12.696/24)):
    frac = float((sig <= val).mean())
    print(f"{name} = {val:.4f} : P(sigma{{T_j}} <= valeur) = {frac:.4f}")
    res[name] = {"value": val, "cdf": frac}
json.dump(res, open("poisson_sigma_output.json", "w"), indent=1)
