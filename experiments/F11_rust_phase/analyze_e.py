"""F11 Stage E analysis (stdlib only). Reads the JSON-lines files of phase_e (scan or family) and prints the phase table.
Run: python3 -I analyze_e.py runs/scan_main.jsonl [runs/scan_fine.jsonl ...]"""
import sys, json

def lmin(p):            # all Hessian eigenvalues > 0 (relative to the largest) -> strict local minimum (float)
    h = p["hess_over_V"]; return h[0] > 1e-9 * abs(h[-1])

def groups(phases):
    """merge phases with equal V (relative 1e-12): for the self-dual f_a, L and L* always tie (FCC/BCC)."""
    out = []
    for p in phases:
        for g in out:
            if abs(p["V"] - g[0]["V"]) <= 1e-12 * abs(g[0]["V"]):
                g.append(p); break
        else:
            out.append([p])
    return out

def label(g):
    names = sorted(set(p["name"] if p["name"] != "other" else f"other(aut {p['aut']})" for p in g))
    return "/".join(names)

recs = []
for f in sys.argv[1:]:
    recs += [json.loads(l) for l in open(f)]
key = "u" if recs and recs[0]["kind"] == "family" else None
print("| a | " + ("u = w a^{3/2} | w | " if key else "") + "best (ground state found) | aut | V_best = E - C | E_best | margin to next local min (rel. to V_best) | next | Hessian eig / V of best | local minima found (hits of the random starts) | non-converged |")
print("|---|" + ("---|---|" if key else "") + "---|---|---|---|---|---|---|---|---|")
others = []
for r in recs:
    ph = [p for p in r["phases"] if lmin(p)]
    sad = [p for p in r["phases"] if not lmin(p)]
    gs = groups(ph)
    b = gs[0]; best = b[0]
    nxt = gs[1] if len(gs) > 1 else None
    margin = (nxt[0]["V"] - best["V"]) / best["V"] if nxt else float("nan")
    allm = "; ".join(f"{label(g)} {g[0]['V']:.6e} ({sum(p['hits'] for p in g)})" for g in gs)
    if sad: allm += " | saddles kept: " + "; ".join(f"{p['name']} {p['V']:.4e}" for p in sad)
    E = best["E"]
    print(f"| {r['a']:g} | " + (f"{r['u']:g} | {r['w']:.6g} | " if key else "") +
          f"{label(b)} | {best['aut']} | {best['V']:.10e} | {E:.15f} | {margin:.4e} | {label(nxt) if nxt else '-'} | "
          f"{', '.join(f'{x:.4g}' for x in best['hess_over_V'])} | {allm} | {len(r.get('failed', []))} |")
    for g in gs:
        for p in g:
            if p["name"] == "other":
                others.append((r, p, g is b))
print(f"\n# records: {len(recs)}; 'other' local minima: {len(others)}; of which ground states: {sum(1 for o in others if o[2])}")
for r, p, isb in others:
    print(json.dumps({"a": r["a"], "u": r.get("u"), "ground": isb, "V": p["V"], "E": p["E"], "aut": p["aut"], "hits": p["hits"],
                      "gram": p["gram"], "hess_over_V": p["hess_over_V"], "norms": p["norms"]}))
