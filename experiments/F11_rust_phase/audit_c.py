"""audit_c.py -- PREREG Kill C audit: random points of CLOSED boxes (closed_sample of a cert_c s1 output, reservoir sample
of all closed boxes) and of the local boxes; float64 energy Phi(p) = log sum_{z != 0, |z_i| <= 6} [e^{-16 pi z.Gz} + e^{-16 pi z.G^-1 z}]
(independent numpy evaluator, chart G(p) re-derived from det G = 1) compared with Phi* (F10-S1 Arb value) + delta.
Kill C fires if some point has Phi(p) < Phi* - 1e-12 (float tolerance) -- reported with the box.
   /mnt/data/xdev-cache/venv-jax-uv/bin/python -I audit_c.py out.json [points_per_box] [delta]"""
import sys, json, itertools
import numpy as np
PHISTAR = -57.9032009518757850735615441
A = 16.0
Z = np.array([z for z in itertools.product(range(-6, 7), repeat=3) if z != (0, 0, 0)], dtype=float)


def gram(p):
    a, b, x, y, w = p
    D = a * b - x * x
    c = (1 + a * w * w + b * y * y - 2 * x * y * w) / D
    return np.array([[a, x, y], [x, b, w], [y, w, c]])


def phi(p):
    G = gram(p)
    if np.linalg.eigvalsh(G)[0] <= 0:
        return None
    I = np.linalg.inv(G)
    q = np.concatenate([np.einsum('ij,jk,ik->i', Z, G, Z), np.einsum('ij,jk,ik->i', Z, I, Z)])
    qm = q.min()
    return -np.pi * A * qm + np.log(np.exp(-np.pi * A * (q - qm)).sum())


def main():
    out = json.load(open(sys.argv[1]))
    npts = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    delta = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0     # nominal claim Phi >= Phi* + delta (controls)
    print('nominal claim audited: Phi >= Phi* + %g' % delta)
    rng = np.random.default_rng(20261215)
    boxes = [(np.array(b[0][0]), np.array(b[0][1])) for b in out['closed_sample']]
    lbs = [b[1] for b in out['closed_sample']]
    loc = out.get('local') or {}
    lboxes = [(np.array(b[0]), np.array(b[1])) for b in loc.get('boxes', [])]
    worst = None; n = 0; viol = []; skipped = 0; lbviol = 0; lbmin = None
    for kind, bl in (('closed', boxes), ('local', lboxes)):
        for ib, (lo, hi) in enumerate(bl):
            pts = [lo + (hi - lo) * rng.random(5) for _ in range(npts)]
            pts += [np.where(np.array(c) == 1, hi, lo) for c in itertools.product((0, 1), repeat=5)]
            pts.append((lo + hi) / 2)
            for p in pts:
                v = phi(p)
                if v is None:
                    skipped += 1
                    continue
                n += 1
                gap = v - PHISTAR - delta
                if kind == 'closed' and lbs[ib] > -1e300 and lbs[ib] != 0.0:
                    # the certified lower bound recorded for the box (mid of its interval) must not exceed Phi
                    d = v - lbs[ib]
                    lbmin = d if lbmin is None else min(lbmin, d)
                    if d < -1e-9:
                        lbviol += 1
                if worst is None or gap < worst[0]:
                    worst = (gap, kind, p.tolist(), lo.tolist(), hi.tolist())
                if gap < -1e-12:
                    viol.append((gap, kind, p.tolist(), lo.tolist(), hi.tolist()))
    print('audited points %d (closed boxes %d, local boxes %d, non-PD skipped %d)' % (n, len(boxes), len(lboxes), skipped))
    print('min Phi - (Phi* + delta) = %.4e  (%s box, point %s)' % (worst[0], worst[1], worst[2]))
    print('violations (Phi < Phi* + delta - 1e-12): %d' % len(viol))
    print('recorded box lower bound vs sampled Phi: min (Phi - LB) = %s, points with Phi < LB - 1e-9: %d' % (lbmin, lbviol))
    for v in viol[:10]:
        print('  VIOLATION', v)
    print('KILL C', 'TRIGGERED' if (viol or lbviol) else 'not triggered')


if __name__ == '__main__':
    main()
