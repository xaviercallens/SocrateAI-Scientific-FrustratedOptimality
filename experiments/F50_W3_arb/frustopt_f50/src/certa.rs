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

/// F15-W: an a-interval [alo, ahi] with exact midpoint am and upper ends of Phi* at its endpoints
#[derive(Clone, Copy, Debug)]
pub struct AInt {
    pub alo: f64,
    pub ahi: f64,
    pub am: f64,
    pub ps_lo: f64,
    pub ps_hi: f64,
}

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
    /// F15-W: a-splitting near the FCC/BCC representatives: a box whose centre is within azone_r (sup norm) of a point
    /// of azone and that fails on A is re-tested on the 2 halves of A, recursively, down to depth asplit.
    pub asplit: u32,
    pub azone: Vec<[f64; 5]>,
    pub azone_r: f64,
    pub n_asplit_closed: std::sync::atomic::AtomicU64,
    pub n_basin: std::sync::atomic::AtomicU64,
    pub shift: f64,
    /// a-splitting is tried only if the worst margin on the parent interval is > -athr / 4^level (heuristic only)
    pub athr: f64,
    /// F15-W: basin boxes certified in Arb by w2/w2_basin.py (Lemma W2: Phi_a >= Phi_a(rep) on the box for all a in A)
    pub wbasin: Vec<Bx>,
    /// F15-W Lemma W2s: (chart point p*, enclosure of C = B_rep^{-1}) for the 7 BCC/FCC chart points, and sigma0:
    /// a box is a basin leaf if every G of it is B_rep e^S B_rep^T with ||S||_F <= sigma0 (Arb certificate w2/w2s_basin.py)
    pub scharts: Vec<([f64; 5], [[Iv; 3]; 3])>,
    pub sigma0: f64,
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
            asplit: 0,
            azone: vec![],
            azone_r: 0.0,
            n_asplit_closed: std::sync::atomic::AtomicU64::new(0),
            n_basin: std::sync::atomic::AtomicU64::new(0),
            shift,
            athr: 1e-5,
            wbasin: vec![],
            scharts: vec![],
            sigma0: 0.0,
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
        self.beats_chord_on(c0, k, lq, &AInt { alo: self.alo, ahi: self.ahi, am: self.am, ps_lo: self.ps_lo, ps_hi: self.ps_hi })
    }

    /// same on a sub-interval ai of A (am exact midpoint, ps_* upper ends of Phi* at the endpoints)
    fn beats_chord_on(&self, c0: Iv, k: Iv, lq: Iv, ai: &AInt) -> (bool, f64) {
        let mut worst = f64::INFINITY;
        let mut ok = true;
        for (a, ps) in [(ai.alo, ai.ps_lo), (ai.ahi, ai.ps_hi)] {
            let b = c0 + (Iv::point(a) - Iv::point(ai.am)) * k + (Iv::point(a) / Iv::point(ai.am)) * lq;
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
        for l in &self.wbasin {
            if inside(b, l) {
                self.n_basin.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                return Outcome::Local(f64::INFINITY); // Lemma W2 (Arb certificate, w2/)
            }
            if meets_interior(b, l) {
                return Outcome::Split(widest, f64::NAN);
            }
        }
        for l in &self.local {
            if inside(b, l) {
                return match self.local_test_a(b) {
                    Some(mu) => {
                        self.n_basin.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                        Outcome::Local(mu)
                    }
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
        if self.in_s_ball(&pv, jb[2].v, &c) {
            self.n_basin.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            return Outcome::Local(f64::INFINITY); // Lemma W2s (Arb certificate w2/w2s_basin.py) + W1
        }
        let ai = AInt { alo: self.alo, ahi: self.ahi, am: self.am, ps_lo: self.ps_lo, ps_hi: self.ps_hi };
        let (ok, worst, g) = self.tests_on(b, &jb, &w, &c, &ai);
        if ok {
            return Outcome::Closed(worst);
        }
        if self.asplit > 0 && worst > -self.athr && self.azone.iter().any(|z| (0..5).all(|j| (c[j] - z[j]).abs() <= self.azone_r)) {
            if let Some(m) = self.split_a(b, &jb, &w, &c, &ai, self.asplit) {
                self.n_asplit_closed.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                return Outcome::Closed(m);
            }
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

impl S1A {
    /// F15-W: the T1 tests (A3, A4, A2) on the a-interval ai (unchanged code, parameters of ai instead of A).
    fn tests_on(&self, b: &Bx, jb: &[Jet; 12], w: &[f64; 5], c: &[f64; 5], ai: &AInt) -> (bool, f64, [Iv; 5]) {
        let c1m = -(pi().scale(ai.am));
        // (A3) zeroth order, e1 alone, both endpoints
        let mut z_ok = true;
        let mut zv = f64::INFINITY;
        for (a, ps) in [(ai.alo, ai.ps_lo), (ai.ahi, ai.ps_hi)] {
            let z = Iv::point(2.0).ln() - pi() * Iv::point(a) * Iv::point(b.1[0]);
            if !(z.lo > ps) {
                z_ok = false;
            }
            zv = zv.min(z.lo - ps);
        }
        if z_ok {
            return (true, zv, [Iv::ZERO; 5]);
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
            let e = (c1m * qh).exp().scale(2.0);
            s0 = s0 + e;
            t0 = t0 + e * qh;
        }
        if s0.lo > 0.0 && t0.hi.is_finite() {
            let slope = -(pi() * t0 / s0);
            let (ok, _) = self.beats_chord_on(s0.ln(), slope, Iv::ZERO, ai);
            if ok {
                return (true, s0.ln().mid(), [Iv::ZERO; 5]);
            }
        }
        // (A2) tangent test in Y = a X
        let (lp, u) = lse_point(&xc, &sel, 0.0, c1m);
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
        let k = ux / Iv::point(ai.am);
        let lqlo = if lq.lo.is_finite() { Iv::point(lq.lo) } else { Iv::ENTIRE };
        let (ok, worst) = self.beats_chord_on(lp, k, lqlo, ai);
        if std::env::var("W_DIAG").is_ok() {
            let (mid, _) = mid_rad(&mt);
            eprintln!("DIAG A2 on [{}, {}]: lp {:?} K {:?} Lq {:?} worst {:e}\n  g {:?}\n  w {:?}\n  lam_lower(u.X'') {:e} diag {:?} nsel {}", ai.alo, ai.ahi, lp, k, lq, worst, g.map(|x| x.mid()), w, lam_lower(&mid), [0,1,2,3,4].map(|i| mid[i][i]), sel.len());
        }
        (ok, worst, g)
    }

    /// F15-W: recursive bisection of the a-interval; Some(worst margin) if every leaf interval closes.
    fn split_a(&self, b: &Bx, jb: &[Jet; 12], w: &[f64; 5], c: &[f64; 5], ai: &AInt, depth: u32) -> Option<f64> {
        let mid = ai.am;
        let ps_mid = (phistar(mid) + Iv::point(self.shift)).hi;
        let mut worst = f64::INFINITY;
        for (lo, hi, pl, ph) in [(ai.alo, mid, ai.ps_lo, ps_mid), (mid, ai.ahi, ps_mid, ai.ps_hi)] {
            let am = 0.5 * (lo + hi);
            if !(am - lo == hi - am && lo < am && am < hi) {
                return None; // midpoint not exact: stop
            }
            let sub = AInt { alo: lo, ahi: hi, am, ps_lo: pl, ps_hi: ph };
            let (ok, m, _) = self.tests_on(b, jb, w, c, &sub);
            if ok {
                worst = worst.min(m);
                continue;
            }
            let level = self.asplit - depth + 1;
            if depth <= 1 || !(m > -self.athr / 4f64.powi(level as i32)) {
                return None;
            }
            worst = worst.min(self.split_a(b, jb, w, c, &sub, depth - 1)?);
        }
        Some(worst)
    }
}

/// F15-W: enclosure of 2^{1/3} (checked by cubing in interval arithmetic).
pub fn cbrt2() -> Iv {
    let x = 2f64.cbrt();
    let mut lo = x;
    while !(Iv::point(lo).powi(3).hi < 2.0) {
        lo = lo.next_down();
    }
    let mut hi = x;
    while !(Iv::point(hi).powi(3).lo > 2.0) {
        hi = hi.next_up();
    }
    Iv { lo, hi }
}

/// F15-W: chart points p = (g11, g22, g12, g13, g23) (det G = 1) of the reduced Gram matrices of BCC (1) and FCC (6),
/// as found by explore/reps.py (all U in GL3(Z) with entries in [-2, 2]); returned as interval enclosures.
/// BCC: cube side s = 2^{1/3}, basis of three vectors (+-1,+-1,+-1) s/2: g_ii = 3 s^2/4, |g_ij| = s^2/4.
/// FCC: cube side 4^{1/3}, basis of three vectors (1,1,0) s/2 type: g_ii = 2^{1/3}, g_ij in {0, +-2^{1/3}/2}.
pub fn cubic_reps() -> Vec<(&'static str, [Iv; 5])> {
    let c = cbrt2();
    let c2 = c.sqr();
    let b = c2.scale(0.25);
    let h = c.scale(0.5);
    let z = Iv::ZERO;
    vec![
        ("BCC", [c2.scale(0.75), c2.scale(0.75), b, b, -b]),
        ("FCC", [c, c, h, h, h]),
        ("FCC", [c, c, h, h, z]),
        ("FCC", [c, c, h, z, h]),
        ("FCC", [c, c, h, z, -h]),
        ("FCC", [c, c, z, h, h]),
        ("FCC", [c, c, z, h, -h]),
    ]
}

#[cfg(test)]
mod tests_w {
    use super::*;
    /// each representative has det G = 1 and is U G0 U^T for the integer U printed by explore/reps.py, G0 the Gram
    /// matrix of the BCT basis (sqrtA,0,0), (0,sqrtA,0), (sqrtA/2, sqrtA/2, sqrtC/2) (BCC: A = C = 2^{2/3};
    /// FCC: A = 2^{1/3}, C = 2^{4/3}).
    #[test]
    fn cubic_reps_are_bcc_fcc() {
        let c = cbrt2();
        assert!(c.width() < 1e-14);
        let us: [[[i64; 3]; 3]; 7] = [
            [[-1, -1, 1], [-1, 0, 1], [0, -1, 1]],
            [[-1, -1, 1], [-1, 0, 0], [-1, 0, 1]],
            [[-1, -1, 1], [-1, 0, 0], [0, -1, 0]],
            [[-1, -1, 1], [-1, 0, 0], [0, 0, -1]],
            [[-1, -1, 1], [-1, 0, 0], [0, 0, 1]],
            [[-1, -1, 1], [0, 0, -1], [-1, 0, 0]],
            [[-1, -1, 1], [0, 0, -1], [-1, 0, 1]],
        ];
        let reps = cubic_reps();
        for (i, (name, p)) in reps.iter().enumerate() {
            let (aa, cc) = if *name == "BCC" { (c.sqr(), c.sqr()) } else { (c, c.sqr().sqr()) };
            // G0 of the BCT basis
            let g0 = [[aa, Iv::ZERO, aa.scale(0.5)], [Iv::ZERO, aa, aa.scale(0.5)], [aa.scale(0.5), aa.scale(0.5), aa.scale(0.5) + cc.scale(0.25)]];
            let u = us[i];
            let mut g = [[Iv::ZERO; 3]; 3];
            for r in 0..3 {
                for s in 0..3 {
                    let mut acc = Iv::ZERO;
                    for k in 0..3 {
                        for l in 0..3 {
                            acc = acc + g0[k][l].scale((u[r][k] * u[s][l]) as f64);
                        }
                    }
                    g[r][s] = acc;
                }
            }
            let want = [g[0][0], g[1][1], g[0][1], g[0][2], g[1][2]];
            for j in 0..5 {
                assert!((want[j] - p[j]).mag() < 1e-13, "rep {} coord {}: {:?} vs {:?}", i, j, want[j], p[j]);
            }
            let (jb, _) = forms(p);
            assert!((jb[2].v - g[2][2]).mag() < 1e-12, "g33 of rep {}", i);
        }
    }
}

impl S1A {
    /// F15-W: H4 Lemma 1 + Lemma 8 with the BCC/FCC charts: every G of the box (g33 enclosed) is C^{-1} e^S C^{-T}
    /// with ||S||_F <= ||K||_F + ||K||_F^2 / (2 (1 - ||K||_F)), K = C G C^T - I (det C G C^T = 1, so log(I + K) is
    /// traceless and equals S). True if that bound is <= sigma0 for one chart.
    pub fn in_s_ball(&self, pv: &[Iv; 5], g33: Iv, c: &[f64; 5]) -> bool {
        if self.sigma0 <= 0.0 {
            return false;
        }
        let g = [[pv[0], pv[2], pv[3]], [pv[2], pv[1], pv[4]], [pv[3], pv[4], g33]];
        for (g0, cm) in &self.scharts {
            if (0..5).any(|i| (c[i] - g0[i]).abs() > 0.05) {
                continue;
            }
            let mut k2 = Iv::ZERO;
            for i in 0..3 {
                for j in 0..3 {
                    let mut sacc = Iv::ZERO;
                    for a in 0..3 {
                        for b in 0..3 {
                            sacc = sacc + cm[i][a] * cm[j][b] * g[a][b];
                        }
                    }
                    let kij = if i == j { sacc - Iv::ONE } else { sacc };
                    k2 = k2 + Iv::point(kij.mag()).sqr();
                }
            }
            let kk = k2.sqrt().hi;
            if !(kk < 0.5) {
                continue;
            }
            let bound = (Iv::point(kk) + Iv::point(kk).sqr() / (Iv::point(1.0) - Iv::point(kk)).scale(2.0)).hi;
            if bound <= self.sigma0 {
                return true;
            }
        }
        false
    }
}

/// F15-W: C = B_rep^{-1} = B_BCT^{-1} U^{-1} for B_rep = U B_BCT, B_BCT rows (x,0,0), (0,x,0), (x/2,x/2,y/2),
/// x = sqrt A, y = sqrt C (BCC: x = y = 2^{1/3}; FCC: x = 2^{1/6}, y = 2^{2/3}). Interval enclosure.
pub fn chart_c_bct(u: &[[i64; 3]; 3], x: Iv, y: Iv) -> [[Iv; 3]; 3] {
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
    let ix = Iv::ONE / x;
    let iy = Iv::ONE / y;
    let binv = [[ix, Iv::ZERO, Iv::ZERO], [Iv::ZERO, ix, Iv::ZERO], [-iy, -iy, iy.scale(2.0)]];
    let mut cm = [[Iv::ZERO; 3]; 3];
    for r in 0..3 {
        for c in 0..3 {
            for m in 0..3 {
                cm[r][c] = cm[r][c] + binv[r][m] * Iv::point(ui[m][c] as f64);
            }
        }
    }
    cm
}

/// the integer U of each cubic representative (same order as cubic_reps), from explore/reps.py
pub const CUBIC_U: [[[i64; 3]; 3]; 7] = [
    [[-1, -1, 1], [-1, 0, 1], [0, -1, 1]],
    [[-1, -1, 1], [-1, 0, 0], [-1, 0, 1]],
    [[-1, -1, 1], [-1, 0, 0], [0, -1, 0]],
    [[-1, -1, 1], [-1, 0, 0], [0, 0, -1]],
    [[-1, -1, 1], [-1, 0, 0], [0, 0, 1]],
    [[-1, -1, 1], [0, 0, -1], [-1, 0, 0]],
    [[-1, -1, 1], [0, 0, -1], [-1, 0, 1]],
];

pub fn cubic_charts() -> Vec<([f64; 5], [[Iv; 3]; 3])> {
    let c = cbrt2();
    let x_fcc = c.sqrt();
    let y_fcc = c.sqr();
    cubic_reps()
        .iter()
        .enumerate()
        .map(|(i, (name, p))| {
            let (x, y) = if *name == "BCC" { (c, c) } else { (x_fcc, y_fcc) };
            (p.map(|t| t.mid()), chart_c_bct(&CUBIC_U[i], x, y))
        })
        .collect()
}

#[cfg(test)]
mod tests_w2s {
    use super::*;
    #[test]
    fn cubic_charts_map_reps_to_identity() {
        let reps = cubic_reps();
        let ch = cubic_charts();
        for (i, (_, p)) in reps.iter().enumerate() {
            let (j, _) = forms(p);
            let g = [[p[0], p[2], p[3]], [p[2], p[1], p[4]], [p[3], p[4], j[2].v]];
            let cm = ch[i].1;
            for a in 0..3 {
                for b in 0..3 {
                    let mut s = Iv::ZERO;
                    for k in 0..3 {
                        for l in 0..3 {
                            s = s + cm[a][k] * cm[b][l] * g[k][l];
                        }
                    }
                    let t = if a == b { 1.0 } else { 0.0 };
                    assert!(s.lo <= t && s.hi >= t && s.width() < 1e-12, "rep {} ({},{}) {:?}", i, a, b, s);
                }
            }
        }
    }
}
