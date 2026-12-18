#!/usr/bin/env python3
"""Mutation tests of the reproduction harness (LL-16). Each planted falsification of the 17 Dec 2026 audit
(Antigravity / Gemini) must be caught; the untouched files must pass. Runs in seconds, no Lean, no Arb.

  python3 -I repro/test_controls.py
"""
import copy, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controls  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F1 = os.path.join(ROOT, "experiments/F1_leech_zeros")
results = []


def expect(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def load(n):
    return json.load(open(os.path.join(F1, n)))

# ---------- certificates (D1, D2a) ----------
for n in ("certificate.json", "certificate_1000.json", "certificate_dominance.json"):
    c = load(n)
    expect(f"control: archived {n} passes", controls.compare_certificate(copy.deepcopy(c), c)[0])

c = load("certificate_1000.json")
m = copy.deepcopy(c); m["boxes"][45]["re_lower_bound"] = 13.4
expect("mutant: re_lower_bound 13.4 on box #45 rejected", not controls.compare_certificate(m, c)[0])
m = copy.deepcopy(c); m["boxes"][45]["re_lower_bound"] = 12.6864
expect("mutant D1: printed bound 12.6864 (rounded up) rejected", not controls.compare_certificate(m, c)[0])
m = copy.deepcopy(c); m["boxes"][3]["winding"] = "FALSIFIED_WINDING"
expect("mutant: falsified winding rejected", not controls.compare_certificate(m, c)[0])
m = copy.deepcopy(c); m["boxes"][3]["winding"] = "[2.0000000000 +/- 4.00e-12]"
expect("mutant: winding 2 rejected", not controls.compare_certificate(m, c)[0])
m = copy.deepcopy(c); m["boxes"][7] = copy.deepcopy(m["boxes"][6])
expect("mutant: duplicated box rejected", not controls.compare_certificate(m, c)[0])
m = copy.deepcopy(c); m["boxes"][0]["certified_exactly_one_zero"] = False
expect("mutant: uncertified box rejected", not controls.compare_certificate(m, c)[0])
m = copy.deepcopy(c); m["boxes"][0]["center"][0] = "12.005"
expect("mutant: square crossing Re s = 12 rejected", not controls.compare_certificate(m, c)[0])

d = load("certificate_dominance.json")
m = copy.deepcopy(d); m["results"][0]["margin"] = "999999.0 (FALSIFIED)"
try:
    ok = controls.compare_certificate(m, d)[0]
except Exception:
    ok = False
expect("mutant: falsified margin rejected", not ok)
m = copy.deepcopy(d); m["results"][0]["margin"] = "[-0.0012 +/- 5e-16]"
expect("mutant: negative margin rejected", not controls.compare_certificate(m, d)[0])

# ---------- script output (D2b) ----------
expect("control: a clean OK line passes", controls.exact_line("T 1 2\n5 4830 1\nOK\n", "OK"))
expect("mutant: 'EVERYTHING FAILED - NOT OK' rejected", not controls.exact_line("EVERYTHING FAILED - NOT OK\n", "OK"))
expect("mutant: 'NOT OK' alone rejected", not controls.exact_line("NOT OK\n", "OK"))
expect("control: Krawczyk summary passes", controls.exact_line("0 OK |K-c|/r=1e-3\nALL OK 51 / 51\n", "ALL OK 51 / 51"))
expect("mutant: 'SOME FAIL 50 / 51' rejected", not controls.exact_line("SOME FAIL 50 / 51\n", "ALL OK 51 / 51"))

# ---------- Lean disks (D2c) ----------
src = open(os.path.join(ROOT, "lean/FrustratedOptimality/LeechZeros51.lean"), encoding="utf-8").read()
body = src.split("def boxes", 1)[1].split(":=", 1)[1].split("]", 1)[0]
boxes = [tuple(int(v) for v in b) for b in re.findall(r"\((\d+), (\d+), (\d+), (\d+)\)", body)]
pinned = open(os.path.join(ROOT, "repro/LEAN_BOXES_SHA256")).read().split()[0]
expect("control: the 51 Lean disks pass geometry and the pinned hash",
       not controls.disk_errors(boxes, 12, 51) and controls.boxes_sha256(boxes) == pinned)
m = list(boxes); A, B, D, Rd = m[0]; m[0] = (A, B, D, 12363)
expect("mutant: disk #0 radius doubled (Rd 24727 -> 12363) rejected by the pinned hash", controls.boxes_sha256(m) != pinned)
expect("mutant: 51 copies of disk #0 rejected", controls.disk_errors([boxes[0]] * 51, 12, 51))
expect("mutant: 50 disks rejected", controls.disk_errors(boxes[:50], 12, 51))
far = (boxes[0][0], boxes[0][1], boxes[0][2], 2)        # radius 1/2: crosses Re s = 12
expect("mutant: disk crossing Re s = 12 rejected", controls.disk_errors([far] + boxes[1:], 12, 51))

# ---------- Lean sources and axioms (D3) ----------
lz = open(os.path.join(ROOT, "lean/FrustratedOptimality/LeechZeros.lean"), encoding="utf-8").read()
expect("control: LeechZeros.lean is clean", not controls.source_errors("LeechZeros", lz))
mut = lz + "\naxiom redteam_bogus_axiom : False\ntheorem redteam_bogus_sorry : False := by sorry\n"
expect("mutant L1: appended axiom and sorry rejected", len(controls.source_errors("LeechZeros", mut)) == 2)
expect("control: 'sorry' inside a comment or string ignored",
       not controls.source_errors("x", '/- sorry /- nested axiom -/ -/\n-- admit\ndef s := "sorry"\n'))
expect("mutant: native_decide rejected", controls.source_errors("x", "theorem t : 2 + 2 = 4 := by native_decide\n"))

ok_out = "'FrustratedOptimality.T' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
expect("control: clean #print axioms answer passes", not controls.axioms_errors(["T"], ok_out))
dup = "'FrustratedOptimality.T' depends on axioms: [propext, sorryAx]\n" + ok_out
expect("mutant: sorryAx line hidden by a later clean line rejected", controls.axioms_errors(["T"], dup))
expect("mutant: missing answer rejected", controls.axioms_errors(["T", "U"], ok_out))
expect("mutant: empty audit file rejected", controls.axioms_errors([], ok_out))

bad = [n for n, ok in results if not ok]
print(f"RESULT: {len(results) - len(bad)}/{len(results)} checks behave as expected" + ("" if not bad else " — FAILED: " + "; ".join(bad)))
sys.exit(1 if bad else 0)
