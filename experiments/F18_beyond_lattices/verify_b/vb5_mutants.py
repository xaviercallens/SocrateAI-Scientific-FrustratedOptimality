"""F18b verifier: mutants of the producer script E5/f18_e5.py (text patches, each run in a subprocess).
For each mutant: do C1..C4 pass, what U_arg comes out, and does A(1.136) still contain the verifier's value (vb1)?
Usage: python3 -I vb5_mutants.py <path to f18_e5.py> <vb1.json> <scratch dir>
"""
import sys, json, subprocess, os, re
SRC = open(sys.argv[1]).read(); REF = json.load(open(sys.argv[2])); SCR = sys.argv[3]
PY = sys.executable
M = {
 "M0_identity": [],
 "M1a_split_list_and_formula": [("i % 5 in (2, 3)", "i % 5 in (1, 4)"), ("- (Pc + ERR)) / 2", "+ (Pc + ERR)) / 2")],
 "M1b_split_formula_only": [("- (Pc + ERR)) / 2", "+ (Pc + ERR)) / 2")],
 "M2_arctan_once": [("return 2 * Pinert(a) + rem - half + arb(0, 1) * half", "return (2 * Pinert(a) + rem - half + arb(0, 1) * half) / 2")],
 "M3_no_3w_term": [("return Sin(sig) + w.asin() + (3 * w).asin()", "return Sin(sig) + w.asin()")],
 "M3b_no_w_term": [("return Sin(sig) + w.asin() + (3 * w).asin()", "return Sin(sig) + (3 * w).asin()")],
 "M4_order4_character": [("flint.dirichlet_char(5, 4)", "flint.dirichlet_char(5, 2)")],
 "M5_no_parity_in_Pchi": [("if k % 2: Pc", "if True: Pc")],
 "M6_remainder_dropped": [("rem += 2 * x.atan() - 2 * x", "rem += 0")],
 "M7_tail_sign": [("+ rem - half + arb(0, 1) * half", "+ rem + half + arb(0, 1) * half")],
 "M8_five_counted": [("(P + ERR) - arb(5) ** (-a) - (Pc + ERR)", "(P + ERR) - (Pc + ERR)")],
 "M9_no_truncation_error": [("ERR = arb(0, 6 * arb(2) ** (-(K + 1)))", "ERR = arb(0)")],
 "M10_K_equals_6": [("N = 100000; K = 200", "N = 100000; K = 6")],
 "M11_arcsin_as_identity": [("w.asin() + (3 * w).asin()", "w + 3 * w")],
}
from flint import arb
lo = arb(REF["1.136"]["A_lo"]); hi = arb(REF["1.136"]["A_hi"])
rows = []
for name, subs in M.items():
    src = SRC
    for a, b in subs:
        assert src.count(a) == 1, (name, a, src.count(a))
        src = src.replace(a, b)
    f = os.path.join(SCR, name + ".py"); o = os.path.join(SCR, name + ".json")
    open(f, "w").write(src)
    if os.path.exists(o): os.replace(o, o + ".old")
    r = subprocess.run([PY, "-I", f, o], capture_output=True, text=True, timeout=300)
    open(os.path.join(SCR, name + ".out"), "w").write(r.stdout + "\n--- stderr ---\n" + r.stderr)
    if r.returncode != 0 or not os.path.exists(o):
        last = (r.stderr.strip().splitlines() or ["?"])[-1]
        rows.append((name, "CRASH rc=%d: %s" % (r.returncode, last[:70]), "-", "-", "-")); continue
    j = json.load(open(o)); c = j["controls"]
    ctl = "".join(k + ("+" if c[k]["ok"] else "-") + " " for k in ("C1", "C2", "C3", "C4"))
    a = arb(j["grid"]["1.136"]["A"])
    agrees = bool(a.overlaps(arb.union(lo, hi)))
    rows.append((name, ctl, str(j["U_arg"]), j["grid"]["1.136"]["A"], "contains verifier value" if agrees else "EXCLUDES verifier value"))
print("%-28s | %-18s | %-6s | %-32s | %s" % ("mutant", "controls", "U_arg", "A(1.136)", "vs vb1"))
for r in rows: print("%-28s | %-18s | %-6s | %-32s | %s" % r)
