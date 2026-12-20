#!/usr/bin/env bash
set -uo pipefail

export PATH="$HOME/.elan/bin:$PATH"
LEAN_BIN="$HOME/.elan/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean"
PKG_DIR="/home/antigravity/red_team_work/repo/lean/.lake/packages"
FO_BUILD="/home/antigravity/red_team_work/repo/lean/.lake/build/lib/lean"
OUT_DIR="/home/antigravity/v2_verify/olean_out"
WT_DIR="/home/antigravity/v2_verify/lean_wt"
LOG_DIR="/home/antigravity/v2_gemini_2026-12-20/logs"

rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR/Harmonic" "$LOG_DIR"

LP="$PKG_DIR/mathlib/.lake/build/lib/lean:$PKG_DIR/batteries/.lake/build/lib/lean:$PKG_DIR/Qq/.lake/build/lib/lean"
LP="$LP:$PKG_DIR/aesop/.lake/build/lib/lean:$PKG_DIR/proofwidgets/.lake/build/lib/lean:$PKG_DIR/importGraph/.lake/build/lib/lean"
LP="$LP:$PKG_DIR/LeanSearchClient/.lake/build/lib/lean:$PKG_DIR/plausible/.lake/build/lib/lean:$PKG_DIR/Cli/.lake/build/lib/lean"
export LEAN_PATH="$LP:$FO_BUILD:$OUT_DIR"

ENTRIES=(
  "lean/harmonic-checkerboard-v1 Checkerboard"
  "lean/harmonic-triangular-v1 Triangular"
  "lean/harmonic-infinitezeros-v1 InfiniteZeros"
  "lean/harmonic-r3summable-v1 R3Summable"
  "lean/harmonic-relativedensity-v1 RelativeDensity"
  "lean/harmonic-crystaldensity-v1 CrystalDensity"
  "lean/harmonic-chi3mathlib-v1 Chi3Mathlib"
  "lean/harmonic-zerocount-v1 ZeroCount"
  "lean/harmonic-zeroupperbound-v1 ZeroUpperBound"
  "lean/harmonic-zerocounttwosided-v1 ZeroCountTwoSided"
)

SUMMARY_LOG="$LOG_DIR/PA_00_summary_blind.log"
: > "$SUMMARY_LOG"

idx=0
for entry in "${ENTRIES[@]}"; do
  idx=$((idx + 1))
  tag="${entry%% *}"
  mod="${entry##* }"
  pad=$(printf "%02d" "$idx")
  mod_log="$LOG_DIR/PA_${pad}_${mod}.log"

  {
    echo "================================================================"
    echo "MODULE: Harmonic.${mod}"
    echo "TAG: ${tag}"
    echo "START_UTC: $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
    git -C "$WT_DIR" checkout --detach -f "$tag"
    commit=$(git -C "$WT_DIR" rev-parse HEAD)
    mathlib_rev=$(jq -r '.packages[] | select(.name=="mathlib") | .rev' "$WT_DIR/lean/lake-manifest.json")
    src_file="$WT_DIR/lean/Harmonic/${mod}.lean"
    src_sha=$(sha256sum "$src_file" | awk '{print $1}')
    echo "COMMIT: ${commit}"
    echo "MANIFEST_MATHLIB_REV: ${mathlib_rev}"
    echo "SOURCE_SHA256: ${src_sha}"

    echo "--- FORBIDDEN TOKEN SCAN ---"
    if grep -nE '(^|[^a-zA-Z0-9_])(sorry|admit|native_decide|unsafe|implemented_by|extern)([^a-zA-Z0-9_]|$)|^\s*axiom\s' "$src_file" | grep -vE ':\s*(/-|--|\*)'; then
      echo "TOKEN_SCAN: FORBIDDEN_FOUND"
    else
      echo "TOKEN_SCAN: CLEAN"
    fi

    echo "--- LEAN COMPILATION ---"
    t0=$(date +%s.%N)
    "$LEAN_BIN" -DautoImplicit=false --root="$WT_DIR/lean" -j2 \
      -o "$OUT_DIR/Harmonic/${mod}.olean" \
      -i "$OUT_DIR/Harmonic/${mod}.ilean" \
      "$src_file"
    rc=$?
    t1=$(date +%s.%N)
    dur=$(python3 -c "print(f'{${t1} - ${t0}:.2f}')")
    echo "COMPILE_RC: ${rc}"
    echo "COMPILE_SECONDS: ${dur}"

    echo "--- EXHAUSTIVE ENVIRONMENT AXIOM AUDIT ---"
    audit_tmp="/tmp/v2_audit_${mod}.lean"
    cat > "$audit_tmp" <<EOF
import Harmonic.${mod}
import Lean

open Lean in
#eval show MetaM Unit from do
  let env ← getEnv
  let some modIdx := env.getModuleIdx? \`Harmonic.${mod}
    | throwError "Module Harmonic.${mod} not found in env"
  let decls := env.header.moduleData[modIdx.toNat]!.constNames
  let mut bad := #[]
  let mut count := 0
  for n in decls do
    if n.isInternal then continue
    count := count + 1
    if let some (ConstantInfo.axiomInfo _) := env.find? n then
      bad := bad.push s!"DECLARED_AXIOM:{n}"
    let axs ← collectAxioms n
    for ax in axs do
      if ax != \`propext && ax != \`Classical.choice && ax != \`Quot.sound then
        bad := bad.push s!"NONSTD_AXIOM:{n}->{ax}"
  IO.println s!"AUDITED_DECLS={count} BAD_COUNT={bad.size} BAD={bad}"
EOF
    "$LEAN_BIN" "$audit_tmp"
    audit_rc=$?
    rm -f "$audit_tmp"
    echo "AUDIT_RC: ${audit_rc}"
    echo "END_BLIND_UTC: $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
  } 2>&1 | tee "$mod_log"

  grep -E "^(MODULE|TAG|START_UTC|COMMIT|SOURCE_SHA256|TOKEN_SCAN|COMPILE_RC|COMPILE_SECONDS|AUDITED_DECLS|AUDIT_RC|END_BLIND_UTC)|depends on axioms" "$mod_log" >> "$SUMMARY_LOG"
  echo "" >> "$SUMMARY_LOG"
done

echo "ALL_PA_MODULES_DONE_UTC=$(date -u +"%Y-%m-%dT%H:%M:%SZ")" | tee -a "$SUMMARY_LOG"
