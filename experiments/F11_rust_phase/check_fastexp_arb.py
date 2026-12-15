"""check_fastexp_arb.py -- PREREG C1 property test of Iv::exp (= exp_fast, the exp used by the certifier) against Arb:
for each line x_lo x_hi y_lo y_hi of the dump (examples/dbg.rs), exp(x_lo) >= y_lo and exp(x_hi) <= y_hi (Arb, 300 bits).
   /mnt/data/xdev-cache/venv-arb/bin/python -I check_fastexp_arb.py runs_c/ivdump_fastexp.txt"""
import sys, struct
from flint import arb, ctx
ctx.prec = 300
h = lambda s: struct.unpack('<d', struct.pack('<Q', int(s, 16)))[0]
bad = n = 0; wmax = 0.0
for line in open(sys.argv[1]):
    xl, xh, yl, yh = [h(s) for s in line.split()]
    n += 1
    a = arb(xl).exp(); b = arb(xh).exp()
    ok = (a > arb(yl) or a == arb(yl)) and (yh == float('inf') or b < arb(yh) or b == arb(yh))
    if not ok:
        bad += 1
        if bad < 10:
            print('VIOLATION', xl, xh, yl, yh, a.str(20), b.str(20))
    if yl > 1e-300 and yh < 1e300 and xh == xl:
        wmax = max(wmax, (yh - yl) / yh)
print('lines %d violations %d  max relative width (point inputs, normal range) %.2e' % (n, bad, wmax))
print('PROPERTY TEST exp_fast', 'PASS' if bad == 0 else 'FAIL')
