#!/usr/bin/env python3
"""Independent V2 audit and mutation test for upstream PR #67 (CP-408 / CP-409 Lean audit).

Read-only with respect to the repository and upstream checkouts; all temporary
Lean compilation units are created in a TemporaryDirectory.
"""
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

CHECKOUT67 = pathlib.Path("/tmp/review_pr67_pr78/checkout67")
LEAN_CACHE_DIR = pathlib.Path("/home/antigravity/red_team_work/repo/lean")
LAKE = "/home/antigravity/.elan/bin/lake"
LEAN = "/home/antigravity/.elan/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean"

FILES = [
    ("ComplementaryQuarter", "computations/formal/cp408/ComplementaryQuarter.lean"),
    ("DisjointSwapHalfSum", "computations/formal/cp408/DisjointSwapHalfSum.lean"),
    ("RootedRecord", "computations/formal/cp408/RootedRecord.lean"),
    ("SealedOperandGluing", "computations/formal/cp408/SealedOperandGluing.lean"),
    ("CubicCoveringArithmetic", "computations/formal/cp409/CubicCoveringArithmetic.lean"),
    ("EndpointHeightBudget", "computations/formal/cp409/EndpointHeightBudget.lean"),
]

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

FORBIDDEN_TOKENS = [
    "sorry", "admit", "native_decide", "axiom", "#eval", "run_cmd",
    "IO.", "unsafe", "extern", "implemented_by", "implementedBy",
    "partial", "Lean.ofReduceBool", "Lean.trustCompiler", "set_option",
]


def get_lean_env():
    r = subprocess.run(
        [LAKE, "env", "printenv", "LEAN_PATH"],
        cwd=LEAN_CACHE_DIR,
        capture_output=True,
        text=True,
        check=True,
    )
    env = os.environ.copy()
    env["LEAN_PATH"] = r.stdout.strip()
    return env


def strip_lean_comments(src: str) -> str:
    # Remove nested /- ... -/ block comments and -- line comments
    out = []
    i = 0
    n = len(src)
    depth = 0
    while i < n:
        if depth == 0 and src[i:i+2] == "--":
            j = src.find("\n", i)
            if j == -1:
                break
            out.append("\n")
            i = j + 1
        elif src[i:i+2] == "/-":
            depth += 1
            i += 2
        elif depth > 0 and src[i:i+2] == "-/":
            depth -= 1
            i += 2
        elif depth == 0:
            out.append(src[i])
            i += 1
        else:
            if src[i] == "\n":
                out.append("\n")
            i += 1
    return "".join(out)


def parse_declarations(src: str):
    code = strip_lean_comments(src)
    ns_stack = []
    pub_theorems = []
    priv_theorems = []
    defs = []
    examples = 0
    existing_prints = []
    for lineno, line in enumerate(code.splitlines(), 1):
        s = line.strip()
        m = re.match(r"^namespace\s+([A-Za-z0-9_.]+)", s)
        if m:
            ns_stack.append(m.group(1))
            continue
        m = re.match(r"^end\s+([A-Za-z0-9_.]+)", s)
        if m:
            if ns_stack and ns_stack[-1] == m.group(1):
                ns_stack.pop()
            continue
        m = re.match(r"^(private\s+)?(theorem|lemma)\s+([A-Za-z0-9_']+)", s)
        if m:
            is_priv = bool(m.group(1))
            name = m.group(3)
            fq = ".".join(ns_stack + [name]) if ns_stack else name
            if is_priv:
                priv_theorems.append((lineno, fq))
            else:
                pub_theorems.append((lineno, fq))
            continue
        m = re.match(r"^(private\s+)?(def|structure|inductive|abbrev)\s+([A-Za-z0-9_']+)", s)
        if m:
            defs.append((lineno, m.group(2), ".".join(ns_stack + [m.group(3)])))
            continue
        if re.match(r"^example\b", s):
            examples += 1
        m = re.match(r"^#print\s+axioms\s+([A-Za-z0-9_.']+)", s)
        if m:
            existing_prints.append((lineno, m.group(1)))
    return {
        "pub_theorems": pub_theorems,
        "priv_theorems": priv_theorems,
        "defs": defs,
        "examples": examples,
        "existing_prints": existing_prints,
    }


def scan_forbidden_tokens(src: str):
    code = strip_lean_comments(src)
    # Remove `#print axioms ...` lines so the word `axioms` isn't misflagged
    hits = []
    for lineno, line in enumerate(code.splitlines(), 1):
        if re.match(r"^\s*#print\s+axioms\b", line):
            continue
        for tok in FORBIDDEN_TOKENS:
            if tok in ("IO.", "#eval"):
                pat = re.escape(tok)
            else:
                pat = r"\b" + re.escape(tok) + r"\b"
            if re.search(pat, line):
                hits.append((lineno, tok, line.strip()))
    return hits


