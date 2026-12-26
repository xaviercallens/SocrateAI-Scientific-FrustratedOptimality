//! n3scan — float scan of G(s) = zeta(s) zeta(s-11) / L(Delta, s) on a grid, zeros of G - w_h by cell winding + Newton.
//! Written with AI assistance (Claude Code). Tier X (float64): candidates only; certification is done in Arb.
//! Usage: n3scan scan STEP TMIN TMAX   (STEP = grid step in sigma and t; env N3_MUTANT=1 flips tau(2))
//!        n3scan eval SIGMA T
use std::env;
use std::f64::consts::PI;
#[derive(Clone, Copy, Debug)]
struct C { re: f64, im: f64 }
impl C {
    fn new(re: f64, im: f64) -> C { C { re, im } }
    fn mul(self, o: C) -> C { C::new(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re) }
    fn add(self, o: C) -> C { C::new(self.re + o.re, self.im + o.im) }
    fn sub(self, o: C) -> C { C::new(self.re - o.re, self.im - o.im) }
    fn div(self, o: C) -> C { let d = o.re * o.re + o.im * o.im; C::new((self.re * o.re + self.im * o.im) / d, (self.im * o.re - self.re * o.im) / d) }
    fn scale(self, x: f64) -> C { C::new(self.re * x, self.im * x) }
    fn abs(self) -> f64 { self.re.hypot(self.im) }
    fn arg(self) -> f64 { self.im.atan2(self.re) }
}
const NZ: usize = 60;      // terms of zeta(s), Re s >= 11
const NE: usize = 1300;    // Euler-Maclaurin cut for zeta(s - 11)
const NT: usize = 2500;    // terms of L(Delta, s)
const KW: f64 = 65520.0 / 691.0;
fn tau_table(n: usize, mutant: bool) -> Vec<f64> {
    // q * prod (1 - q^n)^24 = q * (eta^3)^8, eta^3 = sum (-1)^k (2k+1) q^(k(k+1)/2); exact in i128 (|tau(n)| < 2 n^6 < 5e20)
    let mut p = vec![0i128; n]; let mut k = 0usize;
    while k * (k + 1) / 2 < n { p[k * (k + 1) / 2] = if k % 2 == 0 { 2 * k as i128 + 1 } else { -(2 * k as i128 + 1) }; k += 1; }
    for _ in 0..3 { let mut q = vec![0i128; n];
        for i in 0..n { if p[i] == 0 { continue; } for j in 0..n - i { q[i + j] += p[i] * p[j]; } } p = q; }
    let mut t = vec![0.0; n + 1]; for i in 0..n { t[i + 1] = p[i] as f64; }
    assert!(t[1] == 1.0 && t[2] == -24.0 && t[3] == 252.0 && t[4] == -1472.0 && t[7] == -16744.0);
    if mutant { t[2] = 24.0; }
    t
}
struct Ev { ln: Vec<f64>, tau: Vec<f64> }
impl Ev {
    fn new(mutant: bool) -> Ev { let m = NT.max(NE) + 1; Ev { ln: (0..=m).map(|n| if n == 0 { 0.0 } else { (n as f64).ln() }).collect(), tau: tau_table(NT, mutant) } }
    /// cis[n] = n^(-i t) for n = 1..=max
    fn cis(&self, t: f64) -> Vec<C> { self.ln.iter().map(|l| { let a = -t * l; C::new(a.cos(), a.sin()) }).collect() }
    /// G(sigma + i t) given cis for this t
    fn g(&self, sigma: f64, t: f64, cis: &[C]) -> C {
        let mut z = C::new(0.0, 0.0);
        for n in 1..=NZ { z = z.add(cis[n].scale((-sigma * self.ln[n]).exp())); }
        let mut l = C::new(0.0, 0.0);
        for n in 1..=NT { if self.tau[n] != 0.0 { l = l.add(cis[n].scale(self.tau[n] * (-sigma * self.ln[n]).exp())); } }
        // zeta(u), u = sigma - 11 + i t, Euler-Maclaurin with N = NE
        let us = sigma - 11.0; let u = C::new(us, t);
        let mut e = C::new(0.0, 0.0);
        for n in 1..NE { e = e.add(cis[n].scale((-us * self.ln[n]).exp())); }
        let nu = cis[NE].scale((-us * self.ln[NE]).exp());               // N^(-u)
        let nn = NE as f64;
        e = e.add(nu.scale(0.5)).add(nu.scale(nn).div(u.sub(C::new(1.0, 0.0))));
        // sum_k B_2k/(2k)! u (u+1) ... (u+2k-2) N^(-u-2k+1)
        const B: [f64; 10] = [1.0 / 6.0, -1.0 / 30.0, 1.0 / 42.0, -1.0 / 30.0, 5.0 / 66.0, -691.0 / 2730.0, 7.0 / 6.0, -3617.0 / 510.0, 43867.0 / 798.0, -174611.0 / 330.0];
        let mut term = u.mul(nu).scale(1.0 / nn);                         // u N^(-u-1)
        let mut fact = 2.0;                                               // (2k)!
        for k in 1..=10usize {
            e = e.add(term.scale(B[k - 1] / fact));
            let a = u.add(C::new(2.0 * k as f64 - 1.0, 0.0)); let b = u.add(C::new(2.0 * k as f64, 0.0));
            term = term.mul(a).mul(b).scale(1.0 / (nn * nn));
            fact *= (2.0 * k as f64 + 1.0) * (2.0 * k as f64 + 2.0);
        }
        z.mul(e).div(l)
    }
    fn g_at(&self, sigma: f64, t: f64) -> C { let c = self.cis(t); self.g(sigma, t, &c) }
}
fn wrap(d: f64) -> f64 { let mut x = d; while x > PI { x -= 2.0 * PI; } while x <= -PI { x += 2.0 * PI; } x }
fn main() {
    let a: Vec<String> = env::args().collect();
    let ev = Ev::new(env::var("N3_MUTANT").is_ok());
    if a[1] == "eval" { let s: f64 = a[2].parse().unwrap(); let t: f64 = a[3].parse().unwrap(); let g = ev.g_at(s, t); println!("{:.17e} {:.17e}", g.re, g.im); return; }
    let step: f64 = a[2].parse().unwrap(); let tmin: f64 = a[3].parse().unwrap(); let tmax: f64 = a[4].parse().unwrap();
    // h, sigma_dom (N2_dominance/RESULT.md, rounded up at the 6th decimal); h = 0 is the positive witness (Leech)
    let hs: [(u32, f64); 19] = [(0, 13.411070), (2, 13.177901), (3, 12.892685), (4, 12.722002), (5, 12.607319), (6, 12.524603), (7, 12.461979), (8, 12.412854),
        (9, 12.373256), (10, 12.340639), (12, 12.290041), (13, 12.270014), (14, 12.252584), (16, 12.223722), (18, 12.200796), (22, 12.166663), (25, 12.147827), (30, 12.124403), (46, 12.082562)];
    let ncol_h: Vec<usize> = hs.iter().map(|&(_, sd)| ((sd - 11.0) / step - 1e-9).ceil() as usize + 1).collect();
    let ncol = *ncol_h.iter().max().unwrap();
    let w: Vec<f64> = hs.iter().map(|&(h, _)| 1.0 - 24.0 * h as f64 / KW).collect();
    let nrow = ((tmax - tmin) / step).round() as usize + 1;
    let sig: Vec<f64> = (0..ncol).map(|i| 11.0 + step * i as f64).collect();
    let row = |j: usize| -> Vec<C> { let t = tmin + step * j as f64; let c = ev.cis(t); sig.iter().map(|&s| ev.g(s, t, &c)).collect() };
    let mut prev = row(0);
    let mut cells: Vec<Vec<(usize, usize, i32)>> = vec![vec![]; hs.len()];
    let mut maxstep = vec![0.0f64; hs.len()]; let mut bigsteps = vec![0usize; hs.len()];
    for j in 1..nrow {
        let cur = row(j);
        for (k, &wk) in w.iter().enumerate() {
            let nc = ncol_h[k]; let wc = C::new(wk, 0.0);
            let pa: Vec<f64> = prev[..nc].iter().map(|g| g.sub(wc).arg()).collect();
            let ca: Vec<f64> = cur[..nc].iter().map(|g| g.sub(wc).arg()).collect();
            for i in 0..nc - 1 {
                // counter-clockwise: (i,j-1) -> (i+1,j-1) -> (i+1,j) -> (i,j) -> (i,j-1)
                let d = [wrap(pa[i + 1] - pa[i]), wrap(ca[i + 1] - pa[i + 1]), wrap(ca[i] - ca[i + 1]), wrap(pa[i] - ca[i])];
                for x in d.iter() { let ax = x.abs(); if ax > maxstep[k] { maxstep[k] = ax; } if ax >= PI / 2.0 { bigsteps[k] += 1; } }
                let wn = ((d[0] + d[1] + d[2] + d[3]) / (2.0 * PI)).round() as i32;
                if wn != 0 { cells[k].push((i, j - 1, wn)); }
            }
        }
        prev = cur;
        if j % 10000 == 0 { eprintln!("row {}/{}", j, nrow); }
    }
    for (k, &(h, sd)) in hs.iter().enumerate() {
        let wc = C::new(w[k], 0.0); let mut zeros: Vec<(f64, f64, f64)> = vec![]; let mut unref = 0; let mut bad = 0;
        for &(i, j, wn) in &cells[k] {
            if wn != 1 { bad += 1; }
            let (mut s, mut t) = (sig[i] + step / 2.0, tmin + step * (j as f64 + 0.5)); let (s0, t0) = (s, t); let mut ok = false; let mut res = 0.0;
            for _ in 0..40 {
                let f = ev.g_at(s, t).sub(wc); res = f.abs();
                if res < 1e-11 * (1.0 + w[k].abs()) { ok = true; break; }
                let dl = 1e-6; let fp = ev.g_at(s + dl, t).sub(ev.g_at(s - dl, t)).scale(1.0 / (2.0 * dl));
                let ds = f.div(fp); s -= ds.re; t -= ds.im;
                if (s - s0).abs() > 3.0 * step || (t - t0).abs() > 3.0 * step { break; }
            }
            if ok && (s - s0).abs() <= 1.5 * step && (t - t0).abs() <= 1.5 * step {
                if !zeros.iter().any(|z| (z.0 - s).abs() < 1e-7 && (z.1 - t).abs() < 1e-7) { zeros.push((s, t, res)); }
            } else { unref += 1; println!("UNREFINED h={} cell sigma={:.4} t={:.4} winding={}", h, sig[i], tmin + step * j as f64, wn); }
        }
        zeros.sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap());
        println!("H {} w {:.6} sigma_dom {:.6} cols {} cells_nonzero {} cells_not_plus1 {} zeros {} unrefined {} max_phase_step {:.4} steps_ge_pi_over_2 {}",
            h, w[k], sd, ncol_h[k], cells[k].len(), bad, zeros.len(), unref, maxstep[k], bigsteps[k]);
        for z in &zeros { println!("Z {} {:.12} {:.10} {:.2e}", h, z.0, z.1, z.2); }
    }
}
