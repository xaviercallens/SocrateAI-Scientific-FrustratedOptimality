"""dump leaves of an .npz to text with exact hex floats (the Arb venv has no numpy). usage: export_leaves.py in.npz out.txt [nsample seed]"""
import sys, numpy as np
d = np.load(sys.argv[1]); lo, hi, code = d["lo"], d["hi"], d["code"]
idx = np.arange(len(lo))
if len(sys.argv) > 3:
    idx = np.random.default_rng(int(sys.argv[4])).choice(len(lo), min(len(lo), int(sys.argv[3])), replace=False)
with open(sys.argv[2], "w") as f:
    f.write(f"a0 {float(d['a0'])!r} Zt {float(d['Zt'])!r} Zp {float(d['Zp'])!r} xi {float(d['xi']) if 'xi' in d else 0.0!r} open {int(d['open'])} total {len(lo)}\n")
    for n in idx:
        f.write(" ".join(float(x).hex() for x in lo[n]) + " " + " ".join(float(x).hex() for x in hi[n]) + f" {int(code[n])}\n")
