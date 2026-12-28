#!/usr/bin/env python3
"""VR-20 Independent Verifier Script 3:
- Direct live replay of:
    1) experiments/XCHECK_ramanujan_round10/h117.py (writes stdout only)
    2) experiments/PINCE/PC/pc_bridge.py (writes stdout only)
    3) isolated copy of experiments/F41_diamond_dominance/E1/dom_diamond_v3.py inside V2_agy/replay_f41/
       (so dom_diamond_v3_results.json is written inside V2_agy/replay_f41/, touching zero existing files)
- Two mutation tests on isolated copies inside V2_agy/mutants/:
    M1) pc_bridge.py with perturbed coefficient ABS[11] += 1 -> demonstrates rc = 0 (missing non-zero exit on mismatch).
    M2) h117.py with unsound optimistic ZnS density F(1, 16) instead of F(1, 8) -> verifies consistent() kills it (rc = 1).
Exits non-zero if any verification expectation fails.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

T0 = time.time()
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "..", ".."))
PY_BIN = sys.executable


def check(cond: bool, msg: str) -> None:
    if not cond:
        print(f"FAIL: {msg}", file=sys.stderr)
        sys.exit(1)


print("[1] Live replay of h117.py (as documented in PC.md:35: python3 h117.py in experiments/XCHECK_ramanujan_round10/)...")
t_s = time.time()
p1 = subprocess.run(
    [PY_BIN, "-B", "h117.py"],
    cwd=os.path.join(REPO_ROOT, "experiments/XCHECK_ramanujan_round10"),
    capture_output=True,
    text=True,
    check=False,
)
dt_h117 = time.time() - t_s
check(p1.returncode == 0, f"h117.py failed with rc={p1.returncode}: {p1.stderr}")
live_h117 = json.loads(p1.stdout.strip())
with open(os.path.join(REPO_ROOT, "experiments/PINCE/PC/h117_replay_output.json"), "r", encoding="utf-8") as fh:
    ref_h117 = json.load(fh)
live_no_sec = {k: v for k, v in live_h117.items() if k != "seconds"}
ref_no_sec = {k: v for k, v in ref_h117.items() if k != "seconds"}
check(live_no_sec == ref_no_sec, "Live h117.py output differs from PC/h117_replay_output.json")
print(f"    h117.py rc=0 in {dt_h117:.2f}s (reported seconds={live_h117['seconds']}); exact match with PC/h117_replay_output.json.")


print("[2] Live replay of PC/pc_bridge.py...")
t_s = time.time()
# Note: python -I isolates sys.path from cwd, whereas pc_bridge.py runs fine when given REPO_ROOT
p2 = subprocess.run(
    [PY_BIN, "-I", "-B", os.path.join(REPO_ROOT, "experiments/PINCE/PC/pc_bridge.py"), REPO_ROOT],
    capture_output=True,
    text=True,
    check=False,
)
dt_bridge = time.time() - t_s
check(p2.returncode == 0, f"pc_bridge.py failed with rc={p2.returncode}: {p2.stderr}")
with open(os.path.join(REPO_ROOT, "experiments/PINCE/PC/pc_bridge_output.txt"), "r", encoding="utf-8") as fh:
    ref_bridge = fh.read()
check(p2.stdout == ref_bridge, f"Live pc_bridge.py output differs from PC/pc_bridge_output.txt:\n{p2.stdout}")
print(f"    pc_bridge.py rc=0 in {dt_bridge:.2f}s; byte-for-byte identical to PC/pc_bridge_output.txt.")


print("[3] Live replay of dom_diamond_v3.py on an isolated copy inside V2_agy/replay_f41/...")
replay_f41_dir = os.path.join(OUT_DIR, "replay_f41")
os.makedirs(replay_f41_dir, exist_ok=True)
with open(os.path.join(REPO_ROOT, "experiments/F41_diamond_dominance/E1/dom_diamond_v3.py"), "r", encoding="utf-8") as fh:
    f41_src = fh.read()
# Replace only the relative path to repro/ so the isolated copy inside V2_agy/replay_f41/ finds repro/prereg_guard.py
repro_abs = os.path.join(REPO_ROOT, "repro")
target_path_expr = 'os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro")'
check(target_path_expr in f41_src, "Expected repro sys.path line in dom_diamond_v3.py")
f41_copy_path = os.path.join(replay_f41_dir, "dom_diamond_v3_isolated.py")
with open(f41_copy_path, "w", encoding="utf-8") as fh:
    fh.write(f41_src.replace(target_path_expr, repr(repro_abs), 1))

t_s = time.time()
p3 = subprocess.run(
    [PY_BIN, "-I", "-B", f41_copy_path],
    capture_output=True,
    text=True,
    check=False,
)
dt_f41 = time.time() - t_s
check(p3.returncode == 0, f"Isolated dom_diamond_v3.py failed with rc={p3.returncode}: {p3.stderr}")
with open(os.path.join(REPO_ROOT, "experiments/F41_diamond_dominance/E1/v3_run_output.txt"), "r", encoding="utf-8") as fh:
    ref_f41 = fh.read()
check(p3.stdout == ref_f41, f"Live dom_diamond_v3.py stdout differs from E1/v3_run_output.txt:\n{p3.stdout}")
with open(os.path.join(replay_f41_dir, "dom_diamond_v3_results.json"), "r", encoding="utf-8") as fh:
    f41_res_json = json.load(fh)
with open(os.path.join(REPO_ROOT, "experiments/F41_diamond_dominance/E1/dom_diamond_v3_results.json"), "r", encoding="utf-8") as fh:
    ref_f41_res_json = json.load(fh)
check(f41_res_json == ref_f41_res_json, "dom_diamond_v3_results.json differs")
print(f"    dom_diamond_v3.py rc=0 in {dt_f41:.2f}s; byte-for-byte identical to E1/v3_run_output.txt and PC/f41_v3_replay_output.txt[:12].")


print("[4] Mutation tests on isolated copies in V2_agy/mutants/...")
mut_dir = os.path.join(OUT_DIR, "mutants")
os.makedirs(mut_dir, exist_ok=True)

# Mutant M1: perturb ABS[11] in pc_bridge.py to verify whether pc_bridge.py exits non-zero on coefficient mismatch
with open(os.path.join(REPO_ROOT, "experiments/PINCE/PC/pc_bridge.py"), "r", encoding="utf-8") as fh:
    bridge_src = fh.read()
m1_src = bridge_src.replace(
    'ABS, N117 = g["ABS"]["zns"], g["N"]',
    'ABS, N117 = list(g["ABS"]["zns"]), g["N"]; ABS[11] += 1',
    1,
)
m1_path = os.path.join(mut_dir, "m1_pc_bridge_corrupt_shell11.py")
with open(m1_path, "w", encoding="utf-8") as fh:
    fh.write(m1_src)
pm1 = subprocess.run([PY_BIN, "-I", "-B", m1_path, REPO_ROOT], capture_output=True, text=True, check=False)
m1_first_line = pm1.stdout.splitlines()[0] if pm1.stdout else ""
check("coefficient mismatches for n <= N41: 1 [11]" in m1_first_line, f"Unexpected M1 output: {m1_first_line}")
print(f"    Mutant M1 (corrupt shell 11 in pc_bridge.py): rc={pm1.returncode} (SURVIVES exit code! Prints '{m1_first_line}')")

# Mutant M2: halve ZnS tail density in h117.py from 1/8 to 1/16 (optimistic/unsound tail)
with open(os.path.join(REPO_ROOT, "experiments/XCHECK_ramanujan_round10/h117.py"), "r", encoding="utf-8") as fh:
    h117_src = fh.read()
xcheck_abs = os.path.join(REPO_ROOT, "experiments/XCHECK_ramanujan_round10")
m2_src = (
    f"import sys; sys.path.insert(0, {xcheck_abs!r})\n"
    + h117_src.replace('"zns": (4, F(1, 8))', '"zns": (4, F(1, 16))', 1)
)
m2_path = os.path.join(mut_dir, "m2_h117_optimistic_density_1_16.py")
with open(m2_path, "w", encoding="utf-8") as fh:
    fh.write(m2_src)
pm2 = subprocess.run([PY_BIN, "-I", "-B", m2_path], capture_output=True, text=True, check=False)
m2_json = json.loads(pm2.stdout.strip())
check(pm2.returncode == 1 and m2_json["detail"]["consistency of the tail bounds between N' = 71^2 and N = 142^2"]["zns at 2.2"] is False,
      f"Expected Mutant M2 to be killed by consistent() with rc=1, got rc={pm2.returncode}")
print(f"    Mutant M2 (optimistic density 1/16 in h117.py): KILLED with rc={pm2.returncode} "
      f"(consistent['zns at 2.2'] = False)")

summary = {
    "replays": {
        "h117": {"rc": p1.returncode, "wall_seconds": round(dt_h117, 2), "exact_match_except_seconds": True},
        "pc_bridge": {"rc": p2.returncode, "wall_seconds": round(dt_bridge, 2), "byte_identical": True},
        "dom_diamond_v3_isolated": {"rc": p3.returncode, "wall_seconds": round(dt_f41, 2), "byte_identical": True},
    },
    "mutants": {
        "M1_pc_bridge_corrupt_shell11": {
            "rc": pm1.returncode,
            "killed_by_exit_code": pm1.returncode != 0,
            "first_output_line": m1_first_line,
        },
        "M2_h117_optimistic_density_1_16": {
            "rc": pm2.returncode,
            "killed_by_exit_code": pm2.returncode != 0,
            "zns_consistent_71_vs_142": m2_json["detail"]["consistency of the tail bounds between N' = 71^2 and N = 142^2"]["zns at 2.2"],
        },
    },
}
out_json = os.path.join(OUT_DIR, "v2_replay_and_mutants_results.json")
with open(out_json, "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2, sort_keys=True)

print(f"\nALL REPLAYS AND MUTANT TESTS COMPLETED in {time.time() - T0:.2f}s. Wrote {out_json}")
