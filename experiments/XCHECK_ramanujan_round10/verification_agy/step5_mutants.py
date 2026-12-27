#!/usr/bin/env python3
"""Step 5 mutation testing on copies of scripts under review (Gemini 4 Carbon).

Creates modified COPIES inside verification_agy/mutants/ (never touching the
original scripts under review) and verifies whether each mutant is detected
by the copy's own internal controls and/or by comparison with Step 3's
independent 256-bit Arb recomputation.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

VDIR = Path(__file__).resolve().parent
R10_DIR = VDIR.parent
MDIR = VDIR / "mutants"
MDIR.mkdir(exist_ok=True)


def make_copy_with_syspath(src_name: str, dst_name: str, target: str, replacement: str) -> Path:
    src_txt = (R10_DIR / src_name).read_text(encoding="utf-8")
    assert target in src_txt, f"Target not found in {src_name}: {target!r}"
    mutated = src_txt.replace(target, replacement, 1)
    # Prepend sys.path insertion so imports of round5_lib/round6_lib/round10_lib resolve from R10_DIR
    header = f"import sys as _sys; _sys.path.insert(0, {str(R10_DIR)!r})\n"
    idx = mutated.find("import ")
    assert idx != -1
    mutated = mutated[:idx] + header + mutated[idx:]
    dst = MDIR / dst_name
    dst.write_text(mutated, encoding="utf-8")
    return dst


def run_mutant(path: Path) -> tuple[int, dict, str]:
    proc = subprocess.run(
        ["python3", str(path)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    out = proc.stdout.strip()
    data = json.loads(out) if out else {}
    return proc.returncode, data, proc.stderr.strip()


def main() -> None:
    step3 = json.loads((VDIR / "step3_results.json").read_text(encoding="utf-8"))
    s3_map = {r["quantity"]: r for r in step3["S_partial_sums"]}
    d3_map = {r["quantity"]: r for r in step3["D_leech_partial_sums"]}

    results = []

    # Mutant M1: Change ZnS class density in h117.py from 1/8 to 1/4 (omitting the 1/2 weight on odd cosets)
    m1_path = make_copy_with_syspath(
        "h117.py",
        "m1_h117_zns_density_quarter.py",
        'TAIL = {"cscl": (2, F(1, 4)), "zns": (4, F(1, 8))}',
        'TAIL = {"cscl": (2, F(1, 4)), "zns": (4, F(1, 4))}',
    )
    rc1, d1, err1 = run_mutant(m1_path)
    m1_cons = d1["detail"]["consistency of the tail bounds between N' = 71^2 and N = 142^2"]
    m1_zns_2196 = d1["detail"]["enclosures (display)"]["S_zns(2.196)"]
    results.append(
        {
            "id": "M1_h117_zns_density_quarter",
            "mutation": 'h117.py: change TAIL["zns"] density from F(1, 8) to F(1, 4)',
            "exit_code": rc1,
            "ok_field": d1.get("ok"),
            "controls_failed_over_total": f"{d1.get('controls_failed')}/{d1.get('controls_total')}",
            "consistency_check": m1_cons,
            "mutant_S_zns_2.196": m1_zns_2196,
            "killed_by_own_controls": rc1 != 0,
            "mechanism": "Killed BOTH by consistent('zns at 2.2') == False (exit code 1) AND ok == False (S_zns(2.196) jumps above 1).",
        }
    )

    # Mutant M2: Drop tail(x, s, ROOT) from final quantity S(x, s) in h117.py
    m2_path = make_copy_with_syspath(
        "h117.py",
        "m2_h117_drop_tail_in_S.py",
        "return (partial(x, s, 4, N) + tail(x, s, ROOT)) / (table(s)[3] * ABS[x][3])",
        "return partial(x, s, 4, N) / (table(s)[3] * ABS[x][3])",
    )
    rc2, d2, err2 = run_mutant(m2_path)
    m2_cons = d2["detail"]["consistency of the tail bounds between N' = 71^2 and N = 142^2"]
    m2_zns_2195 = d2["detail"]["enclosures (display)"]["S_zns(2.195)"]
    s3_zns_2195_lo = s3_map["S_zns(2.195)"]["partial_N160000_lo_hi"][0]
    results.append(
        {
            "id": "M2_h117_drop_tail_in_S",
            "mutation": "h117.py: drop + tail(x, s, ROOT) from S(x, s)",
            "exit_code": rc2,
            "ok_field": d2.get("ok"),
            "controls_failed_over_total": f"{d2.get('controls_failed')}/{d2.get('controls_total')}",
            "consistency_check": m2_cons,
            "mutant_S_zns_2.195": m2_zns_2195,
            "step3_partial_N160000_lower_bound": s3_zns_2195_lo,
            "killed_by_own_controls": rc2 != 0,
            "killed_by_step3_recomputation": s3_zns_2195_lo > m2_zns_2195[1],
            "mechanism": (
                "Note: consistent() and K1..K3 all still pass (consistent() does not call S()), "
                "but S_zns(2.195) drops below 1 (~0.99788) causing ok=False (exit code 2), AND "
                "Step 3's partial sum at N=160000 (>1.0003) strictly exceeds the mutant's upper bound."
            ),
        }
    )

    # Mutant M3: Drop second shell (n = 2) from S(x, s) in h116.py
    m3_path = make_copy_with_syspath(
        "h116.py",
        "m3_h116_drop_shell_n2.py",
        "return (partial(x, s, 2, N) + tail(x, s, ROOT)) / ABS[x][1]",
        "return (partial(x, s, 3, N) + tail(x, s, ROOT)) / ABS[x][1]",
    )
    rc3, d3, err3 = run_mutant(m3_path)
    results.append(
        {
            "id": "M3_h116_drop_shell_n2",
            "mutation": "h116.py: drop shell n=2 in S(x, s) (sum from n=3 instead of n=2)",
            "exit_code": rc3,
            "ok_field": d3.get("ok"),
            "controls_failed_over_total": f"{d3.get('controls_failed')}/{d3.get('controls_total')}",
            "killed_by_own_controls": rc3 != 0,
            "mechanism": "Killed BOTH by negative controls K1..K3 (controls_failed drops from 4/4 to 1/4, exit code 1) and ok=False.",
        }
    )

    # Mutant M4: Drop tail.hi from D(s) in h130.py (SURVIVES h130.py's own controls, caught by Step 3!)
    m4_path = make_copy_with_syspath(
        "h130.py",
        "m4_h130_drop_tail_in_D.py",
        "return RI(acc.lo, acc.hi + tail.hi)",
        "return RI(acc.lo, acc.hi)",
    )
    rc4, d4, err4 = run_mutant(m4_path)
    m4_d412 = d4["detail"]["D(13.40), D(13.411), D(13.412), D(13.42) (display)"][2]
    d3_412_m10000_lo = d3_map["D_Leech(13.412)"]["partial_M10000_lo_hi"][0]
    caught_by_step3 = d3_412_m10000_lo > m4_d412[1]
    results.append(
        {
            "id": "M4_h130_drop_tail_in_D",
            "mutation": "h130.py: drop + tail.hi from D(s), returning RI(acc.lo, acc.hi)",
            "exit_code": rc4,
            "ok_field": d4.get("ok"),
            "controls_failed_over_total": f"{d4.get('controls_failed')}/{d4.get('controls_total')}",
            "mutant_D_13.412": m4_d412,
            "step3_D_13.412_partial_M10000_lower_bound": d3_412_m10000_lo,
            "killed_by_own_controls": rc4 != 0,
            "killed_by_step3_recomputation": caught_by_step3,
            "mechanism": (
                "SURVIVES h130.py's own controls (exit code 0, ok=True, controls 3/3) because h130.py lacks "
                "a two-cutoff tail consistency control and tail(M=4000) ~ 3.06e-5 is ~30x smaller than "
                "1 - D(13.412) ~ 9.2e-4. DETECTED AND REFUTED by Step 3 recomputation: our rigorous partial-sum "
                f"lower bound at M=10000 ({d3_412_m10000_lo:.10f}) strictly exceeds the mutant's claimed upper bound "
                f"({m4_d412[1]:.10f}) by {d3_412_m10000_lo - m4_d412[1]:.3e}."
            ),
        }
    )

    for r in results:
        print(f"[{r['id']}] rc={r['exit_code']} ok={r['ok_field']} cf={r['controls_failed_over_total']}")
        print(f"   own_controls_kill={r['killed_by_own_controls']} | {r['mechanism']}")

    assert results[0]["killed_by_own_controls"] is True
    assert results[1]["killed_by_own_controls"] is True and results[1]["killed_by_step3_recomputation"] is True
    assert results[2]["killed_by_own_controls"] is True
    assert results[3]["killed_by_own_controls"] is False and results[3]["killed_by_step3_recomputation"] is True

    (VDIR / "step5_results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print("Saved step5_results.json")


if __name__ == "__main__":
    main()
