"""F1-bis : extension de la recherche à 0 < Im s <= 200.

Fenêtre : 12,1 <= Re s <= 13,5 (aucun zéro au-delà de 13,411 : dominance.py, numérique).
Évaluation directe de Z(s) = (65520/691)(zeta(s) zeta(s-11) - L(Delta,s)), L(Delta) tronquée à N=500
(la forme complétée est inutilisable en précision finie pour t grand : LL-2). Grille 0,1 x 0,25,
minima locaux de |Z|, raffinement de Newton (mpmath, 30 chiffres). Sortie : zeros_ext.json.
Aucune conclusion sur sup Re(rho) sans certificat (certify_ext.py).
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from flint import acb, ctx
from mpmath import mp, mpf, mpc, zeta, findroot, fabs
import leech_zeta as L
N = 500
TAU = L.tau_list(N)
ctx.prec = 128
C = 65520/691
def Zf(sig, t):
    s = acb(sig, t)
    LD = sum((TAU[n]*acb(n)**(-s) for n in range(1, N+1)), acb(0))
    return abs(complex((s.zeta()*(s-11).zeta() - LD).mid()))
mp.dps = 30
def Zmp(s):
    return mpf(65520)/691*(zeta(s)*zeta(s-11) - sum(TAU[n]*mpf(n)**(-s) for n in range(1, N+1)))
t0 = time.time()
sig = [12.1 + 0.1*i for i in range(15)]
ts = [0.25*j for j in range(1, 801)]
grid = [[Zf(s, t) for t in ts] for s in sig]
print("grille faite", round(time.time()-t0), "s", flush=True)
cands = []
for i in range(0, len(sig)):
    for j in range(1, len(ts)-1):
        v = grid[i][j]
        nb = [grid[i+di][j+dj] for di in (-1,0,1) for dj in (-1,0,1)
              if (di,dj) != (0,0) and 0 <= i+di < len(sig)]
        if all(v <= w for w in nb): cands.append((sig[i], ts[j]))
print("minima locaux :", len(cands), flush=True)
roots = []
for s, t in cands:
    try: r = findroot(Zmp, mpc(s, t), tol=mpf(10)**-25, maxsteps=40)
    except Exception: continue
    if r.real > 12 and fabs(Zmp(r)) < 1e-15 and all(fabs(r-q) > 1e-8 for q in roots): roots.append(r)
roots.sort(key=lambda z: z.imag)
for r in roots: print("zéro : s =", mp.nstr(r, 20), " |Z| =", mp.nstr(fabs(Zmp(r)), 3), flush=True)
json.dump([{"re": mp.nstr(r.real, 28), "im": mp.nstr(r.imag, 28)} for r in roots], open("zeros_ext.json", "w"), indent=1)
print("total", round(time.time()-t0), "s")
