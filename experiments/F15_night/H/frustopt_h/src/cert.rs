//! F11 Stage C2/C3: interval branch and bound over the Minkowski-reduced domain of covolume-one 3D lattices.
//!
//! Chart (F8 DOMAIN.md): p = (g11, g22, g12, g13, g23), g33 = N/D, D = g11 g22 - g12^2,
//! N = 1 + g11 g23^2 + g22 g13^2 - 2 g12 g13 g23 (det G = 1), G^-1 = adj G.
//! Two objectives share the interval layer:
//!  * S1 (F10-S1, PREREG Stage C): Phi(p) = log(T_a(G) - 2) = log sum_{z in Z^3\0} [e^{c1 z.Gz} + e^{c1 z.G^-1 z}],
//!    c1 = -pi a, compared with Phi* = log(2 (theta_mcc(a) - 1)). A finite subset of vectors gives Phi_trunc <= Phi.
//!  * Phi3 (F8 cert2.py, cross-check): lam f_G + (1 - lam) f_I - log theta_FCC(beta) > t with
//!    f_X = log(1 + 2 sum_{z in Z/+-} e^{-pi beta z.Xz}).
//! Box test (cert2.py docstring, Tier C): Taylor at the dyadic centre with Lagrange remainder; Hess f >= M(xi)
//! (Loewner) by the covariance lemma with lower weights; M(box) enclosed entrywise from 2-jets over the box.
//! New in F11 (PREREG C2): besides the isotropic bound (cert2 quad_lower) a FULL-MATRIX box-constrained bound:
//!   q(D) = g.D + 1/2 D^T Mmid D - 1/2 h^T Rad h,  Mmid = M' + s I, M' PSD (certified LDL), s = min(lam_lb, 0),
//!   q(D) >= -1/2 D*^T M' D* - sum_j |g_j + (M' D*)_j| h_j + s/2 |h|^2 - 1/2 h^T Rad h  for every D in the box
//! (tangent plane of the convex part at a float point D*, chosen by projected coordinate descent; any D* is valid).

use crate::interval::{pi, Iv};
use std::sync::atomic::{AtomicUsize, Ordering};

pub const PAIRS: [(usize, usize); 15] = [
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 1), (1, 2), (1, 3), (1, 4), (2, 2), (2, 3), (2, 4), (3, 3), (3, 4), (4, 4),
];
#[allow(dead_code)]
pub fn pidx(i: usize, j: usize) -> usize {
    let (i, j) = if i <= j { (i, j) } else { (j, i) };
    PAIRS.iter().position(|&(a, b)| a == i && b == j).unwrap()
}

#[derive(Clone, Copy, Debug)]
pub struct Jet {
    pub v: Iv,
    pub g: [Iv; 5],
    pub h: [Iv; 15],
}

impl Jet {
    pub fn var(i: usize, val: Iv) -> Jet {
        let mut g = [Iv::ZERO; 5];
        g[i] = Iv::ONE;
        Jet { v: val, g, h: [Iv::ZERO; 15] }
    }
    pub fn cst(val: Iv) -> Jet {
        Jet { v: val, g: [Iv::ZERO; 5], h: [Iv::ZERO; 15] }
    }
    pub fn add(&self, o: &Jet) -> Jet {
        let mut r = *self;
        r.v = self.v + o.v;
        for i in 0..5 {
            r.g[i] = self.g[i] + o.g[i];
        }
        for k in 0..15 {
            r.h[k] = self.h[k] + o.h[k];
        }
        r
    }
    pub fn sub(&self, o: &Jet) -> Jet {
        let mut r = *self;
        r.v = self.v - o.v;
        for i in 0..5 {
            r.g[i] = self.g[i] - o.g[i];
        }
        for k in 0..15 {
            r.h[k] = self.h[k] - o.h[k];
        }
        r
    }
    pub fn scal(&self, s: f64) -> Jet {
        let mut r = *self;
        r.v = self.v.scale(s);
        for i in 0..5 {
            r.g[i] = self.g[i].scale(s);
        }
        for k in 0..15 {
            r.h[k] = self.h[k].scale(s);
        }
        r
    }
    pub fn mul(&self, y: &Jet) -> Jet {
        let x = self;
        let mut r = Jet::cst(x.v * y.v);
        for i in 0..5 {
            r.g[i] = x.g[i] * y.v + x.v * y.g[i];
        }
        for (k, &(i, j)) in PAIRS.iter().enumerate() {
            r.h[k] = x.h[k] * y.v + x.g[i] * y.g[j] + x.g[j] * y.g[i] + x.v * y.h[k];
        }
        r
    }
    pub fn sq(&self) -> Jet {
        let mut r = self.mul(self);
        r.v = self.v.sqr();
        r
    }
    pub fn inv(&self) -> Jet {
        let x = self;
        let r = Iv::ONE / x.v;
        let r2 = r.sqr();
        let r3 = r2 * r;
        let mut o = Jet::cst(r);
        for i in 0..5 {
            o.g[i] = -(x.g[i] * r2);
        }
        for (k, &(i, j)) in PAIRS.iter().enumerate() {
            o.h[k] = -(x.h[k] * r2) + (x.g[i] * x.g[j] * r3).scale(2.0);
        }
        o
    }
}

/// Gram jets G (11,22,33,12,13,23) then I = G^-1 = adj G (same order), and D.
pub fn forms(pv: &[Iv; 5]) -> ([Jet; 12], Jet) {
    let a = Jet::var(0, pv[0]);
    let b = Jet::var(1, pv[1]);
    let x = Jet::var(2, pv[2]);
    let y = Jet::var(3, pv[3]);
    let w = Jet::var(4, pv[4]);
    let one = Jet::cst(Iv::ONE);
    let d = a.mul(&b).sub(&x.sq());
    let n = one.add(&a.mul(&w.sq())).add(&b.mul(&y.sq())).sub(&x.mul(&y).mul(&w).scal(2.0));
    let c = n.mul(&d.inv());
    let i0 = b.mul(&c).sub(&w.sq());
    let i1 = a.mul(&c).sub(&y.sq());
    let i2 = d;
    let i3 = y.mul(&w).sub(&x.mul(&c));
    let i4 = x.mul(&w).sub(&b.mul(&y));
    let i5 = x.mul(&y).sub(&a.mul(&w));
    ([a, b, c, x, y, w, i0, i1, i2, i3, i4, i5], d)
}

/// Integer vectors z with |z_i| <= R, first non-zero coordinate positive; m = (z1^2, z2^2, z3^2, 2z1z2, 2z1z3, 2z2z3).
pub fn pool(r: i32) -> Vec<[f64; 6]> {
    let mut v = Vec::new();
    for z1 in -r..=r {
        for z2 in -r..=r {
            for z3 in -r..=r {
                let z = [z1, z2, z3];
                let first = z.iter().find(|&&c| c != 0);
                match first {
                    None => continue,
                    Some(&f) if f < 0 => continue,
                    _ => {}
                }
                v.push([
                    (z1 * z1) as f64,
                    (z2 * z2) as f64,
                    (z3 * z3) as f64,
                    (2 * z1 * z2) as f64,
                    (2 * z1 * z3) as f64,
                    (2 * z2 * z3) as f64,
                ]);
            }
        }
    }
    v
}

#[derive(Clone, Copy, Debug)]
pub struct Vecm {
    pub side: usize,
    pub m: [f64; 6],
}

#[inline]
pub fn qval(m: &[f64; 6], x: &[Iv]) -> Iv {
    let mut s = Iv::ZERO;
    for k in 0..6 {
        if m[k] != 0.0 {
            s = s + x[k].scale(m[k]);
        }
    }
    s
}

/// Mean-value enclosure of q over the box: q(p0) + sum_j (m . dX/dp_j)(box) D_j.
pub fn q_box(v: &Vecm, jb: &[Jet; 12], xc: &[Iv; 12], dev: &[Iv; 5]) -> Iv {
    let o = 6 * v.side;
    let mut q = qval(&v.m, &xc[o..o + 6]);
    for j in 0..5 {
        let mut dq = Iv::ZERO;
        for k in 0..6 {
            if v.m[k] != 0.0 {
                dq = dq + jb[o + k].g[j].scale(v.m[k]);
            }
        }
        q = q + dq * dev[j];
    }
    q
}

/// log(c0 + sum 2 e^{c1 q}) and U = d/d(G,I) (12) at a point (xc: 12 point enclosures).
pub fn lse_point(xc: &[Iv; 12], sel: &[Vecm], c0: f64, c1: Iv) -> (Iv, [Iv; 12]) {
    let mut s = Iv::point(c0);
    let mut mm = [Iv::ZERO; 12];
    for v in sel {
        let o = 6 * v.side;
        let e = (c1 * qval(&v.m, &xc[o..o + 6])).exp().scale(2.0);
        s = s + e;
        for k in 0..6 {
            if v.m[k] != 0.0 {
                mm[o + k] = mm[o + k] + e.scale(v.m[k]);
            }
        }
    }
    let mut u = [Iv::ZERO; 12];
    for k in 0..12 {
        u[k] = c1 * mm[k] / s;
    }
    (s.ln(), u)
}

