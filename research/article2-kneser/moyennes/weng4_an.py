import numpy as np, math, json, sys
sys.path.insert(0, "/home/claude/livre4/scripts"); from style import *
d = np.load("G_WENG4.npz"); G, t, us = d["G"], d["t"], d["us"]; a = np.exp(us)
du = np.diff(us)[:, None]; inc = (G[1:] + G[:-1]) / 2 * du
F = 2 * np.concatenate([np.cumsum(inc[::-1], 0)[::-1], np.zeros((1, len(t)))])   # F[i] = 2∫_{u_i}^{top}
def zeros(f): 
    i = np.where(np.diff(np.sign(f)) != 0)[0]; return t[i] - f[i] * (t[i + 1] - t[i]) / (f[i + 1] - f[i])
Z = [zeros(F[i]) for i in range(len(a) - 1)]; n = np.array([len(z) for z in Z])
print("contrôle:", {x: int(n[np.argmin(abs(a[:-1] - x))]) for x in (.7071, .5, .8, 1.0, .6, .9, 1.1)})
# plages
runs = []; s = 0
for i in range(1, len(n) + 1):
    if i == len(n) or n[i] != n[s]: runs.append((round(a[s], 3), round(a[i - 1], 3), int(n[s]))); s = i
print("plages (a_min, a_max, zéros sur la droite):"); [print("  ", r) for r in runs]
# hauteurs des paires manquantes : comparer à une liste de référence (a = 0,7071)
ref = Z[int(np.argmin(abs(a[:-1] - .7071)))]; miss = {}
for i in range(len(n)):
    if n[i] < 19:
        used = np.zeros(len(ref), bool)
        for z in Z[i]: used[np.argmin(np.where(used, 1e9, abs(ref - z)))] = True
        miss[round(float(a[i]), 3)] = [round(float(x), 1) for x in ref[~used]]
ks = list(miss); print("hauteurs (réf.) des zéros manquants, échantillon:"); [print("  a=", k, miss[k]) for k in ks[::6]]
print("zéros de référence:", np.round(ref, 2))
json.dump({"plages": runs, "manquants": miss, "ref": ref.tolist()}, open("RESULT_WENG4.json", "w"), indent=1)
fig, ax = plt.subplots(figsize=(W1, 3.6))
ax.pcolormesh(a[:-1], t, np.sign(F[:-1]).T, cmap="RdBu", vmin=-2.2, vmax=2.2, shading="nearest", rasterized=True)
ax.axvline(2 ** -.5, color="k", lw=.8, ls="--"); ax.axvline(1, color="k", lw=.8, ls=":")
ax.set(xlabel="borne a de la zone moyennée [a ; √2/a]", ylabel="hauteur t sur la droite critique"); fig.savefig("weng4_carte.png", dpi=200, bbox_inches="tight")
