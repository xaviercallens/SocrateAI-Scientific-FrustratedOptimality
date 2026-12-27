#!/usr/bin/env python3
"""B3 : continuation du zero de G(s) = w_h de h = 8 a h = 46 (Newton, pas de 1/20 en h). Assistance IA.
Usage : b3_curve.py N3SCAN CERT_JSON [mutant]"""
import sys, os, json, subprocess
BIN, CERT = sys.argv[1], sys.argv[2]; env = dict(os.environ)
if len(sys.argv) > 3: env["N3_MUTANT"] = "1"
K = 65520/691
def G(s):
    o = subprocess.run([BIN, "eval", repr(s.real), repr(s.imag)], capture_output=True, text=True, env=env).stdout.split()
    return complex(float(o[0]), float(o[1]))
C = {int(k): v for k, v in json.load(open(CERT)).items()}
tgt = {h: complex(C[h][0]["sigma"], C[h][0]["t"]) for h in (8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46)}
s = tgt[8]; h = 8.0; ok = True; worst = 0.0; diverged = False
def newton(s, w):
    for _ in range(30):
        g = G(s) - w; d = (G(s + 1e-6) - G(s - 1e-6))/2e-6; step = g/d
        if abs(step) > 0.05: return s, False
        s -= step
        if abs(step) < 1e-11: return s, True
    return s, False
s, c = newton(s, 1 - 24*h/K); print(f"depart h=8 : {s.real:.9f} + {s.imag:.9f} i (cible {tgt[8].real:.9f} + {tgt[8].imag:.9f} i) ecart {abs(s-tgt[8]):.1e}")
steps = 0
while h < 46 - 1e-9:
    h = round(h + 0.05, 2); s, c = newton(s, 1 - 24*h/K); steps += 1
    if not c: diverged = True; print(f"Newton ne converge pas a h={h}"); break
    if abs(h - round(h)) < 1e-9 and int(round(h)) in tgt:
        d = abs(s - tgt[int(round(h))]); worst = max(worst, d); ok &= d < 1e-6
        print(f"h={int(round(h))} : {s.real:.9f} + {s.imag:.9f} i ; ecart a la cible certifiee {d:.2e} {'PASS' if d < 1e-6 else 'FAIL'}")
print(f"{steps} pas ; pire ecart {worst:.2e} ; B3 :", "TENUE" if ok and not diverged else "MANQUEE")
