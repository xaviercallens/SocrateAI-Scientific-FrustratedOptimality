"""Assertion audit of computations/CP-T01/check.js (the repository file is only read; every run uses a temporary copy).

For each single edit of a quantity the checker asserts, the edited checker must fail AT AN ok(...) CALL SITE, or change the
counters it logs. Every ok() in CP-T01 throws the same message, so the failing site is identified by the line number of the
first stack frame inside the temporary file, not by the message text.

Classification of a run:
  ASSERT line N   exit != 0, "check failed" raised, innermost check.js frame at line N
  COUNTERS        exit 0 and the logged counters differ from computations/CP-T01/output.json. The temporary copy logs each
                  counter as (name, JavaScript typeof, decimal string): a counter that is not a "number" written as a plain
                  non-negative integer, a missing counter and an extra key all count as a difference.
  SURVIVED        exit 0 and identical counters
  PROCESS ERROR   anything else (SyntaxError, TypeError, RangeError, timeout): the edit itself is broken, not caught
The script exits 1 if an anchor does not occur exactly once (a skipped edit), if any run is a PROCESS ERROR, or if an edit
whose declared expectation is "caught" survives. Only applied edits are counted. No CPU affinity is set.
Three further edits (CONTROLS) change only the logged object (a fractional counter, a BigInt counter, an extra key): they test
the comparison itself and must be classified COUNTERS; they are not counted among the 18 edits of the checker.
Usage: REPO=<repository root> python3 -I assertion_audit.py        (Python standard library, node on PATH)"""
import json, os, pathlib, re, subprocess, sys, tempfile

REPO = pathlib.Path(os.environ.get("REPO", "."))
SRC = (REPO / "computations/CP-T01/check.js").read_text()
REF = json.loads((REPO / "computations/CP-T01/output.json").read_text())
OK_LINES = [i + 1 for i, l in enumerate(SRC.splitlines()) if re.search(r"(?<![A-Za-z_])ok\(", l) and "function ok" not in l]


def strict_eq(a, b):
    if type(a) is not type(b): return False
    if isinstance(a, dict): return a.keys() == b.keys() and all(strict_eq(a[k], b[k]) for k in a)
    return a == b


CALL = "check(console.log);"
HOOK = "check(o=>console.log(JSON.stringify(Object.entries(o).map(([k,v])=>[k,typeof v,String(v)]))));"
assert SRC.count(CALL) == 1, "call site of check() not found exactly once"


def counters(stdout):
    """Logged counters as {name: int}, or {name: "<typeof>:<text>"} for anything that is not a plain integer Number."""
    return {k: (int(v) if t == "number" and re.fullmatch(r"\d+", v) else "%s:%s" % (t, v)) for k, t, v in json.loads(stdout)}


