"""F13-T1 audit (Tier B for each sampled point): independent Arb evaluation, own code (no producer Rust).
For sampled closed boxes of a cert_a run (closed_sample) and random scales a in the run's interval A = [alo, ahi]:
  Phi_a(G) >= log sum_{0 < |z|_inf <= R} [e^{-pi a z.Gz} + e^{-pi a z.G^-1 z}]   (truncation drops positive terms)
  Phi*(a) = log(2 (theta_mcc(a) - 1)) from the BCT product formula (F9-H2) with explicit geometric tails.
A point is a violation of the CLAIM Phi_a >= Phi*(a) + claim if  Phi_lower < Phi*_upper + claim  in Arb (then re-checked
with R = 6; still below = counterexample to the claim at that sampled point).
usage: audit_t1.py run.json NBOX PTS_PER_BOX [claim=0] [seed=1]
       audit_t1.py --near a0 Zt Zp NPTS [seed]   : random S in the H4 near zone, lattice exp(S/2) mcc, random a in [a0, 24]
"""
import sys, json, random, math, itertools
from flint import arb, fmpq, ctx
ctx.prec = 200
PI = arb.pi()
def F(x): return fmpq(*float(x).as_integer_ratio())
def mu0(x, half):
    # sum_{n in Z (+1/2 if half), n != 0 unless half} e^{-pi x n^2}, with geometric tail bound (x >= 1)
    s = arb(0); N = 40
    for n in range(N):
        v = (n + arb(1) / 2) if half else arb(n + 1)
        s += 2 * (-PI * x * v * v).exp()
    v0 = (N + arb(1) / 2) if half else arb(N + 1)
    r = (-PI * x * (2 * v0 + 1)).exp(); assert r < arb(1) / 2
    t = 2 * (-PI * x * v0 * v0).exp() / (1 - r)
    return s + arb(0, ub_(t))
def ub_(x): return float(x.mid()) + float(x.rad()) * 2 + 1e-300
def theta_bct_m1(s, A, C):
    ea = mu0(s * A, False); ec = mu0(s * C, False)
    return (2 * ea + ea * ea) * (1 + ec) + ec + mu0(s * A, True) ** 2 * mu0(s * C, True)
def phistar(a):
    return (2 * theta_bct_m1(a, arb(2).sqrt(), arb(2))).log()
def gram(p):
    g11, g22, g12, g13, g23 = [F(x) for x in p]
    D = g11 * g22 - g12 * g12
    N = 1 + g11 * g23 * g23 + g22 * g13 * g13 - 2 * g12 * g13 * g23
    g33 = N / D
    G = [[g11, g12, g13], [g12, g22, g23], [g13, g23, g33]]
    adj = [[G[(j+1)%3][(i+1)%3] * G[(j+2)%3][(i+2)%3] - G[(j+1)%3][(i+2)%3] * G[(j+2)%3][(i+1)%3] for j in range(3)] for i in range(3)]
    return G, adj
ZS = {}
def zs(R):
    if R not in ZS:
        ZS[R] = [z for z in itertools.product(range(-R, R + 1), repeat=3) if z != (0, 0, 0) and [c for c in z if c][0] > 0]
    return ZS[R]
def phi_lower(G, I, a, R):
    s = arb(0)
    for z in zs(R):
        for M in (G, I):
            q = sum(M[i][j] * z[i] * z[j] for i in range(3) for j in range(3))
            s += 2 * (-PI * a * arb(q)).exp()
    return s.log()
def check_point(p, a, claim):
    G, I = gram(p)
    ps = phistar(a) + claim
    lo = phi_lower(G, I, a, 4)
    m = lo - ps
    if m > 0: return float(m.mid()), True
    lo = phi_lower(G, I, a, 6); m = lo - ps
    return float(m.mid()), bool(m > 0)
if sys.argv[1] == "--near":
    import numpy as np, scipy.linalg as sl
    a0, Zt, Zp, n = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    rng = np.random.default_rng(int(sys.argv[6]) if len(sys.argv) > 6 else 1)
    s2 = 2 ** .5; A_, C_ = 2 ** .25, s2
    B0 = np.array([[A_, 0, 0], [0, A_, 0], [A_ / 2, A_ / 2, C_ / 2]])
    p_, r_, q_ = (2 - s2) / 4, s2 / 2, 2 ** -0.25
    t0 = math.pi * a0; worst = (1e9, None); bad = 0
    for k in range(n):
        z = rng.uniform(-1, 1, 5) * np.array([Zt, Zp, Zp, Zp, Zp]) * (rng.uniform() ** 2)   # centre-weighted
        T, D, u, v, w = z[0] / (t0 * p_), z[1] / (t0 * s2 / 4), z[2] / (t0 * r_), z[3] / (t0 * q_), z[4] / (t0 * q_)
        S = np.array([[(T + D) / 2, u, v], [u, (T - D) / 2, w], [v, w, -T]])
        Gf = B0 @ sl.expm(S) @ B0.T
        p = [Gf[0, 0], Gf[1, 1], Gf[0, 1], Gf[0, 2], Gf[1, 2]]
        a = F(rng.uniform(a0, 24.0)); a = arb(a)
        G, I = gram(p)
        m = phi_lower(G, I, a, 4) - phistar(a)
        if not m > 0: bad += 1
        worst = min(worst, (float(m.mid()), (z.round(4).tolist(), float(a.mid()))), key=lambda x: x[0])
    print(f"near-zone audit a0={a0} Zt={Zt} Zp={Zp}: {n} points, not confirmed (Phi_lower <= Phi*_upper): {bad}, smallest margin {worst[0]:.3e} at {worst[1]}")
    print("note: points with |z| ~ 0 have margin ~ 0 (mcc itself); 'not confirmed' there is expected only within rounding of the identity")
    sys.exit()
d = json.load(open(sys.argv[1])); run = d["run"]; alo, ahi = run["alo"], run["ahi"]
nbox, npt = int(sys.argv[2]), int(sys.argv[3])
claim = arb(F(float(sys.argv[4]))) if len(sys.argv) > 4 else arb(0)
random.seed(int(sys.argv[5]) if len(sys.argv) > 5 else 1)
boxes = d["closed_sample"]; random.shuffle(boxes); boxes = boxes[:nbox]
viol = 0; mins = 1e9; n = 0
for b in boxes:
    lo, hi = b[0], b[1]
    pts = [[(l + h) / 2 for l, h in zip(lo, hi)]] + [[random.uniform(l, h) for l, h in zip(lo, hi)] for _ in range(npt - 1)]
    for k, p in enumerate(pts):
        a = alo if k == 0 else (ahi if k == 1 else random.uniform(alo, ahi))
        m, ok = check_point(p, arb(F(a)), claim)
        n += 1; mins = min(mins, m)
        if not ok:
            viol += 1
            if viol <= 5: print("VIOLATION of the claim at p =", p, "a =", a, "margin", m)
print(f"audit {sys.argv[1]}: A = [{alo}, {ahi}], claim Phi >= Phi* + {float(claim.mid())}: {len(boxes)} boxes, {n} points, violations {viol}, smallest margin {mins:.3e}")