pub type M5 = [[Iv; 5]; 5];

/// Entrywise enclosure of a Loewner lower bound of Hess log(c0 + sum 2 e^{c1 q}) over the box (None if no bound).
/// tail = Some((St, Ht, true)): the TRUE function (sel = whole pool, tail bounds of the omitted vectors).
pub fn hess_lower(jb: &[Jet; 12], xc: &[Iv; 12], sel: &[Vecm], c0: f64, c1: Iv, w: &[f64; 5], tail: Option<(f64, f64)>) -> Option<M5> {
    hess_lower_q(jb, xc, sel, c0, c1, w, tail, 0.0, None)
}

/// F13-T1: same, with every weight multiplied by the constant e^{-c1 qref} (does not change Hess log sum e^{c1 q}
/// for a fixed c1; with an interval c1 it keeps the weights narrow). qref = 0 is the F11 code path unchanged.
/// The tail bounds (St, Ht) are multiplied by an upper bound of e^{-c1 qref}. Requires c0 = 0 when qref != 0.
/// c1o = Some(c): the weights are enclosed with the interval c1 (all a of an interval), but the OUTER factors
/// (c^2 in front of the covariance, c in front of sum w m.H and of the tail curvature) use c. The result encloses
/// c^2 Lcov(a) + c Y(a) for every a of the interval (lemma A5' in RESULT.md: PD at both endpoints c(alo), c(ahi) gives PD
/// on the whole interval, because c^2 (L + Y/c) is PD iff L + s Y is, and that is affine in s = 1/c).
#[allow(clippy::too_many_arguments)]
pub fn hess_lower_q(jb: &[Jet; 12], xc: &[Iv; 12], sel: &[Vecm], c0: f64, c1: Iv, w: &[f64; 5], tail: Option<(f64, f64)>, qref: f64, c1o: Option<Iv>) -> Option<M5> {
    let mut dev = [Iv::ZERO; 5];
    for j in 0..5 {
        dev[j] = Iv { lo: -w[j] / 2.0, hi: w[j] / 2.0 };
    }
    let es: Vec<Iv> = if qref == 0.0 {
        sel.iter().map(|v| (c1 * q_box(v, jb, xc, &dev)).exp().scale(2.0)).collect()
    } else {
        assert!(c0 == 0.0);
        sel.iter().map(|v| (c1 * (q_box(v, jb, xc, &dev) - Iv::point(qref))).exp().scale(2.0)).collect()
    };
    let tail = if qref == 0.0 {
        tail
    } else {
        let f = (-(c1 * Iv::point(qref))).exp().hi;
        tail.map(|(st, ht)| ((Iv::point(st) * Iv::point(f)).hi, (Iv::point(ht) * Iv::point(f)).hi))
    };
    let mut sb = Iv::point(c0);
    for e in &es {
        sb = sb + *e;
    }
    if let Some((st, _)) = tail {
        sb = sb + Iv { lo: 0.0, hi: st };
    }
    let shi = sb.hi;
    let slo = sb.lo;
    if !(slo > 0.0) || !shi.is_finite() {
        return None;
    }
    let mut u = [Iv::ZERO; 12];
    let mut wsum = if c0 > 0.0 { Iv::point((Iv::point(c0) / Iv::point(shi)).lo.max(0.0)) } else { Iv::ZERO };
    let mut mu_lo = [Iv::ZERO; 12];
    let mut cm = [[Iv::ZERO; 12]; 12];
    let mut active = [false; 12];
    for (v, e) in sel.iter().zip(es.iter()) {
        let wz = *e / sb;
        let wl = (Iv::point(e.lo) / Iv::point(shi)).lo.max(0.0); // F2: clamp at 0
        let wlv = Iv::point(wl);
        wsum = wsum + wlv;
        let o = 6 * v.side;
        for k in 0..6 {
            if v.m[k] == 0.0 {
                continue;
            }
            active[o + k] = true;
            u[o + k] = u[o + k] + wz.scale(v.m[k]);
            mu_lo[o + k] = mu_lo[o + k] + wlv.scale(v.m[k]);
            for l in k..6 {
                if v.m[l] != 0.0 {
                    cm[o + k][o + l] = cm[o + k][o + l] + wlv.scale(v.m[k] * v.m[l]);
                }
            }
        }
    }
    let wl_tot = wsum.lo;
    if !(wl_tot > 0.0) {
        return None;
    }
    let wlt = Iv::point(wl_tot);
    for k in 0..12 {
        if !active[k] {
            continue;
        }
        for l in k..12 {
            if !active[l] {
                continue;
            }
            let c = cm[k][l] - mu_lo[k] * mu_lo[l] / wlt;
            cm[k][l] = c;
            cm[l][k] = c;
        }
    }
    let c1 = c1o.unwrap_or(c1); // outer factor
    for k in 0..12 {
        u[k] = c1 * u[k];
    }
    let nz: Vec<usize> = (0..12).filter(|&k| active[k]).collect();
    // CA = C A (rows nz)
    let mut ca = [[Iv::ZERO; 5]; 12];
    for &k in &nz {
        for j in 0..5 {
            let mut s = Iv::ZERO;
            for &l in &nz {
                s = s + cm[k][l] * jb[l].g[j];
            }
            ca[k][j] = s;
        }
    }
    let tcurv = if let Some((_, ht)) = tail {
        let mut hmax = 0.0f64;
        for l in 0..12 {
            for kk in 0..15 {
                hmax = hmax.max(jb[l].h[kk].mag());
            }
        }
        let t = (-c1) * Iv::point(ht) * Iv::point(hmax) / Iv::point(slo);
        Some(Iv::sym(t.hi))
    } else {
        None
    };
    let c12 = c1.sqr();
    let mut m = [[Iv::ZERO; 5]; 5];
    for (kk, &(i, j)) in PAIRS.iter().enumerate() {
        let mut s = Iv::ZERO;
        for &l in &nz {
            s = s + jb[l].g[i] * ca[l][j];
        }
        s = s * c12;
        for l in 0..12 {
            if u[l].lo != 0.0 || u[l].hi != 0.0 {
                s = s + u[l] * jb[l].h[kk];
            }
        }
        if let Some(t) = tcurv {
            s = s + t;
        }
        m[i][j] = s;
        m[j][i] = s;
    }
    Some(m)
}

/// Interval LDL^T test: (Mid - lam I) positive definite (all pivots certainly > 0). Mid entries are exact f64.
pub fn ldl_ok(mid: &[[f64; 5]; 5], lam: f64) -> bool {
    let mut l = [[Iv::ZERO; 5]; 5];
    let mut d = [Iv::ZERO; 5];
    for k in 0..5 {
        let mut s = Iv::point(mid[k][k]) - Iv::point(lam);
        for j in 0..k {
            s = s - l[k][j].sqr() * d[j];
        }
        if !(s.lo > 0.0) {
            return false;
        }
        d[k] = s;
        for i in (k + 1)..5 {
            let mut t = Iv::point(mid[i][k]);
            for j in 0..k {
                t = t - l[i][j] * l[k][j] * d[j];
            }
            l[i][k] = t / s;
        }
    }
    true
}

fn float_chol_ok(a: &[[f64; 5]; 5], lam: f64) -> bool {
    let mut l = [[0.0f64; 5]; 5];
    for k in 0..5 {
        let mut s = a[k][k] - lam;
        for j in 0..k {
            s -= l[k][j] * l[k][j];
        }
        if !(s > 0.0) {
            return false;
        }
        l[k][k] = s.sqrt();
        for i in (k + 1)..5 {
            let mut t = a[i][k];
            for j in 0..k {
                t -= l[i][j] * l[k][j];
            }
            l[i][k] = t / l[k][k];
        }
    }
    true
}

/// Certified lower bound of lambda_min(mid) (symmetric, exact f64 entries): float bisection proposes, the interval
/// LDL test certifies; fallback interval Gershgorin (F1).
pub fn lam_lower(mid: &[[f64; 5]; 5]) -> f64 {
    let mut hi = (0..5).map(|i| mid[i][i]).fold(f64::NEG_INFINITY, f64::max);
    let mut lo = -(0..5).flat_map(|i| (0..5).map(move |j| (i, j))).map(|(i, j)| mid[i][j].abs()).sum::<f64>() - 1e-30;
    if !lo.is_finite() || !hi.is_finite() {
        return f64::NEG_INFINITY;
    }
    for _ in 0..50 {
        let m = 0.5 * (lo + hi);
        if float_chol_ok(mid, m) {
            lo = m;
        } else {
            hi = m;
        }
    }
    let cand = lo;
    for sh in [1e-9, 1e-7, 1e-5, 1e-3, 1e-2, 1e-1] {
        let lam = cand - sh * (cand.abs() + 1e-12);
        if ldl_ok(mid, lam) {
            return lam;
        }
    }
    let mut m = f64::INFINITY;
    for i in 0..5 {
        let mut g = Iv::point(mid[i][i]);
        for j in 0..5 {
            if j != i {
                g = g - Iv::point(mid[i][j].abs());
            }
        }
        m = m.min(g.lo);
    }
    m
}

