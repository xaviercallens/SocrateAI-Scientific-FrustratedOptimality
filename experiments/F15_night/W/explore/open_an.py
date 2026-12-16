import json, numpy as np, sys, importlib.util
spec = importlib.util.spec_from_file_location('reps', 'explore/reps.py'); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
d = json.load(open(sys.argv[1]))
p0 = np.array([float(x) for x in sys.argv[2].split(',')])
a1, a2 = 10.744520942758754, 10.79296875
rows = []
for lo, hi in d['open_sample']:
    lo = np.array(lo); hi = np.array(hi); c = (lo + hi) / 2
    # float min of the margin over 64 random points of the box, both a ends
    rng = np.random.default_rng(0)
    pts = lo + (hi - lo) * rng.random((32, 5))
    m1 = min(r.phi(p, a1) - r.phi(p0, a1) for p in pts)
    rows.append((np.abs(c - p0).max(), *(hi - lo), r.phi(c, a1) - r.phi(p0, a1), m1))
rows.sort()
print("sup-dist | widths(5) | margin at centre (a=alo, vs BCC) | min margin of 32 random points")
for x in rows[::max(1, len(rows) // 15)]: print(" ".join("%.2e" % v for v in x))
