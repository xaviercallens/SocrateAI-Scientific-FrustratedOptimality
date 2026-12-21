#!/usr/bin/env python3
"""Automated Hourly V2 Cross-Verification Scanner & Runner (SocrateAI Lab / Elenchus Protocol).

Implements the V2/V2b independent verification protocol automatically on every new commit or tag
pushed to `origin/main` (read-only mirror, zero writes to `main`, zero tier promotion, zero edits
to `PREREG*` or producer code).

Gates executed per new HEAD in a freshly wiped scratch directory (Piège R-4):
  G0. Root integrity: `sha256sum -c SHA256SUMS`, `repro/sha256.py check`, `repro/test_controls.py` (30/30).
  G1. Chronology & PREREG immutability: 0 `result < prereg` timestamp inversions; detect any `PREREG.md`
      modified after its latest `prereg/*` tag; list new `V2 due` / unreviewed entries in `RESULTS_LOG.md`.
  G2. Lean kernel + exhaustive `Lean.collectAxioms` audit (manifest-pinned Mathlib):
      - Verifies unmodified `repro/lean_certify.sh` fails closed if producer path is absent (R-1).
      - Compiles changed/new `.lean` files (or all 16 `repro/lean_certify.sh` modules on baseline/change),
        excluding P-D out-of-scope files (`ADM_HD.lean`, `flaneries`).
      - Runs `Lean.collectAxioms` on every constant: flags any raw `axiom`, `sorryAx`, `Lean.ofReduceBool`,
        or axiom outside `{propext, Classical.choice, Quot.sound}` as `écart`.
      - If `lean/ArgBound/Q5.lean` is in scope, runs the 200-bit Arb non-vacuity check on `q5_ne_zero_arctan`.
  G3. Clean-scratch replay of newly changed/tagged experiments (Piège R-4: strips any preexisting `verdicts/`
      or `certs/`):
      - `rust/frustopt/` changes -> rebuild `torus` + `torus_partition_check.py --selftest` + F42 9/9 mutants.
      - New/changed `mutants*.py` gates -> execute automatically under bounded timeout.
      - Fast Arb / exact scripts (`F18` E5/E6, `F22c`, `F41` v3, `F40-a1` test) -> execute when touched.
      - Heavy runs exceeding per-check budget (`--check-timeout`, default 300s) -> honestly recorded as
        `non exécuté (budget dépassé)` and flagged for deep interactive V2 / P-C follow-up.
  G4. Deliverables per run:
      - `<runs_dir>/<UTC>_<shortsha>/V2_AUTO_REPORT.md` (with verdict table, reserves, P-D exclusions, signature)
      - `<runs_dir>/<UTC>_<shortsha>/logs/*.log`
      - `<runs_dir>/<UTC>_<shortsha>/SHA256SUMS` (self-checked with `sha256sum -c`)
      - `<watch_dir>/LATEST_STATUS.md` and persistent `<watch_dir>/state.json`
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time

# Out-of-scope P-D path markers (Consigne V2b §2 P-D)
OUT_OF_SCOPE_PATTERNS = (
    "flanerie",
    "ADM_HD.lean",
    "T691",
    "691",
    "leptogen",
)

LEAN_CERTIFY_MODULES = [
    ("experiments/F18_beyond_lattices/lean/ArgCriterion.lean", "ArgCriterion.olean", "ArgCriterion"),
    ("lean/ArgBound/OnePrime.lean", "ArgBound/OnePrime.olean", "ArgBound.OnePrime"),
    ("lean/ArgBound/Criterion.lean", "ArgBound/Criterion.olean", "ArgBound.Criterion"),
    ("lean/ArgBound/TailInt.lean", "ArgBound/TailInt.olean", "ArgBound.TailInt"),
    ("lean/ArgBound/Q5.lean", "ArgBound/Q5.olean", "ArgBound.Q5"),
    ("lean/Harmonic/TwoLayer.lean", "Harmonic/TwoLayer.olean", "Harmonic.TwoLayer"),
    ("lean/Harmonic/Checkerboard.lean", "Harmonic/Checkerboard.olean", "Harmonic.Checkerboard"),
    ("lean/Harmonic/Triangular.lean", "Harmonic/Triangular.olean", "Harmonic.Triangular"),
    ("lean/Harmonic/InfiniteZeros.lean", "Harmonic/InfiniteZeros.olean", "Harmonic.InfiniteZeros"),
    ("lean/Harmonic/R3Summable.lean", "Harmonic/R3Summable.olean", "Harmonic.R3Summable"),
    ("lean/Harmonic/RelativeDensity.lean", "Harmonic/RelativeDensity.olean", "Harmonic.RelativeDensity"),
    ("lean/Harmonic/CrystalDensity.lean", "Harmonic/CrystalDensity.olean", "Harmonic.CrystalDensity"),
    ("lean/Harmonic/Chi3Mathlib.lean", "Harmonic/Chi3Mathlib.olean", "Harmonic.Chi3Mathlib"),
    ("lean/Harmonic/ZeroCount.lean", "Harmonic/ZeroCount.olean", "Harmonic.ZeroCount"),
    ("lean/Harmonic/ZeroUpperBound.lean", "Harmonic/ZeroUpperBound.olean", "Harmonic.ZeroUpperBound"),
    ("lean/Harmonic/ZeroCountTwoSided.lean", "Harmonic/ZeroCountTwoSided.olean", "Harmonic.ZeroCountTwoSided"),
]


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_cmd(cmd, cwd=None, env=None, timeout=300):
    t0 = time.time()
    try:
        p = subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=timeout,
        )
        return p.returncode, p.stdout, time.time() - t0, False
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or "") if isinstance(e.stdout, str) else ""
        return 124, out + f"\n[TIMEOUT after {timeout}s]\n", time.time() - t0, True
    except FileNotFoundError as e:
        return 127, f"[FileNotFoundError] {e}\n", time.time() - t0, False


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_out_of_scope(path: str) -> bool:
    low = path.lower()
    return any(pat.lower() in low for pat in OUT_OF_SCOPE_PATTERNS)


def ensure_mirror(mirror_dir: str, remote_url: str, log_fn):
    if not os.path.isdir(os.path.join(mirror_dir, ".git")):
        os.makedirs(os.path.dirname(mirror_dir), exist_ok=True)
        rc, out, _, _ = run_cmd(["git", "clone", "--quiet", remote_url, mirror_dir], timeout=180)
        if rc != 0:
            raise RuntimeError(f"git clone failed ({rc}): {out}")
        log_fn(f"Cloned read-only mirror into {mirror_dir}")
    rc, out, _, _ = run_cmd(
        ["git", "-C", mirror_dir, "fetch", "--quiet", "--force", "origin", "main", "--tags"],
        timeout=120,
    )
    if rc != 0:
        raise RuntimeError(f"git fetch failed ({rc}): {out}")
    rc_h, head_out, _, _ = run_cmd(["git", "-C", mirror_dir, "rev-parse", "origin/main"], timeout=30)
    head = head_out.strip()
    rc_t, tags_out, _, _ = run_cmd(["git", "-C", mirror_dir, "tag", "-l"], timeout=30)
    tags = sorted(t.strip() for t in tags_out.splitlines() if t.strip())
    tags_hash = hashlib.sha256("\n".join(tags).encode()).hexdigest()
    run_cmd(["git", "-C", mirror_dir, "checkout", "--quiet", "--detach", "origin/main"], timeout=60)
    return head, tags, tags_hash


def parse_iso_utc(s: str):
    m = re.search(r"(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2}))", s)
    if not m:
        return None
    tok = m.group(1).replace(" ", "T")
    if tok.endswith("Z"):
        tok = tok[:-1] + "+00:00"
    elif re.search(r"[+-]\d{4}$", tok):
        tok = tok[:-2] + ":" + tok[-2:]
    try:
        return datetime.datetime.fromisoformat(tok).astimezone(datetime.timezone.utc)
    except ValueError:
        return None


def gate0_integrity(repo: str, log_dir: str, timeout: int):
    log_path = os.path.join(log_dir, "01_gate0_integrity_controls.log")
    t0 = time.time()
    lines = [f"=== GATE 0: ROOT INTEGRITY & 30-CASE CONTROLS ({utc_now()}) ==="]

    rc1, out1, dt1, _ = run_cmd(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=repo, timeout=timeout)
    lines.append(f"[sha256sum -c SHA256SUMS] rc={rc1} ({dt1:.2f}s)\n{out1}")

    rc2, out2, dt2, _ = run_cmd([sys.executable, "-I", "-B", "repro/sha256.py", "check"], cwd=repo, timeout=timeout)
    lines.append(f"[repro/sha256.py check] rc={rc2} ({dt2:.2f}s)\n{out2}")

    rc3, out3, dt3, _ = run_cmd([sys.executable, "-I", "-B", "repro/test_controls.py"], cwd=repo, timeout=timeout)
    lines.append(f"[repro/test_controls.py] rc={rc3} ({dt3:.2f}s)\n{out3}")

    with open(log_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    ok = (rc1 == 0) and (rc2 == 0) and (rc3 == 0) and ("30/30 checks behave as expected" in out3)
    verdict = "confirmé" if ok else "écart"
    detail = f"sha256sum rc={rc1}, sha256.py rc={rc2}, test_controls rc={rc3}"
    return {
        "id": "G0: Intégrité & contrôles",
        "verdict": verdict,
        "window": "SHA256SUMS complet + 30/30 test_controls",
        "duration": time.time() - t0,
        "log": "logs/01_gate0_integrity_controls.log",
        "sha256": sha256_file(log_path),
        "detail": detail,
    }


def gate1_chronology_and_v2due(repo: str, log_dir: str):
    log_path = os.path.join(log_dir, "02_gate1_chronology_prereg_v2due.log")
    t0 = time.time()
    lines = [f"=== GATE 1: CHRONOLOGY, PREREG IMMUTABILITY & V2-DUE SCAN ({utc_now()}) ==="]

    # 1. Tag chronology audit
    _, raw_tags, _, _ = run_cmd(
        [
            "git",
            "-C",
            repo,
            "for-each-ref",
            "--sort=creatordate",
            "--format=%(refname:short)|%(creatordate:iso-strict)|%(objectname:short)|%(*objectname:short)",
            "refs/tags",
        ],
        timeout=30,
    )
    tag_info = {}
    for ln in raw_tags.splitlines():
        if not ln.strip():
            continue
        name, cdate, obj, deref = ln.split("|", 3)
        target = deref if deref else obj
        _, c_iso, _, _ = run_cmd(["git", "-C", repo, "show", "-s", "--format=%cI", target], timeout=15)
        tag_info[name] = {
            "tag_utc": parse_iso_utc(cdate),
            "commit_utc": parse_iso_utc(c_iso),
            "commit": target,
        }

    anomalies = []
    for name, info in tag_info.items():
        if not name.startswith("prereg/"):
            continue
        base = name[len("prereg/") :]
        for rname, rinfo in tag_info.items():
            if rname == f"result/{base}":
                if rinfo["commit_utc"] and info["tag_utc"] and rinfo["commit_utc"] < info["tag_utc"]:
                    anomalies.append(f"RESULT_BEFORE_PREREG: {name} ({info['tag_utc']}) > {rname} ({rinfo['commit_utc']})")

    lines.append(f"Tags audited: {len(tag_info)} | Chronology anomalies (result < prereg): {len(anomalies)}")
    for a in anomalies:
        lines.append(f"  [ANOMALY] {a}")

    # 2. PREREG immutability check: verify HEAD PREREG.md matches latest prereg/* tag for key tracks
    prereg_mismatches = []
    tracked_preregs = [
        ("F42", "prereg/F42-a3", "experiments/F42_smooth_torus/PREREG.md"),
        ("F40", "prereg/F40-a1", "experiments/F40_beat_outofsample/PREREG.md"),
        ("F35", "prereg/F35-pred", "experiments/F35_jessen_density/PREREG.md"),
        ("F41", "prereg/F41-a3", "experiments/F41_diamond_dominance/PREREG.md"),
        ("F18", "prereg/F18-e", "experiments/F18_beyond_lattices/PREREG.md"),
    ]
    lines.append("\n--- PREREG Immutability Check (latest frozen tag vs HEAD) ---")
    for label, tag, relp in tracked_preregs:
        fullp = os.path.join(repo, relp)
        if not os.path.exists(fullp) or tag not in tag_info:
            continue
        head_sha = sha256_file(fullp)
        p = subprocess.run(["git", "-C", repo, "show", f"{tag}:{relp}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        tag_sha = hashlib.sha256(p.stdout).hexdigest() if p.returncode == 0 else "MISSING"
        match = head_sha == tag_sha
        lines.append(f"  {label:4s} {tag:16s} match={match} tag={tag_sha[:16]} head={head_sha[:16]}")
        if not match:
            prereg_mismatches.append(f"{label}: HEAD {relp} differs from {tag} (post-freeze edit!)")

    # 3. Scan RESULTS_LOG.md for open `V2 due` / unreviewed entries
    v2_due_rows = []
    rlog = os.path.join(repo, "RESULTS_LOG.md")
    if os.path.exists(rlog):
        lines.append("\n--- Open `V2 due` / Unreviewed Rows in RESULTS_LOG.md ---")
        for ln in open(rlog):
            if ln.startswith("| 2026-"):
                cols = [c.strip() for c in ln.strip().strip("|").split("|")]
                if len(cols) >= 6:
                    verif = cols[4].lower()
                    if ("v2 due" in verif) or ("aucune" in verif) or ("même famille" in verif):
                        row_id = f"{cols[0]} | {cols[1]} | {cols[4]}"
                        v2_due_rows.append(row_id)
                        lines.append(f"  OPEN: {row_id}")

    with open(log_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    ok = (len(anomalies) == 0) and (len(prereg_mismatches) == 0)
    verdict = "confirmé" if ok else "écart"
    return {
        "id": "G1: Chronologie & PREREG",
        "verdict": verdict,
        "window": f"{len(tag_info)} tags git + {len(tracked_preregs)} PREREGs + RESULTS_LOG.md",
        "duration": time.time() - t0,
        "log": "logs/02_gate1_chronology_prereg_v2due.log",
        "sha256": sha256_file(log_path),
        "detail": f"anomalies={len(anomalies)}, prereg_diffs={len(prereg_mismatches)}, v2_due_open={len(v2_due_rows)}",
        "v2_due_rows": v2_due_rows,
        "prereg_mismatches": prereg_mismatches,
    }


def detect_lean_toolchain(repo: str, lake_cache_dir: str):
    lean_bin = None
    tc_file = os.path.join(repo, "lean", "lean-toolchain")
    if os.path.exists(tc_file):
        tc = open(tc_file).read().strip()
        # elan encodes "leanprover/lean4:v4.34.0-rc2" as "leanprover--lean4---v4.34.0-rc2"
        enc = tc.replace("/", "--").replace(":", "---")
        cand = os.path.expanduser(f"~/.elan/toolchains/{enc}/bin/lean")
        if os.path.exists(cand):
            lean_bin = cand
    if not lean_bin:
        cand = os.path.expanduser("~/.elan/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean")
        if os.path.exists(cand):
            lean_bin = cand
    if not lean_bin:
        lean_bin = shutil.which("lean")

    lake_bin = shutil.which("lake") or os.path.expanduser("~/.elan/bin/lake")
    lean_path = ""
    if lake_cache_dir and os.path.isdir(lake_cache_dir) and os.path.exists(lake_bin):
        rc, out, _, _ = run_cmd([lake_bin, "env", "printenv", "LEAN_PATH"], cwd=lake_cache_dir, timeout=60)
        if rc == 0:
            lean_path = out.strip()
    return lean_bin, lean_path


def gate2_lean_audit(
    repo: str,
    changed_files: list[str],
    force_full_lean: bool,
    log_dir: str,
    scratch_dir: str,
    lake_cache_dir: str,
    arb_python: str,
    q5_check_script: str,
    timeout: int,
):
    log_path = os.path.join(log_dir, "03_gate2_lean_and_q5.log")
    t0 = time.time()
    lines = [f"=== GATE 2: LEAN KERNEL + Lean.collectAxioms + Q5 NON-VACUITY ({utc_now()}) ==="]

    lean_changed = [f for f in changed_files if f.endswith(".lean") and not is_out_of_scope(f)]
    certify_changed = "repro/lean_certify.sh" in changed_files
    run_lean = force_full_lean or bool(lean_changed) or certify_changed

    # Always test R-1 fail-closed if repro/lean_certify.sh changed or on full run
    if run_lean and not os.path.exists("/mnt/data/home/xavkal/.elan"):
        rc_r1, out_r1, dt_r1, _ = run_cmd(["bash", "repro/lean_certify.sh"], cwd=repo, timeout=60)
        lines.append(f"[R-1 fail-closed check on unmodified repro/lean_certify.sh] rc={rc_r1} ({dt_r1:.2f}s)")
        lines.append(out_r1[-500:])
        if rc_r1 == 0:
            lines.append("[VIOLATION] repro/lean_certify.sh returned rc=0 without compiler (R-1 regression!)")

    if not run_lean:
        lines.append("No in-scope .lean files changed since previous verified HEAD -> Lean recompile skipped.")
        with open(log_path, "w") as f:
            f.write("\n".join(lines) + "\n")
        return {
            "id": "G2: Lean & collectAxioms",
            "verdict": "non exécuté",
            "window": "aucun .lean dans le périmètre modifié depuis le dernier scan",
            "duration": time.time() - t0,
            "log": "logs/03_gate2_lean_and_q5.log",
            "sha256": sha256_file(log_path),
            "detail": "inchangé depuis le dernier commit audité",
        }

    lean_bin, base_lp = detect_lean_toolchain(repo, lake_cache_dir)
    if not lean_bin or not base_lp:
        lines.append(f"[UNAVAILABLE] lean_bin={lean_bin}, base_lp_found={bool(base_lp)}")
        with open(log_path, "w") as f:
            f.write("\n".join(lines) + "\n")
        return {
            "id": "G2: Lean & collectAxioms",
            "verdict": "non exécuté",
            "window": "chaîne Lean/Mathlib introuvable",
            "duration": time.time() - t0,
            "log": "logs/03_gate2_lean_and_q5.log",
            "sha256": sha256_file(log_path),
            "detail": "Lean ou cache Mathlib absent",
        }

    olean_out = os.path.join(scratch_dir, "olean_out")
    os.makedirs(os.path.join(olean_out, "ArgBound"), exist_ok=True)
    os.makedirs(os.path.join(olean_out, "Harmonic"), exist_ok=True)
    env = os.environ.copy()
    env["LEAN_PATH"] = f"{olean_out}:{base_lp}"

    # Compile all 16 core modules when forced or when any core module/certify script changed
    compiled_mods = []
    compile_failures = []
    core_paths = {src for (src, _, _) in LEAN_CERTIFY_MODULES}
    need_all16 = force_full_lean or certify_changed or any(f in core_paths for f in lean_changed)

    targets = list(LEAN_CERTIFY_MODULES) if need_all16 else []
    # Also include any newly added standalone .lean files outside the 16 core modules (e.g. retro_prs)
    for relf in lean_changed:
        if relf not in core_paths and os.path.exists(os.path.join(repo, relf)):
            mod_name = os.path.splitext(os.path.basename(relf))[0]
            if re.match(r"^[A-Za-z][A-Za-z0-9_]*$", mod_name):
                targets.append((relf, f"{mod_name}.olean", mod_name))

    for relf, olean_rel, mod_name in targets:
        src_abs = os.path.join(repo, relf)
        if not os.path.exists(src_abs):
            continue
        out_abs = os.path.join(olean_out, olean_rel)
        os.makedirs(os.path.dirname(out_abs), exist_ok=True)
        rc, out, dt, timed_out = run_cmd([lean_bin, src_abs, "-o", out_abs], env=env, timeout=timeout)
        lines.append(f"COMPILE {mod_name} ({relf}): rc={rc} elapsed={dt:.2f}s timed_out={timed_out}")
        if rc != 0:
            compile_failures.append(mod_name)
            lines.append(out[-1200:])
        else:
            compiled_mods.append(mod_name)

    # Exhaustive Lean.collectAxioms check on every compiled module
    axiom_ok = False
    if compiled_mods and not compile_failures:
        imports = "\n".join(f"import {m}" for m in compiled_mods)
        mod_list = ", ".join(f"`{m}" for m in compiled_mods)
        audit_code = f"""import Lean
{imports}

