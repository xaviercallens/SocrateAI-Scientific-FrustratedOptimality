"""F15-H (H1): independent soundness check of rust/frustopt/src/interval.rs (the Iv type used by cert_a).

Reads the dump of src/bin/ivdump.rs on stdin (op, inputs, output as f64 hex bit patterns) and checks the enclosure
property: the output interval contains the exact image of the input interval.
- add, sub, mul, div, scale, addf, sqr, recip, neg, abs, powi3, ball: exact rational arithmetic (fractions.Fraction);
- sqrt, exp, exp_slow, exp_fast_pt, exp_point_pt, ln, ln_pt and the constants pi, ln 2, sqrt 2: Arb (python-flint) at
  300 bits (more if a comparison is undecided).
Output: counts per op, violations (should be 0), ENTIRE outputs (sound but useless), widest relative widths.
Usage: ivdump N SEED [planted] | python -I ivcheck.py
"""
import sys
import struct
from fractions import Fraction
from collections import Counter
import flint
from flint import arb

flint.ctx.prec = 300
INF = float("inf")


def f(hx):
    return struct.unpack(">d", bytes.fromhex(hx))[0]


def F(x):
    return Fraction(x)


def contains_exact(lo, hi, smin, smax):
    # lo <= smin and hi >= smax (Fractions or floats; infinities allowed on lo/hi)
    return lo <= smin and hi >= smax


def arb_le(a, b):
    """certainly a <= b (a, b arb); raise precision on undecided comparisons"""
    if a <= b:
        return True
    if a > b:
        return False
    return None


def lower_ok(lo, fx):
    """lo (float) <= fx (an arb-valued function of nothing) certainly"""
    if lo == -INF:
        return True
    if lo == INF:
        return False
    return arb(lo) <= fx


def upper_ok(hi, fx):
    if hi == INF:
        return True
    if hi == -INF:
        return False
    return arb(hi) >= fx


def check_line(parts):
    op = parts[0]
    v = [f(x) for x in parts[1:]]
    lo, hi = v[-2], v[-1]
    ins = v[:-2]
    if lo != lo or hi != hi or lo > hi:
        return False, "nan-or-inverted"
    entire = lo == -INF and hi == INF
    if entire:
        return True, "entire"
    if op in ("add", "sub", "mul", "div"):
        xl, xh, yl, yh = map(F, ins)
        if op == "add":
            smin, smax = xl + yl, xh + yh
        elif op == "sub":
            smin, smax = xl - yh, xh - yl
        elif op == "mul":
            c = [xl * yl, xl * yh, xh * yl, xh * yh]
            smin, smax = min(c), max(c)
        else:
            if yl <= 0 <= yh:
                return False, "div-by-interval-containing-0-not-entire"
            c = [xl / yl, xl / yh, xh / yl, xh / yh]
            smin, smax = min(c), max(c)
        return contains_exact(lo, hi, smin, smax), ""
    if op in ("scale", "addf"):
        xl, xh, s = map(F, ins)
        if op == "scale":
            c = [xl * s, xh * s]
        else:
            c = [xl + s, xh + s]
        return contains_exact(lo, hi, min(c), max(c)), ""
    if op in ("sqr", "recip", "neg", "abs", "powi3"):
        xl, xh = map(F, ins)
        if op == "sqr":
            smax = max(xl * xl, xh * xh)
            smin = 0 if xl <= 0 <= xh else min(xl * xl, xh * xh)
        elif op == "recip":
            if xl <= 0 <= xh:
                return False, "recip-of-interval-containing-0-not-entire"
            smin, smax = 1 / xh, 1 / xl
        elif op == "neg":
            smin, smax = -xh, -xl
        elif op == "abs":
            smax = max(abs(xl), abs(xh))
            smin = 0 if xl <= 0 <= xh else min(abs(xl), abs(xh))
        else:
            smin, smax = xl ** 3, xh ** 3
        return contains_exact(lo, hi, smin, smax), ""
    if op == "ball":
        s, rad = map(F, ins)
        return contains_exact(lo, hi, s - rad, s + rad), ""
    # Arb-checked ops
    for prec in (300, 1200):
        flint.ctx.prec = prec
        if op == "sqrt":
            xl, xh = ins
            ok_lo = lower_ok(lo, arb(xl).sqrt())
            ok_hi = upper_ok(hi, arb(xh).sqrt())
        elif op in ("exp", "exp_slow"):
            xl, xh = ins
            ok_lo = lower_ok(lo, arb(xl).exp())
            ok_hi = upper_ok(hi, arb(xh).exp())
        elif op in ("exp_fast_pt", "exp_point_pt"):
            (x,) = ins
            ex = arb(x).exp()
            ok_lo = lower_ok(lo, ex)
            ok_hi = upper_ok(hi, ex)
        elif op == "ln":
            xl, xh = ins
            ok_lo = True if xl == 0 else lower_ok(lo, arb(xl).log())
            ok_hi = (hi == INF) if xh == 0 else upper_ok(hi, arb(xh).log())
            if xl == 0 and lo != -INF:
                ok_lo = False
        elif op == "ln_pt":
            (x,) = ins
            lx = arb(x).log()
            ok_lo = lower_ok(lo, lx)
            ok_hi = upper_ok(hi, lx)
        elif op in ("pi", "pi_series"):
            ok_lo = lower_ok(lo, arb.pi())
            ok_hi = upper_ok(hi, arb.pi())
        elif op == "ln2":
            ok_lo = lower_ok(lo, arb(2).log())
            ok_hi = upper_ok(hi, arb(2).log())
        elif op == "sqrt2":
            ok_lo = lower_ok(lo, arb(2).sqrt())
            ok_hi = upper_ok(hi, arb(2).sqrt())
        else:
            raise ValueError(op)
        if ok_lo and ok_hi:
            flint.ctx.prec = 300
            return True, ""
    flint.ctx.prec = 300
    return False, ""


def relwidth(parts):
    lo, hi = f(parts[-2]), f(parts[-1])
    if not (abs(lo) < INF and abs(hi) < INF):
        return None
    m = max(abs(lo), abs(hi))
    return (hi - lo) / m if m > 0 else 0.0


def main():
    cnt, bad, ent = Counter(), Counter(), Counter()
    worst = {}
    examples = []
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        op = parts[0]
        cnt[op] += 1
        ok, note = check_line(parts)
        if note == "entire":
            ent[op] += 1
        if not ok:
            bad[op] += 1
            if len(examples) < 20:
                examples.append((op, [f(x) for x in parts[1:]], note))
        rw = relwidth(parts)
        if rw is not None and op in ("exp", "exp_fast_pt", "exp_point_pt", "ln_pt", "sqrt", "mul", "add"):
            # width of tight outputs only: point-like inputs
            ins = [f(x) for x in parts[1:-2]]
            if op in ("exp_fast_pt", "exp_point_pt", "ln_pt") and abs(f(parts[-1])) > 1e-300:
                worst[op] = max(worst.get(op, 0.0), rw)
    total = sum(cnt.values())
    print(f"evaluations {total}, violations {sum(bad.values())}, ENTIRE outputs {sum(ent.values())}")
    for op in sorted(cnt):
        print(f"  {op:14s} n={cnt[op]:7d} violations={bad[op]} entire={ent[op]}")
    for op, w in sorted(worst.items()):
        print(f"  widest relative width of point {op}: {w:.3e}")
    for e in examples:
        print("  VIOLATION", e)


if __name__ == "__main__":
    main()
