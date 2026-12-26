#!/usr/bin/env python3
"""N3 : G(s) = zeta(s) zeta(s-11) / L(Delta, s) en Arb, contrôle K1 de l'évaluateur Rust, et certification de zéros de
G - w_h par le principe de l'argument (enveloppes Arb, subdivision adaptative). Rédigé avec l'assistance d'une IA.
Usage : n3_arb.py k1 BIN | n3_arb.py cert FICHIER_DE_BALAYAGE [N_PAR_H]   (sortie 1 si un contrôle échoue)"""
import sys, subprocess, json, math
from flint import arb, acb, ctx, fmpz_poly
ctx.prec = 128
NL = 4000
c = [0] * NL; k = 0
while k * (k + 1) // 2 < NL: c[k * (k + 1) // 2] = (-1) ** k * (2 * k + 1); k += 1
p = fmpz_poly(c)
for _ in range(3): p = fmpz_poly((p * p).coeffs()[:NL])
pc = p.coeffs(); TAU = [0] + [int(x) for x in pc] + [0] * (NL - len(pc))
assert TAU[1:8] == [1, -24, 252, -1472, 4830, -6048, -16744]
K = arb(65520) / 691
def Ldelta(s):
    """Enclosure of L(Delta, s) for s an acb (ball allowed), Re s > 7 : partial sum + Deligne tail 2 N^(7-sigma)/(sigma-7)."""
    tot = acb(0)
    for n in range(1, NL + 1):
        if TAU[n]: tot += TAU[n] * acb(n) ** (-s)
    sl = s.real.lower() if hasattr(s.real, "lower") else s.real
    sl = arb(sl); tail = 2 * arb(NL) ** (7 - sl) / (sl - 7); tu = arb(0, float(tail.upper()) * 1.0000001)
    return tot + acb(tu, tu)
def G(s): return s.zeta() * (s - 11).zeta() / Ldelta(s)
def w_of(h): return 1 - 24 * arb(h) / K
def seg_arg(f, a, b, depth=0):
    """Variation of arg f along the segment [a, b] (acb midpoints), certified; None if depth is exhausted."""
    mid = (a + b) / 2; half = (b - a) / 2
    ball = acb(arb(mid.real.mid(), abs(half.real).upper()), arb(mid.imag.mid(), abs(half.imag).upper()))
    v = f(ball)
    if not (v.real.contains(0) and v.imag.contains(0)) and (bool(v.real > 0) or bool(v.real < 0) or bool(v.imag > 0) or bool(v.imag < 0)):
        q = f(b) / f(a); return float(q.imag.mid()) and math.atan2(float(q.imag.mid()), float(q.real.mid())) or (0.0 if float(q.real.mid()) > 0 else math.pi)
    if depth >= 16: return None
    x = seg_arg(f, a, mid, depth + 1); y = seg_arg(f, mid, b, depth + 1)
    return None if x is None or y is None else x + y
def winding(f, cs, ct, half, nseg=8):
    corners = [(cs - half, ct - half), (cs + half, ct - half), (cs + half, ct + half), (cs - half, ct + half)]
    tot = 0.0
    for i in range(4):
        (s0, t0), (s1, t1) = corners[i], corners[(i + 1) % 4]
        for j in range(nseg):
            a = acb(s0 + (s1 - s0) * j / nseg, t0 + (t1 - t0) * j / nseg); b = acb(s0 + (s1 - s0) * (j + 1) / nseg, t0 + (t1 - t0) * (j + 1) / nseg)
            v = seg_arg(f, a, b)
            if v is None: return None
            tot += v
    return tot / (2 * math.pi)
def parse(path):
    Z = {}; H = {}
    for l in open(path):
        x = l.split()
        if x and x[0] == "Z": Z.setdefault(int(x[1]), []).append((float(x[2]), float(x[3])))
        if x and x[0] == "H": H[int(x[1])] = l.strip()
    return Z, H
if __name__ == "__main__":
    fails = []
    if sys.argv[1] == "k1":
        pts = [(11.0, 1.0), (11.0, 999.0), (11.5, 14.134725), (11.5, 500.0), (11.25, 777.7), (12.0, 250.0), (12.3, 14.0), (12.9, 3.0), (13.4, 1000.0), (11.01, 631.4), (11.75, 88.8), (12.5, 999.9)]
        worst = 0.0
        for s, t in pts:
            out = subprocess.run([sys.argv[2], "eval", repr(s), repr(t)], capture_output=True, text=True).stdout.split()
            g = G(acb(arb(repr(s)), arb(repr(t)))); r = complex(float(out[0]), float(out[1])); e = complex(float(g.real.mid()), float(g.imag.mid()))
            rel = abs(r - e) / abs(e); worst = max(worst, rel)
            print(f"K1 s = {s} + {t} i : Rust {r:.12g} ; Arb {e:.12g} ; écart relatif {rel:.2e} {'PASS' if rel < 1e-9 else 'FAIL'}")
            if rel >= 1e-9: fails.append((s, t))
        print("K1 pire écart relatif", f"{worst:.2e}", "PASS" if not fails else "FAIL")
    else:
        Z, H = parse(sys.argv[2]); npar = int(sys.argv[3]) if len(sys.argv) > 3 else 1; half = arb(1) / 1000; res = {}
        for h in sorted(Z):
            w = w_of(h); f = lambda s, w=w: G(s) - w; res[h] = []
            for sg, t in Z[h][:npar]:
                cs = arb(repr(round(sg, 9))); ct = arb(repr(round(t, 9)))
                wn = winding(f, cs, ct, half); wsh = winding(f, cs + arb(1) / 100, ct, half)
                ok = wn is not None and abs(wn - 1) < 1e-6 and wsh is not None and abs(wsh) < 1e-6
                res[h].append({"sigma": round(sg, 9), "t": round(t, 9), "winding": wn, "winding_shifted_0.01": wsh, "certified": ok, "left_edge": round(sg, 9) - 0.001})
                print(f"h = {h:2d} : {round(sg, 9):.9f} + {round(t, 9):.9f} i : tours {wn}, carré décalé {wsh} -> {'CERTIFIÉ' if ok else 'NON CERTIFIÉ'}", flush=True)
        json.dump(res, open(sys.argv[2] + ".cert.json", "w"), indent=1)
    sys.exit(1 if fails else 0)
