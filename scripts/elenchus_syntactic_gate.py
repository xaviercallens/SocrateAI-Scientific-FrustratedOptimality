#!/usr/bin/env python3
"""Syntactic wind-egg gate: runs the Elenchus seed detector on every tracked .lean file.

The detector is tools/elenchus_check.py of SocrateAI-Scientific-Elenchus (MIT), fetched at a pinned commit and
checked by sha256 in the workflow. This wrapper adds a baseline and a planted control. It can say no; it cannot say
yes: only the SYNTACTIC layer runs here (a predicate defined as True, a theorem whose conclusion is True or a
conjunction of its own hypotheses). The axiom footprint (`sorryAx`, extra axioms) is NOT read by this gate: that
needs `lean` and is the job of the Lean workflows. A green run means "no new syntactic finding", nothing more.

usage: elenchus_syntactic_gate.py DETECTOR.py BASELINE.json
exit 0: findings == baseline, control detected.   exit 1: new finding, stale baseline entry, or control missed.
"""
import json
import os
import subprocess
import sys
import tempfile

CONTROL = """def plantedPredicate (n : Nat) : Prop := True

theorem planted_claim (n : Nat) : plantedPredicate n := by
  trivial
"""


def run(detector, paths, cwd=None):
    out = []
    for i in range(0, len(paths), 200):
        p = subprocess.run([sys.executable, "-I", detector, "--json", *paths[i:i + 200]], capture_output=True,
                           text=True, cwd=cwd)
        out.extend(json.loads(p.stdout)["findings"])
    return out


def main():
    detector, baseline_path = os.path.abspath(sys.argv[1]), sys.argv[2]
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "Planted.lean"), "w") as f:
            f.write(CONTROL)
        got = {x["code"] for x in run(detector, ["Planted.lean"], cwd=d)}
    if not {"VACUOUS_DEF", "VACUOUS_THEOREM"} <= got:
        print(f"CONTROL MISSED: the planted wind-egg gave {sorted(got)}. The gate proves nothing; failing.")
        return 1
    files = subprocess.run(["git", "ls-files", "*.lean"], capture_output=True, text=True, check=True).stdout.split("\n")
    files = [f for f in files if f and "/.lake/" not in f]
    found = {(x["code"], x["path"], x["name"]) for x in run(detector, files)}
    base = json.load(open(baseline_path))["known"]
    known = {(b["code"], b["path"], b["name"]) for b in base}
    new, stale = sorted(found - known), sorted(known - found)
    print(f"SYNTACTIC LAYER ONLY: {len(files)} .lean files read as text; axiom footprint NOT read by this gate.")
    print(f"control: planted wind-egg detected. findings: {len(found)}; baseline: {len(known)}.")
    for c, p, n in new:
        print(f"NEW      {c:20} {p}  {n}")
    for c, p, n in stale:
        print(f"STALE    {c:20} {p}  {n}   (in the baseline, no longer found: remove the entry)")
    return 1 if (new or stale) else 0


if __name__ == "__main__":
    sys.exit(main())