/// Symmetrise, take exact float midpoints and upper radii.
pub fn mid_rad(mb: &M5) -> ([[f64; 5]; 5], [[f64; 5]; 5]) {
    let mut mid = [[0.0; 5]; 5];
    let mut rad = [[0.0; 5]; 5];
    for i in 0..5 {
        for j in 0..5 {
            let s = (mb[i][j] + mb[j][i]).scale(0.5);
            let c = s.mid();
            mid[i][j] = c;
            rad[i][j] = (Iv::point(s.hi) - Iv::point(c)).hi.max((Iv::point(c) - Iv::point(s.lo)).hi);
            if !c.is_finite() {
                rad[i][j] = f64::INFINITY;
            }
        }
    }
    // exact symmetry of mid
    for i in 0..5 {
        for j in 0..i {
            mid[i][j] = mid[j][i];
            rad[i][j] = rad[i][j].max(rad[j][i]);
            rad[j][i] = rad[i][j];
        }
    }
    (mid, rad)
}

/// cert2 quad_lower (isotropic mu in box-scaled coordinates). Returns (lower bound, float mu).
pub fn quad_lower_iso(g: &[Iv; 5], mb: &M5, w: &[f64; 5]) -> (Iv, f64) {
    let mut ga = [0.0f64; 5];
    for j in 0..5 {
        ga[j] = (Iv::point(g[j].mag()) * Iv::point(w[j] / 2.0)).hi;
    }
    let mut mp = [[Iv::ZERO; 5]; 5];
    for i in 0..5 {
        for j in 0..5 {
            mp[i][j] = mb[i][j] * (Iv::point(w[i]) * Iv::point(w[j])).scale(0.25);
        }
    }
    let (mid, rad) = mid_rad(&mp);
    let mut rho = 0.0f64;
    for i in 0..5 {
        let mut r = Iv::ZERO;
        for j in 0..5 {
            r = r + Iv::point(rad[i][j]);
        }
        rho = rho.max(r.hi);
    }
    if !rho.is_finite() {
        return (Iv::ENTIRE, f64::NEG_INFINITY);
    }
    let lam = lam_lower(&mid);
    let mu = (Iv::point(lam) - Iv::point(rho)).lo; // certified lower bound of mu
    if mu > 0.0 {
        let mui = Iv::point(mu);
        let mut tot = Iv::ZERO;
        for j in 0..5 {
            let gaj = Iv::point(ga[j]);
            if ga[j] >= mu {
                tot = tot - gaj + mui.scale(0.5);
            } else {
                tot = tot - gaj.sqr() / mui.scale(2.0);
            }
        }
        (tot, mu)
    } else {
        let mut tot = Iv::ZERO;
        for j in 0..5 {
            tot = tot - Iv::point(ga[j]);
        }
        (tot + Iv::point(mu).scale(2.5), mu)
    }
}

/// Full-matrix box-constrained lower bound of min_{|D_j| <= w_j/2} g.D + 1/2 D^T M D, M in mb (see module doc).
pub fn quad_lower_qp(g: &[Iv; 5], mb: &M5, w: &[f64; 5]) -> Iv {
    let (mid, rad) = mid_rad(mb);
    let h: [f64; 5] = [w[0] / 2.0, w[1] / 2.0, w[2] / 2.0, w[3] / 2.0, w[4] / 2.0];
    let lam = lam_lower(&mid);
    if !lam.is_finite() {
        return Iv::ENTIRE;
    }
    let s = lam.min(0.0);
    // M' = mid - s I (interval)
    let mut mpr = [[Iv::ZERO; 5]; 5];
    let mut mf = [[0.0f64; 5]; 5];
    for i in 0..5 {
        for j in 0..5 {
            mpr[i][j] = if i == j { Iv::point(mid[i][j]) - Iv::point(s) } else { Iv::point(mid[i][j]) };
            mf[i][j] = mpr[i][j].mid();
        }
    }
    // float D*: projected coordinate descent on g_mid.D + 1/2 D^T M' D
    let gm: [f64; 5] = [g[0].mid(), g[1].mid(), g[2].mid(), g[3].mid(), g[4].mid()];
    let mut d = [0.0f64; 5];
    for _ in 0..200 {
        let mut chg = 0.0f64;
        for j in 0..5 {
            if !(mf[j][j] > 0.0) {
                continue;
            }
            let mut r = gm[j];
            for k in 0..5 {
                if k != j {
                    r += mf[j][k] * d[k];
                }
            }
            let nv = (-r / mf[j][j]).clamp(-h[j], h[j]);
            chg = chg.max((nv - d[j]).abs() / (h[j] + 1e-300));
            d[j] = nv;
        }
        if chg < 1e-12 {
            break;
        }
    }
    if d.iter().any(|x| !x.is_finite()) {
        d = [0.0; 5];
    }
    let mut md = [Iv::ZERO; 5];
    for i in 0..5 {
        let mut t = Iv::ZERO;
        for j in 0..5 {
            t = t + mpr[i][j].scale(d[j]);
        }
        md[i] = t;
    }
    let mut dmd = Iv::ZERO;
    for i in 0..5 {
        dmd = dmd + md[i].scale(d[i]);
    }
    let mut lb = -(dmd.scale(0.5));
    for j in 0..5 {
        let gr = g[j] + md[j];
        lb = lb - Iv::point(gr.mag()) * Iv::point(h[j]);
    }
    let mut hh = Iv::ZERO;
    let mut hrh = Iv::ZERO;
    for i in 0..5 {
        hh = hh + Iv::point(h[i]).sqr();
        for j in 0..5 {
            hrh = hrh + Iv::point(rad[i][j]) * Iv::point(h[i]) * Iv::point(h[j]);
        }
    }
    lb + Iv::point(s).scale(0.5) * hh - hrh.scale(0.5)
}

// ------------------------------------------------------------------------------------------------------------
// Lattice-sum tail over a box (C3): for |z|_inf > R, q = z.Xz >= lam |z|^2 with lam a lower bound of the smallest
// eigenvalue of X over the WHOLE box (interval Gershgorin of X, or 1/Gershgorin-upper of X^-1 since det = 1).
// #{|z|_inf = n} <= 26 n^2, |z|^2 in [n^2, 3 n^2]; terms bounded by 234 n^4 e^{-c n^2} (covers both St and
// Ht = sum e^{c1 q} 3|z|^2, the factor 3 from |m.h| <= 3|z|^2 max|h|: 26 * 3 * 3 = 234, VERIFY F10-S1 D2 fixed);
// if the term ratio at n0 = R+1 is < 1/2 the sum is <= 2 * 234 n0^4 e^{-c n0^2}.
// ------------------------------------------------------------------------------------------------------------
pub fn tail_bounds(jb: &[Jet; 12], c1: Iv, r: i32) -> Option<(f64, f64)> {
    let mut glo = [0.0f64; 2];
    let mut ghi = [0.0f64; 2];
    for side in 0..2 {
        let x: Vec<Iv> = (0..6).map(|k| jb[6 * side + k].v).collect();
        let rows = [(x[0], x[3], x[4]), (x[1], x[3], x[5]), (x[2], x[4], x[5])];
        let mut lo_ = f64::INFINITY;
        let mut hi_ = f64::NEG_INFINITY;
        for (d, o1, o2) in rows {
            let gl = (Iv::point(d.lo) - Iv::point(o1.mag()) - Iv::point(o2.mag())).lo;
            let gu = (Iv::point(d.mag()) + Iv::point(o1.mag()) + Iv::point(o2.mag())).hi;
            lo_ = lo_.min(gl);
            hi_ = hi_.max(gu);
        }
        glo[side] = lo_;
        ghi[side] = hi_;
    }
    let mut st = Iv::ZERO;
    for side in 0..2 {
        let mut lam = glo[side];
        let alt = (Iv::ONE / Iv::point(ghi[1 - side])).lo;
        if alt > lam {
            lam = alt;
        }
        if !(lam > 0.0) {
            return None;
        }
        let c = ((-c1) * Iv::point(lam)).lo;
        let n0 = (r + 1) as f64;
        let ratio = (Iv::point(n0 + 1.0) / Iv::point(n0)).powi(4) * (Iv::point(-c) * Iv::point(2.0 * n0 + 1.0)).exp();
        if !(ratio.hi < 0.5) {
            return None;
        }
        let t = Iv::point(2.0 * 234.0) * Iv::point(n0).powi(4) * (Iv::point(-c) * Iv::point(n0 * n0)).exp();
        st = st + t;
    }
    Some((st.hi, st.hi))
}

