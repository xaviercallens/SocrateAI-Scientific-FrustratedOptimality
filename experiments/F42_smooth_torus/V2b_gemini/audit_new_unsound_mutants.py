"""Run NEW unsound mutants (none in E1/mutants.py) on /mnt/data/xdev-cache/v2-f42-a2/cert_cscl_2.400.json
with strip 2.3975 2.4025 in modes '' and '--sound'.

Supports --batch 1 (4 primary mutants: N2, N3, N4, N7) and --batch 2 (4 additional mutants: N1, N5, N6, N8),
or no flag for all 8. Writes only inside verify_v2b/mutants/new/ (depth 3 from repo root) and runs with -I -B.
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
CHECKER = os.path.join(REPO, "experiments", "F42_smooth_torus", "E1", "check_cert42.py")
DRY_CERT = "/mnt/data/xdev-cache/v2-f42-a2/cert_cscl_2.400.json"
PY = sys.executable

BATCH_1 = {
    "N2_halve_tail_formula": (
        "return (R / (R - H)) ** (2 * s) * 4 * arb.pi() * (R - H) ** (3 - 2 * s) / (2 * s - 3)",
        "return (R / (R - H)) ** (2 * s) * 2 * arb.pi() * (R - H) ** (3 - 2 * s) / (2 * s - 3)",
    ),
    "N3_quad_div_4": (
        "lb2 = u_r * re + u_i * im - lin - quad / 2",
        "lb2 = u_r * re + u_i * im - lin - quad / 4",
    ),
    "N4_var_with_h_div_2": (
        "khp = arb(sum(k * hn[j] for j, k in nz)) * ipi; var += wabs[i] * khp; quad += wabs[i] * khp * khp",
        "khp = arb(sum(k * hn[j] for j, k in nz)) * ipi; var += wabs[i] * (khp / 2); quad += wabs[i] * khp * khp",
    ),
    "N7_nonsmooth_zeroed": (
        "r = abs(a[n]) * arb(n) ** (-S1); slack += r; NS += r",
        "r = arb(0); slack += r; NS += r",
    ),
}

BATCH_2 = {
    "N1_drop_tail_from_slack": (
        "ns, K = [], []; slack = tail(S1, N); E_term = arb(0); NS = arb(0)",
        "ns, K = [], []; slack = arb(0); E_term = arb(0); NS = arb(0)",
    ),
    "N5_phi_conjugate_grad": (
        "lin = sum(((u_r * dre[j] + u_i * dim[j]).abs_upper() * arb(hn[j]) * ipi for j in range(d)), arb(0))",
        "lin = sum(((u_r * dre[j] - u_i * dim[j]).abs_upper() * arb(hn[j]) * ipi for j in range(d)), arb(0))",
    ),
    "N6_E_with_HW_div_4": (
        "ns.append(n); K.append(v); e = abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * HW   # E, strip term",
        "ns.append(n); K.append(v); e = abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * (HW / 4)   # E, strip term",
    ),
    "N8_bypass_partition_check": (
        "partition = is_partition(leaves, d)",
        "partition = True",
    ),
}


def run_mode(script_path, mode):
    args = [PY, "-I", "-B", script_path, "cscl", DRY_CERT, "2.3975", "2.4025"]
    if mode:
        args.append(mode)
    t0 = time.monotonic()
    p = subprocess.run(args, capture_output=True, text=True)
    dt = time.monotonic() - t0
    return p, dt


def main():
    if sys.argv[1:] == ["--batch", "1"]:
        selected = BATCH_1
    elif sys.argv[1:] == ["--batch", "2"]:
        selected = BATCH_2
    else:
        selected = {**BATCH_1, **BATCH_2}

    src = open(CHECKER).read()
    out_dir = os.path.join(HERE, "mutants", "new")
    os.makedirs(out_dir, exist_ok=True)

    summary = []
    for name, (old, new) in selected.items():
        cnt = src.count(old)
        assert cnt == 1, f"{name}: target appeared {cnt} times"
        mpath = os.path.join(out_dir, f"mut_{name}.py")
        with open(mpath, "w") as f:
            f.write(src.replace(old, new))

        print("============================================================", flush=True)
        print(f"NEW MUTANT: {name}", flush=True)

        # 1. Mode --sound
        ps, dts = run_mode(mpath, "--sound")
        fails_s = [ln for ln in ps.stdout.splitlines() if ": FAIL" in ln]
        caught_sound = (ps.returncode != 0 and len(fails_s) > 0)
        print(f"  [--sound] rc={ps.returncode} ({dts:.2f}s) -> {'CAUGHT' if caught_sound else 'SURVIVES --sound!'}", flush=True)
        for ln in ps.stdout.splitlines():
            if any(k in ln for k in ("C2_", "C5_", "C6_", "NO VERDICT", "FAIL")):
                print(f"    {ln}", flush=True)

        # 2. Mode ''
        pn, dtn = run_mode(mpath, "")
        print(f"  [mode ''] rc={pn.returncode} ({dtn:.2f}s)", flush=True)
        for ln in pn.stdout.splitlines():
            if any(k in ln for k in ("certified=", "STRIP_CERTIFIED", "FAIL", "NO VERDICT")):
                print(f"    {ln}", flush=True)

        summary.append((name, pn.returncode, ps.returncode, caught_sound, fails_s))

    print("\n==================== BATCH SUMMARY ====================", flush=True)
    surviving = 0
    for name, rcn, rcs, caught_sound, fails_s in summary:
        why = "; ".join(x.split(":")[0].replace("control ", "") for x in fails_s) if caught_sound else "SURVIVES"
        if not caught_sound:
            surviving += 1
        print(f"{name:28} | mode='' rc={rcn} | --sound rc={rcs} | {why}", flush=True)
    print(f"Batch tested: {len(summary)} | Caught by --sound: {len(summary) - surviving} | SURVIVING --sound: {surviving}", flush=True)


if __name__ == "__main__":
    main()