def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "check.js"); open(p, "w").write(text.replace(CALL, HOOK))
        try: r = subprocess.run(["node", p], capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired: return "PROCESS ERROR", "timeout"
        if r.returncode == 0:
            try: got = counters(r.stdout)
            except (ValueError, TypeError) as e: return "PROCESS ERROR", ("unreadable log: %s" % e)[:80]
            return ("SURVIVED", "") if strict_eq(got, REF) else ("COUNTERS", ", ".join("%s %s->%s" % (k, REF.get(k), got.get(k)) for k in sorted(set(REF) | set(got)) if not (k in REF and k in got and strict_eq(REF[k], got[k]))))
        if "Error: check failed" in r.stderr:
            frames = [int(m.group(1)) for m in re.finditer(re.escape(p) + r":(\d+):\d+", r.stderr)]
            sites = [n for n in frames if n in OK_LINES]
            if sites: return "ASSERT", "line %d" % sites[0]
        first = next((l.strip() for l in r.stderr.splitlines() if "Error" in l), "(no error line)")
        return "PROCESS ERROR", first[:80]


# (name, anchor, replacement, expectation): "caught" = must be ASSERT or COUNTERS; "survive" = documented blind spot
EDITS = [
    ("carry: floor -> ceil",                   "N*Math.floor((s+t)/N)", "N*Math.ceil((s+t)/N)", "caught"),
    ("carry: u uses k-l instead of k+l",       "u=mod(D*a*(k+l),N)", "u=mod(D*a*(k-l),N)", "caught"),
    ("profile: running gcd drops D",           "gcd(gs,D*a)", "gcd(gs,a)", "caught"),
    ("profile: separate uses min not max",     "sep+Math.max(...sets[a])", "sep+Math.min(...sets[a])", "caught"),
    ("profile: g = gcd(N, D+1)",               "const g=gcd(N,D);", "const g=gcd(N,D+1);", "caught"),
    ("coefficients: residue c shifted by 1",   "c=ua%BigInt(p)", "c=(ua+1n)%BigInt(p)", "caught"),
    ("coefficients: steepest slope reversed",  "v*rd<rn*(N-i)", "v*rd>rn*(N-i)", "caught"),
    # The next two were first declared "caught" and survived; the reason is arithmetic, see README: line 40 bounds p-adic
    # valuations, and the bound follows from the valuations of the b_i alone, whatever unit or integer multiplies each term.
    ("coefficients: recursion sign",           "lam.push(-b.reduce(", "lam.push(b.reduce(", "survive"),
    ("coefficients: every term scaled by 5",   "v+bi*lam[s-N+i]", "v+5n*bi*lam[s-N+i]", "survive"),
    ("coefficients: line-37 bound made strict",  "rn*N>=rd", "rn*N>rd", "caught"),
    ("coefficients: bound shifted s-N+2",      "v*rd>=rn*(s-N+1)", "v*rd>=rn*(s-N+2)", "caught"),
    ("fourier: reduction adds instead",        "hist[k-phi+z*N/p]-=h", "hist[k-phi+z*N/p]+=h", "caught"),
    ("fourier: sign of the c term",            "-a*i-b*j+c*mod(i+j,N)", "-a*i-b*j-c*mod(i+j,N)", "caught"),
    ("phases: base 1+p -> 1+p^2",              "(1n+P)**BigInt(2*a)", "(1n+P*P)**BigInt(2*a)", "caught"),
    ("phases: exponent 2a -> p*a",             "BigInt(2*a)%p2", "BigInt(p*a)%p2", "caught"),
    ("sampling: modulus 25 dropped (unasserted)", "[2,3,4,5,8,9,16,25]", "[2,3,4,5,8,9,16]", "caught"),
    ("diversity control: units 1,2,1,1,1",     "[1,2,1+p,1+p*p,2*p+1]", "[1,2,1,1,1]", "survive"),
    ("diversity control: all units u0 = 1",    "[1,2,1+p,1+p*p,2*p+1]", "[1,1,1,1,1]", "caught"),
]

LOG = "log({profiles,carries,coefficients,fourier,phases});"
CONTROLS = [
    ("control: a counter made fractional",   LOG, "log({profiles:profiles+0.5,carries,coefficients,fourier,phases});"),
    ("control: a counter made a BigInt",     LOG, "log({profiles:BigInt(profiles),carries,coefficients,fourier,phases});"),
    ("control: an extra key in the log",     LOG, "log({profiles,carries,coefficients,fourier,phases,extra:1});"),
]

status, detail = run(SRC)
print("ok() call sites at lines:", OK_LINES)
print("baseline:", status, detail or "counters identical to output.json (names, JavaScript types, values)")
if status != "SURVIVED": print("ABORT: baseline does not reproduce output.json"); sys.exit(2)
bad = 0; applied = 0
for name, old, new, expect in EDITS:
    n = SRC.count(old)
    if n != 1: print("%-44s SKIPPED (anchor occurs %d times)" % (name, n)); bad += 1; continue
    applied += 1; status, detail = run(SRC.replace(old, new))
    good = (status in ("ASSERT", "COUNTERS")) if expect == "caught" else (status == "SURVIVED")
    if status == "PROCESS ERROR" or not good: bad += 1
    print("%-44s %-13s %-34s expected %-7s %s" % (name, status, detail, expect, "as expected" if good and status != "PROCESS ERROR" else "UNEXPECTED"))
print("\n%d edits applied, %d unexpected outcome(s)" % (applied, bad))
cbad = 0
for name, old, new in CONTROLS:
    assert SRC.count(old) == 1, "log anchor not unique"
    status, detail = run(SRC.replace(old, new)); good = status == "COUNTERS"; cbad += not good
    print("%-44s %-13s %-34s expected COUNTERS %s" % (name, status, detail, "as expected" if good else "UNEXPECTED"))
print("%d comparison controls, %d unexpected outcome(s)" % (len(CONTROLS), cbad)); bad += cbad
sys.exit(1 if bad else 0)