// ------------------------------------------------------------------------------------------------------------
// Boxes and outcomes
// ------------------------------------------------------------------------------------------------------------
pub type Bx = ([f64; 5], [f64; 5]);

#[derive(Clone, Copy, Debug)]
pub enum Outcome {
    Closed(f64),
    Infeasible,
    Local(f64),
    Split(usize, f64),
}

pub trait BoxTest: Sync {
    fn process(&self, b: &Bx) -> Outcome;
    fn scale(&self) -> [f64; 5];
}

/// index of the first maximum (Python max(range(5), key=...) semantics, so the split order matches cert2/cert_s1)
pub fn argmax_first(v: &[f64; 5]) -> usize {
    let mut b = 0;
    for j in 1..5 {
        if v[j] > v[b] {
            b = j;
        }
    }
    b
}

pub fn box_ivs(b: &Bx) -> ([Iv; 5], [f64; 5], [f64; 5]) {
    let (lo, hi) = b;
    let mut pv = [Iv::ZERO; 5];
    let mut w = [0.0; 5];
    let mut c = [0.0; 5];
    for j in 0..5 {
        pv[j] = Iv { lo: lo[j], hi: hi[j] };
        w[j] = hi[j] - lo[j]; // exact for dyadic boxes of the same root (checked by the driver)
        c[j] = 0.5 * (lo[j] + hi[j]); // exact (dyadic)
    }
    (pv, w, c)
}

/// Common Minkowski infeasibility tests (DOMAIN.md items 1-3, F8/F10 process()); true = box is outside the domain.
pub fn infeasible_pre(b: &Bx, pv: &[Iv; 5], abcmax: f64, use_order: bool, minkowski3: bool) -> bool {
    let (lo, hi) = b;
    if use_order && hi[1] < lo[0] {
        return true;
    }
    if lo[2] > hi[0] / 2.0 || lo[3] > hi[0] / 2.0 || lo[4] > hi[1] / 2.0 || hi[4] < -hi[1] / 2.0 {
        return true;
    }
    if (Iv::point(lo[0]) * Iv::point(lo[1]).sqr()).lo > abcmax {
        return true;
    }
    if minkowski3 {
        for s1 in [1.0, -1.0] {
            for s2 in [1.0, -1.0] {
                let v = pv[0] + pv[1] + (pv[3].scale(s1) + pv[4].scale(s2) + pv[2].scale(s1 * s2)).scale(2.0);
                if v.hi < 0.0 {
                    return true;
                }
            }
        }
    }
    false
}

pub fn grad_at(u: &[Iv; 12], jp: &[Jet; 12]) -> [Iv; 5] {
    let mut g = [Iv::ZERO; 5];
    for j in 0..5 {
        let mut s = Iv::ZERO;
        for l in 0..12 {
            if u[l].lo != 0.0 || u[l].hi != 0.0 {
                s = s + u[l] * jp[l].g[j];
            }
        }
        g[j] = s;
    }
    g
}

// ------------------------------------------------------------------------------------------------------------
// S1 objective (a = 16)
// ------------------------------------------------------------------------------------------------------------
pub struct S1 {
    pub a: f64,
    pub c1: Iv,
    pub target_hi: f64,
    pub thr: f64,
    pub pool: Vec<[f64; 6]>,
    pub r: i32,
    pub root_lo: [f64; 5],
    pub root_hi: [f64; 5],
    pub abcmax: f64,
    pub local: Vec<Bx>,
    pub use_qp: bool,
    pub use_iso: bool,
    pub use_tangent: bool,
    pub split_v2: bool,
    pub local_sub: u32,
    pub qref: f64,
    pub c1o: Option<Iv>,
}

pub fn inside(b: &Bx, l: &Bx) -> bool {
    (0..5).all(|j| b.0[j] >= l.0[j] && b.1[j] <= l.1[j])
}
pub fn meets_interior(b: &Bx, l: &Bx) -> bool {
    (0..5).all(|j| b.0[j] < l.1[j] && b.1[j] > l.0[j])
}

impl S1 {
    pub fn new(a: f64, target_hi: f64, r: i32, cut: f64, root_lo: [f64; 5], root_hi: [f64; 5]) -> S1 {
        let c1 = -(pi().scale(a));
        S1 {
            a,
            c1,
            target_hi,
            thr: -cut.ln() / (std::f64::consts::PI * a),
            pool: pool(r),
            r,
            root_lo,
            root_hi,
            abcmax: 3.65,
            local: vec![],
            use_qp: true,
            use_iso: true,
            use_tangent: true,
            split_v2: true,
            local_sub: 0,
            qref: 0.0,
            c1o: None,
        }
    }

    pub fn select(&self, gf: &[f64; 12]) -> Vec<Vecm> {
        let mut qs = Vec::with_capacity(2 * self.pool.len());
        let mut qmin = f64::INFINITY;
        for m in &self.pool {
            for side in 0..2 {
                let q: f64 = (0..6).map(|k| m[k] * gf[6 * side + k]).sum();
                qmin = qmin.min(q);
                qs.push((side, *m, q));
            }
        }
        qs.into_iter().filter(|&(_, _, q)| q <= qmin + self.thr).map(|(side, m, _)| Vecm { side, m }).collect()
    }

    pub fn all_vectors(&self) -> Vec<Vecm> {
        let mut v = Vec::new();
        for m in &self.pool {
            for side in 0..2 {
                v.push(Vecm { side, m: *m });
            }
        }
        v
    }

    /// Hess Phi (TRUE function: whole pool + tail) Loewner-PD on the whole box; returns the certified mu.
    pub fn local_test(&self, b: &Bx) -> Option<f64> {
        let (pv, w, c) = box_ivs(b);
        let d = pv[0] * pv[1] - pv[2].sqr();
        if !d.pos() {
            return None;
        }
        let (jb, _) = forms(&pv);
        let cp = [Iv::point(c[0]), Iv::point(c[1]), Iv::point(c[2]), Iv::point(c[3]), Iv::point(c[4])];
        let (jp, _) = forms(&cp);
        let mut xc = [Iv::ZERO; 12];
        for l in 0..12 {
            xc[l] = jp[l].v;
        }
        let tail = tail_bounds(&jb, self.c1, self.r)?;
        let sel = self.all_vectors();
        let m = hess_lower_q(&jb, &xc, &sel, 0.0, self.c1, &w, Some(tail), self.qref, self.c1o)?;
        let (mid, rad) = mid_rad(&m);
        let mut rho = 0.0f64;
        for i in 0..5 {
            let mut r = Iv::ZERO;
            for j in 0..5 {
                r = r + Iv::point(rad[i][j]);
            }
            rho = rho.max(r.hi);
        }
        let lam = lam_lower(&mid);
        let mu = (Iv::point(lam) - Iv::point(rho)).lo;
        if mu > 0.0 {
            Some(mu)
        } else {
            None
        }
    }

    /// local test on 2^s sub-boxes per axis of b (Hess PD at every point of each sub-box => at every point of b).
    pub fn local_test_sub(&self, b: &Bx, s: u32) -> Option<f64> {
        let n = 1usize << s;
        let mut mumin = f64::INFINITY;
        let total = n.pow(5);
        for idx in 0..total {
            let mut lo = [0.0; 5];
            let mut hi = [0.0; 5];
            let mut t = idx;
            for j in 0..5 {
                let i = t % n;
                t /= n;
                let wj = (b.1[j] - b.0[j]) / n as f64;
                lo[j] = b.0[j] + i as f64 * wj;
                hi[j] = if i + 1 == n { b.1[j] } else { b.0[j] + (i + 1) as f64 * wj };
            }
            let mu = self.local_test(&(lo, hi))?;
            mumin = mumin.min(mu);
        }
        Some(mumin)
    }

    /// Certified lower bound of Phi_trunc over the box (None if not computable); also the float split score.
    pub fn lower_bound(&self, b: &Bx) -> Option<(Iv, [f64; 5])> {
        let (pv, w, c) = box_ivs(b);
        let (jb, _) = forms(&pv);
        let cp = [Iv::point(c[0]), Iv::point(c[1]), Iv::point(c[2]), Iv::point(c[3]), Iv::point(c[4])];
        let (jp, _) = forms(&cp);
        let mut xc = [Iv::ZERO; 12];
        let mut gf = [0.0f64; 12];
        for l in 0..12 {
            xc[l] = jp[l].v;
            gf[l] = jp[l].v.mid();
        }
        let sel = self.select(&gf);
        let (lp, u) = lse_point(&xc, &sel, 0.0, self.c1);
        let g = grad_at(&u, &jp);
        let m = hess_lower(&jb, &xc, &sel, 0.0, self.c1, &w, None)?;
        let mut best = Iv::ENTIRE;
        if self.use_iso {
            let (q, _) = quad_lower_iso(&g, &m, &w);
            best = lp + q;
        }
        if self.use_qp {
            let q = lp + quad_lower_qp(&g, &m, &w);
            if !(best.lo > f64::NEG_INFINITY) || q.lo > best.lo {
                best = q;
            }
        }
        let score: [f64; 5] = [0, 1, 2, 3, 4].map(|j| g[j].mag() * w[j]);
        Some((best, score))
    }
}

