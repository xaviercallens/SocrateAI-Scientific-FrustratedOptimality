// L7 (PREREG.md): census of the zeros of Z_h to the right of vertical lines, and Skewes-type sums over them.
// Same floating-point evaluator as L4 (hiscan). Written with AI assistance. Tier X.
// Usage: census scan H T0 T1 DT S1 S2 ...   -> lines "ZERO beta gamma Re(G') Im(G') Re(L) Im(L)" and "END ..."
//        census eval H SIGMA T              -> G and L(Delta) at one point
//        census sum FILE AR EPS Y0 Y1 DY    -> FILE: "delta gamma Re(c) Im(c)"; first y with S_eps(y) > 0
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

fn gl(ln: &Line, t: f64) -> ((f64, f64), (f64, f64)) {   // G and L(Delta) at one point of a line
    let n_rs = ((t / (2.0 * PI)).sqrt().floor() as usize).max(1); let m = n_rs.max(NL);
    let logs: Vec<f64> = (0..=m).map(|n| if n == 0 { 0.0 } else { (n as f64).ln() }).collect();
    let mut cs = vec![(0.0, 0.0); m + 1]; let mut out = vec![(0.0, 0.0)];
    let one = [Line { h: ln.h, sigma: ln.sigma, w: ln.w, a: ln.a.clone(), b: ln.b.clone(), z: ln.z.clone(), l: ln.l.clone() }];
    eval(&one, &logs, t, &mut cs, &mut out);
    let (mut lr, mut li) = (0.0, 0.0);
    for n in 1..=NL { let (c, s) = cs[n]; lr += ln.l[n] * c; li -= ln.l[n] * s; }
    (out[0], (lr, li))
}
fn at(h: u32, sg: f64, t: f64, tau: &[f64]) -> ((f64, f64), (f64, f64)) {
    let nmax = ((t / (2.0 * PI)).sqrt() as usize + 2).max(NL); gl(&mk(h, sg, nmax, tau), t)
}
const E: f64 = 1e-3;
fn newton(h: u32, w: f64, mut sg: f64, mut t: f64, tau: &[f64]) -> Option<(f64, f64, (f64, f64), (f64, f64))> {
    for _ in 0..40 {
        if !(sg > 10.9 && sg < 12.6 && t > 1.0) { return None; }
        let (g, l) = at(h, sg, t, tau); let gp = at(h, sg + E, t, tau).0; let gm = at(h, sg - E, t, tau).0;
        let d = ((gp.0 - gm.0) / (2.0 * E), (gp.1 - gm.1) / (2.0 * E)); let f = (g.0 - w, g.1);
        let mut st = div(f, d); let n = (st.0 * st.0 + st.1 * st.1).sqrt();
        if n < 1e-10 { return Some((sg, t, d, l)); }
        if n > 0.05 { st = (st.0 * 0.05 / n, st.1 * 0.05 / n); }
        sg -= st.0; t -= st.1;
    }
    None
}
fn main() {
    let a: Vec<String> = env::args().collect(); let tau = tau_table();
    assert!(tau[1] == 1.0 && tau[2] == -24.0 && tau[3] == 252.0 && tau[4] == -1472.0 && tau[5] == 4830.0);
    if a[1] == "eval" {
        let (g, l) = at(a[2].parse().unwrap(), a[3].parse().unwrap(), a[4].parse().unwrap(), &tau);
        println!("{:.12} {:.12} {:.12} {:.12}", g.0, g.1, l.0, l.1); return;
    }
    if a[1] == "sum" {
        let txt = std::fs::read_to_string(&a[2]).unwrap(); let ar: f64 = a[3].parse().unwrap(); let eps: f64 = a[4].parse().unwrap();
        let y0: f64 = a[5].parse().unwrap(); let y1: f64 = a[6].parse().unwrap(); let dy: f64 = a[7].parse().unwrap();
        let mut zs: Vec<(f64, f64, f64, f64)> = Vec::new();   // delta, gamma, smoothed amplitude (re, im)
        for ln in txt.lines() {
            let v: Vec<f64> = ln.split_whitespace().map(|x| x.parse().unwrap()).collect(); let (d, g) = (v[0], v[1]);
            let m = ((d * d - g * g) * eps * eps / 2.0).exp(); let ph = d * g * eps * eps; let k = (m * ph.cos(), m * ph.sin());
            zs.push((d, g, v[2] * k.0 - v[3] * k.1, v[2] * k.1 + v[3] * k.0));
        }
        let steps = ((y1 - y0) / dy).round() as u64; let every = (steps / 400).max(1); let mut first: Option<f64> = None; let mut best = f64::NEG_INFINITY;
        for k in 0..=steps {
            let y = y0 + k as f64 * dy; let mut s = ar; let mut env = 0.0;
            for &(d, g, cr, ci) in &zs { let e = (d * y).exp(); let th = g * y; s += 2.0 * e * (cr * th.cos() - ci * th.sin()); env += 2.0 * e * (cr * cr + ci * ci).sqrt(); }
            if s / ar.abs() > best { best = s / ar.abs(); }
            if k % every == 0 { println!("Y {:.9} S/|Ar|={:.6e} env/|Ar|={:.6e} max_so_far={:.6e}", y, s / ar.abs(), env / ar.abs(), best); }
            if s > 0.0 && first.is_none() { first = Some(y); println!("FIRST y={:.9} log10x={:.6} S/|Ar|={:.6e}", y, y / std::f64::consts::LN_10, s / ar.abs()); break; }
        }
        if first.is_none() { println!("NONE up to y={} ; max S/|Ar| = {:.6e} ; zeros used {}", y1, best, zs.len()); }
        return;
    }
    let h: u32 = a[2].parse().unwrap(); let t0: f64 = a[3].parse().unwrap(); let t1: f64 = a[4].parse().unwrap(); let dt: f64 = a[5].parse().unwrap();
    let sig: Vec<f64> = a[6..].iter().map(|x| x.parse().unwrap()).collect();
    let nmax = ((t1 / (2.0 * PI)).sqrt() as usize + 2).max(NL);
    let logs: Vec<f64> = (0..=nmax).map(|n| if n == 0 { 0.0 } else { (n as f64).ln() }).collect();
    let lines: Vec<Line> = sig.iter().map(|&s| mk(h, s, nmax, &tau)).collect(); let w = lines[0].w;
    let nl = lines.len(); let mut cs = vec![(0.0, 0.0); nmax + 1]; let mut out = vec![(0.0, 0.0); nl];
    let mut prev = vec![(0.0, 0.0); nl]; let mut cum = vec![0.0f64; nl]; let mut turns = vec![0i64; nl]; let mut big = vec![0u64; nl];
    println!("# census h={} w={:.9} t0={} t1={} dt={} lines {:?}", h, w, t0, t1, dt, sig);
    let steps = ((t1 - t0) / dt).round() as u64;
    for k in 0..=steps {
        let t = t0 + k as f64 * dt; eval(&lines, &logs, t, &mut cs, &mut out);
        for i in 0..nl {
            let f = (out[i].0 - w, out[i].1);
            if k > 0 {
                let q = div(f, prev[i]); let d = q.1.atan2(q.0); cum[i] += d; if d.abs() > 2.5 { big[i] += 1; }
                let c = cum[i] / (2.0 * PI); let nt = c.round() as i64;
                if nt != turns[i] && (c - turns[i] as f64).abs() > 0.75 {
                    turns[i] = nt;
                    for off in [0.012, 0.035] { for back in [0.5] {
                        if let Some((b, g, d, l)) = newton(h, w, sig[i] + off, t - back * dt, &tau) {
                            if b > sig[0] - 0.02 { println!("ZERO {:.9} {:.6} {:.8e} {:.8e} {:.9} {:.9}", b, g, d.0, d.1, l.0, l.1); }
                        }
                    } }
                }
            }
            prev[i] = f;
        }
    }
    for i in 0..nl { println!("END line={:.6} cumulative_turns={:.4} large_steps={}", sig[i], cum[i] / (2.0 * PI), big[i]); }
}
