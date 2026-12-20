"""Adversarial mutant harness for F42 Question 6.
Runs baseline check_cert42.py (confirming exact worst_lower_endpoint rounding too) and 4 surgical mutants
of check_cert42.py on /mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json with strip [2.3975, 2.4025],
testing BOTH normal certification mode ("") and all controls (--plant, drop_leaf, --sound):
  - Mutant M1a (flip_dre_sign): flip `- w[i] * k * sn` -> `+ w[i] * k * sn` on line 70 (one derivative component)
  - Mutant M1b (flip_both_derivs): flip BOTH `dre` and `dim` signs `-` -> `+` on line 70 (algebraically equivalent!)
  - Mutant M2a (drop_half_factor): `- quad / 2` -> `- quad` on line 72 (literally drop the 1/2 factor)
  - Mutant M2b (drop_quad_term): `- quad / 2` -> `- 0` on line 72 (unsound: drop entire 2nd-order Taylor remainder!)
  - Mutant M3  (drop_strip_E): drop `+ abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * HW` on line 112 (unsound: drop E!)
"""
import os
import subprocess
import sys
import time

REPO = "/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-f42-checker"
ORIG = os.path.join(REPO, "experiments/F42_smooth_torus/E1/check_cert42.py")
CERT = "/mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json"
MUT_DIR = os.path.join(REPO, "verify_v2/mutants")
os.makedirs(MUT_DIR, exist_ok=True)


def make_mutant(name: str, target: str, replacement: str) -> str:
    src = open(ORIG).read()
    assert src.count(target) == 1, f"Target count {src.count(target)} != 1 for {name}"
    # Adjust relative path to repro/ from verify_v2/mutants/ (2 levels deep instead of 3)
    src = src.replace('"..", "..", "..", "repro"', '"..", "..", "repro"', 1)
    mutated = src.replace(target, replacement, 1)
    out_path = os.path.join(MUT_DIR, f"{name}.py")
    with open(out_path, "w") as f:
        f.write(mutated)
    return out_path


def run_checker(script_path: str, mode: str) -> tuple[int, float, str]:
    cmd = [sys.executable, "-I", script_path, "cscl", CERT, "2.3975", "2.4025"]
    if mode:
        cmd.append(mode)
    t0 = time.monotonic()
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.monotonic() - t0
    return p.returncode, dt, (p.stdout + p.stderr).strip()


def main() -> None:
    mutants = [
        (
            "M1a_flip_dre_sign",
            "dre[j] = dre[j] - w[i] * k * sn; dim[j] = dim[j] - w[i] * k * cs",
            "dre[j] = dre[j] + w[i] * k * sn; dim[j] = dim[j] - w[i] * k * cs",
            "Flip sign of Re(dZ_S/dtheta_j) only (line 70)",
        ),
        (
            "M1b_flip_both_derivs",
            "dre[j] = dre[j] - w[i] * k * sn; dim[j] = dim[j] - w[i] * k * cs",
            "dre[j] = dre[j] + w[i] * k * sn; dim[j] = dim[j] + w[i] * k * cs",
            "Flip sign of BOTH Re and Im of dZ_S/dtheta_j (line 70; |-g_j| == |g_j| invariant)",
        ),
        (
            "M2a_drop_half_factor",
            "lb2 = u_r * re + u_i * im - lin - quad / 2",
            "lb2 = u_r * re + u_i * im - lin - quad",
            "Drop the 1/2 factor in quadratic remainder (- quad / 2 -> - quad, line 72)",
        ),
        (
            "M2b_drop_quad_term",
            "lb2 = u_r * re + u_i * im - lin - quad / 2",
            "lb2 = u_r * re + u_i * im - lin",
            "Unsoundly drop entire quadratic remainder (- quad / 2 -> removed, line 72)",
        ),
        (
            "M3_drop_strip_E",
            "if smooth: ns.append(n); K.append(v); slack += abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * HW   # E, strip term",
            "if smooth: ns.append(n); K.append(v)   # MUTANT: E dropped!",
            "Unsoundly drop strip-widening term E from slack (line 112)",
        ),
    ]

    # Also build a probe to print the unrounded worst.lower() of unmodified check_cert42.py
    probe_path = make_mutant(
        "baseline_unrounded_probe",
        'worst_lower_endpoint={float(worst.lower().mid()) if worst is not None else None:.6f}',
        'worst_lower_endpoint={float(worst.lower().mid()) if worst is not None else None:.6f} exact_worst_lower={worst.lower() if worst is not None else None}',
    )

    print("=== BASELINE REPLAY (with exact unrounded worst.lower() printed) ===")
    for mode in ("", "--plant", "drop_leaf", "--sound"):
        rc, dt, out = run_checker(probe_path, mode)
        print(f"[baseline mode={mode!r}] rc={rc} ({dt:.2f}s)")
        for line in out.splitlines():
            print("  ", line)
        sys.stdout.flush()

    print("\n=== MUTANT SUITE ON DRY CERTIFICATE [2.3975, 2.4025] ===")
    for name, tgt, rep, desc in mutants:
        mpath = make_mutant(name, tgt, rep)
        print(f"\n--- {name}: {desc} ---")
        if name == "M1b_flip_both_derivs":
            modes = ("--sound",)
        elif name in ("M2b_drop_quad_term", "M3_drop_strip_E"):
            modes = ("", "--sound", "--plant", "drop_leaf")
        else:
            modes = ("", "--sound")
        for mode in modes:
            rc, dt, out = run_checker(mpath, mode)
            print(f"[{name} mode={mode!r}] rc={rc} ({dt:.2f}s)")
            for line in out.splitlines():
                print("  ", line)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
