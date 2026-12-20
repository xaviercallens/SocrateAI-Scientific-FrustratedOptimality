"""F41 addendum-1 mutant gate: each unsound mutant of dom_diamond_v2.py must end with exit 2 (NO VERDICT)
and must not write a results file. Usage: python3 -I mutants_f41.py <python with flint>"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, "dom_diamond_v3.py")).read()
out = os.path.join(here, "..", "M1"); os.makedirs(out, exist_ok=True)
M = {
    "tail_dropped_from_margin": ("for n, k in items[1:]), arb(0)) + tail_d(s)", "for n, k in items[1:]), arb(0))"),
    "tail_without_4_power": ("for n, k in items[1:]), arb(0)) + tail_d(s)", "for n, k in items[1:]), arb(0)) + tail3(s)"),
    # addendum 2: tail/2 is a sound weakening (tail_upper_check.py); tail/20 is unsound (below C5's lower bound at 2.2)
    "tail_div20": ("def tail_d(s): return arb(4) ** s * tail3(s)", "def tail_d(s): return arb(4) ** s * tail3(s) / 20"),
    "tail_div15": ("def tail_d(s): return arb(4) ** s * tail3(s)", "def tail_d(s): return arb(4) ** s * tail3(s) / 15"),   # addendum 3 (verifier's mutant)
    "wrong_lattice": ("ok = (pa == 0 and pb == 0 and pc == 0 and (a + b + c) % 4 == 0) or (pa == 1 and pb == 1 and pc == 1 and (a + b + c) % 4 == 3)",
                      "ok = (pa == pb == pc)"),
}
caught = 0
for name, (a, b) in M.items():
    assert src.count(a) == 1, name
    d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, "dom_diamond_v3.py")
    open(f, "w").write(src.replace(a, b).replace('sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))',
                                                 'sys.path.insert(0, %r)' % os.path.abspath(os.path.join(here, "..", "..", "..", "repro"))))
    p = subprocess.run([sys.argv[1], "-I", f], capture_output=True, text=True)
    wrote = os.path.exists(os.path.join(d, "dom_diamond_v3_results.json"))
    ok = p.returncode == 2 and not wrote
    caught += ok
    fails = [l.split(":")[0] for l in p.stdout.splitlines() if ": FAIL" in l]
    print(f"{name:26} rc={p.returncode} wrote={wrote} {fails} ->", "CAUGHT" if ok else "NOT CAUGHT", flush=True)
print(f"caught {caught}/{len(M)}", "ALL_CAUGHT" if caught == len(M) else "GATE_FAILS"); sys.exit(0 if caught == len(M) else 1)
