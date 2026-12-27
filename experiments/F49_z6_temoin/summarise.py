"""F49: tables of RESULT.md generated from the output files (no number is typed by hand).
Run: python3 summarise.py   (from experiments/F49_z6_temoin); prints markdown."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGMA_STAR = 3.4714099285


def e1() -> None:
    txt = (HERE / "E1/majorant_output.txt").read_text()
    oks = len(re.findall(r"^ok ", txt, re.M))
    wrong = len(re.findall(r"^WRONG", txt, re.M))
    print("### E1 (P1)\n")
    for pat in (r"^M\(3\.46\).*$", r"^sigma\* in.*$", r"^dominance threshold.*$", r"^E1: .*$", r"^E1 exit.*$"):
        m = re.search(pat, txt, re.M)
        print("    " + (m.group(0) if m else "MISSING: " + pat))
    print(f"\nLines `ok`: {oks}; lines `WRONG`: {wrong}.\n")


def e2() -> None:
    print("### E2 known (P2)\n")
    for line in (HERE / "E2/known_output.txt").read_text().splitlines():
        m = re.match(r"(H\d+)\s+c = (\S+) \+ (\S+) i\s+(CERTIFIED|NOT CERTIFIED)", line)
        if m:
            print(f"- {m.group(1)}: {m.group(2)} + {m.group(3)} i, {m.group(4)}")
        elif line.startswith(("control", "E2 known")):
            print("- " + line)
    print("\n### E2 search (P3)\n")
    print("| k | score | real part | imaginary part | verdict | σ* − real part |")
    print("|---|---|---|---|---|---|")
    rows, tail = [], []
    for line in (HERE / "E2/search_output.txt").read_text().splitlines():
        m = re.match(r"k=(\d+) score=(\S+) c = (\S+) \+ (\S+) i\s+(CERTIFIED|NOT CERTIFIED)", line)
        if m:
            re_ = float(m.group(3))
            rows.append(re_)
            print(f"| {m.group(1)} | {m.group(2)} | {m.group(3)} | {m.group(4)} | {m.group(5)} | {SIGMA_STAR - re_:.4f} |")
        elif line.startswith("k="):
            print(f"| {line} | | | | | |")
        else:
            tail.append(line)
    print()
    for line in tail:
        print("    " + line)
    print(f"\nLargest real part in the table: {max(rows):.10f}; smallest: {min(rows):.10f}; rows: {len(rows)}.\n")


def torus(name: str) -> None:
    path = HERE / "E3" / name
    if not path.exists():
        print(f"### {name}: missing\n")
        return
    lines = path.read_text().splitlines()
    print(f"### {name}\n")
    print("| section | material | M | σ | pad | search | nodes | smallest centre value | slack | checker | leaves | worst lower bound | rc |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    section, cur = "", None

    def flush() -> None:
        nonlocal cur
        if cur:
            print("| " + " | ".join(str(cur.get(k, "")) for k in
                                   ("section", "mat", "M", "sigma", "pad", "search", "nodes", "centre", "slack", "checker", "leaves", "wlb", "rc")) + " |")
        cur = None
    for line in lines:
        if line.startswith("== ") and "strip [" not in line:
            flush()
            section = line[3:].split(":")[0].split("(")[0].strip()[:40]
            continue
        m = re.match(r"== (\S+) M=(\d+) strip \[\S+\] search at (\S+) pad (\S+)", line)
        if m:
            flush()
            cur = {"section": section, "mat": m.group(1), "M": m.group(2), "sigma": m.group(3), "pad": m.group(4)}
            continue
        if line.startswith("-- probe M="):
            flush()
            cur = {"section": section, "M": line.split("=")[1], "pad": "0.20"}
            continue
        m = re.match(r"(\S+) sigma=(\S+) (CERT_NO_ZERO\(f64\)|UNDECIDED) nodes=(\d+) open=\d+ min\|Ztrunc\| centre=(\S+) slack=(\S+)", line)
        if m:
            if cur is None:
                cur = {"section": section, "M": "13", "pad": "0.20"}
            cur.update(mat=m.group(1), sigma=m.group(2), search="CERT(f64)" if m.group(3).startswith("CERT") else "UNDECIDED",
                       nodes=m.group(4), centre=m.group(5), slack=m.group(6))
            if float(m.group(5)) < float(m.group(6)):
                cur["search"] += ", centre < slack"
            if section.startswith(("floor", "P5(a)")):
                flush()
            continue
        m = re.match(r"\S+ strip \[\S+\] M=\d+ N=\d+ terms=\d+ slack=\[(\S+) .*leaves=(\d+) .*certified=(True|False) worst_lower_bound=\[(\S+) ", line)
        if m and cur is not None and "checker" not in cur:
            cur.update(checker="certified" if m.group(3) == "True" else "refused", leaves=m.group(2), wlb=m.group(4))
            continue
        m = re.match(r"check rc=(\d+)", line)
        if m and cur is not None and "rc" not in cur:
            cur["rc"] = m.group(1)
    flush()
    print()
    for key in ("C3 mutants", "P5(b)"):
        idx = [i for i, l in enumerate(lines) if l.startswith("== " + key)]
        if not idx:
            continue
        end = next((i for i in range(idx[0] + 1, len(lines)) if lines[i].startswith("== ")), len(lines))
        block = lines[idx[0] + 1:end]
        n_cases = sum(1 for l in block if l.startswith("-- "))
        n_true = sum(1 for l in block if "certified=True" in l)
        rcs = sorted(set(re.findall(r"check rc=(\d+)", "\n".join(block))))
        print(f"- {key}: {n_cases} cases; lines with `certified=True`: {n_true}; exit codes seen: {', '.join(rcs) or 'none'}.")
    print(f"- lines `ALLDONE`: {sum(1 for l in lines if l == 'ALLDONE')}; lines with `printf: ` errors: {sum(1 for l in lines if 'printf: ' in l)};"
          f" `ladder stops` lines: {[l for l in lines if l.startswith('ladder stops')]}.\n")


if __name__ == "__main__":
    e1()
    e2()
    torus("torus_output_run1.txt")
    torus("torus_output_run2.txt")
