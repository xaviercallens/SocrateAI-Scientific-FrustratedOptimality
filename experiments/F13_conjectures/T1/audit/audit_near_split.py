"""F13-T1 it09b: the --near mode of audit_t1.py split in two because no venv has both numpy and python-flint.
  gen  (numpy venv): audit_near_split.py gen a0 Zt Zp N seed out.json  -> random S in the H4 near zone (same law as
       audit_t1.py --near), lattice exp(S/2) mcc as 5 float Gram parameters, random a in [a0, 24]
  check (Arb venv): audit_near_split.py check out.json  -> Phi_lower(R=4, then 6) - Phi*(a) in Arb for each point."""
import sys, json, math
if sys.argv[1] == "gen":
    import numpy as np, scipy.linalg as sl
    a0, Zt, Zp, n, seed, out = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    rng = np.random.default_rng(seed)
    s2 = 2 ** .5; A_, C_ = 2 ** .25, s2
    B0 = np.array([[A_, 0, 0], [0, A_, 0], [A_ / 2, A_ / 2, C_ / 2]])
    p_, r_, q_ = (2 - s2) / 4, s2 / 2, 2 ** -0.25
    t0 = math.pi * a0; pts = []
    for k in range(n):
        z = rng.uniform(-1, 1, 5) * np.array([Zt, Zp, Zp, Zp, Zp]) * (rng.uniform() ** 2)
        T, D, u, v, w = z[0] / (t0 * p_), z[1] / (t0 * s2 / 4), z[2] / (t0 * r_), z[3] / (t0 * q_), z[4] / (t0 * q_)
        S = np.array([[(T + D) / 2, u, v], [u, (T - D) / 2, w], [v, w, -T]])
        Gf = B0 @ sl.expm(S) @ B0.T
        pts.append({"z": z.tolist(), "p": [Gf[0, 0], Gf[1, 1], Gf[0, 1], Gf[0, 2], Gf[1, 2]], "a": float(rng.uniform(a0, 24.0))})
    json.dump({"a0": a0, "Zt": Zt, "Zp": Zp, "pts": pts}, open(out, "w"))
else:
    sys.argv = ["x", "--none"]
    src = open(__file__.replace("audit_near_split.py", "audit_t1.py")).read().split('if sys.argv[1] == "--near"')[0]
    exec(src)
    import sys as _s
    path = _s.orig_argv[-1]
    d = json.load(open(path)); bad = 0; worst = (1e9, None); nz = 0
    for P in d["pts"]:
        m, ok = check_point(P["p"], arb(F(P["a"])), arb(0))
        zn = max(abs(x) for x in P["z"])
        if not ok:
            bad += 1
            if zn < 1e-3: nz += 1
        if m < worst[0]: worst = (m, ([round(x, 5) for x in P["z"]], P["a"]))
    print(f"near-zone audit a0={d['a0']} Zt={d['Zt']} Zp={d['Zp']}: {len(d['pts'])} points, not confirmed: {bad} (of which |z|_inf < 1e-3: {nz}), smallest margin {worst[0]:.3e} at z, a = {worst[1]}")
