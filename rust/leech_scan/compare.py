"""Compare la sortie de leech_scan (Rust, f64) à zeros_ext.json (Python, 28 chiffres) : python3 -I compare.py rust.txt zeros_ext.json"""
import json, sys
r = [tuple(map(float, l.split())) for l in open(sys.argv[1]) if l.strip()]
p = [(float(z["re"]), float(z["im"])) for z in json.load(open(sys.argv[2]))]
assert len(r) == len(p), (len(r), len(p))
print(len(r), "zéros ; écart max |Rust - Python| =", max(abs(a[0]-b[0]) + abs(a[1]-b[1]) for a, b in zip(r, p)))
