#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LEAN_DIR="$ROOT/lean"
OUT_DIR="$ROOT/verify_agy/lean_out"
MUT_DIR="$ROOT/verify_agy/mutants"
mkdir -p "$OUT_DIR"

LP="$(cd <prebuilt-mathlib-project> && lake env printenv LEAN_PATH)"
export LEAN_PATH="$LP:$OUT_DIR"

echo "=== 1. Lean and Mathlib versions ==="
(cd "$LEAN_DIR" && lean --version)
(cd <prebuilt-mathlib-project>/.lake/packages/mathlib && git rev-parse HEAD)

echo ""
echo "=== 2. SHA-256 verification against audit.log ==="
(cd "$LEAN_DIR" && sha256sum Statements.lean Main.lean Challenge.lean scripts/PrintAxioms.lean scripts/PrintStatements.lean lean-toolchain)

echo ""
echo "=== 3. Forbidden words scan (Statements.lean and Main.lean) ==="
python3 - "$LEAN_DIR" <<'PY'
import re, sys, pathlib
lean_dir = pathlib.Path(sys.argv[1])
forbidden = [
    "sorry", "admit", "axiom", "constant", "opaque", "partial", "unsafe",
    "native_decide", "implemented_by", "extern", "csimp", "macro_rules",
    "elab", "notation", "local_notation"
]
pat = re.compile(r"\b(" + "|".join(forbidden) + r")\b")
for fname in ["Statements.lean", "Main.lean"]:
    text = (lean_dir / fname).read_text()
    # strip block comments /-- ... -/ and /- ... -/ and line comments --
    no_block = re.sub(r"/-.*?-/", "", text, flags=re.S)
    no_comm = re.sub(r"--[^\n]*", "", no_block)
    hits_code = pat.findall(no_comm)
    hits_raw = pat.findall(text)
    print(f"{fname}: code_hits={hits_code}, raw_including_comments={hits_raw}")
    if hits_code:
        sys.exit(1)
PY

echo ""
echo "=== 4. Compile Statements.lean ==="
(cd "$LEAN_DIR" && taskset -c 4,5 nice -n 19 lean -o "$OUT_DIR/Statements.olean" Statements.lean)
echo "Statements.lean compiled: exit 0"

echo ""
echo "=== 5. Compile Main.lean ==="
(cd "$LEAN_DIR" && taskset -c 4,5 nice -n 19 lean -o "$OUT_DIR/Main.olean" Main.lean > "$OUT_DIR/main_stdout.txt" 2>&1)
echo "Main.lean compiled: exit 0, output lines: $(wc -l < "$OUT_DIR/main_stdout.txt")"
cat "$OUT_DIR/main_stdout.txt"

echo ""
echo "=== 6. Compile Challenge.lean (expect 9 sorry warnings) ==="
(cd "$LEAN_DIR" && taskset -c 4,5 nice -n 19 lean -o "$OUT_DIR/Challenge.olean" Challenge.lean > "$OUT_DIR/challenge_stdout.txt" 2>&1 || true)
cat "$OUT_DIR/challenge_stdout.txt"
echo "Challenge sorry warning count: $(grep -c "declaration uses" "$OUT_DIR/challenge_stdout.txt" || true)"

echo ""
echo "=== 7. #print axioms on all 9 theorems ==="
(cd "$LEAN_DIR" && taskset -c 4,5 nice -n 19 lean scripts/PrintAxioms.lean > "$OUT_DIR/print_axioms.txt" 2>&1)
cat "$OUT_DIR/print_axioms.txt"

echo ""
echo "=== 8. Elaborated statements (pp.all) diff against producer statements_elaborated.txt ==="
(cd "$LEAN_DIR" && taskset -c 4,5 nice -n 19 lean scripts/PrintStatements.lean > "$OUT_DIR/print_statements.txt" 2>&1)
diff -u "$LEAN_DIR/statements_elaborated.txt" "$OUT_DIR/print_statements.txt" && echo "Exact match with statements_elaborated.txt!"

echo ""
echo "=== 9. Run Positive Control + 6 Mutants in $MUT_DIR ==="
cp "$LEAN_DIR/lean-toolchain" "$MUT_DIR/lean-toolchain"
echo "--- Testing Control0_Positive (MUST PASS) ---"
(cd "$MUT_DIR" && taskset -c 4,5 nice -n 19 lean -o "$OUT_DIR/Control0_Positive.olean" Control0_Positive.lean)
echo "[PASS] Control0_Positive compiled with exit 0."

failures=0
passed_unexpectedly=0
for m in "$MUT_DIR"/Mutant*.lean; do
    b="$(basename "$m" .lean)"
    echo "--- Testing $b (MUST FAIL ON PROOF/TACTIC) ---"
    if (cd "$MUT_DIR" && taskset -c 4,5 nice -n 19 lean -o "$OUT_DIR/$b.olean" "$b.lean" > "$OUT_DIR/$b.log" 2>&1); then
        echo "[UNEXPECTED SURVIVAL] $b compiled with exit 0!"
        passed_unexpectedly=$((passed_unexpectedly + 1))
    else
        if grep -q "must be contained in root directory" "$OUT_DIR/$b.log"; then
            echo "[HARNESS ERROR] $b failed due to root directory check!"
            cat "$OUT_DIR/$b.log"
            exit 1
        fi
        echo "[KILLED BY LEAN KERNEL/TACTIC] $b failed compilation:"
        cat "$OUT_DIR/$b.log"
        failures=$((failures + 1))
    fi
done
echo "Summary: positive control passed; $failures mutants killed by mathematical proof failure, $passed_unexpectedly survived."
if [ "$passed_unexpectedly" -ne 0 ]; then
    exit 1
fi
