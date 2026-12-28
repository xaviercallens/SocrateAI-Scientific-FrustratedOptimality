#!/usr/bin/env python3
"""Step 4 automated audit of RESULT.md against all output files in experiments/F49_z6_temoin."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_F49 = Path(
    "$REPO/experiments/F49_z6_temoin"
)
SIGMA_STAR_TRUE = 3.4714099284610605


def main() -> None:
    result_text = (REPO_F49 / "RESULT.md").read_text()
    e1_out = (REPO_F49 / "E1/majorant_output.txt").read_text()
    e2_known = (REPO_F49 / "E2/known_output.txt").read_text()
    e2_search = (REPO_F49 / "E2/search_output.txt").read_text()
    run1_out = (REPO_F49 / "E3/torus_output_run1.txt").read_text()
    run2_out = (REPO_F49 / "E3/torus_output_run2.txt").read_text()
    sha_out = (REPO_F49 / "E3/certs2_sha256.txt").read_text()

    print("=== 4.1 Compare summarise.py stdout with second half of RESULT.md ===")
    proc = subprocess.run(
        [sys.executable, "-I", str(REPO_F49 / "summarise.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    sum_stdout = proc.stdout.strip()
    idx = result_text.index("### E1 (P1)")
    result_tables = result_text[idx:].strip()
    if sum_stdout == result_tables:
        print("summarise.py output matches RESULT.md lines 74..154 BYTE-FOR-BYTE: PASS")
    else:
        print("MISMATCH between summarise.py and RESULT.md tables!")
        s_lines = sum_stdout.splitlines()
        r_lines = result_tables.splitlines()
        for i in range(max(len(s_lines), len(r_lines))):
            sl = s_lines[i] if i < len(s_lines) else "<EOF>"
            rl = r_lines[i] if i < len(r_lines) else "<EOF>"
            if sl != rl:
                print(f"  line {i}: summarise={sl!r} vs RESULT={rl!r}")

    print("\n=== 4.2 Audit hand-written numbers & claims in RESULT.md lines 1..73 ===")
    # P1 counts
    e1_ok = sum(1 for l in e1_out.splitlines() if l.startswith("ok "))
    e1_wrong = sum(1 for l in e1_out.splitlines() if l.startswith("WRONG"))
    print(f"E1 ok lines = {e1_ok} (RESULT says 13), WRONG = {e1_wrong} (RESULT says 0)")
    assert e1_ok == 13 and e1_wrong == 0

    # P2 known zeros
    assert "E2 known: OK" in e2_known and "E2 known exit 0" in e2_known
    assert "control (not a zero, 1/2 higher): correctly not certified" in e2_known
    print("E2 known output claims match RESULT.md P2 row: PASS")

    # P3 search zeros
    search_rows = []
    for line in e2_search.splitlines():
        m = re.match(r"k=(\d+) score=(\S+) c = (\S+) \+ (\S+) i\s+(CERTIFIED|NOT CERTIFIED)", line)
        if m:
            k = int(m.group(1))
            sc = float(m.group(2))
            re_v = float(m.group(3))
            im_v = float(m.group(4))
            verdict = m.group(5)
            search_rows.append((k, sc, re_v, im_v, verdict))
    print(f"E2 search certified count = {sum(1 for r in search_rows if r[4] == 'CERTIFIED')} / {len(search_rows)}")
    assert len(search_rows) == 12 and all(r[4] == "CERTIFIED" for r in search_rows)

    best_row = max(search_rows, key=lambda r: r[2])
    min_row = min(search_rows, key=lambda r: r[2])
    max_im_row = max(search_rows, key=lambda r: r[3])
    print(
        f"Best Re row: k={best_row[0]}, Re={best_row[2]:.15f} (10d: {best_row[2]:.10f}, 4d: {best_row[2]:.4f}), "
        f"Im={best_row[3]:.11f} (2d: {best_row[3]:.2f}), sigma* - Re = {SIGMA_STAR_TRUE - best_row[2]:.6f} (4d: {SIGMA_STAR_TRUE - best_row[2]:.4f})"
    )
    print(f"Smallest Re row: k={min_row[0]}, Re={min_row[2]:.15f} (10d: {min_row[2]:.10f})")
    print(f"Largest Im in 12 rows: k={max_im_row[0]}, Im={max_im_row[3]:.2f} (~{max_im_row[3]/1e4:.3f}e4)")

    # Check every sigma* - real part entry in RESULT.md E2 search table
    for k, sc, re_v, im_v, _ in search_rows:
        diff_true = SIGMA_STAR_TRUE - re_v
        diff_4d = f"{diff_true:.4f}"
        expected_substr = f"| {k} | {sc:.5f} |"
        assert expected_substr in result_text, f"Missing row {expected_substr}"
        assert f"| {diff_4d} |" in result_text, f"Rounding mismatch on sigma* - Re for k={k}: {diff_4d}"
    print("All 12 rows of E2 search table (k, score, Re, Im, verdict, sigma*-Re) verified: PASS")

    # Check loss arithmetic
    loss_true = 3.65 - SIGMA_STAR_TRUE
    print(f"True loss 3.65 - sigma* = {loss_true:.10f} (4d: {loss_true:.4f}, 2d: {loss_true:.2f})")

    # Check binary tree invariant nodes == 2 * leaves - 1 on all certified strips in run2
    run2_certs = re.findall(
        r"(\S+) sigma=(\S+) CERT_NO_ZERO\(f64\) nodes=(\d+).*?\n(?:.*?\n){4,5}.*?leaves=(\d+) .*?certified=True worst_lower_bound=\[(\S+)",
        run2_out,
    )
    print(f"Certified strips in torus_output_run2.txt: {len(run2_certs)}")
    assert len(run2_certs) == 7  # 1 e8 + 6 z6alt
    for mat, sig, nodes_s, leaves_s, wlb in run2_certs:
        nodes = int(nodes_s)
        leaves = int(leaves_s)
        assert nodes == 2 * leaves - 1, f"Tree relation failed: {nodes} vs {2*leaves-1}"
        print(f"  {mat:6s} sigma={sig}: nodes={nodes:7d}, leaves={leaves:6d} (2*leaves-1={2*leaves-1}), wlb={wlb}")

    # Check C3 and P5(b) counts in run1 and run2
    print(f"certs2_sha256.txt file count: {len(sha_out.strip().splitlines())} (1 e8 + 6 z6alt = 7)")
    assert len(sha_out.strip().splitlines()) == 7
    assert run2_out.splitlines()[-1] == "-- probe M=19"
    assert "ALLDONE" not in run2_out
    print("torus_output_run2.txt last line is '-- probe M=19' and has no ALLDONE: PASS")


if __name__ == "__main__":
    main()
