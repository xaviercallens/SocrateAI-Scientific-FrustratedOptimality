"""F18b verifier: try to break the inequality |arg H| <= A(sigma) < pi, and look for zeros of F on/right of 1.136.
H(s) = (L(s,chi)/zeta(s)) / (1 + 3*5^-s)  (= [prod_inert (1-p^-s)/(1+p^-s)] (1-w)/(1+3w));  F = zeta/2 * (1+3w) * (1 + H).
Lines Re s = sigma, t = 0 .. TMAX step dt; python-flint acb at 64 bits (midpoints), continuous argument by unwrapping
from t = 0 (H(sigma) > 0). The largest step of the principal argument is reported (must stay well below pi for the
unwrapping to be valid). A(sigma) reference values are passed in from vb1 / the producer grid only for display.
Usage: python3 -I vb2_arg_scan.py <out.json>
"""
import sys, json, time, cmath, math
import flint
from flint import acb, arb, ctx
ctx.prec = 64
CHI = flint.dirichlet_char(5, 4)
# (the character is checked separately in vb4_char_check.py)
t0 = time.time()
LINES = [(1.136, 0.05), (1.15, 0.1), (1.2, 0.1), (1.3, 0.1)]
TMAX = 2000.0
res = {}
for sg, dt in LINES:
    n = int(round(TMAX / dt))
    maxarg = 0.0; tmax = 0.0; minF = float("inf"); tminF = 0.0; maxstep = 0.0; cont = 0.0; prev = 0.0
    min1H = float("inf"); tmin1H = 0.0
    for i in range(n + 1):
        t = i * dt
        s = acb(sg, t)
        w = acb(5) ** (-s)
        Z = s.zeta(); Lv = s.dirichlet_l(CHI)
        H = complex((Lv / Z) / (1 + 3 * w))
        F = abs(complex(((1 + 3 * w) * Z + Lv) / 2))
        ph = cmath.phase(H)
        d = ph - prev
        while d > math.pi: d -= 2 * math.pi
        while d < -math.pi: d += 2 * math.pi
        cont += d; prev = ph
        if abs(d) > maxstep: maxstep = abs(d)
        if abs(cont) > maxarg: maxarg = abs(cont); tmax = t
        if F < minF: minF = F; tminF = t
        if abs(1 + H) < min1H: min1H = abs(1 + H); tmin1H = t
        if i % 5000 == 0: print(f"  sigma={sg} t={t:.1f} max|arg|={maxarg:.6f} min|F|={minF:.6f} [{time.time()-t0:.0f}s]", flush=True)
    res[str(sg)] = {"dt": dt, "points": n + 1, "max_abs_cont_arg": maxarg, "t_at_max": tmax, "max_step_of_arg": maxstep,
                    "min_abs_F": minF, "t_at_minF": tminF, "min_abs_1plusH": min1H, "t_at_min1H": tmin1H}
    print(f"sigma={sg}: {json.dumps(res[str(sg)])}", flush=True)
print(f"elapsed {time.time()-t0:.0f}s")
json.dump(res, open(sys.argv[1], "w"), indent=1)
