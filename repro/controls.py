"""Shared, tested checks for the reproduction harness (LL-16, audit D1-D3 of 17 Dec 2026).

Every function returns a list of error strings: empty means PASS. `repro/test_controls.py` plants the auditor's
falsifications and asserts that each one is caught.
"""
import hashlib, json, re
from fractions import Fraction

ARB = re.compile(r"^\[\s*([-+0-9.eE]+)\s*\+/-\s*([0-9.eE+-]+)\s*\]$")
ENCLOSURES = {"winding", "margin"}          # printed balls: may differ across FLINT builds, checked semantically


def interval(s):
    """(lo, hi) of an Arb ball printed as "[m +/- r]", or of a plain number."""
    m = ARB.match(str(s).strip())
    if m:
        mid, rad = Fraction(m.group(1)), Fraction(m.group(2))
        return mid - rad, mid + rad
    try:
        v = Fraction(str(s))
    except (ValueError, ZeroDivisionError):
        return None, None
    return v, v


def semantic_errors(x, re_min=Fraction(12)):
    """What a certificate claims must hold, field by field (not only the yes/no verdict)."""
    errs = []
    if "boxes" in x:
        sq = []
        for i, b in enumerate(x["boxes"]):
            if b.get("certified_exactly_one_zero") is not True:
                errs.append(f"box {i}: not certified")
            lo, hi = interval(b["winding"]) if "winding" in b else (None, None)
            if lo is None or not (Fraction(1, 2) < lo and hi < Fraction(3, 2)):
                errs.append(f"box {i}: winding {b.get('winding')!r} does not enclose exactly 1")
            cre, cim = (Fraction(str(v)) for v in b["center"])
            h = Fraction(str(b["half_side"]))
            # The certifying scripts build the square in double precision around float(center): its left edge is
            # exactly the double float(center) - half_side. The printed lower bound must not exceed that edge.
            edge = Fraction(float(b["center"][0]) - float(b["half_side"]))
            lb = b.get("re_lower_bound")
            # a JSON number is a double (compare its exact value); a string is an exact decimal
            lb = None if lb is None else (Fraction(lb) if isinstance(lb, float) else Fraction(str(lb)))
            if lb is not None and lb > edge:
                errs.append(f"box {i}: re_lower_bound {b['re_lower_bound']} is above the square's left edge {float(edge)}")
            if cre - h <= re_min:
                errs.append(f"box {i}: square not right of Re s = {re_min}")
            sq.append((cre, cim, h))
        for i in range(len(sq)):
            for j in range(i + 1, len(sq)):
                (a, b_, h1), (c, d, h2) = sq[i], sq[j]
                if abs(a - c) < h1 + h2 and abs(b_ - d) < h1 + h2:
                    errs.append(f"boxes {i} and {j} overlap")
    elif "results" in x:
        for i, r in enumerate(x["results"]):
            if r.get("certified") is not True:
                errs.append(f"result {i}: not certified")
            lo, _ = interval(r.get("margin", "[-1 +/- 0]"))
            if lo is None or not lo > 0:
                errs.append(f"result {i}: margin {r.get('margin')!r} not certified positive")
    else:
        errs.append("unknown certificate format")
    return errs


def claim_fields(x):
    """Everything a certificate states except printed enclosures, as canonical JSON."""
    def strip(o):
        if isinstance(o, dict):
            return {k: strip(v) for k, v in o.items() if k not in ENCLOSURES}
        if isinstance(o, list):
            return [strip(v) for v in o]
        return o
    return json.dumps(strip(x), sort_keys=True)


def compare_certificate(new, old, is_certificate=True):
    if is_certificate:
        errs = semantic_errors(new)
        if errs:
            return False, "; ".join(errs[:5])
    if new == old:
        return True, "identical to the archive"
    if is_certificate and claim_fields(new) == claim_fields(old):
        return True, "same claims, enclosures printed differently"
    return False, "differs from the archive"


def exact_line(output, line):
    """PASS only if `line` is a whole line of the output and no line reports a failure."""
    if re.search(r"(?mi)^.*\b(FAIL|NOT OK|ERROR)\b", output):
        return False
    return re.search(r"(?m)^" + re.escape(line) + r"\s*$", output) is not None


def disk_errors(boxes, re_min=12, expected=None):
    """boxes: list of (A, B, D, Rd), centre (A + B i)/D, radius 1/Rd. Exact rational geometry."""
    errs = []
    if expected is not None and len(boxes) != expected:
        errs.append(f"{len(boxes)} disks, expected {expected}")
    disks = [(Fraction(A, D), Fraction(B, D), Fraction(1, Rd)) for A, B, D, Rd in boxes]
    for i, (x, y, r) in enumerate(disks):
        if x - r <= re_min:
            errs.append(f"disk {i}: not right of Re s = {re_min}")
    for i in range(len(disks)):
        for j in range(i + 1, len(disks)):
            (x1, y1, r1), (x2, y2, r2) = disks[i], disks[j]
            if (x1 - x2) ** 2 + (y1 - y2) ** 2 <= (r1 + r2) ** 2:
                errs.append(f"disks {i} and {j} not disjoint")
    return errs


def boxes_sha256(boxes):
    return hashlib.sha256("\n".join(" ".join(str(v) for v in b) for b in boxes).encode()).hexdigest()


# ---- Lean side ----
FORBIDDEN = re.compile(r"\b(axiom|sorry|admit|native_decide|implemented_by|extern|unsafe)\b")


def strip_lean(src):
    """Remove comments (nested /- -/ and --) and string literals."""
    out, i, depth, n = [], 0, 0, len(src)
    while i < n:
        if src.startswith("/-", i):
            depth += 1; i += 2; continue
        if depth and src.startswith("-/", i):
            depth -= 1; i += 2; continue
        if depth:
            i += 1; continue
        if src.startswith("--", i):
            while i < n and src[i] != "\n":
                i += 1
            continue
        if src[i] == '"':
            i += 1
            while i < n and src[i] != '"':
                i += 2 if src[i] == "\\" else 1
            i += 1; continue
        out.append(src[i]); i += 1
    return "".join(out)


def source_errors(name, src):
    errs = []
    for k, line in enumerate(strip_lean(src).splitlines(), 1):
        m = FORBIDDEN.search(line)
        if m:
            errs.append(f"{name}:{k}: forbidden `{m.group(1)}`")
    return errs


def axioms_errors(asked, out, prefix="FrustratedOptimality."):
    """Lean's `#print axioms` answers. Any line for a name counts (no overwrite); duplicates and sorryAx fail."""
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    errs, seen = [], {}
    for n, a in re.findall(r"'(\S+)' depends on axioms: \[([^\]]*)\]", out):
        seen.setdefault(n, []).append({t for t in re.split(r"[,\s]+", a.strip()) if t})
    for n in re.findall(r"'(\S+)' does not depend on any axioms", out):
        seen.setdefault(n, []).append(set())
    if "sorryAx" in out:
        errs.append("sorryAx appears in Lean's output")
    for name in asked:
        full = prefix + name
        answers = seen.get(full)
        if not answers:
            errs.append(f"{full}: no answer from Lean")
        elif len(answers) > 1:
            errs.append(f"{full}: {len(answers)} answers (duplicate line)")
        elif not answers[0] <= allowed:
            errs.append(f"{full}: {sorted(answers[0])}")
    if not asked:
        errs.append("no #print axioms in the audit file")
    return errs
