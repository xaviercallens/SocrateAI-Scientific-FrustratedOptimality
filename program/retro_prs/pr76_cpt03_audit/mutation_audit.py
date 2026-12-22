"""Mutation audit of the upstream exact checker computations/CP-T03/check.js (read-only on the upstream clone).
For each mutation of a quantity the file asserts, the checker must either throw or produce different counters.
A mutant that survives with identical counters marks an assertion that does not discriminate.
Comparison with output.json is type-strict (int vs bool vs float all distinguished)."""
import json, subprocess, sys, tempfile, os, pathlib
UP = pathlib.Path(os.environ.get("REPO", "."))
SRC = (UP / "computations/CP-T03/check.js").read_text()
REF = json.loads((UP / "computations/CP-T03/output.json").read_text())

def strict_eq(a, b):
    if type(a) is not type(b): return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(strict_eq(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(strict_eq(x, y) for x, y in zip(a, b))
    return a == b

def run(text):
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(text); p = f.name
    try:
        r = subprocess.run(["taskset", "-c", "2", "nice", "-n", "19", "node", p],
                           capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            # the assertion text is on the "Error: ..." line, not on node's trailing version banner
            lines = [l.strip() for l in r.stderr.splitlines() if "Error:" in l]
            msg = lines[0] if lines else "(no Error line)"
            return "THREW", msg.split("Error:", 1)[-1].strip()[:70]
        return "RAN", r.stdout.strip()
    finally:
        os.unlink(p)

MUTANTS = [
    ("valuation relation 10->11",      "ok((10*a+4*b-2)%M===0", "ok((11*a+4*b-2)%M===0"),
    ("valuation relation -2->-3",      "ok((10*a+4*b-2)%M===0", "ok((10*a+4*b-3)%M===0"),
    ("grading vector Ds 2->3",         "Ds=[10,4,2]", "Ds=[10,4,3]"),
    ("unit u3 third entry -M -> -M+1", "us=[e1,e2,[a,b,-M]]", "us=[e1,e2,[a,b,-M+1]]"),
    ("top() swaps a and b",            "const top=(t,N)=>[mod(t[0]+a*t[2],N),mod(t[1]+b*t[2],N)]",
                                       "const top=(t,N)=>[mod(t[0]+b*t[2],N),mod(t[1]+a*t[2],N)]"),
    ("c() shifts last entry by 1",     "return [-h[0],-h[1],(M/N)*t[2]]", "return [-h[0],-h[1],(M/N)*t[2]+1]"),
    ("c() drops a sign",               "return [-h[0],-h[1],(M/N)*t[2]]", "return [h[0],-h[1],(M/N)*t[2]]"),
    ("Bareiss minus -> plus",          "const v=pivot*A[j][k]-A[j][i]*A[i][k]", "const v=pivot*A[j][k]+A[j][i]*A[i][k]"),
    ("fiber count M*M*L -> M*M*L+1",   "ok(counts.size===M*M*L", "ok(counts.size===M*M*L+1"),
    ("cotangent e = a-t -> a-t+1",     "e=Math.max(0,a-t)", "e=Math.max(0,a-t+1)"),
    ("depth ceil -> floor",            "ord=Math.max(0,Math.ceil((d-v)/M))", "ord=Math.max(0,Math.floor((d-v)/M))"),
    ("Bockstein R uses G instead of G-1", "const R=M*N2-(G-1)*v", "const R=M*N2-G*v"),
    ("centre digit bound 2|c|<=B -> <B", "ok(2n*(c<0n?-c:c)<=BB", "ok(2n*(c<0n?-c:c)<BB"),
    ("weighted norm C2 max -> min",    "15n*AA*AA>10n*BB*BB?15n*AA*AA:10n*BB*BB", "15n*AA*AA>10n*BB*BB?10n*BB*BB:15n*AA*AA"),
    ("square family gcd 2 -> 1",       'ok(gcd(a-b,a+b)===2', 'ok(gcd(a-b,a+b)===1'),
    ("sampling 3200 -> 3100 (not asserted)", "j<3200", "j<3100"),
]

st, out = run(SRC)
print("baseline:", st)
base_ok = st == "RAN" and strict_eq(json.loads(out), REF)
print("baseline reproduces output.json (type-strict):", base_ok)
if not base_ok:
    print("ABORT: baseline does not match"); sys.exit(2)
survived = 0
for name, old, new in MUTANTS:
    if SRC.count(old) != 1:
        print("%-42s SKIPPED (anchor occurs %d times)" % (name, SRC.count(old))); continue
    st, out = run(SRC.replace(old, new))
    if st == "THREW":
        verdict = "caught (assertion threw: %s)" % out
    else:
        try: same = strict_eq(json.loads(out), REF)
        except Exception: same = False
        verdict = "SURVIVED (identical counters)" if same else "caught (counters differ)"
        if same: survived += 1
    print("%-42s %s" % (name, verdict), flush=True)
print("\n%d of %d mutants survived" % (survived, len(MUTANTS)))
