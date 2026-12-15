"""Multistart max-min search (Tier X): random covolume-one Gram matrices -> sequential LP ascent (common.lp_ascent).
Usage: search.py d nstarts seed tag. Writes one line per start to runs/<tag>.txt (incremental checkpoint) and the
final Grams to scratch/<tag>.npy. Resumes from runs/<tag>.txt if present."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *

d, n, seed, tag = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f"{here}/runs", exist_ok=True)
txt = f"{here}/runs/{tag}.txt"
npy = f"{here}/scratch/{tag}.npy"
done = 0
grams = []
if os.path.exists(txt) and os.path.exists(npy):
    lines = [l for l in open(txt) if not l.startswith("#")]
    grams = list(np.load(npy))
    done = min(len(lines), len(grams))  # npy is saved every 25 starts: resume from the last saved one
    grams = grams[:done]
    hdr = [l for l in open(txt) if l.startswith("#")]
    open(txt, "w").writelines(hdr[:1] + lines[:done])
rng = np.random.default_rng(seed)
f = open(txt, "a")
if done == 0:
    f.write(f"# d={d} n={n} seed={seed}; columns: start value kissing(L) kissing(L*) iters seconds\n")
for s in range(n):
    Q0 = random_gram(d, rng)  # always drawn, so resumed runs use the same starts
    if s < done:
        continue
    t = time.time()
    Q, v, h = lp_ascent(Q0)
    k1 = kissing(Q)[1]; k2 = kissing(np.linalg.inv(Q))[1]
    f.write(f"{s} {v:.15f} {k1} {k2} {len(h)} {time.time()-t:.2f}\n"); f.flush()
    grams.append(Q)
    np.save(npy, np.array(grams))
