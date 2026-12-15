"""local.py -- local part of F10_S1 (Arb).  For each mcc representative p* in the root box (reps.json, float enumeration):
 (1) p* := entries of U^T G_mcc U in Arb (G_mcc from the basis (h,h,k),(h,-h,k),(-h,h,k), h = 2^(1/4)/2, k = 2^(-1/2));
     check det = 1 and that g33(p*) from the chart equals (U^T G U)_33 (consistency of the chart);
 (2) audit: Phi_trunc(p*) (pool R=4, a lower bound of Phi) and Phi_trunc + tail (upper) enclose Phi* = log(2(theta_mcc-1));
 (3) gradient of Phi_trunc at p* encloses ~0 (cross-check of Theorem A); planted fault PF(b): p* + 1e-3 must fail;
 (4) local boxes B = [v - h, v + h] on the dyadic grid of the root box (v = grid point nearest p*), for levels k given
     on the command line; Loewner-PD test of the TRUE Hessian on B split into 2^s sub-boxes per axis (s given).
usage: python -I local.py config.json k s [out.json]"""
import sys, os, json, itertools, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cert_s1 as C
from flint import arb, ctx


def main():
    cfg = json.load(open(sys.argv[1])); k = int(sys.argv[2]); s = int(sys.argv[3])
    C.setup_worker(cfg)
    reps = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reps.json')))
    h = arb(2).root(4) / 2; kk = 1 / arb(2).sqrt()
    B = [[h, h, -h], [h, -h, h], [kk, kk, kk]]
    G0 = [[sum((B[r][i] * B[r][j] for r in range(3)), arb(0)) for j in range(3)] for i in range(3)]
    lo0, hi0 = cfg['root_lo'], cfg['root_hi']
    W = [hi0[j] - lo0[j] for j in range(5)]
    boxes = []; report = []
    for rep in reps:
        U = rep['U']
        G = [[sum((U[r][i] * G0[r][q] * U[q][j] for r in range(3) for q in range(3)), arb(0)) for j in range(3)] for i in range(3)]
        p = [G[0][0], G[1][1], G[0][1], G[0][2], G[1][2]]
        Gj, Ij, _ = C.forms(p, False)
        assert Gj[2].v.overlaps(G[2][2]), 'chart g33 mismatch'
        det = (G[0][0] * (G[1][1] * G[2][2] - G[1][2] ** 2) - G[0][1] * (G[0][1] * G[2][2] - G[1][2] * G[0][2])
               + G[0][2] * (G[0][1] * G[1][2] - G[1][1] * G[0][2]))
        assert det.overlaps(arb(1)) and det.rad() < 1e-20
        Gc = [x.v for x in Gj]; Ic = [x.v for x in Ij]
        sel = [(sd, m) for z, m in C.CFG['pool'] for sd in (0, 1)]
        lP, Ugr = C.lse_point(Gc, Ic, sel)
        g = [sum((Ugr[q] * Gj[q].g[j] for q in range(6)), arb(0)) + sum((Ugr[6 + q] * Ij[q].g[j] for q in range(6)), arb(0)) for j in range(5)]
        # planted fault PF(b): shifted centre
        ps = [p[0] + arb(1e-3)] + p[1:]
        Gs, Is, _ = C.forms(ps, False)
        lPs, Us = C.lse_point([x.v for x in Gs], [x.v for x in Is], sel)
        gs = [sum((Us[q] * Gs[q].g[j] for q in range(6)), arb(0)) + sum((Us[6 + q] * Is[q].g[j] for q in range(6)), arb(0)) for j in range(5)]
        gmax = max(float(x.abs_upper()) for x in g); gsmax = max(float(x.abs_lower()) for x in gs)
        # audit: Phi_trunc(p*) <= Phi* and Phi_trunc(p*) close to Phi*
        dphi = C.CFG['phistar'] - lP
        print('rep', [round(float(x.mid()), 6) for x in p], ' Phi*-Phi_trunc(p*) =', dphi.str(5),
              ' |grad Phi_trunc(p*)| <=', '%.2e' % gmax, ' PF(b) shifted |grad| >=', '%.2e' % gsmax, flush=True)
        print('   dphi', dphi, 'Phi*', C.CFG['phistar'], 'lP', lP)
        assert dphi > -arb(1e-20) and dphi < arb(1e-15), 'audit: Phi_trunc(p*) inconsistent with Phi*'
        grad_ok = gmax < 1e-15; pf_ok = gsmax > 1e-3
        # local box on the grid
        hj = [W[j] / 2 ** k for j in range(5)]
        v = [lo0[j] + round((float(p[j].mid()) - lo0[j]) / hj[j]) * hj[j] for j in range(5)]
        Blo = [v[j] - hj[j] for j in range(5)]; Bhi = [v[j] + hj[j] for j in range(5)]
        inner = all((p[j] > arb(Blo[j]) + arb(hj[j]) / 4) and (p[j] < arb(Bhi[j]) - arb(hj[j]) / 4) for j in range(5))
        # Loewner-PD test on 2^s sub-boxes per axis
        n = 2 ** s; ok_all = True; mus = []
        for idx in itertools.product(range(n), repeat=5):
            lo = tuple(Blo[j] + idx[j] * (2 * hj[j]) / n for j in range(5))
            hi = tuple(Blo[j] + (idx[j] + 1) * (2 * hj[j]) / n for j in range(5))
            ok, mu = C.local_test((lo, hi))
            mus.append(mu if mu is not None else float('nan'))
            if not ok:
                ok_all = False
                break
        print('   k=%d s=%d box half-widths %s  p* interior (margin h/4): %s  Hess PD on all sub-boxes: %s  min mu %.4g'
              % (k, s, ['%.2e' % x for x in hj], inner, ok_all, min(mus)), flush=True)
        report.append(dict(p_mid=[float(x.mid()) for x in p], U=U, grad_ok=grad_ok, pf_grad_detected=pf_ok,
                           interior=bool(inner), pd_ok=ok_all, min_mu=min(mus), lo=Blo, hi=Bhi, k=k, s=s))
        boxes.append(dict(lo=Blo, hi=Bhi))
    if len(sys.argv) > 4:
        json.dump(dict(reps=report, local_boxes=boxes, all_ok=all(r['grad_ok'] and r['interior'] and r['pd_ok'] for r in report),
                       pf_b_detected=all(r['pf_grad_detected'] for r in report)), open(sys.argv[4], 'w'), indent=1)


if __name__ == '__main__':
    main()