impl BoxTest for S1 {
    fn scale(&self) -> [f64; 5] {
        [0, 1, 2, 3, 4].map(|j| self.root_hi[j] - self.root_lo[j])
    }
    fn process(&self, b: &Bx) -> Outcome {
        let sc = self.scale();
        let (pv, w, c) = box_ivs(b);
        let widest = argmax_first(&[0, 1, 2, 3, 4].map(|j| w[j] / sc[j]));
        for l in &self.local {
            if inside(b, l) {
                return match if self.local_sub > 0 { self.local_test_sub(b, self.local_sub) } else { self.local_test(b) } {
                    Some(mu) => Outcome::Local(mu),
                    None => Outcome::Split(widest, f64::NAN),
                };
            }
            if meets_interior(b, l) {
                return Outcome::Split(widest, f64::NAN);
            }
        }
        if infeasible_pre(b, &pv, self.abcmax, true, true) {
            return Outcome::Infeasible;
        }
        let d = pv[0] * pv[1] - pv[2].sqr();
        if !d.pos() {
            return Outcome::Split(widest, f64::NAN);
        }
        // zeroth order: the vector e1 alone, Phi >= log 2 + c1 g11
        let z0 = Iv::point(2.0).ln() + self.c1 * Iv::point(b.1[0]);
        if z0.lo > self.target_hi {
            return Outcome::Closed(z0.mid());
        }
        let (jb, _) = forms(&pv);
        if jb[2].v.hi < b.0[1] {
            return Outcome::Infeasible; // g33 < g22 on the whole box
        }
        if (Iv::point(b.0[0]) * Iv::point(b.0[1]) * jb[2].v).lo > self.abcmax {
            return Outcome::Infeasible;
        }
        let cp = [Iv::point(c[0]), Iv::point(c[1]), Iv::point(c[2]), Iv::point(c[3]), Iv::point(c[4])];
        let (jp, _) = forms(&cp);
        let mut xc = [Iv::ZERO; 12];
        let mut gf = [0.0f64; 12];
        for l in 0..12 {
            xc[l] = jp[l].v;
            gf[l] = jp[l].v.mid();
        }
        let sel = self.select(&gf);
        // zeroth-order interval test
        let mut dev = [Iv::ZERO; 5];
        for j in 0..5 {
            dev[j] = Iv { lo: -w[j] / 2.0, hi: w[j] / 2.0 };
        }
        let mut s0 = Iv::ZERO;
        for v in &sel {
            let e = (self.c1 * q_box(v, &jb, &xc, &dev)).exp().scale(2.0);
            s0 = s0 + Iv::point(e.lo);
        }
        if s0.lo > 0.0 {
            let l0 = s0.ln();
            if l0.lo > self.target_hi {
                return Outcome::Closed(l0.mid());
            }
        }
        let (lp, u) = lse_point(&xc, &sel, 0.0, self.c1);
        let g = grad_at(&u, &jp);
        // tangent test (F11): Phi_trunc is convex in X = (G, G^-1) in R^12, so Phi_trunc(p) >= Phi_trunc(p0) + U(p0).(X(p) - X(p0))
        // and F(p) = U(p0).X(p) has Hessian sum_l U_l(p0) H_l(xi): only the chart curvature varies over the box.
        let mut lb_t = Iv::ENTIRE;
        if self.use_tangent {
            let mut mt = [[Iv::ZERO; 5]; 5];
            for (kk, &(i, j)) in PAIRS.iter().enumerate() {
                let mut sacc = Iv::ZERO;
                for l in 0..12 {
                    if u[l].lo != 0.0 || u[l].hi != 0.0 {
                        sacc = sacc + u[l] * jb[l].h[kk];
                    }
                }
                mt[i][j] = sacc;
                mt[j][i] = sacc;
            }
            lb_t = lp + quad_lower_qp(&g, &mt, &w);
            if lb_t.lo > self.target_hi {
                return Outcome::Closed(lb_t.mid());
            }
        }
        let m = match hess_lower(&jb, &xc, &sel, 0.0, self.c1, &w, None) {
            Some(m) => m,
            None => return Outcome::Split(widest, f64::NAN),
        };
        let mut lb = Iv::ENTIRE;
        if self.use_iso {
            let (q, _) = quad_lower_iso(&g, &m, &w);
            lb = lp + q;
        }
        if self.use_qp {
            let q = lp + quad_lower_qp(&g, &m, &w);
            if lb.lo.is_nan() || !(lb.lo > f64::NEG_INFINITY) || q.lo > lb.lo {
                lb = q;
            }
        }
        if lb.lo > self.target_hi {
            return Outcome::Closed(lb.mid());
        }
        if lb_t.lo > lb.lo || lb.lo.is_nan() {
            lb = lb_t;
        }
        let mut dbest = 0;
        let mut sbest = f64::NEG_INFINITY;
        for j in 0..5 {
            let sj = g[j].mag() * w[j] + 1e-3 * w[j] / sc[j];
            if sj > sbest {
                sbest = sj;
                dbest = j;
            }
        }
        // split rule v2 (F11 C2c): never let a box become a slab -- if the widest relative side is > 8x the side chosen
        // by the gradient score, split the widest side (a zero gradient at a symmetric centre otherwise freezes it)
        if self.split_v2 && w[widest] / sc[widest] > 8.0 * w[dbest] / sc[dbest] {
            dbest = widest;
        }
        Outcome::Split(dbest, lb.lo)
    }
}

// ------------------------------------------------------------------------------------------------------------
// Phi3 objective (port of F8 cert2.py, cross-check of the interval layer)
// ------------------------------------------------------------------------------------------------------------
pub struct Phi3 {
    pub beta: f64,
    pub c1: Iv,
    pub t: Iv,
    pub log_f: Iv,
    pub th_f: Iv,
    pub sel_thr: f64,
    pub pool: Vec<[f64; 6]>,
    pub nlam: usize,
    pub root_lo: [f64; 5],
    pub root_hi: [f64; 5],
    pub abcmax: f64,
    pub split_width: bool,
    pub use_qp: bool,
}

/// theta_FCC(beta) (covolume 1) = (th3(q)^3 + th4(q)^3)/2, q = exp(-pi beta 2^{-2/3}), terms n <= 12 and the tail
/// sum_{n>12} q^{n^2} in [0, q^169/(1-q^27)] (cert2 theta_fcc_upper; Tier C lemma there).
pub fn theta_fcc(beta: f64) -> Iv {
    // 2^{-2/3}: float candidate, enclosure certified by monotonicity of x^3 (x^3 = 1/4)
    let c = 0.25f64.cbrt();
    let mut lo = c;
    let mut hi = c;
    for _ in 0..8 {
        lo = lo.next_down();
        hi = hi.next_up();
    }
    assert!(Iv::point(lo).powi(3).hi < 0.25 && Iv::point(hi).powi(3).lo > 0.25);
    let x = Iv { lo, hi };
    let q = (-(pi() * Iv::point(beta) * x)).exp();
    let mut s3 = Iv::ONE;
    let mut s4 = Iv::ONE;
    let n_max = 12u32;
    for n in 1..=n_max {
        let t = q.powi(n * n);
        s3 = s3 + t.scale(2.0);
        s4 = s4 + t.scale(if n % 2 == 0 { 2.0 } else { -2.0 });
    }
    let tail = q.powi((n_max + 1) * (n_max + 1)) / (Iv::ONE - q.powi(2 * n_max + 3));
    let e = Iv { lo: 0.0, hi: tail.hi };
    let th3 = s3 + e.scale(2.0);
    let th4 = s4 + Iv::sym(e.hi).scale(2.0);
    (th3.powi(3) + th4.powi(3)).scale(0.5)
}

impl Phi3 {
    pub fn new(beta: f64, t: Iv, fault: f64, r: i32, cut: f64, nlam: usize, root_lo: [f64; 5], root_hi: [f64; 5]) -> Phi3 {
        let th_f = theta_fcc(beta);
        let log_f = th_f.ln() - Iv::point(fault);
        Phi3 {
            beta,
            c1: -(pi() * Iv::point(beta)),
            t,
            log_f,
            th_f,
            sel_thr: -cut.ln() / (std::f64::consts::PI * beta),
            pool: pool(r),
            nlam,
            root_lo,
            root_hi,
            abcmax: 3.65,
            split_width: true,
            use_qp: false,
        }
    }
    fn select(&self, gf: &[f64; 12], side: usize) -> Vec<Vecm> {
        self.pool
            .iter()
            .filter(|m| (0..6).map(|k| m[k] * gf[6 * side + k]).sum::<f64>() <= self.sel_thr)
            .map(|m| Vecm { side, m: *m })
            .collect()
    }
}

