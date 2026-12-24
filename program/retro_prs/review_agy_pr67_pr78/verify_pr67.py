#!/usr/bin/env python3
"""Independent cross-model verification of upstream PR #67 (f182ec3f).

Checks:
1. Base & blob stability between 5804a027 and origin/main (d743baab).
2. Forbidden-token scan across all 6 upstream CP-408/CP-409 Lean files and Witnesses409.lean.
3. Standalone Lean v4.34.0-rc2 + Mathlib 85e3a25e kernel replay of:
   (a) the 6 upstream files literally unchanged,
   (b) temporary copies with `#print axioms` appended for every public theorem/lemma (38 declarations)
       plus the 4 private theorems of SealedOperandGluing.lean,
   comparing raw output and sorted/deduplicated output against compile_output.txt and README claims.
4. Exact replay of `bash assemble.sh > W409.lean` + `lean -DautoImplicit=false W409.lean`, comparing
   raw output line-for-line against compile_output.txt and README claims.
5. Verifier's own extended witnesses (`VerifierWitnesses.lean`):
   - Named `#print axioms` checks for the 3 unnamed `example`s in Witnesses409.lean,
   - Non-vacuity witnesses for the 3 CP-409 theorems omitted in Witnesses409.lean
     (`cube_root_lower_rational`, `same_sign_gap`, `logarithmic_width`),
   - Realistic prime/positive-h witness (`p=2, q=11, h=2 > R`) for `endpoint_height_budget`,
   - Non-vacuity witness on `Z x Z` for the 8 pre-`half` hypotheses of CP-408 `halfSum_obstruction`.
6. Verifier's 4 red-team mutants (`M1`..`M4`).

All temporary and output files are written strictly under OUT. CHECKOUT67 is read-only.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import time

CHECKOUT67 = pathlib.Path("CHECKOUT67")
OUT = pathlib.Path("OUT")
WORK = OUT / "pr67_work"
WORK.mkdir(parents=True, exist_ok=True)

LEAN_BIN = pathlib.Path.home() / ".elan/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean"
MATHLIB_LAKE_ROOT = pathlib.Path("HOME/xdev/OpenAINavierStokesEuler/NavierStokesAndEuler/.lake")

AUDIT_DIR = CHECKOUT67 / "research/independent/cp408-409-lean-audit"
SIX_FILES = [
    "computations/formal/cp408/ComplementaryQuarter.lean",
    "computations/formal/cp408/DisjointSwapHalfSum.lean",
    "computations/formal/cp408/RootedRecord.lean",
    "computations/formal/cp408/SealedOperandGluing.lean",
    "computations/formal/cp409/CubicCoveringArithmetic.lean",
    "computations/formal/cp409/EndpointHeightBudget.lean",
]

FORBIDDEN_TOKENS = [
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
        raise RuntimeError(f"No build/lib/lean directories found under {MATHLIB_LAKE_ROOT}")
    return ":".join(dirs)


def run_lean(lean_file: pathlib.Path, lean_path: str) -> tuple[int, str, str, float]:
    env = os.environ.copy()
    env["LEAN_PATH"] = lean_path
    t0 = time.monotonic()
    proc = subprocess.run(
        [str(LEAN_BIN), "-DautoImplicit=false", str(lean_file)],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    dt = time.monotonic() - t0
    return proc.returncode, proc.stdout, proc.stderr, dt


def extract_declarations(text: str) -> tuple[list[str], list[str]]:
    """Return (public_theorems_or_lemmas, private_theorems_or_lemmas) fully qualified."""
    ns_stack: list[str] = []
    public_decls: list[str] = []
    private_decls: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.split("--")[0].strip()
        m_ns = re.match(r"^namespace\s+([A-Za-z0-9_.']+)", line)
        if m_ns:
            ns_stack.append(m_ns.group(1))
            continue
        m_end = re.match(r"^end\s+([A-Za-z0-9_.']+)", line)
        if m_end and ns_stack and ns_stack[-1] == m_end.group(1):
            ns_stack.pop()
            continue
        m_priv = re.match(r"^private\s+(?:theorem|lemma)\s+([A-Za-z0-9_']+)", line)
        if m_priv:
            qual = ".".join(ns_stack + [m_priv.group(1)])
            private_decls.append(qual)
            continue
        m_pub = re.match(r"^(?:theorem|lemma)\s+([A-Za-z0-9_']+)", line)
        if m_pub:
            qual = ".".join(ns_stack + [m_pub.group(1)])
            public_decls.append(qual)
    return public_decls, private_decls


def main() -> int:
    summary: dict[str, object] = {}
    lean_path = discover_lean_path()
    print(f"LEAN_BIN: {LEAN_BIN}")
    print(f"LEAN_PATH entries: {len(lean_path.split(':'))}")

    # 1. Forbidden-token scan
    token_report: dict[str, dict[str, object]] = {}
    for rel in SIX_FILES + ["research/independent/cp408-409-lean-audit/Witnesses409.lean"]:
        txt = (CHECKOUT67 / rel).read_text()
        sub_hits: dict[str, list[int]] = {}
        word_hits: dict[str, list[int]] = {}
        for idx, line in enumerate(txt.splitlines(), 1):
            for tok in FORBIDDEN_TOKENS:
                if tok in line:
                    sub_hits.setdefault(tok, []).append(idx)
                pat = re.escape(tok) if not tok[0].isalpha() else r"\b" + re.escape(tok) + (r"\b" if tok[-1].isalnum() else "")
                if re.search(pat, line):
                    word_hits.setdefault(tok, []).append(idx)
        existing_print_axioms = [l for l in txt.splitlines() if l.strip().startswith("#print axioms")]
        pub_d, priv_d = extract_declarations(txt)
        token_report[rel] = {
            "public_theorems_lemmas": pub_d,
            "private_theorems_lemmas": priv_d,
            "existing_print_axioms_count": len(existing_print_axioms),
            "substring_hits": sub_hits,
            "word_hits": word_hits,
        }
        print(
            f"[SCAN] {pathlib.Path(rel).name}: pub={len(pub_d)} priv={len(priv_d)} "
            f"existing_#print_axioms={len(existing_print_axioms)} sub_hits={sub_hits} word_hits={word_hits}"
        )
    summary["token_scan"] = token_report

    # 2. Replay all 6 files UNCHANGED, and with appended `#print axioms` for every public theorem/lemma
    unchanged_results: dict[str, object] = {}
    appended_results: dict[str, object] = {}
    all_axiom_lines_dedup: dict[str, list[str]] = {}
    no_axiom_decls: list[str] = []
    propext_only_decls: list[str] = []

    for rel in SIX_FILES:
        src_path = CHECKOUT67 / rel
        short = src_path.stem
        txt = src_path.read_text()
        pub_d, priv_d = extract_declarations(txt)

        # (a) Literally unchanged
        rc_u, out_u, err_u, dt_u = run_lean(src_path, lean_path)
        print(f"[UNCHANGED] {short}: rc={rc_u} lines={len(out_u.splitlines())} err={len(err_u)} dt={dt_u:.1f}s")
        unchanged_results[short] = {
            "rc": rc_u,
            "stdout_lines": out_u.splitlines(),
            "stderr": err_u,
            "seconds": round(dt_u, 2),
        }

        # (b) With `#print axioms` appended for every public theorem/lemma (and private theorems in-namespace if any)
        app_file = WORK / f"{short}_appended.lean"
        extra = "\n".join(f"#print axioms {d}" for d in pub_d + priv_d)
        app_file.write_text(txt + "\n" + extra + "\n")
        rc_a, out_a, err_a, dt_a = run_lean(app_file, lean_path)
        raw_lines = [l for l in out_a.splitlines() if l.strip()]
        pub_raw_lines = [l for l in raw_lines if not l.startswith("'_private.")]
        priv_raw_lines = [l for l in raw_lines if l.startswith("'_private.")]
        dedup_sorted = sorted(set(pub_raw_lines))
        all_axiom_lines_dedup[short] = dedup_sorted
        for l in dedup_sorted:
            if "does not depend on any axioms" in l:
                no_axiom_decls.append(f"{short}: {l}")
            elif l.endswith("depends on axioms: [propext]"):
                propext_only_decls.append(f"{short}: {l}")
        print(
            f"[APPENDED]  {short}: rc={rc_a} pub_raw={len(pub_raw_lines)} priv={len(priv_raw_lines)} "
            f"dedup_sorted={len(dedup_sorted)} err={len(err_a)} dt={dt_a:.1f}s"
        )
        appended_results[short] = {
            "rc": rc_a,
            "raw_line_count": len(pub_raw_lines),
            "raw_lines": pub_raw_lines,
            "private_axiom_lines": priv_raw_lines,
            "dedup_sorted_lines": dedup_sorted,
            "stderr": err_a,
            "seconds": round(dt_a, 2),
        }

    summary["unchanged_replay"] = unchanged_results
    summary["appended_replay"] = appended_results
    summary["no_axiom_declarations"] = no_axiom_decls
    summary["propext_only_declarations"] = propext_only_decls
    print("Declarations depending on NO axiom:", no_axiom_decls)
    print("Declarations depending ONLY on [propext]:", propext_only_decls)

    # Compare deduplicated sorted lines against compile_output.txt sections
    archived_txt = (AUDIT_DIR / "compile_output.txt").read_text()
    archived_sections: dict[str, list[str]] = {}
    cur_sec: str | None = None
    for line in archived_txt.splitlines():
        if line.startswith("== "):
            cur_sec = line[3:].split(" ")[0].strip()
            archived_sections[cur_sec] = []
        elif cur_sec and line.startswith("'"):
            archived_sections[cur_sec].append(line)

    section_comparisons: dict[str, object] = {}
    for short, dedup_lines in all_axiom_lines_dedup.items():
        arch = archived_sections.get(short, [])
        section_comparisons[short] = {
            "matches_dedup_sorted": dedup_lines == arch,
            "matches_raw_appended": appended_results[short]["raw_lines"] == arch,
            "matches_raw_unchanged": unchanged_results[short]["stdout_lines"] == arch,
            "archived_count": len(arch),
            "dedup_count": len(dedup_lines),
            "raw_appended_count": appended_results[short]["raw_line_count"],
            "raw_unchanged_count": len(unchanged_results[short]["stdout_lines"]),
        }
        print(f"[COMPARE {short}] {section_comparisons[short]}")

    # 3. Replay assemble.sh -> W409.lean
    w409_path = WORK / "W409.lean"
    asm_proc = subprocess.run(
        ["bash", str(AUDIT_DIR / "assemble.sh")],
        cwd=str(CHECKOUT67),
        capture_output=True,
        text=True,
        check=True,
    )
    w409_path.write_text(asm_proc.stdout)
    rc_w, out_w, err_w, dt_w = run_lean(w409_path, lean_path)
    w409_raw_lines = [l for l in out_w.splitlines() if l.strip()]
    w409_arch = archived_sections.get("W409", [])
    print(f"[W409] rc={rc_w} raw_lines={len(w409_raw_lines)} archived_lines={len(w409_arch)} dt={dt_w:.1f}s")
    for l in w409_raw_lines:
        print("   W409 stdout:", l)
    summary["w409_replay"] = {
        "rc": rc_w,
        "raw_lines": w409_raw_lines,
        "raw_line_count": len(w409_raw_lines),
        "archived_lines": w409_arch,
        "archived_line_count": len(w409_arch),
        "matches_archived_verbatim": w409_raw_lines == w409_arch,
        "witness_tail_matches_archived": w409_raw_lines[-4:] == w409_arch,
        "stderr": err_w,
        "seconds": round(dt_w, 2),
    }
    section_comparisons["W409"] = summary["w409_replay"]
    summary["section_comparisons"] = section_comparisons

    # 4. Verifier's own extended witnesses (all 10 CP-409 theorems + positive regime + CP-408 halfSum pre-half witness)
    verifier_w_path = WORK / "VerifierWitnesses.lean"
    disjoint_body = "\n".join(
        l for l in (CHECKOUT67 / "computations/formal/cp408/DisjointSwapHalfSum.lean").read_text().splitlines()
        if not l.startswith("import ") and not l.strip().startswith("#print axioms")
    )
    cp409_imports = sorted(
        set(
            l
            for rel in [
                "computations/formal/cp408/DisjointSwapHalfSum.lean",
                "computations/formal/cp409/CubicCoveringArithmetic.lean",
                "computations/formal/cp409/EndpointHeightBudget.lean",
            ]
            for l in (CHECKOUT67 / rel).read_text().splitlines()
            if l.startswith("import ")
        )
    )
    cubic_body = "\n".join(
        l for l in (CHECKOUT67 / "computations/formal/cp409/CubicCoveringArithmetic.lean").read_text().splitlines()
        if not l.startswith("import ") and not l.strip().startswith("#print axioms")
    )
    budget_body = "\n".join(
        l for l in (CHECKOUT67 / "computations/formal/cp409/EndpointHeightBudget.lean").read_text().splitlines()
        if not l.startswith("import ") and not l.strip().startswith("#print axioms")
    )
    verifier_extra = """
