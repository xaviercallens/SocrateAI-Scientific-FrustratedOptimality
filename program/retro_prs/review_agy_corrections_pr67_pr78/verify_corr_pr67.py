#!/usr/bin/env python3
"""Independent cross-model verification of corrections on PR #67 (f182ec3f..c3a8a8f4).

Verifies:
1. Checkout cleanliness & exact HEAD SHA (c3a8a8f43ff57794bcaf0afb0811c235916e0bda), base 5804a027,
   and audited blob SHAs against origin/main (d743baab).
2. Resolution of earlier findings 67-D1..67-D4 and the assemble.sh path/error-handling bug:
   - Run assemble.sh from (a) repository root, (b) its own directory (`bash assemble.sh`),
     and (c) an external directory (`OUT`), comparing outputs byte-for-byte.
   - Verify assemble.sh fails non-zero (`set -euo pipefail`) when an input is missing in a sandbox test.
3. Full Lean v4.34.0-rc2 + Mathlib 85e3a25e (`-DautoImplicit=false`) replay:
   - All 6 upstream CP-408/CP-409 files (5 unchanged + SealedOperandGluing with `#print axioms CP408.mem_available`
     appended in a temporary copy, plus SealedOperandGluing unchanged).
   - Assembled unit `W409.lean` (`rc=0`, 0 warnings, 0 errors, exact 10 `#print axioms` lines).
   - Line-by-line comparison against `compile_output.txt` and `README.md` counts (38 total: 30 / 3 / 4 / 1;
     10 CP-409 theorems, 8 applied directly + 2 indirectly; 10 named witnesses).
   - Keyword scan across the 6 upstream files and `Witnesses409.lean`.
4. Red-team mutants:
   - Re-run earlier Mutant M3 (contradictory hypothesis `(hvac : b < 1)` on `cube_root_lower_rational`):
     standalone `CubicCoveringArithmetic` compiles vacuously (`rc=0`), while `W409.lean` now REJECTS it (`rc=1`).
   - New Mutant N1 (`Mutant_N1_SumCubed478`): tighten `480` to `478` in `sum_cubed_lt_480` (note `(1+1.259+5)^3 = 382.5 < 478`,
     so the witness value itself satisfies `< 478`, while the supremum `(1 + 1.259 + 7/1.259)^3 ≈ 478.0228 > 478`):
     verify Lean kernel REJECTS the proof (`rc=1`).
   - New Mutant N2 (`Mutant_N2_IndirectLogWidthVacuous`): add contradictory `∧ p < 0` inside `hwidth` of the
     indirectly-tested lemma `logarithmic_width` (and `endpoint_height_budget`): standalone `EndpointHeightBudget`
     compiles vacuously (`rc=0`), while `W409.lean` REJECTS it (`rc=1`), confirming indirect non-vacuity propagation.
   - New Mutant N3 (`Mutant_N3_BudgetRegimeLock`): strengthen `hwidth` in `endpoint_height_budget` to require
     `K = 1 ∧ c = 1 ∧ W = 1 ∧ t ≤ 2 ∧ c^t ≤ W^t * p`: `W409.lean` compiles (`rc=0`), confirming experimentally
     the scope boundary stated in `README.md` ("Limits": all budget witnesses have `t ∈ {1, 2}` and `K = c = W = 1`).

CHECKOUT67 is strictly read-only. All temporary files and logs are written under OUT.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time
from collections import Counter

CHECKOUT67 = pathlib.Path("CHECKOUT67")
AUDIT_DIR = CHECKOUT67 / "research/independent/cp408-409-lean-audit"
OUT = pathlib.Path("OUT")
WORK = OUT / "pr67_work"
WORK.mkdir(parents=True, exist_ok=True)

LEAN_BIN = pathlib.Path.home() / ".elan/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean"
MATHLIB_LAKE_ROOT = pathlib.Path("HOME/xdev/OpenAINavierStokesEuler/NavierStokesAndEuler/.lake")

SIX_FILES = [
    ("ComplementaryQuarter", "computations/formal/cp408/ComplementaryQuarter.lean", "8c0222b0"),
    ("DisjointSwapHalfSum", "computations/formal/cp408/DisjointSwapHalfSum.lean", "96b1c3b4"),
    ("RootedRecord", "computations/formal/cp408/RootedRecord.lean", "7b2af5b2"),
    ("SealedOperandGluing", "computations/formal/cp408/SealedOperandGluing.lean", "01854427"),
    ("CubicCoveringArithmetic", "computations/formal/cp409/CubicCoveringArithmetic.lean", "f0b6b66a"),
    ("EndpointHeightBudget", "computations/formal/cp409/EndpointHeightBudget.lean", "de570062"),
]

FORBIDDEN_KEYWORDS = [
    "sorry",
    "admit",
    "native_decide",
    "axiom",
    "#eval",
    "run_cmd",
    "IO.",
    "unsafe",
    "extern",
    "implemented_by",
]


def discover_lean_path() -> str:
    dirs: list[str] = []
    for root, dirnames, _ in os.walk(MATHLIB_LAKE_ROOT, followlinks=True):
        p = pathlib.Path(root)
        if p.name == "lean" and p.parent.name == "lib" and p.parent.parent.name == "build":
            dirs.append(str(p))
            dirnames[:] = []
    dirs.sort()
    if not dirs:
        raise RuntimeError(f"No build/lib/lean directories under {MATHLIB_LAKE_ROOT}")
    return ":".join(dirs)


def git_out(args: list[str]) -> str:
    r = subprocess.run(
        ["git", "-C", str(CHECKOUT67), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return r.stdout.strip()


def run_lean(lean_file: pathlib.Path, lean_path: str) -> dict[str, object]:
    env = os.environ.copy()
    env["LEAN_PATH"] = lean_path
    t0 = time.monotonic()
    r = subprocess.run(
        [str(LEAN_BIN), "-DautoImplicit=false", str(lean_file)],
        capture_output=True,
        text=True,
        env=env,
        timeout=900,
    )
    dt = time.monotonic() - t0
    lines = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    return {
        "file": str(lean_file),
        "returncode": r.returncode,
        "seconds": round(dt, 2),
        "stdout": r.stdout,
        "stderr": r.stderr,
        "lines": lines,
    }


def parse_compile_output_txt(path: pathlib.Path) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    cur: str | None = None
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("Compiler:"):
            continue
        if line.startswith("== "):
            cur = line[3:].split()[0]
            sections[cur] = []
        elif line.startswith("rc="):
            continue
        elif cur is not None:
            sections[cur].append(line)
    return sections


def scan_forbidden(path: pathlib.Path) -> dict[str, list[int]]:
    hits: dict[str, list[int]] = {}
    for idx, raw in enumerate(path.read_text().splitlines(), 1):
        code = raw.split("--")[0]
        code_no_print = re.sub(r"#print\s+axioms\b", "", code)
        for tok in FORBIDDEN_KEYWORDS:
            if tok == "IO.":
                pat = r"\bIO\."
            elif tok.startswith("#"):
                pat = re.escape(tok) + r"\b"
            else:
                pat = r"\b" + re.escape(tok) + r"\b"
            if re.search(pat, code_no_print):
                hits.setdefault(tok, []).append(idx)
    return hits


def classify_axiom_line(line: str) -> str:
    if line.endswith("does not depend on any axioms"):
        return "none"
    m = re.search(r"depends on axioms: \[([^\]]+)\]$", line)
    if not m:
        return f"UNRECOGNIZED:{line}"
    axs = tuple(sorted(x.strip() for x in m.group(1).split(",")))
    return ",".join(axs)


def main() -> int:
    summary: dict[str, object] = {}

    # 0. Pre-check cleanliness and HEAD
    status_before = git_out(["status", "--porcelain"])
    assert status_before == "", f"CHECKOUT67 dirty before run: {status_before}"
    head_sha = git_out(["rev-parse", "HEAD"])
    assert head_sha.startswith("c3a8a8f4"), f"Unexpected HEAD: {head_sha}"
    base_sha = git_out(["merge-base", "HEAD", "origin/main"])
    lean_ver = subprocess.run([str(LEAN_BIN), "--version"], capture_output=True, text=True, check=True).stdout.strip()
    lean_path = discover_lean_path()
    print(f"HEAD={head_sha}\nBASE={base_sha}\nLEAN={lean_ver}")
    summary["head"] = head_sha
    summary["base"] = base_sha
    summary["lean_version"] = lean_ver

    # 1. Verify blobs at base 5804a027 and origin/main d743baab match README short SHAs
    blob_checks = []
    for label, rel, readme_short in SIX_FILES:
        b_base = git_out(["rev-parse", f"5804a027:{rel}"])
        b_main = git_out(["rev-parse", f"origin/main:{rel}"])
        b_head = git_out(["rev-parse", f"HEAD:{rel}"])
        ok = (b_base == b_main == b_head) and b_base.startswith(readme_short)
        blob_checks.append({
            "label": label,
            "path": rel,
            "readme_short": readme_short,
            "blob_sha": b_base,
            "unchanged_on_main_and_head": b_base == b_main == b_head,
            "matches_readme": ok,
        })
        print(f"[BLOB] {label:25s} {b_base[:8]} (readme={readme_short}) ok={ok}")
        assert ok, f"Blob mismatch for {rel}"
    summary["blobs"] = blob_checks

    # 2. Test assemble.sh from (a) repository root, (b) its own directory (`bash assemble.sh`), (c) OUT
    r_root = subprocess.run(
        ["bash", "research/independent/cp408-409-lean-audit/assemble.sh"],
        cwd=str(CHECKOUT67),
        capture_output=True,
        text=True,
        check=True,
    )
    r_own = subprocess.run(
        ["bash", "assemble.sh"],
        cwd=str(AUDIT_DIR),
        capture_output=True,
        text=True,
        check=True,
    )
    r_ext = subprocess.run(
        ["bash", str(AUDIT_DIR / "assemble.sh")],
        cwd=str(OUT),
        capture_output=True,
        text=True,
        check=True,
    )
    w409_root = WORK / "W409_from_root.lean"
    w409_own = WORK / "W409_from_own_dir.lean"
    w409_root.write_text(r_root.stdout)
    w409_own.write_text(r_own.stdout)
    sha_root = hashlib.sha256(r_root.stdout.encode()).hexdigest()
    sha_own = hashlib.sha256(r_own.stdout.encode()).hexdigest()
    sha_ext = hashlib.sha256(r_ext.stdout.encode()).hexdigest()
    assemble_equal = (r_root.stdout == r_own.stdout == r_ext.stdout) and (r_root.stderr == r_own.stderr == r_ext.stderr == "")
    print(f"[ASSEMBLE] from_root == from_own_dir == from_OUT: {assemble_equal} (sha256={sha_root}, bytes={len(r_root.stdout)})")
    assert assemble_equal

    # Also test that `set -euo pipefail` in assemble.sh really stops with non-zero exit on error (in a temp non-git dir)
    broken_dir = WORK / "broken_assemble_test"
    broken_dir.mkdir(exist_ok=True)
    (broken_dir / "assemble.sh").write_text((AUDIT_DIR / "assemble.sh").read_text())
    # Note: broken_dir is inside OUT (OUT), which is NOT a git repo!
    r_broken = subprocess.run(["bash", "assemble.sh"], cwd=str(broken_dir), capture_output=True, text=True)
    print(f"[ASSEMBLE ERROR STOP] outside git / missing files -> rc={r_broken.returncode} (expected != 0)")
    assert r_broken.returncode != 0

    summary["assemble_tests"] = {
        "from_root_rc": r_root.returncode,
        "from_own_dir_rc": r_own.returncode,
        "from_out_rc": r_ext.returncode,
        "byte_identical": assemble_equal,
        "w409_sha256": sha_root,
        "w409_lines": len(r_root.stdout.splitlines()),
        "error_stop_outside_git_rc": r_broken.returncode,
    }

    # 3. Keyword scan
    scan_results = {}
    for _, rel, _ in SIX_FILES:
        scan_results[rel] = scan_forbidden(CHECKOUT67 / rel)
    scan_results["Witnesses409.lean"] = scan_forbidden(AUDIT_DIR / "Witnesses409.lean")
    print(f"[SCAN] forbidden hits: { {k: v for k, v in scan_results.items() if v} }")
    assert all(not v for v in scan_results.values())
    summary["keyword_scan"] = scan_results

    # 4. Standalone kernel replay of all 6 files + comparison with compile_output.txt
    archived_sections = parse_compile_output_txt(AUDIT_DIR / "compile_output.txt")
    replay_files = {}
    all_38_lines: list[str] = []
    for label, rel, _ in SIX_FILES:
        src_path = CHECKOUT67 / rel
        if label == "SealedOperandGluing":
            # Compile both unchanged (37th/9 lines) and copy with `#print axioms CP408.mem_available`
            res_unchanged = run_lean(src_path, lean_path)
            assert res_unchanged["returncode"] == 0 and res_unchanged["stderr"] == ""
            assert len(res_unchanged["lines"]) == 9
            tmp_copy = WORK / "SealedOperandGluing_with_mem_available.lean"
            tmp_copy.write_text(src_path.read_text() + "\n#print axioms CP408.mem_available\n")
            res = run_lean(tmp_copy, lean_path)
            res["unchanged_rc"] = res_unchanged["returncode"]
            res["unchanged_line_count"] = len(res_unchanged["lines"])
        else:
            res = run_lean(src_path, lean_path)
        assert res["returncode"] == 0, f"Lean failed on {label}: {res['stderr']}"
        assert res["stderr"] == "", f"Stderr non-empty on {label}: {res['stderr']}"
        sorted_lines = sorted(res["lines"])
        archived = archived_sections[label]
        matches = (sorted_lines == archived)
        print(f"[LEAN 6] {label:25s} rc={res['returncode']} sec={res['seconds']:5.2f} lines={len(sorted_lines):2d} match_compile_output={matches}")
        assert matches, f"Mismatch on {label}:\nGOT: {sorted_lines}\nEXP: {archived}"
        all_38_lines.extend(sorted_lines)
        replay_files[label] = {
            "returncode": res["returncode"],
            "seconds": res["seconds"],
            "raw_lines": res["lines"],
            "sorted_lines": sorted_lines,
            "matches_compile_output_txt": matches,
        }

    axiom_buckets = Counter(classify_axiom_line(ln) for ln in all_38_lines)
    print(f"[AXIOM BUCKETS 38] {dict(axiom_buckets)}")
    assert len(all_38_lines) == 38
    assert axiom_buckets["Classical.choice,Quot.sound,propext"] == 30
    assert axiom_buckets["Quot.sound,propext"] == 3
    assert axiom_buckets["propext"] == 4
    assert axiom_buckets["none"] == 1
    summary["replay_six_files"] = replay_files
    summary["axiom_buckets_38"] = dict(axiom_buckets)

    # 5. Compile W409.lean and compare line-by-line (NOT sorted — raw order!) with compile_output.txt
    res_w409 = run_lean(w409_root, lean_path)
    assert res_w409["returncode"] == 0 and res_w409["stderr"] == ""
    w409_archived = archived_sections["W409"]
    w409_exact_match = (res_w409["lines"] == w409_archived)
    print(f"[W409] rc={res_w409['returncode']} sec={res_w409['seconds']:5.2f} lines={len(res_w409['lines'])} exact_raw_match={w409_exact_match}")
    assert w409_exact_match, f"W409 mismatch:\nGOT: {res_w409['lines']}\nEXP: {w409_archived}"
    assert len(res_w409["lines"]) == 10
    summary["replay_w409"] = {
        "returncode": res_w409["returncode"],
        "seconds": res_w409["seconds"],
        "lines": res_w409["lines"],
        "exact_match_compile_output_txt": w409_exact_match,
    }

    # 6. Mutants: M3 (re-run) + N1, N2, N3 (new mutants)
    cubic_src = (CHECKOUT67 / "computations/formal/cp409/CubicCoveringArithmetic.lean").read_text()
    budget_src = (CHECKOUT67 / "computations/formal/cp409/EndpointHeightBudget.lean").read_text()
    witness_src = (AUDIT_DIR / "Witnesses409.lean").read_text()

    def build_w409_custom(cubic_text: str, budget_text: str, witness_text: str) -> str:
        imports = sorted({
            ln for ln in (cubic_text.splitlines() + budget_text.splitlines())
            if ln.startswith("import")
        })
        c_body = [ln for ln in cubic_text.splitlines() if not re.match(r"^(import|#print axioms)", ln)]
        b_body = [ln for ln in budget_text.splitlines() if not re.match(r"^(import|#print axioms)", ln)]
        return "\n".join(imports + c_body + b_body) + "\n" + witness_text

    mutants_report = {}

    # Mutant M3 (re-run): contradictory hypothesis `(hvac : b < 1)` on `cube_root_lower_rational`
    target_m3 = "theorem cube_root_lower_rational (s b : ℝ) (hs : 0 < s) (h : s^3 = 2) (hb : s ≤ b) :"
    repl_m3 = "theorem cube_root_lower_rational (s b : ℝ) (hs : 0 < s) (h : s^3 = 2) (hb : s ≤ b) (hvac : b < 1) :"
    assert cubic_src.count(target_m3) == 1
    cubic_m3 = cubic_src.replace(target_m3, repl_m3, 1)
    m3_standalone_path = WORK / "Mutant_M3_Standalone.lean"
    m3_standalone_path.write_text(cubic_m3)
    res_m3_sa = run_lean(m3_standalone_path, lean_path)

    m3_w409_path = WORK / "Mutant_M3_W409.lean"
    m3_w409_path.write_text(build_w409_custom(cubic_m3, budget_src, witness_src))
    res_m3_w409 = run_lean(m3_w409_path, lean_path)
    print(f"[MUTANT M3] standalone_rc={res_m3_sa['returncode']} (vacuous ok), W409_rc={res_m3_w409['returncode']} (REJECTED by new witness)")
    assert res_m3_sa["returncode"] == 0 and res_m3_w409["returncode"] != 0
    mutants_report["M3_retest_cube_root_lower_vacuous"] = {
        "standalone_rc": res_m3_sa["returncode"],
        "w409_rc": res_m3_w409["returncode"],
        "w409_error_excerpt": (res_m3_w409["stdout"] + res_m3_w409["stderr"]).strip()[:400],
    }

    # New Mutant N1: tighten 480 -> 478 in `sum_cubed_lt_480`
    # Note: `(1 + 1.259 + 5)^3 = 382.499 < 478`, so the witness point satisfies `< 478`,
    # whereas `(1 + 1.259 + 7/1.259)^3 ≈ 478.02284 > 478`! Tests kernel sharpness of the 480 bound.
    target_n1 = "(a+b+d)^3 < 480 := by"
    repl_n1 = "(a+b+d)^3 < 478 := by"
    target_n1_step = "_ < 480 := by norm_num [r]"
    assert cubic_src.count(target_n1) == 1 and cubic_src.count(target_n1_step) == 1
    cubic_n1 = cubic_src.replace(target_n1, repl_n1, 1).replace(target_n1_step, "_ < 478 := by norm_num [r]", 1)
    witness_n1 = witness_src.replace("(1 + 1259/1000 + 5 : ℝ) ^ 3 < 480", "(1 + 1259/1000 + 5 : ℝ) ^ 3 < 478", 1)
    n1_path = WORK / "Mutant_N1_SumCubed478_W409.lean"
    n1_path.write_text(build_w409_custom(cubic_n1, budget_src, witness_n1))
    res_n1 = run_lean(n1_path, lean_path)
    print(f"[MUTANT N1] sum_cubed_lt_480 tightened 480->478: W409_rc={res_n1['returncode']} (REJECTED by kernel)")
    assert res_n1["returncode"] != 0
    mutants_report["N1_sum_cubed_480_to_478"] = {
        "w409_rc": res_n1["returncode"],
        "error_excerpt": (res_n1["stdout"] + res_n1["stderr"]).strip()[:400],
    }

    # New Mutant N2: indirect lemma vacuity check on `logarithmic_width` (not called directly in Witnesses409.lean!)
    # Bundle contradictory `∧ p < 0` into `hwidth` in `logarithmic_width` and `endpoint_height_budget` (keeping arity identical!).
    budget_n2 = (
        budget_src
        .replace("(hwidth : c^t ≤ W^t*p) :", "(hwidth : c^t ≤ W^t*p ∧ p < 0) :", 1)
        .replace("have hh := Real.log_le_log (show 0 < c^t by positivity) hwidth",
                 "have hh := Real.log_le_log (show 0 < c^t by positivity) hwidth.1", 1)
        .replace("    (hwidth : c^t ≤ W^t*p)\n", "    (hwidth : c^t ≤ W^t*p ∧ p < 0)\n", 1)
    )
    n2_sa_path = WORK / "Mutant_N2_IndirectLogWidthVacuous_Standalone.lean"
    n2_sa_path.write_text(budget_n2)
    res_n2_sa = run_lean(n2_sa_path, lean_path)

    n2_w409_path = WORK / "Mutant_N2_IndirectLogWidthVacuous_W409.lean"
    n2_w409_path.write_text(build_w409_custom(cubic_src, budget_n2, witness_src))
    res_n2_w409 = run_lean(n2_w409_path, lean_path)
    print(f"[MUTANT N2] indirect logarithmic_width vacuous: standalone_rc={res_n2_sa['returncode']} (vacuous ok), W409_rc={res_n2_w409['returncode']} (REJECTED via endpoint_height_budget)")
    assert res_n2_sa["returncode"] == 0 and res_n2_w409["returncode"] != 0
    mutants_report["N2_indirect_logarithmic_width_vacuous"] = {
        "standalone_rc": res_n2_sa["returncode"],
        "w409_rc": res_n2_w409["returncode"],
        "w409_error_excerpt": (res_n2_w409["stdout"] + res_n2_w409["stderr"]).strip()[:400],
    }

    # New Mutant N3: regime-lock mutant on `endpoint_height_budget` (`K = 1 ∧ c = 1 ∧ W = 1 ∧ t ≤ 2 ∧ c^t ≤ W^t*p`)
    # Tests whether any witness in Witnesses409.lean exercises `t > 2` or `(K, c, W) ≠ (1, 1, 1)`.
    budget_n3 = (
        budget_src
        .replace("    (hwidth : c^t ≤ W^t*p)\n", "    (hwidth : K = 1 ∧ c = 1 ∧ W = 1 ∧ t ≤ 2 ∧ c^t ≤ W^t*p)\n", 1)
        .replace("have hw := logarithmic_width t hc hW hp hwidth",
                 "have hw := logarithmic_width t hc hW hp hwidth.2.2.2.2", 1)
    )
    n3_w409_path = WORK / "Mutant_N3_RegimeLock_K1_t_le_2_W409.lean"
    n3_w409_path.write_text(build_w409_custom(cubic_src, budget_n3, witness_src))
    res_n3_w409 = run_lean(n3_w409_path, lean_path)
    print(f"[MUTANT N3] regime lock (K=c=W=1, t<=2) on endpoint_height_budget: W409_rc={res_n3_w409['returncode']} (SURVIVES -> confirms README Limits scope)")
    assert res_n3_w409["returncode"] == 0
    mutants_report["N3_regime_lock_K1_c1_W1_t_le_2"] = {
        "w409_rc": res_n3_w409["returncode"],
        "w409_lines_count": len(res_n3_w409["lines"]),
    }

    summary["mutants"] = mutants_report

    # 7. Post-check cleanliness
    status_after = git_out(["status", "--porcelain"])
    assert status_after == "", f"CHECKOUT67 dirty after run: {status_after}"
    summary["checkout67_clean_before_and_after"] = True

    (OUT / "pr67_corr_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print("Saved summary to", OUT / "pr67_corr_summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
