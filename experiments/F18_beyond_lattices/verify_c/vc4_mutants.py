"""F18c verifier: mutants of the frozen script E6/f18_e6.py (text patches; each mutant is run in full in a subprocess).
Question: do the controls C1-C6 catch them?  For each: controls, U_arg, HF1 verdict, and whether the mutant's ball for
A'(1.133) still meets the verifier's own interval (vc1.json, Method I).
"(A)" = patched in A() only;  "(all)" = the same wrong formula in every place where the script writes it (A, C5 direct sum, C6).
Usage: python3 -I vc4_mutants.py <f18_e6.py> <vc1.json> <scratch dir>
"""
import sys, json, subprocess, os
from flint import arb
SRC = open(sys.argv[1]).read(); REF = json.load(open(sys.argv[2])); SCR = sys.argv[3]; os.makedirs(SCR, exist_ok=True)
A_ = "return Sin(sig) + (4 * r / (1 + 3 * r * r)).asin()"
D_ = "+ (4 * r3 / (1 + 3 * r3 * r3)).asin()"
C_ = "bnd = math.asin(4 * rr / (1 + 3 * rr * rr))"
S_ = "return 2 * Pinert(a) + rem - half + arb(0, 1) * half"
M = [
 ("V0 identity", "-", []),
 # the three unsound mutants of VERIFY_b (M3/M3b, M11, M6/M2), adapted
 ("V1 5-part dropped (A)", "unsound", [(A_, "return Sin(sig)")]),
 ("V1c 5-part dropped (A and C5 direct sum)", "unsound", [(A_, "return Sin(sig)"), (D_, "")]),
 ("V2 x for arcsin x (A)", "unsound", [(A_, "return Sin(sig) + (4 * r / (1 + 3 * r * r))")]),
 ("V2c x for arcsin x (all)", "unsound", [(A_, "return Sin(sig) + (4 * r / (1 + 3 * r * r))"), (D_, "+ (4 * r3 / (1 + 3 * r3 * r3))"), (C_, "bnd = (4 * rr / (1 + 3 * rr * rr))")]),
 ("V3a 2x for 2arctan x (remainder dropped)", "conservative", [("rem += 2 * x.atan() - 2 * x", "rem += 0")]),
 ("V3b arctan counted once (Sin)", "unsound", [(S_, "return (2 * Pinert(a) + rem - half + arb(0, 1) * half) / 2")]),
 ("V3c arctan counted once (Sin and C5 direct sum)", "unsound", [(S_, "return (2 * Pinert(a) + rem - half + arb(0, 1) * half) / 2"), ("dir3 = sum(2 * (arb(p) ** -3).atan()", "dir3 = sum(1 * (arb(p) ** -3).atan()")]),
 # verifier's own, on the joint-bound line
 ("W1 4r/(1+3r) (A)", "unsound", [(A_, "return Sin(sig) + (4 * r / (1 + 3 * r)).asin()")]),
 ("W1c 4r/(1+3r) (all)", "unsound", [(A_, "return Sin(sig) + (4 * r / (1 + 3 * r)).asin()"), (D_, "+ (4 * r3 / (1 + 3 * r3)).asin()"), (C_, "bnd = math.asin(4 * rr / (1 + 3 * rr))")]),
 ("W2 4r/(1-9r^2), radius for sine (A)", "conservative", [(A_, "return Sin(sig) + (4 * r / (1 - 9 * r * r)).asin()")]),
 ("W2c 4r/(1-9r^2) (all)", "conservative", [(A_, "return Sin(sig) + (4 * r / (1 - 9 * r * r)).asin()"), (D_, "+ (4 * r3 / (1 - 9 * r3 * r3)).asin()"), (C_, "bnd = math.asin(4 * rr / (1 - 9 * rr * rr))")]),
 ("W3 arctan for arcsin (A)", "unsound", [(A_, "return Sin(sig) + (4 * r / (1 + 3 * r * r)).atan()")]),
 ("W3c arctan for arcsin (all)", "unsound", [(A_, "return Sin(sig) + (4 * r / (1 + 3 * r * r)).atan()"), (D_, "+ (4 * r3 / (1 + 3 * r3 * r3)).atan()"), (C_, "bnd = math.atan(4 * rr / (1 + 3 * rr * rr))")]),
 ("W4 4r/(1+9r^2) (A)", "unsound", [(A_, "return Sin(sig) + (4 * r / (1 + 9 * r * r)).asin()")]),
 ("W4c 4r/(1+9r^2) (all)", "unsound", [(A_, "return Sin(sig) + (4 * r / (1 + 9 * r * r)).asin()"), (D_, "+ (4 * r3 / (1 + 9 * r3 * r3)).asin()"), (C_, "bnd = math.asin(4 * rr / (1 + 9 * rr * rr))")]),
 ("W5 old split bound arcsin r + arcsin 3r (A)", "conservative", [(A_, "return Sin(sig) + r.asin() + (3 * r).asin()")]),
 # outside the joint-bound line
 ("W6 grid evaluated at sigma + 0.003, labels unchanged", "unsound", [("a = A(arb(fmpq(m, 1000)))", "a = A(arb(fmpq(m + 3, 1000)))")]),
 ("W7 pi replaced by 3.15", "unsound", [("PI = arb.pi()", "PI = arb(315) / 100")]),
 ("W8 tail sign (+half), M7 of VERIFY_b", "unsound (2e-13)", [("+ rem - half + arb(0, 1) * half", "+ rem + half + arb(0, 1) * half")]),
 ("W9 truncation error 0, M9 of VERIFY_b", "harmless (1e-60)", [("ERR = arb(0, 6 * arb(2) ** (-(K + 1)))", "ERR = arb(0)")]),
 ("W10 r = 5^-(sigma+0.01) in the 5-part (A)", "unsound", [("    r = arb(5) ** (-sig)\n", "    r = arb(5) ** (-sig - arb(1) / 100)\n")]),
]
lo = arb(REF["1.133"]["I_lo"]); hi = arb(REF["1.133"]["I_hi"]); mine = arb.union(lo, hi)
rows = []
for i, (name, kind, subs) in enumerate(M):
    src = SRC
    for a, b in subs:
        assert src.count(a) == 1, (name, a, src.count(a))
        src = src.replace(a, b)
    tag = name.split()[0]; f = os.path.join(SCR, tag + ".py"); o = os.path.join(SCR, tag + ".json")
    open(f, "w").write(src)
    if os.path.exists(o): os.replace(o, o + ".old")
    r = subprocess.run([sys.executable, "-I", f, o], capture_output=True, text=True, timeout=300)
    open(os.path.join(SCR, tag + ".out"), "w").write(r.stdout + "\n--- stderr ---\n" + r.stderr)
    if r.returncode != 0 or not os.path.exists(o):
        rows.append((name, kind, "CRASH rc=%d %s" % (r.returncode, (r.stderr.strip().splitlines() or ["?"])[-1][:60]), "-", "-", "-", "-")); continue
    j = json.load(open(o)); c = j["controls"]
    failed = [k for k in ("C1", "C2", "C3", "C4", "C5", "C6") if not c[k]["ok"]]
    a = arb(j["grid"]["1.133"]["A"])
    rows.append((name, kind, "all pass" if not failed else "FAIL " + ",".join(failed), str(j["verdicts"]["controls_ok"]), str(j["U_arg"]),
                 j["grid"]["1.133"]["A"], "meets" if a.overlaps(mine) else "EXCLUDES"))
fmt = "%-52s | %-16s | %-14s | %-11s | %-6s | %-30s | %s"
print(fmt % ("mutant", "kind", "controls", "controls_ok", "U_arg", "A'(1.133) of the mutant", "vs verifier value"))
for r in rows: print(fmt % r)
surv = [r[0] for r in rows[1:] if r[2] == "all pass"]
print("\nmutants that pass C1-C6:", surv)