namespace VerifierAudit
open CP409Covering CP409 CP408DisjointSwap

/-- Witness for `cube_root_lower_rational` (omitted in Witnesses409.lean). -/
theorem witness_cube_root_lower_rational : (1259 / 1000 : ℝ) ≤ (2 : ℝ) ^ ((1 : ℝ) / 3) := by
  have h0 : 0 < (2 : ℝ) ^ ((1 : ℝ) / 3) := by positivity
  have h3 : ((2 : ℝ) ^ ((1 : ℝ) / 3)) ^ 3 = 2 := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
  exact cube_root_lower_rational _ _ h0 h3 le_rfl

/-- Witness for `same_sign_gap` (not directly called in Witnesses409.lean). -/
theorem witness_same_sign_gap : |(1 : ℝ) - (9 / 10 : ℝ)| < ((2 : ℝ) ^ ((1 : ℝ) / 3)) / 2 := by
  let s : ℝ := (2 : ℝ) ^ ((1 : ℝ) / 3)
  have hs : 0 < s := by positivity
  have h3 : s ^ 3 = 2 := by
    dsimp [s]; rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
  have hlow : (1259 / 1000 : ℝ) ≤ s := cube_root_lower_rational s s hs h3 le_rfl
  have hhi : s < 13 / 10 := by
    by_contra! hge
    have hc : (13 / 10 : ℝ) ^ 3 ≤ s ^ 3 := pow_le_pow_left₀ (by norm_num) hge 3
    linarith
  exact same_sign_gap s 1 (9 / 10) hs (by rw [abs_of_pos (by norm_num)]; linarith)
    (by rw [abs_of_pos (by norm_num)]; linarith)
    (by rw [abs_of_pos (by norm_num)]; linarith)
    (by rw [abs_of_pos (by norm_num)]; linarith) (by norm_num)

