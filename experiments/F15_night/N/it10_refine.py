"""It10 (tier X): refine the 5 lowest non-lattice results of each (k, a) from runs3 with a longer polish
(search2.polish, 6 cycles, 4000 BFGS iterations, repeated 3 times), then re-classify (lattice if closed under
differences to 1e-4). Several "non-lattice" results of the runs are unconverged approaches to mcc (see it07b).
Writes scratch/refined/k{k}_a{a}.json (best genuine non-lattice after refinement) and prints a table.
Usage: python it10_refine.py k [k ...]"""
import sys, json, os, glob
import numpy as np
from nlib import *
from search2 import polish, descriptor
from classify import is_lattice
os.makedirs("scratch/refined", exist_ok=True)
for k in [int(x) for x in sys.argv[1:]]:
    recs = list({r["start"]: r for r in (json.loads(l) for l in open(f"scratch/runs3/k{k}.jsonl"))}.values())
    for a in ("16.0", "24.0", "40.0"):
        af = float(a); mm = m_norm(LAT["mcc"], np.zeros((1, 3)), af)
        cand = []
        for r in recs:
            if "error" in r: continue
            v = r["res"][a]; s = np.array(v["P"]) / v["q"] + np.array(v["d"])
            if not is_lattice(s, 1e-4):
                cand.append((v["gap_rel"], r["start"], v))
        cand.sort(key=lambda c: c[0])
        out = []
        for g0, st, v in cand[:5]:
            B = np.array(v["B"]); s = np.array(v["P"]) / v["q"] + np.array(v["d"])
            for rep in range(3):
                B, P, q, d, val = polish(B, s, af, cycles=6, maxiter=4000)
                s = P / q + d
            g = float(np.exp(val) / mm - 1); lat = bool(is_lattice(s, 1e-4))
            out.append(dict(start=st, gap_before=g0, gap_after=g, lattice_after=lat, q=int(q), dmax=float(np.abs(d).max()),
                            B=B.tolist(), P=P.tolist(), d=d.tolist(), **descriptor(B, s, af)))
            print(f"k={k} a={a} start={st} gap {g0:.6g} -> {g:.6g} lattice_after={lat} q={q} dmax={np.abs(d).max():.1e} "
                  f"dmin2={out[-1]['dmin2']:.5f} qmin2={out[-1]['qmin2']:.5f}", flush=True)
        gen = [o for o in out if not o["lattice_after"]]
        if gen:
            b = min(gen, key=lambda o: o["gap_after"])
            json.dump(dict(B=b["B"], P=b["P"], q=b["q"], d=b["d"], k=k, a=af, start=b["start"], gap_rel_float=b["gap_after"],
                           dmin2=b["dmin2"], qmin2=b["qmin2"]), open(f"scratch/refined/k{k}_a{a}.json", "w"))
