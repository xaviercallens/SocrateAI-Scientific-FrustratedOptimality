// L4 (PREREG.md): floating-point candidate finder. G(s) = zeta(s) zeta(s-11) / L(Delta, s) on vertical lines,
// zeta(u+it) by the approximate functional equation (two sums of length sqrt(t/2pi), no correction term).
// Tracks the unwrapped argument of G - w_h along t; a lost turn signals a zero to the right of the line.
// Written with AI assistance. Tier X: candidates only, certified elsewhere (l4.py).
// Usage: hiscan scan T0 T1 DT [SIGMA]   |   hiscan eval H SIGMA T
use std::env; use std::f64::consts::PI;
const HS: [(u32, f64); 10] = [(10, 11.514527294), (12, 11.610969403), (13, 11.645992054), (14, 11.675182561),
    (16, 11.721092469), (18, 11.755580050), (22, 11.803982176), (25, 11.829306417), (30, 11.859531212), (46, 11.910309489)];
const K: f64 = 65520.0 / 691.0;
const NL: usize = 48; const NZ: usize = 16;   // 200 and 40 in the first runs; truncation below 1e-7 for Re s > 11.5
fn tau_table() -> Vec<f64> {
    let mut p = vec![0i128; NL + 1]; p[0] = 1;
    for n in 1..=NL { for _ in 0..24 { for k in (n..=NL).rev() { p[k] -= p[k - n]; } } }
    let mut t = vec![0f64; NL + 1]; for n in 1..=NL { t[n] = p[n - 1] as f64; } t
}
struct Line { h: u32, sigma: f64, w: f64, a: Vec<f64>, b: Vec<f64>, z: Vec<f64>, l: Vec<f64> }
fn mk(h: u32, sigma: f64, nmax: usize, tau: &[f64]) -> Line {
    let u = sigma - 11.0; let mut a = vec![0.0; nmax + 1]; let mut b = vec![0.0; nmax + 1];
    let mut z = vec![0.0; NZ + 1]; let mut l = vec![0.0; NL + 1];
    for n in 1..=nmax { let x = n as f64; a[n] = x.powf(-u); b[n] = x.powf(u - 1.0); }
    for n in 1..=NZ { z[n] = (n as f64).powf(-sigma); }
    for n in 1..=NL { l[n] = tau[n] * (n as f64).powf(-sigma); }
    Line { h, sigma, w: 1.0 - 24.0 * h as f64 / K, a, b, z, l }
}
fn mul(a: (f64, f64), b: (f64, f64)) -> (f64, f64) { (a.0 * b.0 - a.1 * b.1, a.0 * b.1 + a.1 * b.0) }
fn div(a: (f64, f64), b: (f64, f64)) -> (f64, f64) { let d = b.0 * b.0 + b.1 * b.1; ((a.0 * b.0 + a.1 * b.1) / d, (a.1 * b.0 - a.0 * b.1) / d) }
// returns G(sigma_h + i t) for every line
fn eval(lines: &[Line], logs: &[f64], t: f64, cs: &mut [(f64, f64)], out: &mut [(f64, f64)]) {
    let n_rs = ((t / (2.0 * PI)).sqrt().floor() as usize).max(1);
    let m = n_rs.max(NL);
    for n in 1..=m { let th = t * logs[n]; cs[n] = (th.cos(), th.sin()); }
    let aa = (t / (2.0 * PI)).sqrt(); let p = aa - aa.floor(); let sgn = if (aa.floor() as u64) % 2 == 1 { 1.0 } else { -1.0 };
    let lt = (t / (2.0 * PI)).ln(); let ph = -t * lt + t + PI / 4.0; let chi_dir = (ph.cos(), ph.sin());
    for (i, ln) in lines.iter().enumerate() {
        let (mut s1r, mut s1i, mut s2r, mut s2i) = (0.0, 0.0, 0.0, 0.0);
        for n in 1..=n_rs { let (c, s) = cs[n]; s1r += ln.a[n] * c; s1i -= ln.a[n] * s; s2r += ln.b[n] * c; s2i += ln.b[n] * s; }
        let u = ln.sigma - 11.0; let mag = ((0.5 - u) * lt).exp();
        let chi = (mag * chi_dir.0, mag * chi_dir.1); let c2 = mul(chi, (s2r, s2i));
        // leading Riemann-Siegel correction, written for general sigma (checked against mpmath: error 1e-4 to 1e-6;
        // added after the first test, the preregistered text said "no correction term")
        let den = (2.0 * PI * p).cos();
        let (mut kr, mut ki) = (0.0, 0.0);
        if den.abs() > 1e-6 { let c0 = sgn * (-u * aa.ln()).exp() * (2.0 * PI * (p * p - p - 0.0625)).cos() / den; kr = c0 * (ph / 2.0).cos(); ki = c0 * (ph / 2.0).sin(); }
        let zu = (s1r + c2.0 + kr, s1i + c2.1 + ki);
        let (mut zr, mut zi, mut lr, mut li) = (0.0, 0.0, 0.0, 0.0);
        for n in 1..=NZ { let (c, s) = cs[n]; zr += ln.z[n] * c; zi -= ln.z[n] * s; }
        for n in 1..=NL { let (c, s) = cs[n]; lr += ln.l[n] * c; li -= ln.l[n] * s; }
        out[i] = div(mul(zu, (zr, zi)), (lr, li));
    }
}
fn main() {
    let a: Vec<String> = env::args().collect(); let tau = tau_table();
    assert!(tau[1] == 1.0 && tau[2] == -24.0 && tau[3] == 252.0 && tau[4] == -1472.0 && tau[5] == 4830.0);
    if a[1] == "eval" {
        let h: u32 = a[2].parse().unwrap(); let sg: f64 = a[3].parse().unwrap(); let t: f64 = a[4].parse().unwrap();
        let nmax = ((t / (2.0 * PI)).sqrt() as usize + 2).max(NL);
        let logs: Vec<f64> = (0..=nmax).map(|n| if n == 0 { 0.0 } else { (n as f64).ln() }).collect();
        let lines = vec![mk(h, sg, nmax, &tau)]; let mut cs = vec![(0.0, 0.0); nmax + 1]; let mut out = vec![(0.0, 0.0)];
        eval(&lines, &logs, t, &mut cs, &mut out); println!("{:.12} {:.12}", out[0].0, out[0].1); return;
    }
    let t0: f64 = a[2].parse().unwrap(); let t1: f64 = a[3].parse().unwrap(); let dt: f64 = a[4].parse().unwrap();
    let over: Option<f64> = if a.len() > 5 { Some(a[5].parse().unwrap()) } else { None };
    let nmax = ((t1 / (2.0 * PI)).sqrt() as usize + 2).max(NL);
    let logs: Vec<f64> = (0..=nmax).map(|n| if n == 0 { 0.0 } else { (n as f64).ln() }).collect();
    let lines: Vec<Line> = HS.iter().map(|&(h, sr)| mk(h, over.unwrap_or(sr + 0.002), nmax, &tau)).collect();
    let nl = lines.len(); let mut cs = vec![(0.0, 0.0); nmax + 1]; let mut out = vec![(0.0, 0.0); nl];
    let mut prev = vec![(0.0, 0.0); nl]; let mut cum = vec![0.0f64; nl]; let mut turns = vec![0i64; nl];
    let mut big = vec![0u64; nl]; let mut maxabs = vec![0.0f64; nl];
    println!("# scan t0={} t1={} dt={} lines: {}", t0, t1, dt, lines.iter().map(|l| format!("h={} sigma={:.9}", l.h, l.sigma)).collect::<Vec<_>>().join(", "));
    let steps = ((t1 - t0) / dt).round() as u64;
    for k in 0..=steps {
        let t = t0 + k as f64 * dt; eval(&lines, &logs, t, &mut cs, &mut out);
        for i in 0..nl {
            let f = (out[i].0 - lines[i].w, out[i].1); let g = (out[i].0 * out[i].0 + out[i].1 * out[i].1).sqrt();
            if g > maxabs[i] { maxabs[i] = g; }
            if k > 0 {
                let q = div(f, prev[i]); let d = q.1.atan2(q.0); cum[i] += d; if d.abs() > 2.5 { big[i] += 1; }
                let c = cum[i] / (2.0 * PI); let nt = c.round() as i64;
                if nt != turns[i] && (c - turns[i] as f64).abs() > 0.75 { println!("EVENT h={} t={:.3} turns={} G=({:.5},{:.5})", lines[i].h, t, nt, out[i].0, out[i].1); turns[i] = nt; }
            }
            prev[i] = f;
        }
    }
    for i in 0..nl { println!("END h={} sigma={:.9} w={:.6} cumulative_turns={:.4} large_steps={} max|G|={:.4}", lines[i].h, lines[i].sigma, lines[i].w, cum[i] / (2.0 * PI), big[i], maxabs[i]); }
}
