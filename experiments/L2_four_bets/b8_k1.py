#!/usr/bin/env python3
"""B8, controle prealable : Rust (n3scan eval) contre Arb en 4 points de hauteur 1200 a 1999. Assistance IA.
Usage : b8_k1.py ../N3_rightmost_zero/n3_arb.py ../N3_rightmost_zero/rust/target/release/n3scan"""
import sys, subprocess
src = open(sys.argv[1], encoding="utf-8").read().split("def parse(")[0]
sys.argv = [sys.argv[0], "none", sys.argv[2]]
ns = {}; exec(src, ns)
from flint import acb, arb
ok = True
for s, t in [(11.3, 1200.5), (12.1, 1500.25), (11.05, 1777.7), (11.6, 1999.0)]:
    g = ns["G"](acb(arb(s), arb(t)))
    o = subprocess.run([sys.argv[2], "eval", repr(s), repr(t)], capture_output=True, text=True).stdout.split()
    d = abs(complex(float(o[0]), float(o[1])) - complex(float(g.real.mid()), float(g.imag.mid())))
    a = abs(complex(float(g.real.mid()), float(g.imag.mid()))); p = d < 1e-9*(1+a); ok &= p
    print(f"sigma={s} t={t} |G|={a:.6f} ecart absolu={d:.2e} rayon Arb={float(g.real.rad()):.1e} {'PASS' if p else 'FAIL'}")
print("B8 controle prealable :", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
