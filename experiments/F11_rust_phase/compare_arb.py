"""F11 Stage E controls: Rust energies (runs/ref.jsonl, Tier X) against Arb (arbtheta.py of F9-H2, 300 bits, enclosed
tails, Tier B), Rust Hessian spectra against the certified Hessians of F9-H2 it05_hessian.json, Rust a_c against the
certified bracket of F9-H2 Theorem B. Kill E: any relative energy difference > 1e-10.
Run: taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I compare_arb.py runs/ref.jsonl runs/ac.jsonl"""
import sys, os, json
H2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "F9_frontier", "H2")
sys.path.insert(0, H2)
from flint import arb
import arbtheta as T

ref = [json.loads(l) for l in open(sys.argv[1])]
ac = [json.loads(l) for l in open(sys.argv[2])]
FB = {"FCC": ("FCC", "BCC"), "BCC": ("BCC", "FCC"), "mcc": ("mcc", "mcc")}
worstE = worstV = 0.0
rows = []
for r in ref:
    if r["kind"] == "two_scale":
        a = arb(r["a"])  # exact binary value of the float used by Rust
        L, Ld = FB[r["lat"]]
        V = T.theta_m1(a, *T.LAT[L]) + T.theta_m1(a, *T.LAT[Ld])          # T_a(L) - 2
        E = V + 1 - a ** arb(-1.5)
        key = f"a={r['a']}"
    else:
        al = arb(r["alpha"]); L = r["lat"]
        E = T.theta_m1(al, *T.LAT[L])                                       # sum over x != 0 of e^{-pi alpha |x|^2}
        V = E if r["alpha"] >= 1 else E - (al ** arb(-1.5) - 1)
        key = f"single alpha={r['alpha']}"
    dE = float(abs((arb(r["E"]) - E) / E).upper()); dV = float(abs((arb(r["V"]) - V) / V).upper())
    worstE = max(worstE, dE); worstV = max(worstV, dV)
    rows.append((key, r["lat"], float(E.mid()), dE, float(V.mid()), dV))
print("| case | lattice | E (Arb, rounded) | rel. diff E | V = lattice part (Arb, rounded) | rel. diff V |")
print("|---|---|---|---|---|---|")
for k, l, E, dE, V, dV in rows:
    print(f"| {k} | {l} | {E:.15e} | {dE:.1e} | {V:.15e} | {dV:.1e} |")
print(f"\nmax relative difference: E {worstE:.2e}, V {worstV:.2e}; KILL E (> 1e-10): {'TRIGGERED' if max(worstE, worstV) > 1e-10 else 'not triggered'}")

hj = json.load(open(os.path.join(H2, "it05_hessian.json")))
worstH = 0.0
print("\n| lattice, a | Rust eigenvalues of Hess V / V | Arb (it05, certified Hessian, rounded) | max rel. diff |")
print("|---|---|---|---|")
for r in ref:
    if r["kind"] != "two_scale": continue
    k = f"{r['lat']}_{r['a']:g}" if r["a"] != 1.327 else f"{r['lat']}_1.327"
    if k not in hj: continue
    A = sorted(hj[k]["diag"]); R = sorted(r["hess_over_V"])
    d = max(abs(x - y) / max(abs(y), 1e-300) for x, y in zip(R, A)); worstH = max(worstH, d)
    print(f"| {r['lat']}, {r['a']} | {', '.join(f'{x:.10g}' for x in R)} | {', '.join(f'{x:.10g}' for x in A)} | {d:.1e} |")
print(f"\nmax relative Hessian-eigenvalue difference: {worstH:.2e}")

lo = arb("10.74452094275914230141521001577962643713392"); hi = arb("10.74452094275914230141521001577962643713400")
acr = [x for x in ac if x["kind"] == "a_c"][0]
mid = arb(acr["mid"])
err = max(abs(mid - lo), abs(mid - hi))
print(f"\nMETRIC E: a_c(Rust) = {acr['mid']!r} (bracket [{acr['lo']!r}, {acr['hi']!r}]); certified a_c in [{lo.str(30)}, {hi.str(30)}]")
print(f"|a_c(Rust) - a_c(Arb)| <= {float(err.upper()):.3e}  (target 1e-9: {'MET' if err < arb('1e-9') else 'NOT MET'})")
sc = [x for x in ac if x["kind"] == "sign_scan"][0]
print(f"sign scan: {sc['positive']} positive of 580 grid points a = 1.05..30, sign changes at {sc['sign_changes_at']} (F9-H2 it02: 386 of 581 positive incl. a=1 negative, first positive grid point 10.75)")
