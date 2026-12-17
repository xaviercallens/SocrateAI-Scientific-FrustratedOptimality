#!/usr/bin/env python3
"""SHA256SUMS: one line per file tracked by git (except SHA256SUMS itself), in `sha256sum` format.

  python3 -I repro/sha256.py write    hash the content staged in git's index (not the working tree)
  python3 -I repro/sha256.py check    compare the files on disk with SHA256SUMS; rc=1 on any difference

`sha256sum -c --quiet SHA256SUMS` does the same comparison without Python, but does not see added files.
"""
import hashlib, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "SHA256SUMS"


def git(*args, data=None):
    return subprocess.run(["git", "-C", ROOT, *args], input=data, stdout=subprocess.PIPE, check=True).stdout


def write():
    entries = []
    for rec in git("ls-files", "-s", "-z").split(b"\0")[:-1]:
        meta, path = rec.split(b"\t", 1)
        mode, oid, stage = meta.split()
        if stage != b"0" or mode not in (b"100644", b"100755"):
            sys.exit(f"unmerged or non-regular entry: {rec!r}")
        if b"\n" in path or b"\\" in path:
            sys.exit(f"unsupported file name: {path!r}")
        if path != OUT.encode():
            entries.append((path, oid))
    stream = git("cat-file", "--batch", data=b"".join(oid + b"\n" for _, oid in entries))
    pos, lines = 0, []
    for path, oid in entries:
        end = stream.index(b"\n", pos)
        got, kind, size = stream[pos:end].split()
        if got != oid or kind != b"blob":
            sys.exit(f"git object mismatch for {path!r}")
        blob = stream[end + 1:end + 1 + int(size)]
        pos = end + 2 + int(size)
        lines.append((path, hashlib.sha256(blob).hexdigest()))
    with open(os.path.join(ROOT, OUT), "wb") as f:
        for path, h in sorted(lines):
            f.write(h.encode() + b"  " + path + b"\n")
    print(f"{OUT}: {len(lines)} files")


def check():
    want = {}
    with open(os.path.join(ROOT, OUT), "rb") as f:
        for line in f:
            h, path = line.rstrip(b"\n").split(b"  ", 1)
            want[path] = h.decode()
    bad = 0
    for path, h in want.items():
        try:
            with open(os.path.join(os.fsencode(ROOT), path), "rb") as f:
                state = None if hashlib.sha256(f.read()).hexdigest() == h else "CHANGED"
        except FileNotFoundError:
            state = "MISSING"
        if state:
            bad += 1
            print(state, os.fsdecode(path))
    try:
        tracked = set(git("ls-files", "-z").split(b"\0")[:-1]) - {OUT.encode()}
    except (OSError, subprocess.CalledProcessError):
        print("note: no git repository here, added files are not detected")
        tracked = set(want)
    for path in sorted(tracked - set(want)):
        bad += 1
        print("NOT LISTED", os.fsdecode(path))
    print(f"{len(want)} files listed, {bad} difference(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["write"]:
        write()
    elif sys.argv[1:] == ["check"]:
        sys.exit(check())
    else:
        sys.exit(__doc__)
