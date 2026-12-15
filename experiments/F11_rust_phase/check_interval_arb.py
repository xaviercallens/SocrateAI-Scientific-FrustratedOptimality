"""check_interval_arb.py -- PREREG C1 property test of the Rust interval layer against Arb (python-flint, 300 bits).
Checks (i) the two constants (pi in [PI, next_up(PI)], Cody-Waite ln2 split eps in (0, 2e-26)), and (ii) for each line of
the Rust dump (cert_c ivdump): exp(x), ln(y), a*b, a/b, sqrt(y) computed in Arb lie inside the Rust interval.
   /mnt/data/xdev-cache/venv-arb/bin/python -I check_interval_arb.py runs/ivdump.txt"""
import sys, struct, math
from flint import arb, ctx
ctx.prec = 300
h = lambda s: struct.unpack('<d', struct.pack('<Q', int(s, 16)))[0]
inside = lambda v, lo, hi: (v > arb(lo) or v == arb(lo)) and (v < arb(hi) or v == arb(hi)) and v.rad() <= abs(v.mid()) * arb('1e-60') + arb('1e-300')
p = arb.pi()
ok_pi = inside(p, math.pi, math.nextafter(math.pi, 4))
HI = h('3FE62E42FEE00000'); LO = h('3DEA39EF35793C76')
eps = arb(2).log() - arb(HI) - arb(LO)
ok_ln2 = eps > 0 and eps < arb('2e-26')
print('pi in [PI, next_up(PI)]:', ok_pi, ' ln2 split eps =', eps.str(5), 'in (0, 2e-26):', ok_ln2)
bad = 0; n = 0; maxrel = {'exp': 0.0, 'ln': 0.0}
for line in open(sys.argv[1]):
    t = line.split()
    if t[0] == 'pi':
        print('Rust pi() =', [h(t[1]), h(t[2])], 'contains Arb pi:', inside(p, h(t[1]), h(t[2])),
              '; Rust ln2() series =', [h(t[4]), h(t[5])], 'contains:', inside(arb(2).log(), h(t[4]), h(t[5])))
        bad += (not inside(p, h(t[1]), h(t[2]))) + (not inside(arb(2).log(), h(t[4]), h(t[5])))
        continue
    v = [h(s) for s in t]
    x, elo, ehi, y, llo, lhi, a, b, plo, phi, qlo, qhi, slo, shi = v[:14]
    n += 1
    ex = arb(x).exp()
    checks = [inside(ex, elo, ehi) if ehi < float('inf') else (ex > arb(elo)), inside(arb(y).log(), llo, lhi), inside(arb(a) * arb(b), plo, phi),
              inside(arb(a) / arb(b), qlo, qhi), inside(arb(y).sqrt(), slo, shi)]
    if x < -720:      # underflow branch: [0, MIN_POSITIVE]
        checks[0] = (elo == 0.0 and ex < arb(ehi))
    if not all(checks):
        bad += 1
        if bad < 10:
            print('VIOLATION', checks, line.strip())
    if elo > 0:
        maxrel['exp'] = max(maxrel['exp'], (ehi - elo) / ehi)
    maxrel['ln'] = max(maxrel['ln'], (lhi - llo) / max(abs(lhi), 1e-300))
print('lines %d  violations %d  max relative width exp %.2e ln %.2e' % (n, bad, maxrel['exp'], maxrel['ln']))
print('PROPERTY TEST', 'PASS' if bad == 0 and ok_pi and ok_ln2 else 'FAIL')
