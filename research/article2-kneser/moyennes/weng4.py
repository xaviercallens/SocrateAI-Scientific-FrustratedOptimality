import sys, math, numpy as np
sys.argv = ["x", "2500", "0.35"]
exec(open("weng1b.py").read().split('R = {"NQ"')[0])
rot = np.exp(1j * PHI * .75); t = np.linspace(1, 40, 6000); us = np.arange(math.log(.5), math.log(2 ** .25) + 1e-9, .005)
us = np.append(us[us < math.log(2 ** .25) - 1e-9], math.log(2 ** .25)); G = np.empty((len(us), len(t)))
for i, u in enumerate(us):
    gp = gpair(math.exp(u))
    for k in range(0, len(t), 1500): G[i, k:k + 1500] = (Bfun(.75 + 1j * t[k:k + 1500], gp) * rot).real
    if i % 20 == 0: print(i, len(us), flush=True)
np.savez("G_WENG4.npz", G=G, t=t, us=us)