def run_lean(path: pathlib.Path, env: dict):
    t0 = time.monotonic()
    r = subprocess.run(
        ["nice", "-n", "19", LEAN, "-DautoImplicit=false", str(path)],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    dt = time.monotonic() - t0
    return r.returncode, dt, r.stdout, r.stderr


def parse_axiom_lines(output: str):
    parsed = {}
    for line in output.splitlines():
        m = re.match(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", line.strip())
        if m:
            axs = [x.strip() for x in m.group(2).split(",") if x.strip()]
            parsed[m.group(1)] = axs
            continue
        m = re.match(r"^'([^']+)' does not depend on any axioms$", line.strip())
        if m:
            parsed[m.group(1)] = []
    return parsed


def main():
    print(f"=== PR #67 INDEPENDENT AUDIT START: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} ===")
    env = get_lean_env()
    print("Lean binary:", LEAN)
    v = subprocess.run([LEAN, "--version"], capture_output=True, text=True, env=env, check=True)
    print("Lean version:", v.stdout.strip())

    # 1. Static inventory + unchanged compilation + exhaustive #print axioms
    total_pub = 0
    total_priv = 0
    all_axioms = {}
    no_axiom_decls = []

    print("\n--- STEP 1: STATIC INVENTORY, FORBIDDEN-TOKEN SCAN, AND STANDALONE REPLAY ---")
    for label, rel in FILES:
        fpath = CHECKOUT67 / rel
        src = fpath.read_text()
        inv = parse_declarations(src)
        hits = scan_forbidden_tokens(src)
        total_pub += len(inv["pub_theorems"])
        total_priv += len(inv["priv_theorems"])
        print(f"\n== {label} ({rel}) ==")
        print(f"  public theorem/lemma ({len(inv['pub_theorems'])}): {[x[1] for x in inv['pub_theorems']]}")
        print(f"  private theorem/lemma ({len(inv['priv_theorems'])}): {[x[1] for x in inv['priv_theorems']]}")
        print(f"  defs/structures ({len(inv['defs'])}): {[f'{k}:{n}' for _, k, n in inv['defs']]}")
        print(f"  upstream #print axioms ({len(inv['existing_prints'])}): {[x[1] for x in inv['existing_prints']]}")
        print(f"  forbidden token hits (in code): {hits}")

        # 1a. Compile exact unchanged file
        rc, dt, out, err = run_lean(fpath, env)
        print(f"  [UNCHANGED] rc={rc} elapsed={dt:.2f}s stderr_bytes={len(err)}")
        if err.strip():
            print("  [UNCHANGED STDERR]:\n" + err)
        for ln in out.splitlines():
            print("    | " + ln)

        # 1b. Compile copy stripped of upstream #print axioms + appended #print axioms for EVERY public theorem
        #     (and if private theorems exist, also check them inside the namespace before `end`)
        stripped = "\n".join(
            ln for ln in src.splitlines()
            if not re.match(r"^\s*#print\s+axioms\b", ln)
        )
        # Check private theorems before closing namespace if any
        if inv["priv_theorems"]:
            # Insert #print axioms for private theorems right before the final `end CP408`
            ns_end_re = re.compile(r"^(end\s+CP408\s*)$", re.MULTILINE)
            priv_lines = "\n".join(f"#print axioms {fq.split('.')[-1]}" for _, fq in inv["priv_theorems"])
            stripped_with_all = ns_end_re.sub(priv_lines + "\n\\1", stripped, count=1)
        else:
            stripped_with_all = stripped
        pub_lines = "\n".join(f"#print axioms {fq}" for _, fq in sorted(inv["pub_theorems"], key=lambda x: x[1]))
        full_src = stripped_with_all + "\n" + pub_lines + "\n"
        with tempfile.TemporaryDirectory() as td:
            tp = pathlib.Path(td) / f"{label}_all_axioms.lean"
            tp.write_text(full_src)
            rc2, dt2, out2, err2 = run_lean(tp, env)
            print(f"  [EXHAUSTIVE AXIOMS] rc={rc2} elapsed={dt2:.2f}s stderr_bytes={len(err2)}")
            if err2.strip():
                print("  [EXHAUSTIVE STDERR]:\n" + err2)
            ax_map = parse_axiom_lines(out2)
            for k in sorted(ax_map):
                axs = ax_map[k]
                bad = [a for a in axs if a not in ALLOWED_AXIOMS]
                flag = f" !! DISALLOWED={bad}" if bad else ""
                print(f"    AX {k}: {axs}{flag}")
                if not axs:
                    no_axiom_decls.append((label, k))
            all_axioms[label] = ax_map

    print(f"\nTOTAL public theorems/lemmas: {total_pub}")
    print(f"TOTAL private theorems/lemmas: {total_priv}")
    print(f"ALL declarations with NO axioms across all 6 files: {no_axiom_decls}")

    # 2. Compare exhaustive axioms line-by-line against archived compile_output.txt
    print("\n--- STEP 2: COMPARE AGAINST ARCHIVED compile_output.txt ---")
    archived = (CHECKOUT67 / "research/independent/cp408-409-lean-audit/compile_output.txt").read_text()
    arch_map = parse_axiom_lines(archived)
    our_pub_flat = {}
    for label, rel in FILES:
        src = (CHECKOUT67 / rel).read_text()
        inv = parse_declarations(src)
        for _, fq in inv["pub_theorems"]:
            our_pub_flat[fq] = all_axioms[label].get(fq)
    arch_pub_only = {k: v for k, v in arch_map.items() if not k.startswith("CP409Witness.")}
    print(f"Archived non-witness declarations: {len(arch_pub_only)}; Ours: {len(our_pub_flat)}")
    diffs = []
    for k in sorted(set(arch_pub_only) | set(our_pub_flat)):
        if arch_pub_only.get(k) != our_pub_flat.get(k):
            diffs.append((k, arch_pub_only.get(k), our_pub_flat.get(k)))
    print(f"Axiom diffs vs compile_output.txt (38 public decls): {diffs}")

    # 3. Replay assemble.sh from repo root AND from inside subdirectory (test usage bug!)
    print("\n--- STEP 3: ASSEMBLE.SH REPLAY (FROM REPO ROOT vs FROM SUBDIR) ---")
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        # 3a. From repo root (README.md line 18)
        r_root = subprocess.run(
            ["bash", "research/independent/cp408-409-lean-audit/assemble.sh"],
            cwd=CHECKOUT67,
            capture_output=True,
            text=True,
        )
        print(f"  [assemble.sh from repo root] rc={r_root.returncode} stdout_lines={len(r_root.stdout.splitlines())} stderr={r_root.stderr!r}")
        w409 = td / "W409.lean"
        w409.write_text(r_root.stdout)
        rc_w, dt_w, out_w, err_w = run_lean(w409, env)
        print(f"  [lean W409.lean] rc={rc_w} elapsed={dt_w:.2f}s stdout_lines={len(out_w.splitlines())} stderr_bytes={len(err_w)}")
        if err_w.strip():
            print("  [W409 STDERR]:\n" + err_w)
        print("  [W409 FULL RAW STDOUT]:")
        for ln in out_w.splitlines():
            print("    | " + ln)

        # 3b. From subdirectory (assemble.sh line 3 comment: `Usage: bash assemble.sh > W409.lean`)
        r_sub = subprocess.run(
            ["bash", "assemble.sh"],
            cwd=CHECKOUT67 / "research/independent/cp408-409-lean-audit",
            capture_output=True,
            text=True,
        )
        print(f"  [assemble.sh from subdir (line 3 Usage)] rc={r_sub.returncode} stdout_lines={len(r_sub.stdout.splitlines())} stderr={r_sub.stderr!r}")
        print(f"  [contains CP409Witness?] {'CP409Witness' in r_sub.stdout}")

        # 3c. Named versions of the 3 unnamed `example`s + cube_root_lower_rational + actual prime witness (t=2, p=2, q=83)
        w409_ext_text = r_root.stdout
        extra_witnesses = """
namespace CP409IndependentExt
open CP409Covering CP409

theorem ex_sum_cubed_lt_480 : (1 + 1259/1000 + 5 : ℝ) ^ 3 < 480 :=
  sum_cubed_lt_480 1 (1259/1000) 5 le_rfl (by norm_num) (by norm_num) (by norm_num) le_rfl

theorem ex_endpoint_height_budget : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := endpoint_height_budget 1 one_pos (p := 1) (q := 9) (c := 1) (W := 1) (K := 1) (v := 1) (h := 0)
    (R := Real.log 9) one_pos (by norm_num) one_pos one_pos one_pos one_pos (by norm_num) (by norm_num)
    (by norm_num) (by norm_num)
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

theorem ex_two_prime_log_budget : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := two_prime_log_budget 1 one_pos (p := 1) (q := 9) (K := 1) (v := 1) (h := 0) (R := Real.log 9)
    (by norm_num) one_pos (by norm_num)
    (by simp; exact Real.log_pos (by norm_num))
    (by simp; exact Real.log_nonneg (by norm_num))
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

theorem ex_cube_root_lower_rational : ∃ s : ℝ, 0 < s ∧ s^3 = 2 ∧ (1259/1000 : ℝ) ≤ s := by
  obtain ⟨s, hs, h⟩ := CP409Witness.cube_root_two
  exact ⟨s, hs, h, cube_root_lower_rational s s hs h le_rfl⟩

-- Non-trivial actual-prime witness (t = 2, p = 2, q = 83, c = 1, W = 1, K = 1, v = 10, h = log(2000)/3 > 0, R = log(166)):
-- (80*1^2)^2 = 6400 < 83^2 = 6889; 10 < 2*1*83*2*1/1 = 332; exp(3*h) = 2000 = 20*10^2;
-- 2*(log 2 + log 83) = 2*log 166 <= 3*log 166.
theorem ex_endpoint_actual_primes : ((2:ℝ) / ((2:ℝ) + 1)) * (Real.log 2000 / 3) < Real.log 166 := by
  have h166 : Real.log 2 + Real.log 83 = Real.log 166 := by
    rw [← Real.log_mul (by norm_num) (by norm_num)]; norm_num
  have hexp : Real.exp (3 * (Real.log 2000 / 3)) ≤ 20 * (10 : ℝ) ^ 2 := by
    have hmul : (3 : ℝ) * (Real.log 2000 / 3) = Real.log 2000 := by ring
    rw [hmul, Real.exp_log (by norm_num)]
    norm_num
  have := endpoint_height_budget 2 (by norm_num) (p := 2) (q := 83) (c := 1) (W := 1) (K := 1) (v := 10)
    (h := Real.log 2000 / 3) (R := Real.log 166) (by norm_num) (by norm_num) one_pos one_pos one_pos (by norm_num)
    (by norm_num) (by norm_num) (by norm_num) hexp
    (by rw [h166]; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 166 by norm_num)])
  simpa using this

end CP409IndependentExt
#print axioms CP409IndependentExt.ex_sum_cubed_lt_480
#print axioms CP409IndependentExt.ex_endpoint_height_budget
#print axioms CP409IndependentExt.ex_two_prime_log_budget
#print axioms CP409IndependentExt.ex_cube_root_lower_rational
#print axioms CP409IndependentExt.ex_endpoint_actual_primes
"""
        w409_ext = td / "W409_ext.lean"
        w409_ext.write_text(w409_ext_text + "\n" + extra_witnesses)
        rc_e, dt_e, out_e, err_e = run_lean(w409_ext, env)
        print(f"\n  [EXTENDED WITNESSES (3 unnamed examples + cube_root_lower_rational + actual-prime t=2)] rc={rc_e} elapsed={dt_e:.2f}s stderr_bytes={len(err_e)}")
        if err_e.strip():
            print("  [EXT STDERR]:\n" + err_e)
        for ln in out_e.splitlines():
            if "CP409IndependentExt" in ln:
                print("    | " + ln)

    # 4. Independent Lean mutants (>= 2 required; we run 4)
    print("\n--- STEP 4: INDEPENDENT LEAN MUTANTS (4 MUTANTS) ---")
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)

        # Mutant M1: Plant `sorry` in EndpointHeightBudget.two_prime_log_budget
        src_ehb = (CHECKOUT67 / "computations/formal/cp409/EndpointHeightBudget.lean").read_text()
        m1_src = re.sub(
            r"(theorem two_prime_log_budget[\s\S]*?:= by\n)[\s\S]*?(?=\n/-- K =)",
            r"\1  sorry\n",
            src_ehb,
            count=1,
        )
        assert m1_src != src_ehb, "M1 substitution failed"
        m1_path = td / "M1_sorry_ehb.lean"
        m1_path.write_text(m1_src)
        rc, dt, out, err = run_lean(m1_path, env)
        m1_hits = scan_forbidden_tokens(m1_src)
        m1_ax = parse_axiom_lines(out)
        print(f"\n[MUTANT M1: planted `sorry` in two_prime_log_budget]")
        print(f"  rc={rc} elapsed={dt:.2f}s static_hits={len(m1_hits)} ({[h[1] for h in m1_hits]})")
        print(f"  axioms: {m1_ax}")
        print(f"  warnings/stdout: {[l for l in (out + err).splitlines() if 'sorry' in l.lower() or 'warning' in l.lower()]}")
        caught_m1 = any("sorryAx" in axs for axs in m1_ax.values()) and any(h[1] == "sorry" for h in m1_hits)
        print(f"  VERDICT M1: {'CAUGHT' if caught_m1 else 'MISSED'}")

        # Mutant M2: Unsatisfiable witness in Witnesses409.lean (q := 9 -> q := 8, violates 80 < 64)
        m2_src = r_root.stdout.replace("(q := 9)", "(q := 8)", 1)
        assert m2_src != r_root.stdout, "M2 substitution failed"
        m2_path = td / "M2_invalid_witness.lean"
        m2_path.write_text(m2_src)
        rc, dt, out, err = run_lean(m2_path, env)
        print(f"\n[MUTANT M2: invalid witness q := 8 violating (80*1^2)^1 < q^2 in Witnesses409]")
        print(f"  rc={rc} elapsed={dt:.2f}s")
        err_snip = [l for l in (out + "\n" + err).splitlines() if "error:" in l][:5]
        print(f"  error lines: {err_snip}")
        print(f"  VERDICT M2: {'CAUGHT (kernel rejected)' if rc != 0 else 'MISSED'}")

        # Mutant M3: Custom `axiom` smuggled into DisjointSwapHalfSum.lean (rc=0, no warning, caught by #print axioms & scan)
        src_ds = (CHECKOUT67 / "computations/formal/cp408/DisjointSwapHalfSum.lean").read_text()
        m3_src = src_ds.replace(
            "namespace CP408DisjointSwap\n",
            "namespace CP408DisjointSwap\n\naxiom smuggled_false : False\n",
            1,
        )
        m3_src = re.sub(
            r"(half : a z - z - \(q x \+ x\) = h \+ h\) : False := by\n)[\s\S]*?(?=\n#print axioms)",
            r"\1  exact smuggled_false\n",
            m3_src,
            count=1,
        )
        assert m3_src != src_ds, "M3 substitution failed"
        m3_path = td / "M3_custom_axiom.lean"
        m3_path.write_text(m3_src)
        rc, dt, out, err = run_lean(m3_path, env)
        m3_hits = scan_forbidden_tokens(m3_src)
        m3_ax = parse_axiom_lines(out)
        print(f"\n[MUTANT M3: smuggled custom `axiom` in DisjointSwapHalfSum]")
        print(f"  rc={rc} elapsed={dt:.2f}s stderr_bytes={len(err)} static_hits={[(h[0], h[1]) for h in m3_hits]}")
        print(f"  axioms: {m3_ax}")
        bad_m3 = {k: [a for a in v if a not in ALLOWED_AXIOMS] for k, v in m3_ax.items() if any(a not in ALLOWED_AXIOMS for a in v)}
        print(f"  disallowed axioms: {bad_m3}")
        print(f"  VERDICT M3: {'CAUGHT (rc=0 bypassed, caught by #print axioms & static scan)' if bad_m3 and m3_hits else 'MISSED'}")

        # Mutant M4: `native_decide` smuggled into ComplementaryQuarter.upper_singleton_seal
        src_cq = (CHECKOUT67 / "computations/formal/cp408/ComplementaryQuarter.lean").read_text()
        m4_src = src_cq.replace(
            "theorem upper_singleton_seal : 16 + 8 = 24 ∧ 15 + 8 = 23 ∧ 15 + 14 ≥ 24 := by\n  decide",
            "theorem upper_singleton_seal : 16 + 8 = 24 ∧ 15 + 8 = 23 ∧ 15 + 14 ≥ 24 := by\n  native_decide",
            1,
        )
        assert m4_src != src_cq, "M4 substitution failed"
        m4_path = td / "M4_native_decide.lean"
        m4_path.write_text(m4_src)
        rc, dt, out, err = run_lean(m4_path, env)
        m4_hits = scan_forbidden_tokens(m4_src)
        m4_ax = parse_axiom_lines(out)
        print(f"\n[MUTANT M4: `native_decide` smuggled into ComplementaryQuarter.upper_singleton_seal]")
        print(f"  rc={rc} elapsed={dt:.2f}s static_hits={[(h[0], h[1]) for h in m4_hits]}")
        print(f"  upper_singleton_seal axioms: {m4_ax.get('CP408Quarter.upper_singleton_seal')}")
        bad_m4 = [a for a in m4_ax.get("CP408Quarter.upper_singleton_seal", []) if a not in ALLOWED_AXIOMS]
        print(f"  disallowed axioms: {bad_m4}")
        print(f"  VERDICT M4: {'CAUGHT (by #print axioms & static scan)' if bad_m4 and m4_hits else 'MISSED'}")

    print(f"\n=== PR #67 INDEPENDENT AUDIT END: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} ===")


if __name__ == "__main__":
    main()
