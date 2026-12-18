"""F22b VERIFIER: mutants of the producer's evaluation, compared with the third-method reference values (v_third.json).
The producer's definitions (everything above '# ---- C1' in f22_e1b.py) are executed after a textual mutation; F is
then evaluated at the reference points.  A mutant is CAUGHT if some |F_mutant - F_reference| > 1e-20.
Usage: python3 -I v_mutants.py <path to f22_e1b.py> <v_third.json> <out.json>"""
import sys, json
import mpmath as mp
mp.mp.dps = 50
src = open(sys.argv[1]).read(); ref = json.load(open(sys.argv[2])); OUT = sys.argv[3]
head = src[:src.index("# ---- C1")]
MUT = {
 "m0 unmutated (must NOT be caught)": [],
 "m1 theta2 <-> theta4 swapped": [("return th[1], th[2], th[3]", "return th[3], th[2], th[1]")],
 "m2 diamond: all of Z^3+1/2 instead of D3+(1/2,1/2,1/2)": [("(th3 ** 3 + th4 ** 3 + th2 ** 3) / 2", "((th3 ** 3 + th4 ** 3) / 2 + th2 ** 3)")],
 "m3 polar term -1/s missing": [("return I - 1 / s - (", "return I - (")],
 "m4 diamond polar term -1/(3/2-s) missing": [("1 / (H32 - s))", "0)")],
 "m5 NaCl uncharged (theta3 for theta4)": [("(th4 ** 3 - 1) +", "(th3 ** 3 - 1) +")],
 "m6 wrong Jacobi power in NaCl dual term (t^(-s) for t^(1/2-s))": [("+ ((HALF - s) * lt).exp() * th2 ** 3", "+ ((- s) * lt).exp() * th2 ** 3")],
 "m7 integral stopped at T = 3 with the same tail bound": [("PI = arb.pi(); T = 80", "PI = arb.pi(); T = 3\nTAILT = 80"), ("(-PI * T / 2)", "(-PI * TAILT / 2)")],
}
res = {}
for name, subs in MUT.items():
    s = head
    for a, b in subs:
        assert s.count(a) == 1, (name, a, s.count(a)); s = s.replace(a, b)
    ns = {"__name__": "mutant"}; sys.argv = ["x", "/dev/null"]
    exec(compile(s, name, "exec"), ns)
    from flint import acb, arb
    worst = {}; 
    for key, (rr, ri) in ref["ref_points"].items():
        kind, re_, im_ = key.split("|")
        v = ns["F"](kind, acb(arb(re_), arb(im_)))
        vm = mp.mpc(mp.mpf(v.real.mid().str(45, radius=False)), mp.mpf(v.imag.mid().str(45, radius=False)))
        d = abs(vm - mp.mpc(mp.mpf(rr), mp.mpf(ri)))
        worst[key] = mp.nstr(d, 3)
    caught_pts = [k for k, d in worst.items() if mp.mpf(d) > mp.mpf(10) ** -20]
    res[name] = {"abs_diff_vs_third_method": worst, "caught": bool(caught_pts), "n_points_flagging": len(caught_pts)}
    print(name, "->", "CAUGHT" if caught_pts else "not caught", f"({len(caught_pts)}/{len(worst)} points)", worst, flush=True)
json.dump(res, open(OUT, "w"), indent=1)
