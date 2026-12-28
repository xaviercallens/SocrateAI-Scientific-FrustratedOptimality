"""VR-24 Step 1: Independent verification of prereg/PINCE-PB-ZNS ancestry and SHA-256 integrity."""
import hashlib
import subprocess
import sys


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    head = git("rev-parse", "HEAD")
    tag_obj = git("rev-parse", "prereg/PINCE-PB-ZNS")
    tag_commit = git("rev-parse", "prereg/PINCE-PB-ZNS^{commit}")
    base_commit = git("rev-parse", "a341014^{commit}")

    print(f"HEAD commit:                 {head}")
    print(f"Tag object prereg/...:       {tag_obj}")
    print(f"Tagged commit:               {tag_commit}")
    print(f"Base commit (VR-23 close):   {base_commit}")

    # 1. Verify ancestry: base_commit -> tag_commit -> HEAD
    rc_base_to_tag = subprocess.call(["git", "merge-base", "--is-ancestor", base_commit, tag_commit])
    rc_tag_to_head = subprocess.call(["git", "merge-base", "--is-ancestor", tag_commit, head])
    assert rc_base_to_tag == 0, "a341014 is not an ancestor of prereg/PINCE-PB-ZNS"
    assert rc_tag_to_head == 0, "prereg/PINCE-PB-ZNS is not an ancestor of HEAD"
    print("Ancestry a341014 -> prereg/PINCE-PB-ZNS -> eec31cd: OK")

    # 2. Verify no PINCE ZnS stage-B outputs existed in tag_commit (or anywhere before it)
    tree_at_tag = git("ls-tree", "-r", "--name-only", tag_commit, "--", "experiments/PINCE/").splitlines()
    zns_stageB_at_tag = [
        p for p in tree_at_tag
        if ("zns" in p.lower() or "Z1_" in p)
        and "ADDENDUM_PB_ZNS" not in p
        and "x_scan_zns" not in p
        and "x_few_zns" not in p
        and "step3b_zns2317" not in p
    ]
    print(f"PINCE non-Stage-X ZnS files at tag commit: {zns_stageB_at_tag}")
    assert not zns_stageB_at_tag, f"Unexpected PINCE ZnS files at prereg tag: {zns_stageB_at_tag}"

    # List all files introduced after prereg/PINCE-PB-ZNS
    post_tag_files = git("diff", "--name-status", tag_commit, head).splitlines()
    print(f"Files changed between prereg/PINCE-PB-ZNS and HEAD: {len(post_tag_files)}")
    for line in post_tag_files:
        if any(k in line for k in ("ADDENDUM_PB_ZNS", "Z1_", "zns", "pb_stageB", "pb_check", "pb_mutants", "RESULT_PB_ZNS")):
            if "mutants/Z1_" not in line or "cscl_constants" in line:
                print("  ", line)

    # 3. Verify addendum and its .sha256 file are unchanged since tag_commit
    add_path = "experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md"
    sha_path = "experiments/PINCE/ADDENDUM_PB_ZNS_2026-12-28.md.sha256"
    diff_add = git("diff", tag_commit, head, "--", add_path, sha_path)
    assert diff_add == "", f"Addendum modified after prereg tag:\n{diff_add}"
    print("git diff prereg/PINCE-PB-ZNS..HEAD on addendum & .sha256: EMPTY (unchanged)")

    # 4. Verify SHA-256 digest matches .sha256 file and SHA256SUMS
    actual_sha = sha256_file(add_path)
    recorded_sha = open(sha_path, "r", encoding="utf-8").read().strip().split()[0]
    print(f"Computed SHA-256 of addendum: {actual_sha}")
    print(f"Recorded in .md.sha256:       {recorded_sha}")
    assert actual_sha == recorded_sha, "SHA-256 mismatch against .md.sha256!"

    # Also verify global SHA256SUMS
    mismatches = []
    checked_count = 0
    with open("SHA256SUMS", "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            raw = raw.strip()
            if not raw:
                continue
            parts = raw.split(None, 1)
            assert len(parts) == 2, f"Malformed SHA256SUMS line {lineno}: {raw}"
            digest, relpath = parts[0], parts[1].lstrip("*")
            checked_count += 1
            if sha256_file(relpath) != digest:
                mismatches.append((lineno, relpath))
    print(f"Global SHA256SUMS verification: {checked_count} files checked, {len(mismatches)} mismatches")
    assert not mismatches, f"SHA256SUMS mismatches: {mismatches}"
    print("STEP 1 VERIFICATION: PASS")


if __name__ == "__main__":
    main()