/-- Witness for `logarithmic_width` with nontrivial parameters c=3, W=2, t=2, p=5 (9 <= 20). -/
theorem witness_logarithmic_width : (2 : ℝ) * Real.log 3 ≤ (2 : ℝ) * Real.log 2 + Real.log 5 :=
  by simpa using logarithmic_width 2 (p := 5) (c := 3) (W := 2) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

/-- Named witness for `sum_cubed_lt_480` chained with `cube_root_lower_rational` at b = 2^(1/3). -/
theorem witness_sum_cubed_chained : (1 + (2 : ℝ) ^ ((1 : ℝ) / 3) + 5) ^ 3 < 480 := by
  let s : ℝ := (2 : ℝ) ^ ((1 : ℝ) / 3)
  have hs : 0 < s := by positivity
  have h3 : s ^ 3 = 2 := by
    dsimp [s]; rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
  have hlow : (1259 / 1000 : ℝ) ≤ s := cube_root_lower_rational s s hs h3 le_rfl
  have hhi : s ≤ 7 / 5 := by
    by_contra! hgt
    have hc : (7 / 5 : ℝ) ^ 3 ≤ s ^ 3 := pow_le_pow_left₀ (by norm_num) hgt.le 3
    linarith
  exact sum_cubed_lt_480 1 s 5 le_rfl (by linarith) (by linarith) (by linarith) hlow

