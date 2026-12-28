"""PB stage B, mutants of a certificate (C-mut of ADDENDUM_PB_B section 4, extended after the four V2 agy passes). Each mutant is a wrong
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
# third pass of V2 agy (B3-F1..F8)
mut("s_wide_ball", lambda m: m["values"][0]["s"].__setitem__(0, "[2.05 +/- 0.50]"))
mut("prec_invalid", lambda m: m.__setitem__("prec", -99999))
mut("value_infinite", lambda m: [r.__setitem__("value_re", "[inf +/- 1]") for r in m["values"]])
mut("error_terms_infinite", lambda m: [r.update({k: "inf" for k in ("TAIL_D", "TAIL_U", "QERR")}) for r in m["values"]])
mut("s_as_string", lambda m: [r.__setitem__("s", "20+9.416457i") for r in m["values"]])
mut("T_empty_q_true", lambda m: m.update({"T": [], "q": True}))
mut("value_im_nonzero", lambda m: [r.__setitem__("value_im", "[1000.0 +/- 0.1]") for r in m["values"]])
mut("cfourier_diff_large", lambda m: m["controls"]["C-fourier"].__setitem__("max_abs_diff", "1e100"))
mut("stored_TAIL_D_above_radius", lambda m: [r.__setitem__("TAIL_D", "1000.0") for r in m["values"]])
mut("value_unbracketed", lambda m: [r.__setitem__("value_re", r["value_re"][1:-1]) for r in m["values"]])
mut("N_boolean", lambda m: m["values"][0].__setitem__("N", True))
mut("GLn_float", lambda m: m["values"][0].__setitem__("GLn", float(m["values"][0]["GLn"])))
mut("q_float", lambda m: m.__setitem__("q", float(m["q"])))
mut("N_unicode_digits", lambda m: m["values"][0].__setitem__("N", "\u0667\u0662"))
mut("extra_key", lambda m: m["values"][0].__setitem__("value_re_alt", "1"))
mut("Wmax_forged", lambda m: [r.__setitem__("Wmax", "-999") for r in m["values"]])
# fourth pass of V2 agy (B4-F1..F9)
def nseg(t0: float, U: float) -> int:
    u, k = 1 / t0, 0
    while u < U: u = min(2 * u, U); k += 1
    return k
mut("t0_huge_N1_GLn1_QERR0", lambda m: [r.update({"t0": "1e45", "N": 1, "GLn": 1, "QERR": "0",
    "segments": nseg(1e45, float(r["U_exact"]))}) for r in m["values"]])
mut("U_exact_ball", lambda m: [r.__setitem__("U_exact", "[" + r["U_exact"] + " +/- 1e-26]") for r in m["values"]])
mut("negative_written_radius", lambda m: [r.__setitem__("TAIL_U", r["TAIL_U"].replace("+/- ", "+/- -")) for r in m["values"]])
mut("trailing_newline", lambda m: [r.__setitem__("QERR", r["QERR"] + "\n") for r in m["values"]])
mut("extra_failed_control", lambda m: m["controls"].__setitem__("C-direct", {"ok": False, "max_abs_diff": "999.9"}))
mut("seconds_boolean", lambda m: m["values"][0].__setitem__("seconds", False))
mut("Wmax_wide_ball", lambda m: [r.__setitem__("Wmax", "[-999 +/- 2000]") for r in m["values"]])
mut("error_midpoints_halved_wide", lambda m: [r.__setitem__("QERR", f"[{0.501 * float(arb(r['QERR']).upper()):.15e} +/- {0.5 * float(arb(r['QERR']).upper()):.15e}]") for r in m["values"]])
# ZnS (ADDENDUM_PB_ZNS section 4): the tail in u written with the CsCl constants (K = 75, c = pi/(4 q^2)) must be refused
if d["crystal"] == "zns":
    from flint import ctx
    ctx.prec = d["prec"]
    def cscl_tail(r: dict) -> None:
        c = arb.pi() / (4 * d["q"] ** 2)
        r["TAIL_U"] = (arb(r["sum_abs_What"]).mid() * 75 / c * (-c * arb(r["U_exact"])).exp()).str(40)
    mut("zns_TAIL_U_cscl_constants", lambda m: [cscl_tail(r) for r in m["values"]])
# ZnS with 2 twisted (ADDENDUM_PB_ZNS2 section 5): a polar constant off by a factor 2, and TAIL_U written with 4 c2
if d["crystal"] == "zns" and 2 in d["T"]:
    from flint import ctx
    ctx.prec = d["prec"]
    mut("zns2_C_doubled", lambda m: [r.__setitem__("C_polar_re", (2 * arb(r["C_polar_re"])).str(40, radius=True)) for r in m["values"]])
    def tail_4c2(r: dict) -> None:
        c = 4 * arb.pi() / (64 * d["q"] ** 2)
        r["TAIL_U"] = (arb(r["sum_abs_What"]).mid() * 38 / c * (-c * arb(r["U_exact"])).exp()).str(40)
    mut("zns2_TAIL_U_4c2", lambda m: [tail_4c2(r) for r in m["values"]])
print("mutants written for", tag, "in", out)
