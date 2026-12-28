"""PB stage B, mutants of a certificate (C-mut of ADDENDUM_PB_B section 4, extended after the two V2 agy passes). Each mutant is a wrong
certificate that pb_check.py must refuse. Writes B/mutants/<tag>_<name>.json.
Usage: python -I pb_mutants.py <certificate.json> <tag>
"""
import sys, json, copy, os
from flint import arb

src, tag = sys.argv[1], sys.argv[2]
d = json.load(open(src))
out = os.path.join(os.path.dirname(src), "mutants")
os.makedirs(out, exist_ok=True)


def scaled(x: str, f: str) -> str:
    return (arb(x) * arb(f)).str(20)


def mut(name: str, fn) -> None:
    m = copy.deepcopy(d); fn(m)
    json.dump(m, open(os.path.join(out, f"{tag}_{name}.json"), "w"), indent=1)


for key in ("TAIL_U", "TAIL_D", "QERR"):
    mut(f"{key}_halved", lambda m, k=key: [r.__setitem__(k, scaled(r[k], "0.5")) for r in m["values"]])
mut("same_sign", lambda m: m["values"][1].__setitem__("value_re", m["values"][0]["value_re"]))
def below(r: dict) -> None:   # radius set below the stored error terms (scale pi^s/Gamma(s) >= 1 here), midpoint kept
    e = (arb(r["TAIL_D"]) + arb(r["TAIL_U"]) + arb(r["QERR"])).upper() / 100
    r["value_re"] = arb(arb(r["value_re"]).mid(), e).str(90, radius=True)


mut("radius_below_bounds", lambda m: [below(r) for r in m["values"]])
mut("forged_q", lambda m: m.__setitem__("q", 1))
mut("extra_prime_same_q", lambda m: m.__setitem__("T", m["T"] + [13]))
mut("reversed_bracket", lambda m: m.__setitem__("values", m["values"][::-1]))
mut("identical_points", lambda m: m["values"][1].__setitem__("s", m["values"][0]["s"]))
mut("t0_tiny_N1", lambda m: [r.update({"t0": "0.0001", "N": 1, "TAIL_D": "0"}) for r in m["values"]])
mut("U_shrunk", lambda m: [r.__setitem__("U_exact", repr(float(r["U_exact"]) / 4)) for r in m["values"]])
# second pass of V2 agy (B2-F1..F4)
mut("t0_wide_ball", lambda m: [r.__setitem__("t0", "[0.500005 +/- 0.499995]") for r in m["values"]])
mut("U_wide_ball", lambda m: [r.__setitem__("U_exact", "[" + r["U_exact"] + " +/- 1e6]") for r in m["values"]])
mut("value_zero_radius", lambda m: [r.__setitem__("value_re", r["value_re"].split(" +/-")[0] + " +/- 0]") for r in m["values"]])
mut("negative_error_balls", lambda m: [r.update({k: "[-1000 +/- 1001]" for k in ("TAIL_D", "TAIL_U", "QERR")}) for r in m["values"]])
mut("sign_re_contradicts", lambda m: [r.__setitem__("sign_re", -1) for r in m["values"]])
mut("cfourier_failed", lambda m: m["controls"]["C-fourier"].__setitem__("ok", False))
mut("segments_miscounted", lambda m: [r.__setitem__("segments", r["segments"] - 1) for r in m["values"]])
print("mutants written for", tag, "in", out)
