"""sample.bin of rust/far (11 f64 per leaf) -> text with hex floats. usage: bin2txt.py sample.bin out.txt a0 Zt Zp"""
import sys, numpy as np
r = np.fromfile(sys.argv[1]).reshape(-1, 11)
with open(sys.argv[2], "w") as f:
    f.write(f"a0 {sys.argv[3]} Zt {sys.argv[4]} Zp {sys.argv[5]} total {len(r)}\n")
    for row in r: f.write(" ".join(float(x).hex() for x in row[:10]) + f" {int(row[10])}\n")
print("leaves in sample:", len(r), "codes:", np.bincount(r[:, 10].astype(int)))
