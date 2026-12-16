"""F15-N analysis of runs3/k*.jsonl (tier X). For each (k, a): starts, errors, mcc (lattice and |gap| < 1e-8),
other lattices, non-lattice configurations, the best non-lattice gap (relative, m/m_mcc - 1) with its start, and
its descriptor (dmin2 = min squared distance, qmin2 = shortest dual vector with S != 0). Writes the best non-lattice
configuration of each (k, a) to scratch/best/k{k}_a{a}.json for cert_config.py.
Usage: python analyze.py scratch/runs3"""
import sys, json, glob, os
import numpy as np
from classify import is_lattice

d = sys.argv[1]
os.makedirs("scratch/best", exist_ok=True)
rows = []
for f in sorted(glob.glob(f"{d}/k*.jsonl")):
    recs = list({r["start"]: r for r in (json.loads(l) for l in open(f))}.values())   # dedupe by start index
    k = recs[0]["k"]
    for a in ("16.0", "24.0", "40.0"):
        n = len(recs); err = sum("error" in r for r in recs)
        nm = nl = nn = 0; best = None; best_any = None
        for r in recs:
            if "error" in r:
                continue
            v = r["res"][a]
            s = np.array(v["P"]) / v["q"] + np.array(v["d"])
            lat = is_lattice(s, tol=1e-4)      # 1e-4: unconverged approaches to a lattice (offsets ~1e-7) count as lattices
            g = v["gap_rel"]
            if lat and abs(g) < 1e-8:
                nm += 1
            elif lat:
                nl += 1
            else:
                nn += 1
                if best is None or g < best[0]:
                    best = (g, r["start"], r["mode"], v)
            if not (lat and abs(g) < 1e-8):
                if best_any is None or g < best_any[0]:
                    best_any = (g, r["start"], r["mode"], lat)
        row = dict(k=k, a=float(a), starts=n, errors=err, mcc=nm, other_lattice=nl, non_lattice=nn,
                   best_nonlattice_gap=best[0] if best else None, start=best[1] if best else None,
                   mode=best[2] if best else None, dmin2=best[3]["dmin2"] if best else None,
                   qmin2=best[3]["qmin2"] if best else None, q=best[3]["q"] if best else None,
                   dmax=best[3]["dmax"] if best else None,
                   best_nonmcc_any=best_any[0] if best_any else None, best_any_is_lattice=best_any[3] if best_any else None)
        rows.append(row)
        if best:
            json.dump(dict(B=best[3]["B"], P=best[3]["P"], q=best[3]["q"], d=best[3]["d"], k=k, a=float(a),
                           start=best[1], gap_rel_float=best[0]), open(f"scratch/best/k{k}_a{a}.json", "w"))
print("| k | a | starts | errors | mcc | other lattices | non-lattice | best non-lattice gap (rel) | start | mode | dmin2 | qmin2 | q | max offset |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    f = lambda x, fmt: (fmt % x) if x is not None else "-"
    print(f"| {r['k']} | {r['a']:g} | {r['starts']} | {r['errors']} | {r['mcc']} | {r['other_lattice']} | {r['non_lattice']} | "
          f"{f(r['best_nonlattice_gap'], '%.6g')} | {r['start']} | {r['mode']} | {f(r['dmin2'], '%.5f')} | {f(r['qmin2'], '%.5f')} | {r['q']} | {f(r['dmax'], '%.1e')} |")
json.dump(rows, open(f"{d}/summary.json", "w"), indent=1)
