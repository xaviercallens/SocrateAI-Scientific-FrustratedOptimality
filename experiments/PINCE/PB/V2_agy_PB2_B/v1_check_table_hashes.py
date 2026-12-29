"""Step 1: Verify SHA-256 checksums and structural integrity of D:\\xdev\\optfrust-pb2b-run\\table
against experiments/PINCE/PB/PB2_B/table_SHA256SUMS.txt (READ-ONLY on table)."""
import hashlib
import os
import re
import sys

TABLE_DIR = r"D:\xdev\optfrust-pb2b-run\table"
SUMS_FILE = r"D:\xdev\optfrust-pb2b-v2\experiments\PINCE\PB\PB2_B\table_SHA256SUMS.txt"
Q = 3 * 5 * 11 * 17 * 29 * 41
HALF = (Q - 1) // 2  # 1667572


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def main():
    sums_hash = sha256_file(SUMS_FILE)
    print(f"table_SHA256SUMS.txt SHA-256: {sums_hash}")
    expected_sums_hash = "60346ba931f8505a735142b2a15e5f9f3fe3e5c5c906d92a6c4547c03d50bff1"
    print(f"Matches RESULT_PB2_B.md §5 hash: {sums_hash == expected_sums_hash}")

    expected = {}
    with open(SUMS_FILE, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            assert len(parts) == 2, f"Bad line {lineno}: {line}"
            digest, fname = parts
            assert fname not in expected, f"Duplicate filename {fname}"
            expected[fname] = digest

    actual_files = sorted(os.listdir(TABLE_DIR))
    expected_files = sorted(expected.keys())
    print(f"Expected files: {len(expected_files)}, Actual files in table dir: {len(actual_files)}")
    extra = set(actual_files) - set(expected_files)
    missing = set(expected_files) - set(actual_files)
    if extra:
        print(f"EXTRA FILES: {sorted(extra)}")
    if missing:
        print(f"MISSING FILES: {sorted(missing)}")

    mismatches = []
    total_bytes = 0
    for fname in expected_files:
        fpath = os.path.join(TABLE_DIR, fname)
        if not os.path.exists(fpath):
            mismatches.append((fname, "MISSING", expected[fname]))
            continue
        total_bytes += os.path.getsize(fpath)
        got = sha256_file(fpath)
        if got != expected[fname]:
            mismatches.append((fname, got, expected[fname]))

    print(f"Total table size: {total_bytes} bytes ({total_bytes / (1024**2):.2f} MiB)")
    print(f"SHA-256 mismatches: {len(mismatches)}")
    for m in mismatches[:10]:
        print("  MISMATCH:", m)

    # Also verify exact coverage of a in [0, HALF], no duplicates, no NaN/inf
    seen_count = 0
    expected_a = 0
    non_ascii = 0
    bad_lines = 0
    max_rad = 0.0
    for fname in expected_files:
        fpath = os.path.join(TABLE_DIR, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                if not line.isascii():
                    non_ascii += 1
                parts = line.strip().split(" ", 1)
                if len(parts) != 2:
                    bad_lines += 1
                    continue
                a = int(parts[0])
                if a != expected_a:
                    print(f"ORDER/GAP ERROR in {fname}: expected a={expected_a}, got {a}")
                    bad_lines += 1
                expected_a += 1
                seen_count += 1
                if "nan" in parts[1].lower() or "inf" in parts[1].lower():
                    print(f"NAN/INF at a={a}: {parts[1]}")
                    bad_lines += 1

    print(f"Total entries parsed: {seen_count} (expected {HALF + 1})")
    print(f"Expected_a final: {expected_a}, non_ascii: {non_ascii}, bad_lines: {bad_lines}")
    ok = (
        sums_hash == expected_sums_hash
        and not extra
        and not missing
        and not mismatches
        and seen_count == HALF + 1
        and bad_lines == 0
        and non_ascii == 0
    )
    print("TABLE INTEGRITY:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
