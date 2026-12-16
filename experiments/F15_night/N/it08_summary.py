"""Summary of it08 (systematic decorated sets): counts and the best non-lattice gap per k and a (tier X)."""
import json, glob
for f in sorted(glob.glob("scratch/dec/k*.jsonl")):
    R = list({r["id"]: r for r in (json.loads(l) for l in open(f))}.values())
    nl = [r for r in R if not r["lattice"]]
    print(f"{f}: {len(R)} sets enumerated, {len(R) - len(nl)} lattices, {len(nl)} non-lattice")
    for a in ("16.0", "40.0"):
        ok = sorted([r for r in nl if a in r], key=lambda r: r[a]["gap_rel"])
        if ok:
            b = ok[0][a]
            print(f"  a={a}: best gap {b['gap_rel']:.6g} (g={ok[0]['g']}, T={ok[0]['T']}), dmin2={b['dmin2']:.5f}, qmin2={b['qmin2']:.5f}; "
                  f"max tau=min(dmin2,qmin2) over sets = {max(min(r[a]['dmin2'], r[a]['qmin2']) for r in ok):.5f}")