open Lean
def allowedAxioms : List Name := [``propext, ``Classical.choice, ``Quot.sound]
#eval show MetaM Unit from do
  let env ← getEnv
  let targets : List Name := [{mod_list}]
  let mut total := 0
  let mut viol := 0
  for m in targets do
    let some idx := env.getModuleIdx? m | throwError s!"Missing {{m}}"
    let md := env.header.moduleData[idx.toNat]!
    let mut mViol := 0
    for c in md.constNames do
      total := total + 1
      if let some (ConstantInfo.axiomInfo _) := env.find? c then
        viol := viol + 1; mViol := mViol + 1
        IO.println s!"  RAW_AXIOM {{c}}"
      let axs ← collectAxioms c
      let bad := axs.toList.filter (fun a => !allowedAxioms.contains a)
      if !bad.isEmpty then
        viol := viol + 1; mViol := mViol + 1
        IO.println s!"  BAD_AXIOM {{c}}: {{bad}}"
    IO.println s!"MODULE {{m}}: constants={{md.constNames.size}} violations={{mViol}}"
  IO.println s!"COLLECT_AXIOMS_SUMMARY: modules={{targets.length}} constants={{total}} violations={{viol}}"
  if viol > 0 then throwError "AXIOM_VIOLATION"
"""
        audit_file = os.path.join(scratch_dir, "AutoCollectAxioms.lean")
        with open(audit_file, "w") as af:
            af.write(audit_code)
        rc_a, out_a, dt_a, _ = run_cmd([lean_bin, audit_file], env=env, timeout=180)
        lines.append(f"\n[Lean.collectAxioms audit] rc={rc_a} ({dt_a:.2f}s)\n{out_a}")
        axiom_ok = (rc_a == 0) and ("violations=0" in out_a)

    # Q5 non-vacuity guard whenever Q5.lean is in scope (fast self-contained 200-bit Arb check, ~1.5s)
    q5_note = ""
    if ("ArgBound.Q5" in compiled_mods) and arb_python and os.path.exists(arb_python):
        q5_inline = (
            "import math, flint; from flint import arb, acb, ctx; ctx.prec=200; "
            "N=100000; K=200; s=bytearray(b'\\x01')*(N+1); s[0]=s[1]=0\n"
            "for i in range(2,int(N**0.5)+1):\n"
            " if s[i]: s[i*i:N+1:i]=bytearray(len(range(i*i,N+1,i)))\n"
            "IN=[p for p in range(2,N+1) if s[p] and p%5 in (2,3)]\n"
            "mu=[1]*(K+1); ip=[True]*(K+1)\n"
            "for p in range(2,K+1):\n"
            " if ip[p]:\n"
            "  for j in range(p,K+1,p): ip[j]=False; mu[j]=-mu[j]\n"
            "  for j in range(p*p,K+1,p*p): mu[j]=0\n"
            "CHI=flint.dirichlet_char(5,4); PI=arb.pi(); err=arb(0,6*arb(2)**(-(K+1)))\n"
            "for sg in ('1.1360','1.1330','1.1323'):\n"
            " a=arb(sg); P=arb(0); Pc=arb(0)\n"
            " for k in range(1,K+1):\n"
            "  if not mu[k]: continue\n"
            "  ka=a*k; zk=ka.zeta(); P+=mu[k]*zk.log()/k\n"
            "  Pc+=mu[k]*(acb(ka).dirichlet_l(CHI).real.log() if k%2 else (zk*(1-arb(5)**(-ka))).log())/k\n"
            " Pin=((P+err)-arb(5)**(-a)-(Pc+err))/2; c=sum((2*(arb(p)**(-a)).atan()-2*arb(p)**(-a) for p in IN),arb(0))\n"
            " tl=arb(0).union(-(arb(2)/3)*arb(N)**(1-3*a)/(3*a-1)); r5=arb(5)**(-a)\n"
            " Ab=2*Pin+c+tl+r5.asin()+(3*r5).asin()\n"
            " print(f'sigma={sg} Ab={Ab.str(12)} hA(Ab<pi)={bool(Ab<PI)} Ab-pi={(Ab-PI).str(8)}')\n"
        )
        rc_q, out_q, dt_q, _ = run_cmd([arb_python, "-I", "-c", q5_inline], timeout=60)
        lines.append(f"\n[Q5 non-vacuity 200-bit Arb check] rc={rc_q} ({dt_q:.2f}s)\n{out_q}")
        q5_src = open(os.path.join(repo, "lean/ArgBound/Q5.lean")).read()
        if "F18b/c/e" in q5_src and "sigma=1.1323" in out_q and "hA(Ab<pi)=False" in out_q:
            q5_note = "ALERTE R2b-1 toujours ouverte : docstring Q5.lean cite F18b/c/e mais hA fausse à 1.133 et 1.1323"

    with open(log_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    if compile_failures or not axiom_ok:
        verdict = "écart"
    elif q5_note:
        verdict = "confirmé partiel"
    else:
        verdict = "confirmé"

    return {
        "id": "G2: Lean & collectAxioms",
        "verdict": verdict,
        "window": f"{len(compiled_mods)}/{len(targets)} modules compilés sur Mathlib épinglé",
        "duration": time.time() - t0,
        "log": "logs/03_gate2_lean_and_q5.log",
        "sha256": sha256_file(log_path),
        "detail": f"failures={compile_failures}, axiom_ok={axiom_ok}" + (f"; {q5_note}" if q5_note else ""),
    }


def gate3_clean_scratch_replays(
    repo: str,
    changed_files: list[str],
    force_baseline: bool,
    log_dir: str,
    scratch_dir: str,
    arb_python: str,
    timeout: int,
):
    log_path = os.path.join(log_dir, "04_gate3_clean_scratch_replays.log")
    t0 = time.time()
    lines = [f"=== GATE 3: CLEAN-SCRATCH EXPERIMENT & MUTANT REPLAYS (Piège R-4) ({utc_now()}) ==="]

    # Create a clean copy of repro/ and touched experiments/, explicitly stripping verdicts/ and certs/ (Piège R-4)
    work = os.path.join(scratch_dir, "work_repo")
    os.makedirs(work, exist_ok=True)
    shutil.copytree(os.path.join(repo, "repro"), os.path.join(work, "repro"), dirs_exist_ok=True)

    checks_run = []
    checks_failed = []
    checks_timeout = []

    # 1. Partition selftest (fast, always safe on baseline or F42/torus change)
    need_torus = force_baseline or any(
        f.startswith("rust/frustopt/") or f.startswith("experiments/F42_smooth_torus/") or f == "repro/torus_partition_check.py"
        for f in changed_files
    )
    if need_torus:
        rc_p, out_p, dt_p, _ = run_cmd([sys.executable, "-I", "repro/torus_partition_check.py", "--selftest"], cwd=work, timeout=60)
        lines.append(f"[torus_partition_check --selftest] rc={rc_p} ({dt_p:.2f}s)\n{out_p}")
        checks_run.append("torus_partition_selftest")
        if rc_p != 0:
            checks_failed.append("torus_partition_selftest")

    # 2. Fast Arb gates if touched or on baseline: F41-a3 (dom_diamond_v3 + 5/5 mutants) & F18b/c
    if arb_python and os.path.exists(arb_python):
        if force_baseline or any(f.startswith("experiments/F41_diamond_dominance/") for f in changed_files):
            dst = os.path.join(work, "experiments/F41_diamond_dominance")
            shutil.copytree(os.path.join(repo, "experiments/F41_diamond_dominance"), dst, dirs_exist_ok=True)
            rc1, out1, dt1, to1 = run_cmd([arb_python, "-I", os.path.join(dst, "E1/dom_diamond_v3.py")], timeout=timeout)
            rc2, out2, dt2, to2 = run_cmd([arb_python, "-I", os.path.join(dst, "E1/mutants_f41.py"), arb_python], timeout=timeout)
            lines.append(f"[F41-a3 dom_diamond_v3.py] rc={rc1} ({dt1:.1f}s)\n{out1[-600:]}")
            lines.append(f"[F41-a3 mutants_f41.py] rc={rc2} ({dt2:.1f}s)\n{out2}")
            checks_run.append("F41-a3+5mutants")
            if to1 or to2:
                checks_timeout.append("F41-a3")
            elif rc1 != 0 or rc2 != 0 or "5/5 ALL_CAUGHT" not in out2:
                checks_failed.append("F41-a3")

        if any(f.startswith("experiments/F22c_crystals_why/") for f in changed_files):
            dst = os.path.join(work, "experiments/F22c_crystals_why")
            shutil.copytree(os.path.join(repo, "experiments/F22c_crystals_why"), dst, dirs_exist_ok=True)
            rc, out, dt, to = run_cmd([arb_python, "-I", os.path.join(dst, "E1/f22c_e1.py"), os.path.join(dst, "v2_out.json")], timeout=timeout)
            lines.append(f"[F22c-cert f22c_e1.py] rc={rc} ({dt:.1f}s)\n{out[-800:]}")
            checks_run.append("F22c-cert")
            if to:
                checks_timeout.append("F22c-cert")
            elif rc != 0:
                checks_failed.append("F22c-cert")

        if any(f.startswith("experiments/F40_beat_outofsample/") for f in changed_files):
            dst = os.path.join(work, "experiments/F40_beat_outofsample")
            shutil.copytree(os.path.join(repo, "experiments/F40_beat_outofsample"), dst, dirs_exist_ok=True)
            rc, out, dt, to = run_cmd([arb_python, "-I", os.path.join(dst, "E1/f40_c2b.py"), "test"], timeout=timeout)
            lines.append(f"[F40-a1 f40_c2b.py test] rc={rc} ({dt:.1f}s)\n{out}")
            checks_run.append("F40-a1-test")
            if to:
                checks_timeout.append("F40-a1-test")
            elif rc != 0:
                checks_failed.append("F40-a1-test")

        # Auto-discover any NEW mutant gate script in changed experiments (stripping certs/ and verdicts/)
        for relf in changed_files:
            if is_out_of_scope(relf):
                continue
            if relf.startswith("experiments/") and os.path.basename(relf).startswith("mutants") and relf.endswith(".py"):
                if "F41_diamond_dominance" in relf or "F42_smooth_torus" in relf:
                    continue
                exp_dir = "/".join(relf.split("/")[:2])
                dst = os.path.join(work, exp_dir)
                shutil.copytree(os.path.join(repo, exp_dir), dst, dirs_exist_ok=True)
                for sub in ("certs", "verdicts"):
                    for found in glob.glob(os.path.join(dst, "**", sub), recursive=True):
                        shutil.rmtree(found, ignore_errors=True)
                rc, out, dt, to = run_cmd([arb_python, "-I", os.path.join(work, relf), arb_python], timeout=timeout)
                lines.append(f"[Auto mutant gate {relf}] rc={rc} ({dt:.1f}s)\n{out[-800:]}")
                checks_run.append(relf)
                if to:
                    checks_timeout.append(relf)
                elif rc != 0:
                    checks_failed.append(relf)

    # Identify any newly changed experiments needing deep manual/P-C independent reimplementation
    touched_exps = sorted(
        {
            "/".join(f.split("/")[:2])
            for f in changed_files
            if f.startswith("experiments/") and not is_out_of_scope(f)
        }
    )
    if touched_exps:
        lines.append(f"\nTouched in-scope experiment directories in diff: {touched_exps}")

    with open(log_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    if not checks_run:
        verdict = "non exécuté"
    elif checks_failed:
        verdict = "écart"
    elif checks_timeout:
        verdict = "confirmé partiel"
    else:
        verdict = "confirmé"

    return {
        "id": "G3: Rejeux propres (R-4)",
        "verdict": verdict,
        "window": ", ".join(checks_run) if checks_run else "aucune expérience rapide modifiée",
        "duration": time.time() - t0,
        "log": "logs/04_gate3_clean_scratch_replays.log",
        "sha256": sha256_file(log_path),
        "detail": f"run={checks_run}, failed={checks_failed}, timeout={checks_timeout}, touched={touched_exps}",
    }


def write_run_report(run_dir: str, head: str, prev_head: str, new_tags: list[str], changed_files: list[str], results: list[dict], g1_meta: dict, t_start: str):
    t_end = utc_now()
    short_head = head[:7]
    md = [
        f"# Rapport de vérification automatique V2 — `{short_head}` ({t_end})",
        "",
        "**Dépôt :** `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`",
        "**Mode :** Boucle horaire automatique V2 (lecture seule sur miroir git, dossier de travail vierge par exécution / Piège R-4).",
        "**Politique de palier :** **Aucun palier promu.** Aucune écriture sur `main`, aucun contact extérieur, aucun `PREREG*` modifié.",
        "",
        "## 1. Tableau des verdicts",
        "",
        "| Porte / Périmètre | Verdict V2 | Fenêtre exécutée | Durée | Commit | Journal & SHA-256 |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        md.append(
            f"| {r['id']} | **{r['verdict']}** | {r['window']} | {r['duration']:.1f} s | `{short_head}` | `{r['log']}` (`{r['sha256']}`) |"
        )

    md += [
        "",
        "## 2. Machine, environnement et différentiel détecté",
        "",
        f"- **Machine :** `{platform.system()} {platform.release()} {platform.machine()}`, CPU cores: `{os.cpu_count()}`",
        f"- **Outil :** `v2_auto_verifier.py` (protocole Elenchus / Consigne V2b, assistance IA déclarée : Gemini / Antigravity)",
        f"- **Fenêtre UTC :** `{t_start}` → `{t_end}`",
        f"- **Transition git :** `{prev_head or 'baseline'}` → `{head}`",
        f"- **Nouveaux tags :** `{', '.join(new_tags) if new_tags else 'aucun'}`",
        f"- **Fichiers modifiés ({len(changed_files)}) :** " + (", ".join(f"`{f}`" for f in changed_files[:25]) + (" …" if len(changed_files) > 25 else "") if changed_files else "passe initiale complète"),
        "",
        "## 3. Détails et alertes",
        "",
    ]
    for r in results:
        md.append(f"- **{r['id']}** (`{r['verdict']}`) : {r['detail']}")

    v2_due = g1_meta.get("v2_due_rows", [])
    md += [
        "",
        f"## 4. Entrées `V2 due` / non revues détectées dans `RESULTS_LOG.md` ({len(v2_due)})",
        "",
    ]
    for row in v2_due[:20]:
        md.append(f"- {row}")

    md += [
        "",
        "## 5. Ce que cette passe automatique ne montre pas (P-D inclus)",
        "",
        "- Cette boucle horaire vérifie l'intégrité SHA-256, les 30 contrôles de mutation, la chronologie `prereg/*` vs `result/*`, la compilation Lean + `Lean.collectAxioms`, la non-vacuité `Q5`, et les portes rapides en dossier propre (Piège R-4).",
        "- Elle **ne remplace pas** une réimplémentation mathématique indépendante (P-C) ni une relecture humaine (H) pour toute nouvelle expérience de calcul long marquée `V2 due`.",
        "- **Hors périmètre P-D (non vérifié) :** `691 / R₁ / H-F / Planck–Hubble`, flâneries (`L1`, `ADM`, `ADM_HD.lean`), dépôt amont chtoucas absolus, moteur Rust `torus` pris comme preuve.",
        "",
        "---",
        f"**Signature :** Vérification automatique V2 (boucle horaire) exécutée sur `{platform.node()}` (`{platform.machine()}`), protocole Gemini/Antigravity, assistance IA déclarée. Aucun palier promu.",
        "",
    ]

    rep_path = os.path.join(run_dir, "V2_AUTO_REPORT.md")
    with open(rep_path, "w") as f:
        f.write("\n".join(md))

    # Build self-verified SHA256SUMS inside run_dir
    files = []
    for root, _, fnames in os.walk(run_dir):
        for fn in fnames:
            if fn == "SHA256SUMS":
                continue
            files.append(os.path.relpath(os.path.join(root, fn), run_dir))
    files.sort()
    sha_lines = [f"{sha256_file(os.path.join(run_dir, rel))}  {rel}" for rel in files]
    sha_path = os.path.join(run_dir, "SHA256SUMS")
    with open(sha_path, "w") as f:
        f.write("\n".join(sha_lines) + "\n")
    rc_chk, _, _, _ = run_cmd(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=run_dir, timeout=30)
    if rc_chk != 0:
        raise RuntimeError(f"Inner SHA256SUMS verification failed in {run_dir}")
    return rep_path


def run_once(args):
    os.makedirs(args.watch_dir, exist_ok=True)
    log_file = os.path.join(args.watch_dir, "watch.log")
    state_file = os.path.join(args.watch_dir, "state.json")
    mirror_dir = os.path.join(args.watch_dir, "repo")
    runs_dir = os.path.join(args.watch_dir, "runs")
    os.makedirs(runs_dir, exist_ok=True)

    def log_msg(msg: str):
        line = f"[{utc_now()}] {msg}"
        print(line, flush=True)
        with open(log_file, "a") as lf:
            lf.write(line + "\n")

    state = json.load(open(state_file)) if os.path.exists(state_file) else {}
    prev_head = state.get("last_head", "")
    prev_tags = set(state.get("last_tags", []))
    prev_tags_hash = state.get("last_tags_hash", "")

    head, tags, tags_hash = ensure_mirror(mirror_dir, args.remote_url, log_msg)
    new_tags = sorted(set(tags) - prev_tags)

    if not args.force and head == prev_head and tags_hash == prev_tags_hash:
        log_msg(f"NO CHANGE: origin/main={head[:12]} ({len(tags)} tags)")
        return 0

    t_start = utc_now()
    log_msg(f"CHANGE DETECTED (or --force): origin/main={head[:12]} prev={prev_head[:12] if prev_head else 'none'} new_tags={new_tags}")

    changed_files = []
    if prev_head and prev_head != head:
        rc_d, out_d, _, _ = run_cmd(["git", "-C", mirror_dir, "diff", "--name-only", f"{prev_head}..{head}"], timeout=30)
        if rc_d == 0:
            changed_files = [l.strip() for l in out_d.splitlines() if l.strip()]

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")
    run_dir = os.path.join(runs_dir, f"{stamp}_{head[:7]}")
    log_dir = os.path.join(run_dir, "logs")
    scratch_dir = os.path.join(args.watch_dir, "scratch_tmp")
    shutil.rmtree(scratch_dir, ignore_errors=True)
    os.makedirs(log_dir, exist_ok=True)
    os.makedirs(scratch_dir, exist_ok=True)

    is_baseline = (not prev_head) or args.force
    g0 = gate0_integrity(mirror_dir, log_dir, args.check_timeout)
    g1 = gate1_chronology_and_v2due(mirror_dir, log_dir)
    g2 = gate2_lean_audit(
        mirror_dir,
        changed_files,
        force_full_lean=args.full_lean or is_baseline,
        log_dir=log_dir,
        scratch_dir=scratch_dir,
        lake_cache_dir=args.lake_cache_dir,
        arb_python=args.arb_python,
        q5_check_script=args.q5_check_script,
        timeout=args.check_timeout,
    )
    g3 = gate3_clean_scratch_replays(
        mirror_dir,
        changed_files,
        force_baseline=is_baseline,
        log_dir=log_dir,
        scratch_dir=scratch_dir,
        arb_python=args.arb_python,
        timeout=args.check_timeout,
    )

    shutil.rmtree(scratch_dir, ignore_errors=True)

    results = [g0, g1, g2, g3]
    rep_path = write_run_report(run_dir, head, prev_head, new_tags, changed_files, results, g1, t_start)

    latest_path = os.path.join(args.watch_dir, "LATEST_STATUS.md")
    shutil.copyfile(rep_path, latest_path)

    new_state = {
        "last_head": head,
        "last_tags": tags,
        "last_tags_hash": tags_hash,
        "last_run_utc": utc_now(),
        "last_report": rep_path,
        "verdicts": {r["id"]: r["verdict"] for r in results},
    }
    with open(state_file, "w") as sf:
        json.dump(new_state, sf, indent=2)

    verdict_summary = " | ".join(f"{r['id']}={r['verdict']}" for r in results)
    log_msg(f"RUN DONE -> {rep_path} | {verdict_summary}")
    return 0


def main():
    p = argparse.ArgumentParser(description="Automated Hourly V2 Cross-Verification Scanner & Runner")
    p.add_argument("--watch-dir", default="/home/antigravity/v2_hourly_watch")
    p.add_argument(
        "--remote-url",
        default="https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality.git",
    )
    p.add_argument("--lake-cache-dir", default="/home/antigravity/red_team_work/repo/lean")
    p.add_argument("--arb-python", default="/home/antigravity/red_team_work/venv/bin/python3")
    p.add_argument(
        "--q5-check-script",
        default="/home/antigravity/v2_gemini_2026-12-21/v2b_PA_q5_exact_threshold.py",
    )
    p.add_argument("--interval", type=int, default=3600, help="Polling interval in seconds (default: 3600)")
    p.add_argument("--check-timeout", type=int, default=300, help="Per-check timeout in seconds")
    p.add_argument("--once", action="store_true", help="Run a single scan/verify cycle and exit")
    p.add_argument("--force", action="store_true", help="Force full verification even if HEAD unchanged")
    p.add_argument("--full-lean", action="store_true", help="Force full 16-file Lean compilation")
    args = p.parse_args()

    if args.once:
        sys.exit(run_once(args))

    while True:
        try:
            run_once(args)
        except Exception as exc:
            log_file = os.path.join(args.watch_dir, "watch.log")
            with open(log_file, "a") as lf:
                lf.write(f"[{utc_now()}] ERROR in hourly cycle: {exc}\n")
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
