//! F13-T1: the F11 S1 certificate with the scale a as an interval variable A = [alo, ahi].
//!
//! Claim certified on a run: for every a in A and every reduced p in the root box,
//!   Phi_a(p) = log sum_{z != 0} [e^{-pi a z.Gz} + e^{-pi a z.G^-1 z}] >= Phi*(a) = log(2 (theta_mcc(a) - 1)),
//! with equality only at the mcc representatives (local boxes).
//! Lemmas used (Tier C, stated in RESULT.md):
//!  (A1) a -> Phi*(a) is convex (log of a sum of exponentials of linear functions of a), so on A it is below the
//!       chord through (alo, Phi*(alo)) and (ahi, Phi*(ahi)); we use the upper ends of the Arb-free interval
//!       enclosures phistar(alo).hi, phistar(ahi).hi.
//!  (A2) Psi(Y) = log sum_v 2 e^{-pi m_v . Y_side} is convex in Y in R^12. With Y = a X(p), Phi_trunc(a, p) = Psi(a X(p))
//!       >= Psi(Y0) + (u0 / am) . (a X(p) - am X0), u0 = grad_X Phi_trunc(am, p0) (as computed by lse_point at c1 = -pi am).
//!       = lp + (a / am) u0.(X(p) - X0) + (a - am) K,   K = u0.X0 / am.
//!       u0.(X(p) - X0) >= Lq := box-QP lower bound of F(p) - F(p0), F = u0.X (Hessian enclosed over the box, F11).
//!       The bound B(a) = lp + (a/am) Lq + (a - am) K is affine in a, so B - chord > 0 at alo and ahi gives it on A.
//!  (A3) zeroth order with e1: a -> ln 2 - pi a g11 - Phi*(a) is concave, so its minimum on A is at an endpoint.
//!  (A4) interval zeroth order: a -> log sum 2 e^{-pi a qhi_v} is convex, so it is above its tangent at am (affine).
//!  (A5) local boxes: Hess_p Phi_a PD on the box for every a in A (checked on sub-intervals of A of width <= da_loc),
//!       grad_p Phi_a(p*) = 0 for every a (F9-H2 Theorem A [C]), so Phi_a >= Phi_a(p*) = Phi*(a) on the box.
//!  When alo = ahi the S1 tests of F11 (including the Hessian test) are used unchanged: control "degenerate interval".
use crate::cert::*;
use crate::interval::{pi, Iv};

pub struct S1A {
    pub alo: f64,
    pub ahi: f64,
    pub am: f64,
    pub c1m: Iv,
    pub ps_lo: f64, // phistar(alo).hi (+ delta - fault)
    pub ps_hi: f64, // phistar(ahi).hi (+ delta - fault)
    pub thr: f64,
    pub pool: Vec<[f64; 6]>,
    pub r: i32,
    pub root_lo: [f64; 5],
    pub root_hi: [f64; 5],
    pub abcmax: f64,
    pub local: Vec<Bx>,
    pub da_loc: f64,
    pub charts: Vec<([f64; 5], [[Iv; 3]; 3])>, // (float p* of the chart, interval enclosure of C = B0'^{-1})
    pub near: Option<(Iv, [f64; 5], f64)>,  // (t0 = pi a0_near, zone half-widths in z, xi of the centre lemma): H4 near zone
    pub inner: S1, // used only for degenerate intervals (alo == ahi) and for the local test at sub-intervals
}

impl S1A {
    pub fn new(alo: f64, ahi: f64, shift: f64, r: i32, cut: f64, root_lo: [f64; 5], root_hi: [f64; 5]) -> S1A {
        assert!(alo <= ahi && alo >= 1.0);
        let am = 0.5 * (alo + ahi);
        assert!(am - alo == ahi - am, "am must be exact");
        let ps_lo = (phistar(alo) + Iv::point(shift)).hi;
        let ps_hi = (phistar(ahi) + Iv::point(shift)).hi;
        let mut inner = S1::new(am, ps_lo, r, cut, root_lo, root_hi);
        inner.thr = -cut.ln() / (std::f64::consts::PI * alo);
        S1A {
            alo,
            ahi,
            am,
            c1m: -(pi().scale(am)),
            ps_lo,
            ps_hi,
            thr: -cut.ln() / (std::f64::consts::PI * alo),
            pool: pool(r),
            r,
            root_lo,
            root_hi,
            abcmax: 3.65,
            local: vec![],
            da_loc: 1.0 / 64.0,
            charts: vec![],
            near: None,
            inner,
        }
    }