impl BoxTest for Phi3 {
    fn scale(&self) -> [f64; 5] {
        [0, 1, 2, 3, 4].map(|j| self.root_hi[j] - self.root_lo[j])
    }
    fn process(&self, b: &Bx) -> Outcome {
        let sc = self.scale();
        let (pv, w, c) = box_ivs(b);
        let widest = argmax_first(&[0, 1, 2, 3, 4].map(|j| w[j] / sc[j]));
        if infeasible_pre(b, &pv, self.abcmax, true, true) {
            return Outcome::Infeasible;
        }
        let d = pv[0] * pv[1] - pv[2].sqr();
        let beta = Iv::point(self.beta);
        if d.pos() {
            // 1D Poisson: theta_L >= (beta g11)^{-1/2}, theta_{L*} >= (beta D)^{-1/2}
            let thr = self.th_f * self.t.exp();
            let p1 = (beta * pv[0]).sqrt().recip();
            let p2 = (beta * d).sqrt().recip();
            if p1.lo > thr.hi || p2.lo > thr.hi {
                return Outcome::Closed(0.0);
            }
        } else {
            return Outcome::Split(widest, f64::NAN);
        }
        let (jb, _) = forms(&pv);
        if jb[2].v.hi < b.0[1] {
            return Outcome::Infeasible;
        }
        if (Iv::point(b.0[0]) * Iv::point(b.0[1]) * jb[2].v).lo > self.abcmax {
            return Outcome::Infeasible;
        }
        let cp = [Iv::point(c[0]), Iv::point(c[1]), Iv::point(c[2]), Iv::point(c[3]), Iv::point(c[4])];
        let (jp, _) = forms(&cp);
        let mut xc = [Iv::ZERO; 12];
        let mut gf = [0.0f64; 12];
        for l in 0..12 {
            xc[l] = jp[l].v;
            gf[l] = jp[l].v.mid();
        }
        let sel_g = self.select(&gf, 0);
        let sel_i = self.select(&gf, 1);
        let (lg, ug) = lse_point(&xc, &sel_g, 1.0, self.c1);
        let (li, ui) = lse_point(&xc, &sel_i, 1.0, self.c1);
        let gg = grad_at(&ug, &jp);
        let gi = grad_at(&ui, &jp);
        let nl = self.nlam;
        let logf = self.log_f.mid();
        let mut best = (f64::NEG_INFINITY, 0usize);
        for k in 0..=nl {
            let lam = k as f64 / nl as f64;
            let loss: f64 = (0..5).map(|j| (lam * gg[j].mid() + (1.0 - lam) * gi[j].mid()).abs() * w[j] / 2.0).sum();
            let val = lam * lg.mid() + (1.0 - lam) * li.mid() - logf - loss;
            if val > best.0 {
                best = (val, k);
            }
        }
        let ln = best.1;
        let mg = if ln > 0 { hess_lower(&jb, &xc, &sel_g, 1.0, self.c1, &w, None) } else { None };
        let mi = if ln < nl { hess_lower(&jb, &xc, &sel_i, 1.0, self.c1, &w, None) } else { None };
        let bad = [[Iv::ENTIRE; 5]; 5];
        let lam = Iv::point(ln as f64) / Iv::point(nl as f64);
        let mu = Iv::ONE - lam;
        let mut g = [Iv::ZERO; 5];
        for j in 0..5 {
            g[j] = lam * gg[j] + mu * gi[j];
        }
        let mb: M5 = if ln == nl {
            mg.unwrap_or(bad)
        } else if ln == 0 {
            mi.unwrap_or(bad)
        } else {
            let a = mg.unwrap_or(bad);
            let bb = mi.unwrap_or(bad);
            let mut r = [[Iv::ZERO; 5]; 5];
            for i in 0..5 {
                for j in 0..5 {
                    r[i][j] = lam * a[i][j] + mu * bb[i][j];
                }
            }
            r
        };
        let (q, _) = quad_lower_iso(&g, &mb, &w);
        let mut lb = lam * lg + mu * li - self.log_f + q;
        if self.use_qp {
            let q2 = lam * lg + mu * li - self.log_f + quad_lower_qp(&g, &mb, &w);
            if q2.lo > lb.lo {
                lb = q2;
            }
        }
        if lb.lo > self.t.hi {
            return Outcome::Closed(lb.mid());
        }
        let mut dsel = widest;
        if !self.split_width {
            let mut sb = f64::NEG_INFINITY;
            for j in 0..5 {
                let sj = g[j].mag() * w[j] + 1e-3 * w[j] / sc[j];
                if sj > sb {
                    sb = sj;
                    dsel = j;
                }
            }
        }
        Outcome::Split(dsel, lb.lo)
    }
}

// ------------------------------------------------------------------------------------------------------------
// Driver: level-synchronous branch and bound, exact dyadic volume bookkeeping, per-level checkpoint.
// ------------------------------------------------------------------------------------------------------------
#[derive(Clone, Debug, Default)]
pub struct Stats {
    pub closed: u64,
    pub infeasible: u64,
    pub local: u64,
    pub evaluated: u64,
    pub failed: u64,
    pub min_local_mu: f64,
}

pub struct RunCfg {
    pub root: Bx,
    pub minwidth: f64,
    pub maxdepth: usize,
    pub maxboxes: u64,
    pub threads: usize,
    pub checkpoint: Option<String>,
    pub tag: String,
    pub sample_closed: usize,
    pub max_seconds: f64,
}

pub struct RunOut {
    pub stats: Stats,
    pub leaves: Vec<(u64, u64)>,
    pub complete: bool,
    pub open_boxes: usize,
    pub open_fraction: f64,
    pub covered_num: u128,
    pub depth_levels: usize,
    pub frontier: Vec<Bx>,
    pub closed_sample: Vec<(Bx, f64)>,
    pub seconds: f64,
    pub vol_closed: f64,
    pub vol_infeasible: f64,
    pub vol_local: f64,
}

fn write_ckpt(path: &str, tag: &str, depth: usize, st: &Stats, leaves: &[(u64, u64)], lc: &[u64], secs: f64, fr: &[Bx]) {
    use std::io::Write;
    let tmp = format!("{}.tmp", path);
    {
        let mut f = std::io::BufWriter::new(std::fs::File::create(&tmp).unwrap());
        writeln!(f, "tag {}", tag).unwrap();
        writeln!(f, "depth {}", depth).unwrap();
        writeln!(f, "stats {} {} {} {} {} {:e}", st.closed, st.infeasible, st.local, st.evaluated, st.failed, st.min_local_mu).unwrap();
        writeln!(f, "seconds {}", secs).unwrap();
        let lv: Vec<String> = leaves.iter().zip(lc.iter()).map(|((a, b), c)| format!("{}:{}:{}", a, b, c)).collect();
        writeln!(f, "leaves {}", lv.join(",")).unwrap();
        writeln!(f, "frontier {}", fr.len()).unwrap();
        for (lo, hi) in fr {
            let s: Vec<String> = lo.iter().chain(hi.iter()).map(|x| format!("{:016x}", x.to_bits())).collect();
            writeln!(f, "{}", s.join(" ")).unwrap();
        }
    }
    std::fs::rename(&tmp, path).unwrap();
}

#[allow(clippy::type_complexity)]
fn read_ckpt(path: &str, tag: &str) -> Option<(usize, Stats, Vec<(u64, u64)>, Vec<u64>, f64, Vec<Bx>)> {
    let s = std::fs::read_to_string(path).ok()?;
    let mut it = s.lines();
    let t = it.next()?.strip_prefix("tag ")?.to_string();
    assert_eq!(t, tag, "checkpoint was written with a different configuration");
    let depth: usize = it.next()?.strip_prefix("depth ")?.parse().ok()?;
    let sv: Vec<&str> = it.next()?.strip_prefix("stats ")?.split(' ').collect();
    let st = Stats {
        closed: sv[0].parse().ok()?,
        infeasible: sv[1].parse().ok()?,
        local: sv[2].parse().ok()?,
        evaluated: sv[3].parse().ok()?,
        failed: sv[4].parse().ok()?,
        min_local_mu: sv[5].parse().ok()?,
    };
    let secs: f64 = it.next()?.strip_prefix("seconds ")?.parse().ok()?;
    let lvs = it.next()?.strip_prefix("leaves ")?.to_string();
    let mut leaves = vec![];
    let mut lc = vec![];
    if !lvs.is_empty() {
        for p in lvs.split(',') {
            let q: Vec<u64> = p.split(':').map(|x| x.parse().unwrap()).collect();
            leaves.push((q[0], q[1]));
            lc.push(q[2]);
        }
    }
    let n: usize = it.next()?.strip_prefix("frontier ")?.parse().ok()?;
    let mut fr = Vec::with_capacity(n);
    for _ in 0..n {
        let v: Vec<f64> = it.next()?.split(' ').map(|h| f64::from_bits(u64::from_str_radix(h, 16).unwrap())).collect();
        fr.push(([v[0], v[1], v[2], v[3], v[4]], [v[5], v[6], v[7], v[8], v[9]]));
    }
    Some((depth, st, leaves, lc, secs, fr))
}

