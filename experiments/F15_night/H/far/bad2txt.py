"""collect the leaves not confirmed by audit_far_all.py into the text format of audit_far_infsup.py"""
import sys, json, struct
data = open(sys.argv[1], "rb").read(); R = struct.Struct("<11d")
bad = [i for l in open(sys.argv[2]) for i in json.loads(l)["bad"]]
with open(sys.argv[3], "w") as f:
    f.write(f"bad leaves {len(bad)}\n")
    for i in bad:
        v = R.unpack_from(data, i * R.size)
        f.write(" ".join(float(x).hex() for x in v[:10]) + f" {int(v[10])}\n")
print("bad leaves:", len(bad), "codes:", sorted(set(int(R.unpack_from(data, i * R.size)[10]) for i in bad)))
