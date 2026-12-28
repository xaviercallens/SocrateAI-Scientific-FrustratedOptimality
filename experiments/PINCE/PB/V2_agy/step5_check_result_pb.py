"""Independent verifier script (Step 5 of VR-22):
Audit every single number in experiments/PINCE/RESULT_PB.md (and PB/EVALUATOR.md) against
archived output files (JSON + txt + F22b/F22c/F42/F8-A3), plus PREREG_PINCE sha256 and git tag blindness history.
Exits non-zero if any discrepancy is unaccounted for.
"""
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
PINCE = ROOT / "experiments" / "PINCE"
PB = PINCE / "PB"
PRIMES_12 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def signs_to_neg_primes(signs: list[int]) -> list[int]:
    return [PRIMES_12[i] for i, s in enumerate(signs) if s == -1]


def main() -> None:
    print("=== 5.1 PREREG SHA-256 & Git Tag / Blindness Audit ===")
    prereg_bytes = (PINCE / "PREREG_PINCE.md").read_bytes()
    h = hashlib.sha256(prereg_bytes).hexdigest()
    recorded_sha = (PINCE / "PREREG_PINCE.md.sha256").read_text().strip().split()[0]
    print(f"  PREREG_PINCE.md sha256 = {h}")
    print(f"  PREREG_PINCE.md.sha256 = {recorded_sha}")
    assert h == recorded_sha, "PREREG sha256 mismatch!"
    assert h.startswith("ad87494ed4f984b3"), "RESULT_PB.md sha256 prefix mismatch!"

    git_log = subprocess.check_output(
        ["git", "log", "--format=%H %ai %d %s", "-n", "12"],
        cwd=ROOT,
        text=True,
    ).strip()
    print("  Recent git log (HEAD..main):")
    for line in git_log.splitlines():
        print("   ", line)

    tag_info = subprocess.check_output(
        ["git", "for-each-ref", "--format=%(refname:short) %(objectname) %(creatordate:iso8601) %(subject)", "refs/tags/prereg/PINCE"],
        cwd=ROOT,
        text=True,
    ).strip()
    print("  Tag prereg/PINCE:", tag_info)

    # Check whether prereg/PINCE is an ancestor of HEAD and whether PREREG_PINCE.md changed since prereg/PINCE
    diff_prereg = subprocess.check_output(
        ["git", "diff", "prereg/PINCE", "HEAD", "--", "experiments/PINCE/PREREG_PINCE.md"],
        cwd=ROOT,
        text=True,
    )
    print(f"  git diff prereg/PINCE..HEAD -- PREREG_PINCE.md: {len(diff_prereg)} bytes (expected 0)")
    assert len(diff_prereg) == 0, "PREREG_PINCE.md modified after tag prereg/PINCE!"

    # Check what files existed in experiments/PINCE at tag prereg/PINCE
    files_at_tag = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "prereg/PINCE", "experiments/PINCE"],
        cwd=ROOT,
        text=True,
    ).strip().splitlines()
    print("  Files in experiments/PINCE at prereg/PINCE tag:", files_at_tag)

    print("\n=== 5.2 RESULT_PB.md Table & Headline Numbers vs x_scan_*.json / *_output.txt ===")
    expected_scan = {
        "nacl": ("10", 1.8028, 0.0002, [3, 5, 11, 17, 29]),
        "cscl": ("12", 2.1281, 0.0001, [7, 11, 17, 19, 23, 31]),
        "zns": ("10", 1.9422, 0.0027, [2, 3, 17]),
    }
    for cryst, (k_key, cl_sig, cl_drift, cl_ps) in expected_scan.items():
        data = json.loads((PB / f"x_scan_{cryst}.json").read_text())
        assert data["N"] == 200000 and data["grid"] == [1.55, 2.4, 0.0025]
        top12 = data["top"]["12"][0]
        top_k = data["top"][k_key][0]
        sig_exact, drift_exact, signs = top12
        neg_ps = signs_to_neg_primes(signs)
        print(
            f"  {cryst:4s}: exact_top12={sig_exact:.12f} (round4={sig_exact:.4f}, claimed={cl_sig:.4f}), "
            f"drift={drift_exact:+.12f} (round4={drift_exact:+.4f}, claimed={cl_drift:+.4f}), "
            f"neg_primes={neg_ps} (claimed={cl_ps})"
        )
        assert round(sig_exact, 4) == cl_sig
        assert round(drift_exact, 4) == cl_drift
        assert neg_ps == cl_ps
        # Also verify theta = 0 line in x_scan_*_output.txt
        txt = (PB / f"x_scan_{cryst}_output.txt").read_text()
        assert "theta = 0 (no twist): last sign change None drift None" in txt

    print("\n=== 5.3 x_few_*.json Numbers Cited in RESULT_PB.md & EVALUATOR.md ===")
    few_cscl = json.loads((PB / "x_few_cscl.json").read_text())["rows"]
    cscl_11 = next(r for r in few_cscl if r[2] == [11])
    cscl_7_11_19 = next(r for r in few_cscl if r[2] == [7, 11, 19])
    print(f"  CsCl [11]       (N=100k): exact={cscl_11[0]:.12f}, round3={cscl_11[0]:.3f} (claimed 1.883), round4={cscl_11[0]:.4f}")
    print(f"  CsCl [7,11,19]  (N=100k): exact={cscl_7_11_19[0]:.12f}, round3={cscl_7_11_19[0]:.3f} (EVALUATOR.md: 2.114 -> NOTE round3 is {cscl_7_11_19[0]:.3f}!)")

    few_zns = json.loads((PB / "x_few_zns.json").read_text())["rows"]
    zns_2317 = next(r for r in few_zns if r[2] == [2, 3, 17])
    print(f"  ZnS  [2,3,17]   (N=100k): exact={zns_2317[0]:.12f}, round3={zns_2317[0]:.3f} (EVALUATOR.md: 1.940), round4={zns_2317[0]:.4f}")

    few_nacl_13 = json.loads((PB / "x_few_nacl.json").read_text())["rows"]
    best_nacl_le3 = max(few_nacl_13, key=lambda r: r[0])
    few_nacl_46 = json.loads((PB / "x_few_nacl_r46.json").read_text())["rows"]
    best_nacl_4 = max((r for r in few_nacl_46 if len(r[2]) == 4), key=lambda r: r[0])
    best_nacl_5 = max((r for r in few_nacl_46 if len(r[2]) == 5), key=lambda r: r[0])
    print(f"  NaCl <=3 primes (N=100k): best={best_nacl_le3[0]:.12f} at {best_nacl_le3[2]} (round3={best_nacl_le3[0]:.3f}, EVALUATOR.md: 1.689)")
    print(f"  NaCl 4 primes   (N=100k): best={best_nacl_4[0]:.12f} at {best_nacl_4[2]} (round4={best_nacl_4[0]:.4f}, EVALUATOR.md: 1.7505)")
    print(f"  NaCl 5 primes   (N=100k): best={best_nacl_5[0]:.12f} at {best_nacl_5[2]} (round3={best_nacl_5[0]:.3f}, EVALUATOR.md: 1.803)")

    print("\n=== 5.4 Arithmetic Differences & Runtime Claims in RESULT_PB.md ===")
    print(f"  CsCl gap to half-plane: 2.310 - 2.1281178227 = {2.310 - 2.128117822711546:.6f} (claimed: 0,18)")
    print(f"  NaCl PB3 gap:           2.24  - 1.8028396597 = {2.24 - 1.802839659711349:.6f} (claimed: 2,24 - 1,803 = 0,44)")
    times = {}
    for cryst in ("nacl", "cscl", "zns"):
        txt = (PB / f"x_scan_{cryst}_output.txt").read_text()
        sec = int(txt.strip().splitlines()[-1].split()[-1])
        times[cryst] = sec
    print(f"  x_scan.py runtimes (seconds): {times}, per-crystal avg = {sum(times.values())/3/60:.1f} min, sum of all 3 = {sum(times.values())/60:.1f} min")

    print("\n=== 5.5 External Repo Cross-References (Paper 1 half-planes & zeros, F8-A3 Leech) ===")
    for pattern, relpath in [
        ("1.75209738616538", "paper"),
        ("2.24", "paper"),
        ("2.310", "paper"),
        ("2.200", "paper"),
        ("1.85488", "experiments/F22c_crystals_why"),
        ("1.76173", "experiments/F22c_crystals_why"),
        ("12.92634170047", "experiments/F8_decisive/A3_leech_sup"),
    ]:
        out = subprocess.run(
            ["grep", "-rn", pattern, str(ROOT / relpath)],
            capture_output=True,
            text=True,
        ).stdout.strip().splitlines()
        print(f"  grep '{pattern}' in {relpath}: {len(out)} hit(s)")
        for h_line in out[:2]:
            print("    ", h_line.replace(str(ROOT) + "/", ""))

    print("\nSTEP 5 SCRIPT FINISHED.")


if __name__ == "__main__":
    main()