/// Run the branch and bound. Each level bisects every open box once, so a leaf of level d has volume 2^-d of the root.
pub fn run(test: &dyn BoxTest, cfg: &RunCfg) -> RunOut {
    let t0 = std::time::Instant::now();
    let mut frontier: Vec<Bx> = vec![cfg.root];
    let mut depth = 0usize;
    let mut leaves: Vec<(u64, u64)> = vec![]; // per depth: (closed + local, infeasible)
    let mut leaves_local: Vec<u64> = vec![];
    let mut st = Stats { min_local_mu: f64::INFINITY, ..Default::default() };
    let mut t_prev = 0.0;
    if let Some(p) = &cfg.checkpoint {
        if let Some((d, s, l, lc, secs, fr)) = read_ckpt(p, &cfg.tag) {
            eprintln!("resumed at level {}, {} open boxes", d, fr.len());
            depth = d;
            st = s;
            leaves = l;
            leaves_local = lc;
            t_prev = secs;
            frontier = fr;
        }
    }
    let mut closed_sample: Vec<(Bx, f64)> = vec![];
    let mut rng = 0x2545F4914F6CDD1Du64 ^ (depth as u64);
    let mut seen_closed = 0u64;
    let mut stopped = false;
    let dump_level: Option<usize> = std::env::var("F11_DUMP_LEVEL").ok().and_then(|v| v.parse().ok());
    // F15-H: full leaf dump (10 f64 little-endian: lo[5], hi[5]; then one byte: 1 closed, 2 infeasible, 3 local/near)
    let mut leaf_dump: Option<std::io::BufWriter<std::fs::File>> =
        std::env::var("F15H_DUMP").ok().map(|p| std::io::BufWriter::new(std::fs::File::create(p).unwrap()));
    let mut dump_leaf = |bx: &Bx, kind: u8| {
        if let Some(f) = leaf_dump.as_mut() {
            use std::io::Write;
            for x in bx.0.iter().chain(bx.1.iter()) {
                f.write_all(&x.to_le_bytes()).unwrap();
            }
            f.write_all(&[kind]).unwrap();
        }
    };
    while !frontier.is_empty() {
        let n = frontier.len();
        let res: Vec<std::sync::Mutex<Vec<(usize, Outcome)>>> = (0..cfg.threads).map(|_| std::sync::Mutex::new(vec![])).collect();
        let next = AtomicUsize::new(0);
        let chunk = (n / (cfg.threads * 64)).clamp(1, 2000);
        std::thread::scope(|s| {
            for tid in 0..cfg.threads {
                let fr = &frontier;
                let nx = &next;
                let rs = &res[tid];
                s.spawn(move || {
                    let mut local = Vec::new();
                    loop {
                        let i0 = nx.fetch_add(chunk, Ordering::Relaxed);
                        if i0 >= n {
                            break;
                        }
                        for i in i0..(i0 + chunk).min(n) {
                            local.push((i, test.process(&fr[i])));
                        }
                    }
                    rs.lock().unwrap().extend(local);
                });
            }
        });
        let mut outs: Vec<Option<Outcome>> = vec![None; n];
        for r in res {
            for (i, o) in r.into_inner().unwrap() {
                outs[i] = Some(o);
            }
        }
        let mut nxt = Vec::with_capacity(n);
        let (mut ccl, mut cin, mut clo) = (0u64, 0u64, 0u64);
        for (bx, o) in frontier.iter().zip(outs.into_iter()) {
            match o.unwrap() {
                Outcome::Closed(v) => {
                    dump_leaf(bx, 1);
                    ccl += 1;
                    seen_closed += 1;
                    if cfg.sample_closed > 0 {
                        if closed_sample.len() < cfg.sample_closed {
                            closed_sample.push((*bx, v));
                        } else {
                            rng ^= rng << 13;
                            rng ^= rng >> 7;
                            rng ^= rng << 17;
                            let k = (rng % seen_closed) as usize;
                            if k < cfg.sample_closed {
                                closed_sample[k] = (*bx, v);
                            }
                        }
                    }
                }
                Outcome::Infeasible => {
                    dump_leaf(bx, 2);
                    cin += 1;
                    if dump_level == Some(depth) {
                        println!("DUMP infeasible {:?}", bx);
                    }
                }
                Outcome::Local(mu) => {
                    dump_leaf(bx, 3);
                    clo += 1;
                    st.min_local_mu = st.min_local_mu.min(mu);
                }
                Outcome::Split(d, _) => {
                    let (lo, hi) = *bx;
                    if hi[d] - lo[d] < cfg.minwidth {
                        st.failed += 1;
                        continue;
                    }
                    let mid = 0.5 * (lo[d] + hi[d]);
                    let mut h1 = hi;
                    h1[d] = mid;
                    let mut l2 = lo;
                    l2[d] = mid;
                    nxt.push((lo, h1));
                    nxt.push((l2, hi));
                }
            }
        }
        st.closed += ccl;
        st.infeasible += cin;
        st.local += clo;
        st.evaluated += n as u64;
        leaves.push((ccl + clo, cin));
        leaves_local.push(clo);
        let dm = leaves.len() - 1;
        let cov: f64 = leaves.iter().enumerate().map(|(d, (a, b))| (a + b) as f64 * 2f64.powi(-(d as i32))).sum();
        let secs = t0.elapsed().as_secs_f64() + t_prev;
        eprintln!(
            "level {}: eval {} closed {} infeasible {} local {} split {}  total {}  open_vol {:.4e}  {:.0}s",
            dm, n, ccl, cin, clo, nxt.len() / 2, st.evaluated, 1.0 - cov, secs
        );
        frontier = nxt;
        depth += 1;
        if let Some(p) = &cfg.checkpoint {
            write_ckpt(p, &cfg.tag, depth, &st, &leaves, &leaves_local, secs, &frontier);
        }
        if st.evaluated > cfg.maxboxes || depth > cfg.maxdepth || secs > cfg.max_seconds {
            eprintln!("STOP: cap reached; open boxes {}", frontier.len());
            stopped = true;
            break;
        }
    }
    let dm = leaves.len().saturating_sub(1);
    let mut covered: u128 = 0;
    for (d, (a, b)) in leaves.iter().enumerate() {
        covered += ((a + b) as u128) << (dm - d);
    }
    let complete = !stopped && st.failed == 0 && covered == (1u128 << dm);
    let open_fraction = 1.0 - (covered as f64) / 2f64.powi(dm as i32);
    let vol = |sel: &dyn Fn(usize) -> u64| -> f64 { (0..leaves.len()).map(|d| sel(d) as f64 * 2f64.powi(-(d as i32))).sum() };
    let vol_local = vol(&|d| leaves_local[d]);
    let vol_closed = vol(&|d| leaves[d].0 - leaves_local[d]);
    let vol_inf = vol(&|d| leaves[d].1);
    RunOut {
        stats: st,
        complete,
        open_boxes: frontier.len(),
        open_fraction,
        covered_num: covered,
        depth_levels: dm,
        leaves,
        frontier,
        closed_sample,
        seconds: t0.elapsed().as_secs_f64() + t_prev,
        vol_closed,
        vol_infeasible: vol_inf,
        vol_local,
    }
}

// ------------------------------------------------------------------------------------------------------------
// Comparator and mcc representatives
// ------------------------------------------------------------------------------------------------------------
/// sum_{n in Z + h/2, n != 0 if h = 0} exp(-pi x n^2) enclosure (x >= 1 assumed: tail after N terms is bounded by a
/// geometric series with ratio exp(-pi x (2N+1)) < 1/2; bound 2 * first omitted term / (1 - ratio)).
fn mu0(x: Iv, h: bool) -> Iv {
    let p = pi();
    let n_max = 12;
    let mut s = Iv::ZERO;
    for n in 0..n_max {
        let v = if h { n as f64 + 0.5 } else { (n + 1) as f64 };
        s = s + (-(p * x * Iv::point(v * v))).exp().scale(2.0);
    }
    let v0 = if h { n_max as f64 + 0.5 } else { (n_max + 1) as f64 };
    let r = (-(p * x * Iv::point(2.0 * v0 + 1.0))).exp();
    assert!(r.hi < 0.5);
    let t = (-(p * x * Iv::point(v0 * v0))).exp().scale(2.0) / (Iv::ONE - r);
    s + Iv { lo: 0.0, hi: t.hi }
}

/// theta_BCT(A,C)(s) - 1 (non-zero vectors), A = a^2, C = c^2 (F9-H2 arbtheta.py formula).
pub fn theta_bct_m1(s: Iv, a: Iv, c: Iv) -> Iv {
    let ea = mu0(s * a, false);
    let ec = mu0(s * c, false);
    let int_part = (ea.scale(2.0) + ea * ea) * (Iv::ONE + ec) + ec;
    int_part + mu0(s * a, true).sqr() * mu0(s * c, true)
}