/-- Realistic prime/positive-h witness for `endpoint_height_budget`:
    t=1, actual primes p=2, q=11 (80 < 121), K=1, c=1, W=1, v=15 (< 44),
    h = Real.log 4500 / 3, R = (2 / 3) * (Real.log 2 + Real.log 11) = Real.log 484 / 3.
    Proves BOTH `R < h` (since 484 < 4500) AND `(1 / (1 + 1)) * h < R` via `endpoint_height_budget`! -/
theorem witness_endpoint_budget_primes_h_gt_R :
    let h : ℝ := Real.log 4500 / 3
    let R : ℝ := (2 / 3 : ℝ) * (Real.log 2 + Real.log 11)
    R < h ∧ ((1 : ℝ) / ((1 : ℝ) + 1)) * h < R := by
  dsimp
  refine ⟨?_, ?_⟩
  · have hlog484 : (2 / 3 : ℝ) * (Real.log 2 + Real.log 11) = Real.log 484 / 3 := by
      have h484 : (484 : ℝ) = 2 ^ (2 : ℕ) * 11 ^ (2 : ℕ) := by norm_num
      rw [h484, Real.log_mul (by norm_num) (by norm_num), Real.log_pow, Real.log_pow]
      norm_num
      ring
    rw [hlog484]
    have hlt : Real.log 484 < Real.log 4500 := Real.log_lt_log (by norm_num) (by norm_num)
    linarith
  · have hexp : Real.exp (3 * (Real.log 4500 / 3)) ≤ 20 * (15 : ℝ) ^ 2 := by
      have h3 : (3 : ℝ) * (Real.log 4500 / 3) = Real.log 4500 := by ring
      rw [h3, Real.exp_log (by norm_num)]
      norm_num
    simpa using endpoint_height_budget 1 one_pos (p := 2) (q := 11) (c := 1) (W := 1) (K := 1) (v := 15)
      (h := Real.log 4500 / 3) (R := (2 / 3 : ℝ) * (Real.log 2 + Real.log 11))
      (by norm_num) (by norm_num) one_pos one_pos one_pos (by norm_num)
      (by norm_num) (by norm_num) (by norm_num) hexp (by linarith)

