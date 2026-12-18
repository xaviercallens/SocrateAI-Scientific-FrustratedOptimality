"""F21c verifier: mutants of the producer's frozen script. Each mutant is a textual patch of E2/f21_e2.py written to
the scratch directory and run with the producer's command; we record which control (C1-C3) or verdict changes.
Usage: python3 -I c2_mutants.py <path to f21_e2.py> <scratch dir> <python with flint>
"""
import sys, subprocess, json, os
src = open(sys.argv[1]).read(); scratch = sys.argv[2]; py = sys.argv[3]
MUT = {
 "m0_identity": [],
 "m1_L_factor_once": [("2 * S(sig - fmpq(11, 2))", "S(sig - fmpq(11, 2))")],
 "m2_arcsin_to_x": [("x = arb(p) ** (-a); tot += x.asin() - x", "x = arb(p) ** (-a); tot += x - x"),
                    ("C = (x0.asin() - x0) / x0 ** 3", "C = (x0 - x0) / x0 ** 3")],
 "m3_mobius_sign": [("return -m if n > 1 else m", "return m")],
 "m4_K_20_bound_unchanged": [("N = 100000; K = 200", "N = 100000; K = 20"), ("6 * arb(2) ** (-(K + 1))", "6 * arb(2) ** (-201)")],
 "m5_shift_10_for_11": [("S(sig - 11)", "S(sig - 10)")],
 "m6_tail_interval_dropped": [("return primezeta(a) + tot + half + arb(0, 1) * half", "return primezeta(a) + tot")],
 "m7_weight_half_on_zeta": [("return S(sig) + S(sig - 11)", "return S(sig) + S(sig - 11) / 2")],
}
out = {}
for name, patches in MUT.items():
    s = src
    for a, b in patches:
        assert s.count(a) == 1, (name, a); s = s.replace(a, b)
    f = os.path.join(scratch, name + ".py"); open(f, "w").write(s); oj = os.path.join(scratch, name + ".json")
    if os.path.exists(oj): os.replace(oj, oj + ".old")
    r = subprocess.run([py, "-I", f, oj], capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not os.path.exists(oj):
        out[name] = {"rc": r.returncode, "err": r.stderr.strip().splitlines()[-1:] }; print(name, out[name]); continue
    j = json.load(open(oj)); c = j["controls"]
    out[name] = {"C1": c["C1"]["ok"], "C2": c["C2"]["ok"], "C3": c["C3"]["ok"], "A(12.010)": c["C3"]["A(12.010)"],
                 "A(12.034)": j["grid"]["12.034"]["A"], "A(12.035)": j["grid"]["12.035"]["A"], "U_arg": j["U_arg"],
                 "verdicts": j["verdicts"]}
    print(name, json.dumps(out[name]), flush=True)
json.dump(out, open(os.path.join(scratch, "c2_mutants.json"), "w"), indent=1)
