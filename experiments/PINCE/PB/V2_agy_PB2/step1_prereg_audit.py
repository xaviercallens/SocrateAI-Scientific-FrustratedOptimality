#!/usr/bin/env python3
"""Independent Verification VR-27 (PB2 Stage X) — Step 1: Preregistration & Protocol Audit.

Checks git tag ancestry, timestamps, SHA-256 integrity of frozen addendum and outputs,
and audits x_complex.py + outputs against ADDENDUM_PB2_X_2026-12-28.md.
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))


def git(*args: str) -> str:
    return subprocess.check_output(["git", "-C", ROOT, *args], text=True).strip()


def sha256_file(relpath: str) -> str:
    h = hashlib.sha256()
    with open(os.path.join(ROOT, relpath), "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    print("=== VR-27 STEP 1: PREREGISTRATION & PROTOCOL DEVIATION AUDIT ===")
    head = git("rev-parse", "HEAD")
    tag_obj = git("rev-parse", "prereg/PINCE-PB2-X")
    tag_commit = git("rev-parse", "prereg/PINCE-PB2-X^{commit}")
    print(f"HEAD commit           : {head}")
    print(f"Tag object            : {tag_obj}")
    print(f"Tag target commit     : {tag_commit}")

    is_anc = subprocess.call(
        ["git", "-C", ROOT, "merge-base", "--is-ancestor", tag_commit, head]
    ) == 0
    print(f"Tag is ancestor of HEAD: {is_anc}")
    assert is_anc, "prereg/PINCE-PB2-X is NOT an ancestor of HEAD!"

    # Check files existing at tag commit
    files_at_tag = git("ls-tree", "-r", "--name-only", tag_commit).splitlines()
    x_complex_at_tag = [f for f in files_at_tag if "x_complex" in f or "RESULT_PB2_X" in f]
    print(f"x_complex / RESULT_PB2_X files at tag commit: {x_complex_at_tag}")
    assert len(x_complex_at_tag) == 0, "Outputs existed at prereg tag!"

    # Commit timeline for PB2 files
    log_lines = git(
        "log",
        "--reverse",
        "--format=%H|%ai|%s",
        f"{tag_commit}~1..HEAD",
        "--",
        "experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md",
        "experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md.sha256",
        "experiments/PINCE/RESULT_PB2_X.md",
        "experiments/PINCE/PB/x_complex*",
    ).splitlines()
    print("\n--- Chronological Commit Timeline Touching PB2 Files ---")
    for line in log_lines:
        chash, cdate, cmsg = line.split("|", 2)
        changed = git("show", "--pretty=", "--name-status", chash, "--",
                      "experiments/PINCE/*PB2*", "experiments/PINCE/PB/x_complex*")
        print(f"{chash[:7]} | {cdate} | {cmsg}")
        for cl in changed.splitlines():
            print(f"    {cl}")

    # Verify ADDENDUM_PB2_X_2026-12-28.md unchanged since tag and matches .sha256
    diff_addendum = git("diff", tag_commit, head, "--",
                        "experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md",
                        "experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md.sha256")
    print(f"\nDiff of ADDENDUM_PB2_X since tag: {'EMPTY (unchanged)' if not diff_addendum else diff_addendum}")
    assert not diff_addendum

    actual_sha = sha256_file("experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md")
    with open(os.path.join(ROOT, "experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md.sha256")) as f:
        recorded_sha = f.read().strip().split()[0]
    print(f"ADDENDUM SHA-256 actual  : {actual_sha}")
    print(f"ADDENDUM SHA-256 recorded: {recorded_sha}")
    assert actual_sha == recorded_sha

    # Inspect all x_complex_* artifacts
    pb_dir = os.path.join(ROOT, "experiments/PINCE/PB")
    xc_files = sorted(f for f in os.listdir(pb_dir) if f.startswith("x_complex"))
    print("\n--- Committed x_complex* Files in experiments/PINCE/PB/ ---")
    for fn in xc_files:
        fp = os.path.join(pb_dir, fn)
        sz = os.path.getsize(fp)
        sh = sha256_file(f"experiments/PINCE/PB/{fn}")
        extra = ""
        if fn.endswith(".json"):
            with open(fp) as jf:
                d = json.load(jf)
            extra = f" -> crystal={d.get('crystal')}, N={d.get('N')}, sigma_C={d.get('sigma_C')}"
        elif fn.endswith(".txt") and sz > 0:
            with open(fp) as tf:
                first = tf.readline().strip()
            extra = f" -> '{first}'"
        elif sz == 0:
            extra = " -> [EMPTY 0-BYTE FILE]"
        print(f"  {fn:42s} | {sz:5d} B | sha256={sh[:12]}...{extra}")

    print("\n=== SUMMARY OF PROTOCOL DEVIATIONS DETECTED ===")
    deviations = [
        ("D1 [MEDIUM]", "experiments/PINCE/PB/x_complex.py:58,68 & RESULT_PB2_X.md:23-24",
         "Negative control A2 was only run on [1.75, 2.40] and only at N=100,000, whereas frozen protocol §2 & §4 "
         "require N in {100,000, 200,000} and sigma >= 1.05 ([1.05, 2.40]). Low sigma near 1.05 is precisely where "
         "Dirichlet truncation errors peak."),
        ("D2 [MINOR]", "experiments/PINCE/PB/x_complex_a2_100000_lo1.05_output.txt:1 & x_complex.py:58-79",
         "Commit 1b77fcd (whose message mentions only VR-26 Hecke) silently patched x_complex.py post-result to accept "
         "argv[3]=LO, added x_complex_a2_100000_output.txt (omitted in 70b0611), and committed an empty 0-byte file "
         "x_complex_a2_100000_lo1.05_output.txt (with no matching _lo1.05.json). Also line 68 still hardcodes "
         "'no zero found on [1.75, 2.40]' even when LO != 1.75."),
        ("D3 [MINOR]", "experiments/PINCE/PB/x_complex.py:42,63",
         "Undisclosed early-exit rule `elif last is not None and sig > last + 0.03: break` aborts the [LO, 2.40] scan "
         "after 4 consecutive grid steps without a zero (not in frozen protocol §2, which specifies scanning [1.75, 2.40] "
         "at step 0.01), and warm-starting prepends [warm] as a 66th start making per-sigma search path-dependent."),
        ("D4 [MINOR]", "experiments/PINCE/PB/x_complex.py:25,41 vs ADDENDUM_PB2_X_2026-12-28.md:16",
         "Protocol §2 defines |F|_ref = sum_{n<=N} |b(n)| n^-sigma (unsmoothed), whereas x_complex.py:41 computes "
         "ref = sum_{n<=N} |b(n)| (1 - n/N)^2 n^-sigma (Riesz-smoothed). Since (1-n/N)^2 < 1, the code uses a strictly "
         "tighter tolerance than written."),
        ("D5 [MINOR]", "experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md:10 vs PREREG_PINCE.md:64 & AGENTS.md:45",
         "PREREG_PINCE.md:64 specified scanning primes <= 29 (10 primes), whereas ADDENDUM_PB2_X froze 12 primes (2..37) "
         "before PB2 computation; preregistration lives in experiments/PINCE/ADDENDUM_PB2_X_2026-12-28.md rather than "
         "program.md (AGENTS.md Rule 5); RESULT_PB2_X.md:13 compares both N against sigma_R(200,000) only; and "
         "x_complex.py:76 formats both lo and hi to 4 decimals (`sigma_C >= 1.8509 (no zero found at 1.8509)`).")
    ]
    for code, loc, desc in deviations:
        print(f"- {code} ({loc}):\n    {desc}")


if __name__ == "__main__":
    main()