    fn select(&self, gf: &[f64; 12]) -> Vec<Vecm> {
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

    /// affine-in-a lower bound B(a) = c0 + (a - am) c1 + (a / am) c2 checked against the chord at both endpoints
    fn beats_chord(&self, c0: Iv, k: Iv, lq: Iv) -> (bool, f64) {
        let mut worst = f64::INFINITY;
        let mut ok = true;
        for (a, ps) in [(self.alo, self.ps_lo), (self.ahi, self.ps_hi)] {
            let b = c0 + (Iv::point(a) - Iv::point(self.am)) * k + (Iv::point(a) / Iv::point(self.am)) * lq;
            let m = (b - Iv::point(ps)).lo;
            if !(m > 0.0) {
                ok = false;
            }
            worst = worst.min(m);
        }
        (ok, worst)
    }

    /// Hess Phi_a (true function) PD on the box for all a in A: sub-intervals of A of width <= da_loc.
    pub fn local_test_a(&self, b: &Bx) -> Option<f64> {
        let n = (((self.ahi - self.alo) / self.da_loc).ceil() as usize).max(1);
        let mut mumin = f64::INFINITY;
        for i in 0..n {
            let a0 = self.alo + (self.ahi - self.alo) * (i as f64) / (n as f64);
            let a1 = if i + 1 == n { self.ahi } else { self.alo + (self.ahi - self.alo) * ((i + 1) as f64) / (n as f64) };
            // c1 interval over [a0, a1] (a0, a1 are floats; -pi a enclosed outward by interval arithmetic)
            let c1 = -(pi() * Iv { lo: a0, hi: a1 });
            let mut s = S1::new(self.am, 0.0, self.r, 1e-15, self.root_lo, self.root_hi);
            s.c1 = c1;
            s.qref = 1.2071067811865475; // ~ N0; any constant is valid
            // lemma A5': PD at both endpoints of the sub-interval (outer factor), weights over the sub-interval
            for ae in [a0, a1] {
                s.c1o = Some(-(pi() * Iv::point(ae)));
                let mu = if self.inner.local_sub > 0 { s.local_test_sub(b, self.inner.local_sub)? } else { s.local_test(b)? };
                mumin = mumin.min(mu);
            }
        }
        Some(mumin)
    }
}

impl S1A {
    /// H4 Lemma 1 + Lemma 8: is every G of the box (covolume one; g33 enclosed by g33) of the form exp(S/2) mcc with
    /// S in the near zone |tau| <= Z0, |d|,|alpha|,|beta|,|gamma| <= Z1..Z4 (z = t0 (p T, sqrt2/4 D, r u, q v, q w))?
    pub fn in_near_zone(&self, pv: &[Iv; 5], g33: Iv, c: &[f64; 5]) -> bool {
        let (t0, zb, xi) = match &self.near {
            Some(x) => x,
            None => return false,
        };
        let g = [[pv[0], pv[2], pv[3]], [pv[2], pv[1], pv[4]], [pv[3], pv[4], g33]];
        let s2 = Iv::point(2.0).sqrt();
        let p_ = (Iv::point(2.0) - s2).scale(0.25);
        let q_ = (Iv::ONE / s2).sqrt();
        let scale = [p_.hi, (s2.scale(0.25)).hi, (s2.scale(0.5)).hi, q_.hi, q_.hi];
        for (g0, cm) in &self.charts {
            if (0..5).any(|i| (c[i] - g0[i]).abs() > 0.25) {
                continue;
            }
            let mut k = [[Iv::ZERO; 3]; 3];
            let mut k2 = Iv::ZERO;
            for i in 0..3 {
                for j in 0..3 {
                    let mut sacc = Iv::ZERO;
                    for a in 0..3 {
                        for b in 0..3 {
                            sacc = sacc + cm[i][a] * cm[j][b] * g[a][b];
                        }
                    }
                    k[i][j] = if i == j { sacc - Iv::ONE } else { sacc };
                    k2 = k2 + Iv::point(k[i][j].mag()).sqr();
                }
            }
            let kk = k2.sqrt().hi;
            if !(kk < 0.5) {
                continue;
            }
            let rem = (Iv::point(kk).sqr() / (Iv::point(1.0) - Iv::point(kk)).scale(2.0)).hi;
            let cmb = [
                (Iv::point(((k[2][2].scale(2.0) - k[0][0] - k[1][1]) / Iv::point(3.0)).mag()) + Iv::point(rem)).hi,
                (Iv::point((k[0][0] - k[1][1]).mag()) + Iv::point(rem).scale(2.0)).hi,
                (Iv::point(k[0][1].mag()) + Iv::point(rem)).hi,
                (Iv::point(k[0][2].mag()) + Iv::point(rem)).hi,
                (Iv::point(k[1][2].mag()) + Iv::point(rem)).hi,
            ];
            let zu: [f64; 5] = [0, 1, 2, 3, 4].map(|i| (*t0 * Iv::point(scale[i]) * Iv::point(cmb[i])).hi);
            if (0..5).all(|i| zu[i] <= zb[i]) {
                return true;
            }
            // centre lemma region (H4 Lemma 6): max_k |X_k| <= xi, with |X_k| <= |tau|+|alpha|+|beta|+|gamma| (primal)
            // and |X_k| <= |tau| + |d| + sqrt2 max(|beta|, |gamma|) (dual)
            let xp = Iv::point(zu[0]) + Iv::point(zu[2]) + Iv::point(zu[3]) + Iv::point(zu[4]);
            let xd = Iv::point(zu[0]) + Iv::point(zu[1]) + s2 * Iv::point(zu[3].max(zu[4]));
            if *xi > 0.0 && xp.hi <= *xi && xd.hi <= *xi {
                return true;
            }
        }
        false
    }
}

/// C = B0^{-1} U^{-1} for the H4 basis B0 = rows (A,0,0), (0,A,0), (A/2,A/2,C/2), A = 2^{1/4}, C = sqrt2 (F12-H4 far.rs),
/// U integer unimodular (rows = coordinates of a basis of minimal vectors of mcc in B0). Interval enclosure.
pub fn chart_c(u: &[[i64; 3]; 3]) -> [[Iv; 3]; 3] {
    let det = u[0][0] * (u[1][1] * u[2][2] - u[1][2] * u[2][1]) - u[0][1] * (u[1][0] * u[2][2] - u[1][2] * u[2][0]) + u[0][2] * (u[1][0] * u[2][1] - u[1][1] * u[2][0]);
    assert!(det.abs() == 1);
    let mut ui = [[0i64; 3]; 3];
    for r in 0..3 {
        for c in 0..3 {
            let (r1, r2, c1, c2) = ((r + 1) % 3, (r + 2) % 3, (c + 1) % 3, (c + 2) % 3);
            ui[c][r] = (u[r1][c1] * u[r2][c2] - u[r1][c2] * u[r2][c1]) * det;
        }
    }
    for r in 0..3 {
        for c in 0..3 {
            let s: i64 = (0..3).map(|m| ui[r][m] * u[m][c]).sum();
            assert!(s == (r == c) as i64);
        }
    }
    let r2 = Iv::ONE / Iv::point(2.0).sqrt();
    let r4 = r2.sqrt();
    let b0inv = [[r4, Iv::ZERO, Iv::ZERO], [Iv::ZERO, r4, Iv::ZERO], [-r2, -r2, r2.scale(2.0)]];
    let mut cm = [[Iv::ZERO; 3]; 3];
    for r in 0..3 {
        for c in 0..3 {
            for m in 0..3 {
                cm[r][c] = cm[r][c] + b0inv[r][m] * Iv::point(ui[m][c] as f64);
            }
        }
    }
    cm
}

impl BoxTest for S1A {
    fn scale(&self) -> [f64; 5] {
        [0, 1, 2, 3, 4].map(|j| self.root_hi[j] - self.root_lo[j])
    }
    fn process(&self, b: &Bx) -> Outcome {
        let sc = self.scale();
        let (pv, w, c) = box_ivs(b);
        let widest = argmax_first(&[0, 1, 2, 3, 4].map(|j| w[j] / sc[j]));
        for l in &self.local {
            if inside(b, l) {
                return match self.local_test_a(b) {
                    Some(mu) => Outcome::Local(mu),
                    None => Outcome::Split(widest, f64::NAN),
                };
            }
            if meets_interior(b, l) {
                return Outcome::Split(widest, f64::NAN);
            }
        }
        if self.alo == self.ahi {
            // degenerate interval: F11 S1 test unchanged (local boxes handled above)
            return self.inner.process(b);
        }
        if infeasible_pre(b, &pv, self.abcmax, true, true) {
            return Outcome::Infeasible;
        }
        let d = pv[0] * pv[1] - pv[2].sqr();
        if !d.pos() {
            return Outcome::Split(widest, f64::NAN);
        }
        // (A3) zeroth order, e1 alone, both endpoints
        let mut z_ok = true;
        let mut zv = f64::INFINITY;
        for (a, ps) in [(self.alo, self.ps_lo), (self.ahi, self.ps_hi)] {
            let z = Iv::point(2.0).ln() - pi() * Iv::point(a) * Iv::point(b.1[0]);
            if !(z.lo > ps) {
                z_ok = false;
            }
            zv = zv.min(z.lo - ps);
        }
        if z_ok {
            return Outcome::Closed(zv);
        }
        let (jb, _) = forms(&pv);
        if jb[2].v.hi < b.0[1] {
            return Outcome::Infeasible;
        }
        if (Iv::point(b.0[0]) * Iv::point(b.0[1]) * jb[2].v).lo > self.abcmax {
            return Outcome::Infeasible;
        }
        if self.in_near_zone(&pv, jb[2].v, &c) {
            return Outcome::Local(f64::INFINITY); // near zone (H4 lemmas 4, 5, 6 + Arb near certificate at a0_near <= alo)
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
        // (A4) interval zeroth order: log sum 2 e^{-pi a qhi} >= tangent at am
        let mut dev = [Iv::ZERO; 5];
        for j in 0..5 {
            dev[j] = Iv { lo: -w[j] / 2.0, hi: w[j] / 2.0 };
        }
        let mut s0 = Iv::ZERO;
        let mut t0 = Iv::ZERO;
        for v in &sel {
            let qh = Iv::point(q_box(v, &jb, &xc, &dev).hi);
            let e = (self.c1m * qh).exp().scale(2.0);
            s0 = s0 + e;
            t0 = t0 + e * qh;
        }
        if s0.lo > 0.0 && t0.hi.is_finite() {
            let slope = -(pi() * t0 / s0);
            let (ok, _) = self.beats_chord(s0.ln(), slope, Iv::ZERO);
            if ok {
                return Outcome::Closed(s0.ln().mid());
            }
        }
        // (A2) tangent test in Y = a X
        let (lp, u) = lse_point(&xc, &sel, 0.0, self.c1m);
        let g = grad_at(&u, &jp);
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
        let lq = quad_lower_qp(&g, &mt, &w);
        let mut ux = Iv::ZERO;
        for l in 0..12 {
            ux = ux + u[l] * xc[l];
        }
        let k = ux / Iv::point(self.am);
        let lqlo = if lq.lo.is_finite() { Iv::point(lq.lo) } else { Iv::ENTIRE };
        let (ok, worst) = self.beats_chord(lp, k, lqlo);
        if ok {
            return Outcome::Closed(worst);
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
        if w[widest] / sc[widest] > 8.0 * w[dbest] / sc[dbest] {
            dbest = widest;
        }
        Outcome::Split(dbest, worst)
    }
}
