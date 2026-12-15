"""F13-T1 step 0: Arb property test of the interval type I and the scalar outward operations of F12-H4 rust/far.rs
(copied verbatim in far_t1.rs). Every check compares the Rust enclosure with an exact value computed in Arb
(1000 bits: sums/products of doubles are exact there; exp, cbrt, sqrt are balls far narrower than one ulp).
usage: check_far_iv_arb.py ivdump.txt"""
import sys
from flint import arb, ctx
ctx.prec = 1000
def F(hx): return arb(float.fromhex(hx)) if False else arb(_f(hx))
import struct
def _f(hx): return struct.unpack('>d', bytes.fromhex(hx))[0]
def le(a, b): return bool(a <= b)        # True only if certainly a <= b
nin = 0; bad = []; counts = {}
for ln in open(sys.argv[1]):
    t = ln.split(); op = t[0]; v = [_f(x) for x in t[1:]]
    counts[op] = counts.get(op, 0) + 1
    ok = True
    if op in ('add', 'sub', 'mul'):
        xl, xh, yl, yh, ol, oh = [arb(x) for x in v]
        if op == 'add': ex = [xl + yl, xh + yh]
        elif op == 'sub': ex = [xl - yh, xh - yl]
        else: ex = [xl * yl, xl * yh, xh * yl, xh * yh]
        ok = all(le(ol, e) and le(e, oh) for e in ex) and v[4] <= v[5]
        nin += 1
    elif op == 'explo':
        x, e = arb(v[0]), arb(v[1])
        ok = le(e, x.exp()); nin += 1
    elif op == 'cbrt':
        d, cb, cb2 = [arb(x) for x in v]
        ok = v[1] > 0 and le(cb ** 3, d) and le(cb2, cb * cb); nin += 1
    elif op == 'scal':
        p, q, udiv, ddiv, usq, dmul, umul, dsub, uadd = [arb(x) for x in v]
        ok = (le(p / q, udiv) and le(ddiv, p / q) and le(p.sqrt(), usq) and le(dmul, p * q) and le(p * q, umul)
              and le(dsub, p - q) and le(p + q, uadd))
        nin += 7
    if not ok: bad.append(ln.strip())
print("lines per op:", counts)
print("checked inputs (operation evaluations):", nin)
print("violations:", len(bad))
for b in bad[:10]: print("  ", b)
print("PROPERTY TEST", "PASSED" if not bad else "FAILED")