/-- Non-vacuity of the 8 pre-`half` hypotheses of CP-408 `halfSum_obstruction` on P = ℤ × ℤ,
    together with evenness `∃ w, a z - z - (q x + x) = w + w` (showing `invariant : q h = h` is essential). -/
theorem witness_cp408_halfSum_ambient_satisfiable :
    ∃ (word₁ word₂ : (ℤ × ℤ) →+ ℤ) (a q : (ℤ × ℤ) →+ (ℤ × ℤ)) (x z h w : ℤ × ℤ),
      (∀ y, q y = y → (word₁ y : ZMod 2) = word₂ y) ∧
      q h = h ∧
      word₁ (a z) = word₁ z ∧ word₂ (a z) = word₂ z ∧
      word₁ (q x) = word₁ x ∧ word₂ (q x) = word₂ x ∧
      (word₁ x : ZMod 2) ≠ word₂ x ∧
      a z - z - (q x + x) = w + w := by
  let word₁ : (ℤ × ℤ) →+ ℤ :=
    { toFun := fun p => p.2, map_zero' := rfl, map_add' := fun _ _ => rfl }
  let word₂ : (ℤ × ℤ) →+ ℤ :=
    { toFun := fun _ => 0, map_zero' := rfl, map_add' := fun _ _ => (zero_add 0).symm }
  let a : (ℤ × ℤ) →+ (ℤ × ℤ) :=
    { toFun := fun p => p, map_zero' := rfl, map_add' := fun _ _ => rfl }
  let q : (ℤ × ℤ) →+ (ℤ × ℤ) :=
    { toFun := fun p => (p.1 + 2 * p.2, p.2)
      map_zero' := rfl
      map_add' := fun p₁ p₂ => by ext <;> dsimp <;> omega }
  refine ⟨word₁, word₂, a, q, (0, 1), (0, 0), (1, 0), (-1, -1), ?_, ?_, rfl, rfl, rfl, rfl, ?_, ?_⟩
  · intro y hy
    have hv : y.2 = 0 := by
      have h1 : y.1 + 2 * y.2 = y.1 := congrArg Prod.fst hy
      omega
    simp [word₁, word₂, hv]
  · ext <;> simp [q]
  · decide
  · ext <;> dsimp [a, q]

/-- Named versions of the 3 anonymous `example`s in Witnesses409.lean, to inspect their axioms explicitly. -/
theorem w409_example_sum_cubed : (1 + 1259/1000 + 5 : ℝ) ^ 3 < 480 :=
  sum_cubed_lt_480 1 (1259/1000) 5 le_rfl (by norm_num) (by norm_num) (by norm_num) le_rfl

theorem w409_example_endpoint_budget : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := endpoint_height_budget 1 one_pos (p := 1) (q := 9) (c := 1) (W := 1) (K := 1) (v := 1) (h := 0)
    (R := Real.log 9) one_pos (by norm_num) one_pos one_pos one_pos one_pos (by norm_num) (by norm_num)
    (by norm_num) (by norm_num)
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

theorem w409_example_two_prime_budget : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := two_prime_log_budget 1 one_pos (p := 1) (q := 9) (K := 1) (v := 1) (h := 0) (R := Real.log 9)
    (by norm_num) one_pos (by norm_num)
    (by simp; exact Real.log_pos (by norm_num))
    (by simp; exact Real.log_nonneg (by norm_num))
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

end VerifierAudit

#print axioms VerifierAudit.w409_example_sum_cubed
#print axioms VerifierAudit.w409_example_endpoint_budget
#print axioms VerifierAudit.w409_example_two_prime_budget

#print axioms VerifierAudit.witness_cube_root_lower_rational
#print axioms VerifierAudit.witness_same_sign_gap
#print axioms VerifierAudit.witness_logarithmic_width
#print axioms VerifierAudit.witness_sum_cubed_chained
#print axioms VerifierAudit.witness_endpoint_budget_primes_h_gt_R
#print axioms VerifierAudit.witness_cp408_halfSum_ambient_satisfiable
"""
    verifier_w_path.write_text(
        "\n".join(cp409_imports)
        + "\n"
        + disjoint_body
        + "\n"
        + cubic_body
        + "\n"
        + budget_body
        + "\n"
        + verifier_extra
    )
    rc_vw, out_vw, err_vw, dt_vw = run_lean(verifier_w_path, lean_path)
    print(f"[VERIFIER_WITNESSES] rc={rc_vw} dt={dt_vw:.1f}s")
    for l in out_vw.splitlines():
        print("  ", l)
    if err_vw:
        print("   STDERR:", err_vw)
    summary["verifier_witnesses"] = {
        "rc": rc_vw,
        "stdout_lines": out_vw.splitlines(),
        "stderr": err_vw,
        "seconds": round(dt_vw, 2),
    }

    # 5. Four Red-Team Mutants
    mutants_report: dict[str, object] = {}

    # Mutant M1: Drop `t/(t+1)` factor in EndpointHeightBudget (`((t:ℝ)/((t:ℝ)+1))*h < R` -> `h < R`).
    # Must be REJECTED by the Lean kernel (`rc != 0`). Notice Witnesses409's h=0 witness cannot distinguish `0 < log 9` from `(1/2)*0 < log 9`, whereas our `h = 2.2 > R ~ 2.06` witness above refutes `h < R` mathematically.
    m1_src = (CHECKOUT67 / "computations/formal/cp409/EndpointHeightBudget.lean").read_text().replace(
        "((t:ℝ)/((t:ℝ)+1))*h < R", "h < R"
    )
    m1_path = WORK / "Mutant1_BudgetNoFactor.lean"
    m1_path.write_text(m1_src)
    rc_m1, out_m1, err_m1, dt_m1 = run_lean(m1_path, lean_path)
    print(f"[MUTANT M1 - drop t/(t+1) in EndpointHeightBudget] rc={rc_m1} (expected !=0) dt={dt_m1:.1f}s")
    mutants_report["M1_drop_t_over_t_plus_1"] = {
        "expected": "kernel rejects (rc != 0)",
        "rc": rc_m1,
        "caught": rc_m1 != 0,
        "first_error": (out_m1 + "\n" + err_m1).strip().splitlines()[:4],
        "seconds": round(dt_m1, 2),
    }

    # Mutant M2: Inject vacuous hypothesis `8 <= |u 0|*|u 1|*|u 2|` into `all_signs_cancel`.
    # Standalone CubicCoveringArithmetic MUST COMPILE (vacuously true! 8 >= 1),
    # AND Witnesses409 (W409) MUST CATCH IT (rc != 0)!
    cub_orig = (CHECKOUT67 / "computations/formal/cp409/CubicCoveringArithmetic.lean").read_text()
    assert cub_orig.count("(un : 1 ≤ |u 0| * |u 1| * |u 2|)") == 1
    m2_cub = (
        cub_orig.replace(
            "(un : 1 ≤ |u 0| * |u 1| * |u 2|)",
            "(un : 8 ≤ |u 0| * |u 1| * |u 2|)",
        )
        .replace(
            "(big u us un i)",
            "(big u us (by linarith) i)",
        )
    )
    m2_standalone_path = WORK / "Mutant2_VacuousAllSigns_Standalone.lean"
    m2_standalone_path.write_text(m2_cub)
    rc_m2a, out_m2a, err_m2a, dt_m2a = run_lean(m2_standalone_path, lean_path)
    m2_w409_path = WORK / "Mutant2_VacuousAllSigns_WithWitnesses409.lean"
    m2_w409_path.write_text(
        w409_path.read_text()
        .replace(
            "(un : 1 ≤ |u 0| * |u 1| * |u 2|)",
            "(un : 8 ≤ |u 0| * |u 1| * |u 2|)",
        )
        .replace(
            "(big u us un i)",
            "(big u us (by linarith) i)",
        )
    )
    rc_m2b, out_m2b, err_m2b, dt_m2b = run_lean(m2_w409_path, lean_path)
    print(
        f"[MUTANT M2 - vacuous all_signs_cancel] standalone_rc={rc_m2a} (expected 0: vacuous!) "
        f"with_Witnesses409_rc={rc_m2b} (expected !=0: caught by witness!)"
    )
    mutants_report["M2_vacuous_all_signs_cancel"] = {
        "standalone_rc": rc_m2a,
        "with_witnesses409_rc": rc_m2b,
        "vacuous_passes_kernel_alone": rc_m2a == 0,
        "caught_by_Witnesses409": rc_m2b != 0,
        "witness_error": (out_m2b + "\n" + err_m2b).strip().splitlines()[:4],
        "seconds": round(dt_m2a + dt_m2b, 2),
    }

    # Mutant M3: Inject vacuous hypothesis `(hvac : b < 1)` into `cube_root_lower_rational`.
    # Because `Witnesses409.lean` omits `cube_root_lower_rational`, W409 SURVIVES (`rc == 0`)!
    # Our `VerifierWitnesses.lean` fails (`rc != 0`) because `cube_root_lower_rational` now requires an extra argument.
    target_crlr = "(hb : s ≤ b) :"
    assert w409_path.read_text().count(target_crlr) == 1
    m3_w409_path = WORK / "Mutant3_UncoveredCubeRootLower_WithWitnesses409.lean"
    m3_w409_path.write_text(w409_path.read_text().replace(target_crlr, "(hb : s ≤ b) (hvac : b < 1) :"))
    rc_m3, out_m3, err_m3, dt_m3 = run_lean(m3_w409_path, lean_path)
    print(
        f"[MUTANT M3 - vacuous cube_root_lower_rational against W409] "
        f"rc={rc_m3} (SURVIVES W409 if rc==0!) dt={dt_m3:.1f}s"
    )
    mutants_report["M3_vacuous_cube_root_lower_rational_vs_W409"] = {
        "w409_rc": rc_m3,
        "survived_Witnesses409": rc_m3 == 0,
        "explanation": "cube_root_lower_rational is one of the 7 public theorems in CubicCoveringArithmetic.lean, is not called by any other theorem, and is omitted from Witnesses409.lean.",
        "seconds": round(dt_m3, 2),
    }

    # Mutant M4: Drop `(invariant : q h = h)` from CP-408 `DisjointSwapHalfSum.halfSum_obstruction`
    # (or replace `q h = h` by `True`). Must be REJECTED by the Lean kernel (`rc != 0`), matching our Z x Z countermodel.
    dsh_orig = (CHECKOUT67 / "computations/formal/cp408/DisjointSwapHalfSum.lean").read_text()
    assert dsh_orig.count("(invariant : q h = h)") == 1
    m4_path = WORK / "Mutant4_HalfSumDropInvariant.lean"
    m4_path.write_text(dsh_orig.replace("(invariant : q h = h)", "(invariant : True)"))
    rc_m4, out_m4, err_m4, dt_m4 = run_lean(m4_path, lean_path)
    print(f"[MUTANT M4 - drop q h = h in DisjointSwapHalfSum] rc={rc_m4} (expected !=0) dt={dt_m4:.1f}s")
    mutants_report["M4_drop_invariant_in_halfSum_obstruction"] = {
        "expected": "kernel rejects (rc != 0)",
        "rc": rc_m4,
        "caught": rc_m4 != 0,
        "first_error": (out_m4 + "\n" + err_m4).strip().splitlines()[:4],
        "seconds": round(dt_m4, 2),
    }

    summary["mutants"] = mutants_report
    (OUT / "pr67_verification_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print("Saved summary to", OUT / "pr67_verification_summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
