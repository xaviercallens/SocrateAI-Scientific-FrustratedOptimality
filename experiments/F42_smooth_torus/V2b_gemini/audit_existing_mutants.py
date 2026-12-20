"""Audit of the 6 existing mutants in E1/mutants.py (--sound mode on cert_cscl_2.400.json [2.3975, 2.4025]).

Places generated mutant files at depth 3 from repo root (verify_v2b/mutants/existing/) so check_cert42.py's
relative sys.path ('..', '..', '..', 'repro') resolves identically to E1/ and M1/, without touching files outside verify_v2b/.
"""
import ast
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
E1_DIR = os.path.join(REPO, "experiments", "F42_smooth_torus", "E1")
CHECKER = os.path.join(E1_DIR, "check_cert42.py")
MUTANTS_PY = os.path.join(E1_DIR, "mutants.py")
DRY_CERT = "/mnt/data/xdev-cache/v2-f42-a2/cert_cscl_2.400.json"
PY = sys.executable


def load_existing_mutants_dict():
    src = open(MUTANTS_PY).read()
    tree = ast.parse(src, filename=MUTANTS_PY)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "MUTANTS":
                    return ast.literal_eval(node.value)
    raise RuntimeError("MUTANTS dict not found in mutants.py")


def run_script(script_path, mode):
    args = [PY, "-I", "-B", script_path, "cscl", DRY_CERT, "2.3975", "2.4025"]
    if mode:
        args.append(mode)
    t0 = time.monotonic()
    p = subprocess.run(args, capture_output=True, text=True)
    dt = time.monotonic() - t0
    return p, dt


def main():
    # Remove old depth-2 folder if present
    old_dir = os.path.join(HERE, "mutants_existing")
    if os.path.exists(old_dir):
        shutil.rmtree(old_dir)

    print("=== AUDIT OF THE 6 EXISTING MUTANTS IN E1/mutants.py (--sound) ===", flush=True)
    checker_src = open(CHECKER).read()
    mutants_dict = load_existing_mutants_dict()
    # Depth 3 from REPO: <REPO>/verify_v2b/mutants/existing/mut_*.py -> ../../../repro == <REPO>/repro
    mut_dir = os.path.join(HERE, "mutants", "existing")
    os.makedirs(mut_dir, exist_ok=True)

    caught = 0
    for name, (old, new) in mutants_dict.items():
        cnt = checker_src.count(old)
        assert cnt == 1, f"{name}: target appeared {cnt} times"
        mpath = os.path.join(mut_dir, f"mut_{name}.py")
        with open(mpath, "w") as f:
            f.write(checker_src.replace(old, new))
        p, dt = run_script(mpath, "--sound")
        fails = [ln for ln in p.stdout.splitlines() if ": FAIL" in ln]
        ok = (p.returncode == 2 and len(fails) >= 1)
        caught += int(ok)
        print(f"\nMutant: {name:28} | rc={p.returncode} | wall={dt:.2f}s | caught={ok}", flush=True)
        for ln in p.stdout.splitlines():
            if any(k in ln for k in ("C5_", "C6_", "NO VERDICT", "FAIL")):
                print("  ", ln, flush=True)
        if p.stderr.strip():
            print("  STDERR:", p.stderr.strip(), flush=True)
        assert ok, f"Existing mutant {name} failed unexpectedly!"

    print(f"\nExisting mutants summary: {caught}/{len(mutants_dict)} caught (all rc=2 with explicit control FAIL).", flush=True)


if __name__ == "__main__":
    main()
