"""F42 addendum 2: mutant suite for check_cert42.py. Each unsound mutant must be caught (a control FAILs, exit != 0)
when run with --sound on the dry certificate (sigma 2.40, outside the claimed strips). Usage: python3 -I mutants.py <python> <cert>"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, "check_cert42.py")).read()
outdir = os.path.join(here, "..", "M1"); os.makedirs(outdir, exist_ok=True)
MUTANTS = {   # name: (old, new) textual replacement; all are unsound weakenings of the certificate
    "drop_quadratic_remainder": ("lb2 = u_r * re + u_i * im - lin - quad / 2", "lb2 = u_r * re + u_i * im - lin"),
    "plus_linear_term": ("lb2 = u_r * re + u_i * im - lin - quad / 2", "lb2 = u_r * re + u_i * im + lin - quad / 2"),
    "drop_first_order_variation": ("    lb1 = (re * re + im * im).sqrt() - var", "    lb1 = (re * re + im * im).sqrt()"),
    "E_not_added_to_slack": ("            slack += e; E_term += e", "            E_term += e"),
    "E_zero": ("e = abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * HW", "e = arb(0) * HW"),
    "nonsmooth_dropped": ("r = abs(a[n]) * arb(n) ** (-S1); slack += r; NS += r", "r = abs(a[n]) * arb(n) ** (-S1); NS += r"),
}
py, cert = sys.argv[1], sys.argv[2]; caught = 0
for name, (old, new) in MUTANTS.items():
    assert src.count(old) == 1, name
    f = os.path.join(outdir, f"mut_{name}.py"); open(f, "w").write(src.replace(old, new))
    p = subprocess.run([py, "-I", f, "cscl", cert, "2.3975", "2.4025", "--sound"], capture_output=True, text=True)
    fails = [l for l in p.stdout.splitlines() if ": FAIL" in l]
    ok = p.returncode != 0 and fails
    caught += bool(ok)
    print(f"{name:28} rc={p.returncode} {'CAUGHT by ' + '; '.join(x.split(':')[0].replace('control ', '') for x in fails) if ok else 'NOT CAUGHT'}", flush=True)
print(f"mutants caught: {caught}/{len(MUTANTS)}", "ALL_CAUGHT" if caught == len(MUTANTS) else "SOME_SURVIVE")
sys.exit(0 if caught == len(MUTANTS) else 1)
