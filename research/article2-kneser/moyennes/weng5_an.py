import numpy as np, sys, json
sys.path.insert(0, "/home/claude/livre4/scripts"); from style import *
d = np.load("G_WENG5.npz"); G, t, us = d["G"], d["t"], d["us"]; a = np.exp(us)
inc = (G[1:] + G[:-1]) / 2 * np.diff(us)[:, None]; F = 2 * np.concatenate([np.cumsum(inc[::-1], 0)[::-1], np.zeros((1, len(t)))])[:-1]; a = a[:-1]
cnt = lambda T: np.array([int(np.sum(np.diff(np.sign(f[t <= T])) != 0)) for f in F])
n40, n80 = cnt(40), cnt(80)
print("contrôle t<=40:", {x: int(n40[np.argmin(abs(a - x))]) for x in (.7071, .5, .8, 1.0)})
print("t<=80: max", n80.max(), "atteint pour a =", np.round(a[n80 == n80.max()], 3))
for i in range(0, len(a), 3): print(f"a={a[i]:.3f}  sur la droite t<=40: {n40[i]}   t<=80: {n80[i]}")
json.dump({"a": a.tolist(), "n40": n40.tolist(), "n80": n80.tolist()}, open("RESULT_WENG5.json", "w"))
fig, ax = plt.subplots(figsize=(W1, 5.2))
ax.pcolormesh(a, t, np.sign(F).T, cmap="RdBu", vmin=-2.2, vmax=2.2, shading="nearest", rasterized=True)
ax.axvline(2 ** -.5, color="k", lw=.8, ls="--"); ax.axvline(1, color="k", lw=.8, ls=":"); ax.axhline(40, color="k", lw=.5)
ax.set(xlabel="borne a de la zone moyennée [a ; √2/a]", ylabel="hauteur t sur la droite critique"); fig.savefig("weng5_carte.png", dpi=170, bbox_inches="tight")
