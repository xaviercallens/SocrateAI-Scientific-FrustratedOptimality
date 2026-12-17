"""F18 E4: certified zeros with Re s > 1 of
    F(s) = Z_{5Z u (5Z+1)}(s) = 1/2 (1 + 3*5^-s) zeta(s) + 1/2 L(s, (./5)).
Search box (PREREG): 1 < sigma <= 1.5, 0 <= t <= 5000.
Candidates: |F| on sigma lines SIGMAS, t step DT, python-flint at 53 bits; local minima in t, refined by Newton
(numerical derivative).  Kept if Newton converges to |F| < 1e-10 with 1 < Re s <= 1.5, 0 <= Im s <= 5000.
Certification: Arb at 200 bits, argument principle on a square (method of experiments/F1_leech_zeros/certify_Z.py):
each boundary segment enclosed in a ball, F(ball) must exclude 0; winding in (0.5, 1.5); left edge > 1.
zeta and L from acb.zeta and acb.dirichlet_l (no truncated series, no tail bound).
Wall budget: the scan stops at SCAN_BUDGET seconds; the whole script stays under 30 min.
"""
import sys, json, time, math
import flint
from flint import acb, arb, ctx

OUT = sys.argv[1] if len(sys.argv) > 1 else "e4_results.json"
TMAX = float(sys.argv[2]) if len(sys.argv) > 2 else 5000.0
SCAN_BUDGET = float(sys.argv[3]) if len(sys.argv) > 3 else 1380.0
SIGMAS = [1.01, 1.05, 1.15, 1.3]
DT = 0.1
T0 = time.time()

CHI = flint.dirichlet_char(5, 4)
assert CHI.is_real() and int(CHI.order()) == 2 and CHI.is_primitive()
# (./5): 1, -1, -1, 1 at n = 1, 2, 3, 4.  chi_exponent in Z/exponent(G) = Z/4: value i^k.
E = int(flint.dirichlet_group(5).exponent())
vals = [None if CHI.chi_exponent(n) is None else round(math.cos(2 * math.pi * int(CHI.chi_exponent(n)) / E))
        for n in range(5)]
assert vals == [None, 1, -1, -1, 1], vals


def F(s):
    return (1 + 3 * acb(5) ** (-s)) * s.zeta() / 2 + s.dirichlet_l(CHI) / 2


def Fc(s):
    ctx.prec = 53
    v = F(acb(s.real, s.imag))
    return complex(float(v.real.mid()), float(v.imag.mid()))


def newton(s):
    for _ in range(40):
        f = Fc(s)
        h = 1e-6
        df = (Fc(s + h) - Fc(s - h)) / (2 * h)
        if df == 0:
            return None
        step = f / df
        if abs(step) > 0.5:
            step = step / abs(step) * 0.5
        s = s - step
        if s.real < 0.9 or s.real > 1.7:
            return None
        if abs(step) < 1e-13:
            break
    if abs(Fc(s)) < 1e-10:
        return s
    return None


def ball(z, rad):
    return acb(arb(z.real, rad), arb(z.imag, rad))


def certify(s0, h, K):
    ctx.prec = 200
    if not (s0.real - h > 1):
        return None
    cs = [s0 + complex(-h, -h), s0 + complex(h, -h), s0 + complex(h, h), s0 + complex(-h, h)]
    total = arb(0)
    for c in range(4):
        p, q = cs[c], cs[(c + 1) % 4]
        for k in range(K):
            a = p + (q - p) * k / K
            b = p + (q - p) * (k + 1) / K
            if F(ball((a + b) / 2, abs(b - a) / 2 * 1.001)).contains(0):
                return None
            total += (F(acb(b.real, b.imag)) / F(acb(a.real, a.imag))).arg()
    return total / (2 * arb.pi())


cands = []
found = []
certs = []
t_reached = 0.0
nevals = 0
t = 0.0
prev = {sg: [None, None] for sg in SIGMAS}  # last two |F| values per sigma line
linemin = {sg: [float('inf'), None] for sg in SIGMAS}  # diagnostic: smallest |F| seen on each line
stop_reason = "box finished"
while t <= TMAX:
    if time.time() - T0 > SCAN_BUDGET:
        stop_reason = "scan budget reached"
        break
    for sg in SIGMAS:
        v = abs(Fc(complex(sg, t)))
        nevals += 1
        if v < linemin[sg][0]:
            linemin[sg] = [v, t]
        p2, p1 = prev[sg]
        if p2 is not None and p1 < p2 and p1 <= v:
            s = newton(complex(sg, t - DT))
            if s is not None and 1 < s.real <= 1.5 and 0 <= s.imag <= 5000:
                if all(abs(s - z) > 1e-6 for z in found):
                    found.append(s)
                    # certify right away
                    w = None
                    h0 = min(1e-3, 0.5 * (s.real - 1))
                    for (hh, K) in ((h0, 32), (h0 / 10, 32), (h0 / 100, 64)):
                        w = certify(s, hh, K)
                        if w is not None:
                            break
                    ok = w is not None and float(w.lower()) > 0.5 and float(w.upper()) < 1.5
                    rec = {"center": [repr(s.real), repr(s.imag)], "half_side": hh if w is not None else None,
                           "segments_per_side": K, "winding": str(w), "certified_exactly_one_zero": ok,
                           "re_lower_bound": s.real - hh if w is not None else None,
                           "found_at_scan_t": t, "elapsed_s": time.time() - T0}
                    certs.append(rec)
                    print(f"zero s = {s.real:.12f} + {s.imag:.10f} i | h = {hh:g} | winding = {w} | "
                          f"{'CERTIFIED, Re s > ' + format(s.real - hh, '.6f') if ok else 'NOT certified'} | "
                          f"t_scan {t:.1f}, {time.time() - T0:.0f}s", flush=True)
        prev[sg] = [p1, v]
    t_reached = t
    t = round(t + DT, 10)
    if abs(t - round(t / 250) * 250) < 1e-9:
        print(f"scan t = {t:.0f}, zeros found {len(found)}, certified "
              f"{sum(1 for c in certs if c['certified_exactly_one_zero'])}, {time.time() - T0:.0f}s", flush=True)

M3 = sum(1 for c in certs if c["certified_exactly_one_zero"])
res = {"function": "1/2(1+3*5^-s) zeta(s) + 1/2 L(s,(./5))", "box": [1, 1.5, 0, 5000], "sigmas": SIGMAS, "dt": DT,
       "t_reached": t_reached, "stop_reason": stop_reason, "evaluations_53bit": nevals, "zeros": certs,
       "M3": M3, "line_min_absF_53bit": {str(k): v for k, v in linemin.items()}, "prec_bits_certificate": 200, "elapsed_s": time.time() - T0}
json.dump(res, open(OUT, "w"), indent=1)
print("smallest |F| on each sigma line (53-bit, diagnostic):", linemin, flush=True)
print(f"M3 = {M3} certified zeros with Re s > 1; scan reached t = {t_reached:.1f} ({stop_reason}); "
      f"{nevals} evaluations; elapsed {time.time() - T0:.0f}s", flush=True)
