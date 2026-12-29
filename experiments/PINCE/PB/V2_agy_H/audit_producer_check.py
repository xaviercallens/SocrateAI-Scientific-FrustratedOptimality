#!/usr/bin/env python3
"""Non-modifying audit of experiments/PINCE/PB/hecke_proof_check.py (VR-26)."""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys

PB = Path(__file__).resolve().parents[1]
SCRIPT = PB / "hecke_proof_check.py"
REF_OUT = PB / "hecke_proof_check_output.txt"


def main() -> None:
    # 1. Exact replay of unmodified hecke_proof_check.py against committed output
    res = subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True, check=False)
    ref = REF_OUT.read_text(encoding="utf-8")
    exact_match = (res.returncode == 0) and (res.stdout == ref)
    print(f"[1] Unmodified replay of hecke_proof_check.py: rc={res.returncode}, byte-identical to hecke_proof_check_output.txt: {exact_match}")
    assert exact_match, "Replay output differed from hecke_proof_check_output.txt!"

    # 2. Documented CLI arg [M] with M = 10000 (< 20000) crashes at line 13
    res_cli = subprocess.run([sys.executable, "-I", str(SCRIPT), "10000"], capture_output=True, text=True, check=False)
    last_err = res_cli.stderr.strip().splitlines()[-1] if res_cli.stderr.strip() else ""
    print(f"[2] Documented CLI `hecke_proof_check.py 10000`: rc={res_cli.returncode}, stderr_tail={last_err!r}")
    assert res_cli.returncode != 0 and "ValueError" in last_err

    # 3. Missing sys.exit(1) on failure: perturbing r3[9] += 1 after line 13 causes ok=False ("SOMETHING FAILED") yet rc == 0!
    src = SCRIPT.read_text(encoding="utf-8")
    anchor = "assert (np.convolve(r2, r1[:20001])[:20001] == r3[:20001]).all()\n"
    assert anchor in src
    mutated_src = src.replace(anchor, anchor + "r3[9] += 1  # injected failure after prefix assert? wait: 9 <= 20000, so after assert!\n", 1)
    res_fail = subprocess.run([sys.executable, "-I", "-c", mutated_src, "30000"], capture_output=True, text=True, check=False)
    tail_line = res_fail.stdout.strip().splitlines()[-1] if res_fail.stdout.strip() else ""
    print(f"[3] Failure exit-code audit (r3[9] perturbed): stdout_tail={tail_line!r}, rc={res_fail.returncode} (BUG: rc=0 despite failure!)")
    assert tail_line == "SOMETHING FAILED" and res_fail.returncode == 0


if __name__ == "__main__":
    main()