/// Phi* = log(2 (theta_mcc(a) - 1)), mcc = BCT(A = sqrt2, C = 2).
pub fn phistar(a: f64) -> Iv {
    let s2 = Iv::point(2.0).sqrt();
    (theta_bct_m1(Iv::point(a), s2, Iv::point(2.0)).scale(2.0)).ln()
}

/// mcc Gram G0 = B^T B with columns (h,h,k), (h,-h,k), (-h,h,k), h = 2^{1/4}/2, k = 2^{-1/2}; returns
/// p* = chart coordinates of U^T G0 U (intervals) for each unimodular U.
pub fn mcc_reps(us: &[[[i64; 3]; 3]]) -> Vec<[Iv; 5]> {
    let h = Iv::point(2.0).sqrt().sqrt().scale(0.5);
    let k = Iv::ONE / Iv::point(2.0).sqrt();
    let b = [[h, h, -h], [h, -h, h], [k, k, k]]; // rows r, columns i (F10 local.py)
    let mut g0 = [[Iv::ZERO; 3]; 3];
    for i in 0..3 {
        for j in 0..3 {
            let mut s = Iv::ZERO;
            for r in 0..3 {
                s = s + b[r][i] * b[r][j];
            }
            g0[i][j] = s;
        }
    }
    us.iter()
        .map(|u| {
            let mut g = [[Iv::ZERO; 3]; 3];
            for i in 0..3 {
                for j in 0..3 {
                    let mut s = Iv::ZERO;
                    for r in 0..3 {
                        for q in 0..3 {
                            s = s + g0[r][q].scale((u[r][i] * u[q][j]) as f64);
                        }
                    }
                    g[i][j] = s;
                }
            }
            [g[0][0], g[1][1], g[0][1], g[0][2], g[1][2]]
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn phistar_matches_arb() {
        // F10-S1 Arb value: Phi* = -57.9032009518757850735615441 (+-2e-27)
        let p = phistar(16.0);
        assert!(p.contains(-57.903200951875785), "{:?}", p);
        assert!(p.width() < 1e-12);
    }

    #[test]
    fn theta_fcc_matches_cert2() {
        // cert2 (Arb): theta_FCC upper = 1.062944330286015 (+-3.2e-16) at beta = 1.327152
        let t = theta_fcc(1.327152);
        assert!((t.mid() - 1.062944330286015).abs() < 1e-14, "{:?}", t);
    }

    #[test]
    fn reps_are_mcc_and_chart_consistent() {
        let us = [[[-1, -1, 0], [0, 1, -1], [0, 1, 0]], [[-1, 0, -1], [0, -1, 1], [0, 0, 1]], [[-1, 0, 0], [0, -1, 0], [0, 0, -1]]];
        let reps = mcc_reps(&us);
        let s1 = S1::new(16.0, phistar(16.0).hi, 4, 1e-15, [0.0; 5], [1.0; 5]);
        for p in reps {
            let (j, _) = forms(&p);
            // Phi_trunc at p* is <= Phi* and within 1e-12 of it
            let mut xc = [Iv::ZERO; 12];
            for l in 0..12 {
                xc[l] = j[l].v;
            }
            let sel = s1.all_vectors();
            let (lp, u) = lse_point(&xc, &sel, 0.0, s1.c1);
            let ps = phistar(16.0);
            // Phi_trunc(p*) <= Phi* (truncation drops positive terms) and agrees with it to the interval widths
            assert!(lp.lo <= ps.hi && lp.hi >= ps.lo && lp.width() < 2e-11, "{:?} {:?}", lp, ps);
            let g = grad_at(&u, &j);
            for x in g {
                assert!(x.mag() < 1e-9, "{:?}", x);
            }
        }
    }

    #[test]
    fn jets_match_finite_differences() {
        // value/gradient/Hessian jets of the 12 forms (G, G^-1) against central differences at random points
        let mut st = 777u64;
        let mut rnd = || {
            st ^= st << 13;
            st ^= st >> 7;
            st ^= st << 17;
            (st >> 11) as f64 / (1u64 << 53) as f64
        };
        let val = |p: [f64; 5]| -> [f64; 12] {
            let (j, _) = forms(&p.map(Iv::point));
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(|l| j[l].v.mid())
        };
        for _ in 0..50 {
            let p = [1.0 + 0.4 * rnd(), 1.2 + 0.4 * rnd(), 0.5 * rnd(), 0.5 * rnd(), rnd() - 0.5];
            let (j, _) = forms(&p.map(Iv::point));
            // G G^-1 = identity (adjugate check)
            let g = [[j[0].v.mid(), j[3].v.mid(), j[4].v.mid()], [j[3].v.mid(), j[1].v.mid(), j[5].v.mid()], [j[4].v.mid(), j[5].v.mid(), j[2].v.mid()]];
            let iv = [[j[6].v.mid(), j[9].v.mid(), j[10].v.mid()], [j[9].v.mid(), j[7].v.mid(), j[11].v.mid()], [j[10].v.mid(), j[11].v.mid(), j[8].v.mid()]];
            for r in 0..3 {
                for c in 0..3 {
                    let s: f64 = (0..3).map(|k| g[r][k] * iv[k][c]).sum();
                    assert!((s - if r == c { 1.0 } else { 0.0 }).abs() < 1e-12);
                }
            }
            let e = 1e-5;
            for i in 0..5 {
                let mut pp = p;
                pp[i] += e;
                let mut pm = p;
                pm[i] -= e;
                let (vp, vm) = (val(pp), val(pm));
                for l in 0..12 {
                    let fd = (vp[l] - vm[l]) / (2.0 * e);
                    assert!((fd - j[l].g[i].mid()).abs() < 1e-7 * (1.0 + fd.abs()), "grad l={} i={}", l, i);
                }
                for k in 0..5 {
                    let mut a = p;
                    a[i] += e;
                    a[k] += e;
                    let mut b = p;
                    b[i] += e;
                    b[k] -= e;
                    let mut c = p;
                    c[i] -= e;
                    c[k] += e;
                    let mut d = p;
                    d[i] -= e;
                    d[k] -= e;
                    let (va, vb, vc, vd) = (val(a), val(b), val(c), val(d));
                    for l in 0..12 {
                        let fd = (va[l] - vb[l] - vc[l] + vd[l]) / (4.0 * e * e);
                        let h = j[l].h[pidx(i, k)].mid();
                        assert!((fd - h).abs() < 2e-4 * (1.0 + h.abs()), "hess l={} ({},{}) fd {} jet {}", l, i, k, fd, h);
                    }
                }
            }
        }
    }

    #[test]
    fn qp_bound_is_below_sampled_quadratic() {
        let mut st = 12345u64;
        let mut rnd = || {
            st ^= st << 13;
            st ^= st >> 7;
            st ^= st << 17;
            (st >> 11) as f64 / (1u64 << 53) as f64 * 2.0 - 1.0
        };
        for _ in 0..200 {
            let mut m = [[Iv::ZERO; 5]; 5];
            let mut a = [[0.0; 5]; 5];
            for i in 0..5 {
                for j in 0..5 {
                    a[i][j] = rnd();
                }
            }
            for i in 0..5 {
                for j in 0..5 {
                    let mut s = 0.0;
                    for k in 0..5 {
                        s += a[i][k] * a[j][k];
                    }
                    if i == j {
                        s += 0.3 * rnd();
                    }
                    m[i][j] = Iv::ball(s, 0.01);
                }
            }
            for i in 0..5 {
                for j in 0..i {
                    m[i][j] = m[j][i];
                }
            }
            let g = [0; 5].map(|_| Iv::ball(rnd() * 3.0, 0.01));
            let w = [0; 5].map(|_| (rnd().abs() + 0.1) * 2.0);
            let lb = quad_lower_qp(&g, &m, &w).lo;
            let lb2 = quad_lower_iso(&g, &m, &w).0.lo;
            for _ in 0..2000 {
                let d: [f64; 5] = [0, 1, 2, 3, 4].map(|j| rnd() * w[j] / 2.0);
                let gs: [f64; 5] = [0, 1, 2, 3, 4].map(|j| g[j].lo + (rnd() * 0.5 + 0.5) * g[j].width());
                let mut v = 0.0;
                for i in 0..5 {
                    v += gs[i] * d[i];
                    for j in 0..5 {
                        let mij = m[i][j].lo + 0.5 * m[i][j].width(); // any element of the box (symmetric)
                        v += 0.5 * d[i] * mij * d[j];
                    }
                }
                assert!(lb <= v + 1e-12, "qp lb {} > {}", lb, v);
                assert!(lb2 <= v + 1e-12, "iso lb {} > {}", lb2, v);
            }
        }
    }
}
