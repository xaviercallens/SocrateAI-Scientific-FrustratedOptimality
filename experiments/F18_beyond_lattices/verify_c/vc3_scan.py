"""F18c verifier, sampling on a vertical line (attempt to break |arg H| <= A'(sigma)).
H(s) = (L(s,chi)/zeta(s)) / (1 + 3*5^-s);  F(s) = ((1 + 3*5^-s) zeta(s) + L(s,chi))/2 = zeta(s)(1 + 3*5^-s)(1 + H)/2.
L is computed from Hurwitz zeta, L(s,chi) = 5^-s (z(s,1/5) - z(s,2/5) - z(s,3/5) + z(s,4/5)), not from dirichlet_char.
The continuous argument is unwrapped from t = 0 (H > 0 there).  At the maximum the branch is checked against the
truncated sum of principal logarithms over inert p <= 1e5.  Sampling, not a certificate.
Usage: python3 -I vc3_scan.py <sigma> <tmax> <step> <out.json>
"""
import sys, json, math, time
from flint import acb, arb, ctx
ctx.prec = 64
SIG = float(sys.argv[1]); TMAX = float(sys.argv[2]); STEP = float(sys.argv[3]); OUT = sys.argv[4]
t0 = time.time()
A5 = [(acb(1) / 5, 1), (acb(2) / 5, -1), (acb(3) / 5, -1), (acb(4) / 5, 1)]
def parts(t):
    s = acb(SIG, t); w = acb(5) ** (-s); z = s.zeta()
    L = w * sum(c * s.zeta(a) for a, c in A5)
    return s, w, z, L
def cf(x): return complex(float(x.real.mid()), float(x.imag.mid()))
# check of the Hurwitz formula against flint's Dirichlet L (quadratic character mod 5) at three points
import flint
for tt in (0.0, 14.5, 1999.95):
    s, w, z, L = parts(tt)
    d = abs(cf(L) - cf(s.dirichlet_l(flint.dirichlet_char(5, 4))))
    assert d < 1e-12, (tt, d)
n = int(round(TMAX / STEP))
prev = 0.0; cont = 0.0; maxabs = (-1.0, None, 0.0); minF = (9e9, None); min1H = (9e9, None); maxstep = 0.0; max5 = 0.0; worst_rad = 0.0
for k in range(n + 1):
    t = k * STEP
    s, w, z, L = parts(t)
    H = (L / z) / (1 + 3 * w); F = ((1 + 3 * w) * z + L) / 2
    h = cf(H); ph = math.atan2(h.imag, h.real)
    d = ph - prev
    while d > math.pi: d -= 2 * math.pi
    while d <= -math.pi: d += 2 * math.pi
    cont += d; prev = ph; maxstep = max(maxstep, abs(d))
    if abs(cont) > maxabs[0]: maxabs = (abs(cont), t, cont)
    f = abs(cf(F))
    if f < minF[0]: minF = (f, t)
    g = abs(1 + h)
    if g < min1H[0]: min1H = (g, t)
    m = cf((1 - w) / (1 + 3 * w)); max5 = max(max5, abs(math.atan2(m.imag, m.real)))
    worst_rad = max(worst_rad, float(abs(H).rad()), float(abs(F).rad()))
# branch check at the maximum: truncated sum of principal logs
N = 100000
sv = bytearray([1]) * (N + 1); sv[0] = sv[1] = 0
for i in range(2, int(N ** 0.5) + 1):
    if sv[i]: sv[i * i::i] = bytearray(len(sv[i * i::i]))
import cmath
tm = maxabs[1]; sc = complex(SIG, tm); lam = 0j
for p in range(2, N + 1):
    if sv[p] and p % 5 in (2, 3):
        zz = cmath.exp(-sc * math.log(p)); lam += cmath.log((1 - zz) / (1 + zz))
ww = cmath.exp(-sc * math.log(5)); lam += cmath.log((1 - ww) / (1 + 3 * ww))
res = {"sigma": SIG, "tmax": TMAX, "step": STEP, "points": n + 1, "max_abs_arg_H": maxabs[0], "at_t": maxabs[1], "signed_arg_at_max": maxabs[2],
       "truncated_ImLog_at_max_(p<=1e5)": lam.imag, "min_abs_F": minF[0], "min_abs_F_at_t": minF[1],
       "min_abs_1plusH": min1H[0], "min_abs_1plusH_at_t": min1H[1], "max_arg_step": maxstep,
       "max_abs_arg_5part": max5, "bound_5part": math.asin(4 * 5 ** -SIG / (1 + 3 * 25 ** -SIG)),
       "worst_ball_radius": worst_rad, "seconds": round(time.time() - t0, 1)}
for k, v in res.items(): print(k, "=", v)
json.dump(res, open(OUT, "w"), indent=1)
