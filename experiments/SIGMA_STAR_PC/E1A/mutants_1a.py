"""SIGMA-PC 1A copy of the F42 mutant gate (checker check_cert_1a.py, material nacl, dry strip [2.250, 2.260]).
F42 mutant gate (addenda 2-3). Tests run against a checker:
  T1: --sound on the dry certificate (sigma 2.40, outside the claimed strips) must pass (exit 0);
  T2: normal mode on a crafted certificate (the dry tree with one deep sibling moved to another axis: Kraft 1,
      prefix-free, not a cover) must fail C1 (exit 2).
The unmodified checker must satisfy T1 and T2. Each unsound mutant must violate T1 or T2 (caught).
Usage: python3 -I mutants.py <python> <dry cert>"""
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, "check_cert_1a.py")).read()
outdir = os.path.join(here, "..", "M1"); os.makedirs(outdir, exist_ok=True)   # addendum a1 (VR-31 D1): three levels below the repo root, so that the mutants find repro/
py, cert = sys.argv[1], sys.argv[2]
# crafted non-covering certificate: change the axis of the deepest leaf's last symbol, keep its side
c = json.load(open(cert)); L = c["leaves"]; i = max(range(len(L)), key=lambda k: len(L[k]))
e = L[i][-1]; j, side = e // 2, e % 2; L[i] = L[i][:-1] + [2 * ((j + 1) % c["dim"]) + side]
crafted = os.path.join(outdir, "crafted_noncover.json"); json.dump(c, open(crafted, "w"))
MUTANTS = {
    "drop_quadratic_remainder": ("lb2 = u_r * re + u_i * im - lin - quad / 2", "lb2 = u_r * re + u_i * im - lin"),
    "plus_linear_term": ("lb2 = u_r * re + u_i * im - lin - quad / 2", "lb2 = u_r * re + u_i * im + lin - quad / 2"),
    "drop_first_order_variation": ("    lb1 = (re * re + im * im).sqrt() - var", "    lb1 = (re * re + im * im).sqrt()"),
    "E_not_added_to_slack": ("            slack += e; E_term += e", "            E_term += e"),
    "E_zero": ("e = abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * HW", "e = arb(0) * HW"),
    "nonsmooth_dropped": ("r = abs(a[n]) * arb(n) ** (-S1); slack += r; NS += r", "r = abs(a[n]) * arb(n) ** (-S1); NS += r"),
    "nonsmooth_zeroed": ("r = abs(a[n]) * arb(n) ** (-S1); slack += r; NS += r", "r = arb(0); slack += r; NS += r"),
    "tail_halved": ("    return (R / (R - H)) ** (2 * s) * 4 * arb.pi() * (R - H) ** (3 - 2 * s) / (2 * s - 3)",
                    "    return (R / (R - H)) ** (2 * s) * 2 * arb.pi() * (R - H) ** (3 - 2 * s) / (2 * s - 3)"),
    "partition_bypassed": ("    partition = is_partition(leaves, d)", "    partition = True"),
}
def run(f, crt, mode):
    p = subprocess.run([py, "-I", f, "nacl", crt, "2.250", "2.260"] + ([mode] if mode else []), capture_output=True, text=True)
    return p.returncode, [l.split(":")[0].replace("control ", "") for l in p.stdout.splitlines() if ": FAIL" in l]
base = os.path.join(here, "check_cert_1a.py")
r1, f1 = run(base, cert, "--sound"); r2, f2 = run(base, crafted, "")
base_ok = r1 == 0 and r2 == 2 and "C1_complete_tree" in f2
print(f"baseline: T1 rc={r1} {f1}  T2 rc={r2} {f2}  ->", "OK" if base_ok else "BASELINE FAILS", flush=True)
caught = 0
for name, (old, new) in MUTANTS.items():
    assert src.count(old) == 1, name
    f = os.path.join(outdir, f"mut_{name}.py"); open(f, "w").write(src.replace(old, new))
    r1, f1 = run(f, cert, "--sound")
    why = f"T1 rc={r1} FAIL {f1}" if (r1 == 2 and f1) else None   # a1 (D1): only a named control failure counts; a crash is not a catch
    if r1 not in (0, 2) or (r1 == 2 and not f1): print(f"{name:28} CRASHED (rc={r1})", flush=True); continue
    if why is None:
        r2, f2 = run(f, crafted, "")
        if r2 != 2 or "C1_complete_tree" not in f2: why = f"T2 rc={r2} {f2}: crafted non-cover not rejected by C1"   # a1 (D2)
    caught += why is not None
    print(f"{name:28} {'CAUGHT (' + why + ')' if why else 'NOT CAUGHT'}", flush=True)
print(f"mutants caught: {caught}/{len(MUTANTS)}", "ALL_CAUGHT" if caught == len(MUTANTS) and base_ok else "GATE_FAILS")
sys.exit(0 if caught == len(MUTANTS) and base_ok else 1)
