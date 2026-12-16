//! Command-line driver for the preregistered use cases of F7.
//! Usage: frustopt <control|toy|obstruct|lattice D|epstein>

use frustopt::epstein::epstein;
use frustopt::frustration::{additive_minimax, frustration, frustration_index, geometric_grid, inner_minima, profile, unit};
use frustopt::lattice::*;
use frustopt::linalg::Mat;
use std::f64::consts::PI;

fn named(d: usize) -> Vec<(&'static str, Mat)> {
    let mut v: Vec<(&'static str, Mat)> = vec![("Z^d", gram_zd(d))];
    match d {
        2 => v.push(("hexagonal A2", gram_hex())),
        3 => {
            v.push(("FCC = A3 = D3", gram_fcc()));
            v.push(("BCC = A3*", gram_bcc()));
        }
        4 => {
            v.push(("D4", gram_d(4)));
            v.push(("A4", gram_a(4)));
            v.push(("A4*", dual(&gram_a(4), 4)));
        }
        _ => {}
    }
    v.into_iter().map(|(n, g)| (n, unit(&g, d))).collect()
}

fn control() {
    println!("# C0: dual-scale identity theta_L(2) = 2^(-d/2) theta_L*(1/2), both sides by direct summation");
    for (name, g, d) in [
        ("Z^2", gram_zd(2), 2), ("A2", gram_hex(), 2), ("FCC", gram_fcc(), 3),
        ("BCC", gram_bcc(), 3), ("D4", gram_d(4), 4), ("A4", gram_a(4), 4),
    ] {
        let g = unit(&g, d);
        let lhs = theta_direct(&g, d, 2.0);
        let rhs = 2f64.powf(-(d as f64) / 2.0) * theta_direct(&dual(&g, d), d, 0.5);
        println!("{name:4} d={d}  lhs={lhs:.17}  rhs={rhs:.17}  rel.diff={:.2e}", ((lhs - rhs) / lhs).abs());
    }
}

fn toy() {
    println!("# U0: E_t(x) = (1-t)|x-a|^2 + t|x-b|^2, a=(0,0), b=(3,1), t in [0,1] (101 points); exact Phi = 2.5 at (1.5,0.5)");
    let e = |x: &[f64], t: f64| (1.0 - t) * (x[0] * x[0] + x[1] * x[1]) + t * ((x[0] - 3.0).powi(2) + (x[1] - 1.0).powi(2));
    let grid: Vec<f64> = (0..=100).map(|i| i as f64 / 100.0).collect();
    let (phi, x, ms) = additive_minimax(&e, 2, &grid, &[0.3, -0.2]);
    let exact_m50 = 0.25 * 10.0;
    println!("Phi = {phi:.12}  (error {:.2e})  argmin = ({:.9}, {:.9})", (phi - 2.5).abs(), x[0], x[1]);
    println!("m_(1/2) = {:.12} (exact t(1-t)|a-b|^2 = {exact_m50})", ms[50]);
}

fn dualtoy() {
    println!("# U5: dual-scale toy E_alpha(R) = R/sqrt(alpha) + sqrt(alpha)/R on R > 0, duality R -> 1/R, alpha -> 1/alpha");
    println!("# relative deficit log E - log m (m_alpha = 2); exact: Phi_A = ln cosh(ln(A)/2) at the self-dual point R = 1");
    for &a in &[2.0f64, 8.0, 64.0] {
        let grid = geometric_grid(1.0 / a, a, 201);
        let e = |x: &[f64], al: f64| { let r = x[0].exp(); (r / al.sqrt() + al.sqrt() / r).ln() };
        let (phi, x, _) = additive_minimax(&e, 1, &grid, &[0.7]);
        let exact = (0.5 * a.ln()).cosh().ln();
        println!("A = {a:<5} Phi = {phi:.12}  exact = {exact:.12}  error {:.1e}  argmin R = {:.9}", (phi - exact).abs(), x[0].exp());
    }
}

fn obstruct() {
    println!("# Dual-scale obstruction: densest lattice L (covolume 1) versus its dual L* (covolume 1)");
    println!("# A universal theta-optimum must be densest AND have a densest dual (Theorem). ");
    println!("d  lattice  min|x|^2(L)   kiss(L)  min|y|^2(L*)  kiss(L*)  dual also densest?");
    for (d, name, g) in [
        (2usize, "A2", gram_hex()), (3, "A3=FCC", gram_fcc()), (4, "D4", gram_d(4)), (5, "D5", gram_d(5)),
        (6, "E6", gram_e(6)), (7, "E7", gram_e(7)), (8, "E8", gram_e(8)),
    ] {
        let g = unit(&g, d);
        let (m, k) = shortest(&g, d);
        let (md, kd) = shortest(&dual(&g, d), d);
        let same = (m - md).abs() < 1e-9 * m && k == kd;
        println!("{d}  {name:7} {m:.10}  {k:5}    {md:.10}  {kd:5}     {}", if same { "yes (L* similar to L)" } else { "NO -> Phi_d > 0" });
    }
}

fn lattice_case(d: usize) {
    let grid = geometric_grid(1.0, 8.0, 33);
    let cands: Vec<Mat> = named(d).into_iter().map(|(_, g)| g).collect();
    let rs = match d { 2 => 6, 3 => 10, _ => 12 };
    let t0 = std::time::Instant::now();
    let inner = inner_minima(d, &grid, &cands, rs, 20261214 + d as u64);
    println!("# d = {d}: inner minima m_alpha over covolume-one lattices, alpha in [1, 8] (33-point geometric grid)");
    println!("alpha        log m_alpha          min|x|^2 of argmin   kissing   {}", if d == 3 { "log theta_FCC - log m" } else { "" });
    let fcc = unit(&gram_fcc(), 3);
    for im in &inner {
        let extra = if d == 3 { format!("{:.3e}", theta_direct(&fcc, 3, im.alpha).ln() - im.log_m) } else { String::new() };
        println!("{:<10.6} {:<20.15} {:<20.12} {:<8} {}", im.alpha, im.log_m, im.min_norm, im.kissing, extra);
    }
    println!("# frustration F(L) = sup over alpha in [1/8, 8] of log theta_L(alpha) - log m_alpha (dual scale: alpha >= 1 on L and L*)");
    for (name, g) in named(d) {
        let (a, b) = profile(&g, d, &inner);
        let f = frustration(&g, d, &inner);
        let (ia, va) = a.iter().enumerate().fold((0, f64::NEG_INFINITY), |acc, (i, &v)| if v > acc.1 { (i, v) } else { acc });
        let (ib, vb) = b.iter().enumerate().fold((0, f64::NEG_INFINITY), |acc, (i, &v)| if v > acc.1 { (i, v) } else { acc });
        println!("{name:14} F = {f:.6e}   max on L at alpha={:.4} ({va:.3e});  max on L* at alpha={:.4}, i.e. alpha={:.4} for L ({vb:.3e})",
                 grid[ia], grid[ib], 1.0 / grid[ib]);
    }
    let out = frustration_index(d, &inner, &cands, if d == 2 { 4 } else { 12 }, 7 + d as u64);
    let (m, k) = shortest(&out.gram, d);
    let gd = dual(&out.gram, d);
    let (md, kd) = shortest(&gd, d);
    println!("# frustration index Phi_{d} (minimax over covolume-one lattices) = {:.6e}   ({} evaluations of F)", out.phi, out.evals);
    println!("argmin: min|x|^2 = {m:.8}, kissing {k};  its dual: min|y|^2 = {md:.8}, kissing {kd}");
    print!("argmin Gram (det 1):");
    for v in &out.gram { print!(" {v:.8}"); }
    println!();
    let (a, b) = profile(&out.gram, d, &inner);
    print!("profile r_L(alpha), alpha>=1:");
    for v in &a { print!(" {v:.2e}"); }
    println!();
    print!("profile r_L*(alpha) = r_L(1/alpha):");
    for v in &b { print!(" {v:.2e}"); }
    println!();
    // grid adequacy: alpha = 16
    let inner16 = inner_minima(d, &[16.0], &cands, rs, 99);
    let (a16, b16) = profile(&out.gram, d, &inner16);
    println!("grid check at alpha = 16: r_L = {:.3e}, r_L* = {:.3e} (must be below Phi)", a16[0], b16[0]);
    println!("# wall time {:.1} s", t0.elapsed().as_secs_f64());
}

/// Exact form of the d = 3 minimax compromise found by `lattice 3`:
/// G = [[a, -1/2, 1/2], [-1/2, a, b], [1/2, b, a]], a = (1+sqrt2)/2, b = (sqrt2-1)/2, det G = 1.
fn gram_compromise3() -> Mat {
    let r = 2f64.sqrt();
    let (a, b) = ((1.0 + r) / 2.0, (r - 1.0) / 2.0);
    vec![a, -0.5, 0.5, -0.5, a, b, 0.5, b, a]
}

fn refine3() {
    let d = 3;
    let x = unit(&gram_compromise3(), 3);
    let xd = dual(&x, 3);
    let (m, k) = shortest(&x, 3);
    let (md, kd) = shortest(&xd, 3);
    println!("# d = 3 compromise X: exact Gram [[a,-1/2,1/2],[-1/2,a,b],[1/2,b,a]], a=(1+sqrt2)/2, b=(sqrt2-1)/2");
    println!("min|x|^2(X) = {m:.15} (a = {:.15}), kissing {k};  X*: min = {md:.15}, kissing {kd}", (1.0 + 2f64.sqrt()) / 2.0);
    let mut iso = 0f64;
    for &al in &[1.0, 1.3, 2.0, 3.7] {
        iso = iso.max(((theta_direct(&x, 3, al) - theta_direct(&xd, 3, al)) / theta_direct(&x, 3, al)).abs());
    }
    let mut norms: Vec<f64> = Vec::new();
    enumerate(&x, 3, 2.05, &mut |q| if q > 1e-12 { norms.push(q) });
    norms.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let mut shells: Vec<(f64, usize)> = Vec::new();
    for q in norms {
        match shells.last_mut() { Some((v, c)) if (q - *v).abs() < 1e-9 => *c += 1, _ => shells.push((q, 1)) }
    }
    println!("theta shells of X up to norm 2 (catalogue mcc: 8 at 1.20711, 4 at 1.41421, 2 at 2.00000): {:?}",
             shells.iter().map(|(q, c)| (format!("{q:.5}"), *c)).collect::<Vec<_>>());
    println!("isoduality check: max_alpha |theta_X - theta_X*| / theta_X = {iso:.2e} (alpha in 1, 1.3, 2, 3.7)");
    // fine grid: 121 points on [1, 2], 41 on [2, 8]
    let mut grid = geometric_grid(1.0, 2.0, 121);
    grid.extend(geometric_grid(2.0, 8.0, 41).into_iter().skip(1));
    let fcc = unit(&gram_fcc(), 3);
    let cands = vec![fcc.clone(), unit(&gram_bcc(), 3), unit(&gram_zd(3), 3), x.clone()];
    let inner = inner_minima(d, &grid, &cands, 6, 31337);
    let worst = inner.iter().map(|im| theta_direct(&fcc, 3, im.alpha).ln() - im.log_m).fold(f64::NEG_INFINITY, f64::max);
    println!("fine grid ({} points in [1,8]): max over alpha of log theta_FCC - log m_alpha = {worst:.2e}", grid.len());
    let (a, _) = profile(&x, 3, &inner);
    let (i, v) = a.iter().enumerate().fold((0, f64::NEG_INFINITY), |acc, (i, &v)| if v > acc.1 { (i, v) } else { acc });
    println!("F(X) = {:.10e}, attained at alpha = {:.6} and at 1/alpha = {:.6} (isodual)", frustration(&x, 3, &inner), grid[i], 1.0 / grid[i]);
    let _ = v;
    println!("F(FCC) = F(BCC) = {:.10e}", frustration(&fcc, 3, &inner));
    let out = frustration_index(3, &inner, &[x.clone(), fcc.clone()], 16, 4242);
    let (mo, ko) = shortest(&out.gram, 3);
    println!("re-run minimax on the fine grid: Phi_3 = {:.10e}; argmin min|x|^2 = {mo:.10}, kissing {ko}", out.phi);
    print!("argmin Gram:");
    for v in &out.gram { print!(" {v:.9}"); }
    println!();
}

fn epstein_case() {
    println!("# U4: Epstein zeta by dual-scale (Riemann) splitting, real s");
    let z = unit(&gram_zd(2), 2);
    let ref2 = 4.0 * 1.6449340668482264 * 0.915965594177219;
    let refh = 4.0 * (-1.4603545088095868) * 0.6676914571896092;
    let v2 = epstein(&z, 2, 2.0);
    let vh = epstein(&z, 2, 0.5);
    println!("Z_Z2(2)   = {v2:.15}  reference 4 zeta(2) beta(2)     = {ref2:.15}  rel.err {:.1e}", ((v2 - ref2) / ref2).abs());
    println!("Z_Z2(1/2) = {vh:.15}  reference 4 zeta(1/2) beta(1/2) = {refh:.15}  rel.err {:.1e}", ((vh - refh) / refh).abs());
    println!("# hexagonal versus square, and FCC versus BCC (covolume one), Z_L(s) for real s (s = d/2 excluded)");
    println!("s       Z_A2(s)            Z_Z2(s)            A2<Z2   Z_FCC(s)           Z_BCC(s)          FCC<BCC");
    let h = unit(&gram_hex(), 2);
    let f = unit(&gram_fcc(), 3);
    let b = unit(&gram_bcc(), 3);
    for &s in &[0.25, 0.5, 0.75, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0] {
        let (ha, za) = (epstein(&h, 2, s), epstein(&z, 2, s));
        let (fa, ba) = if (s - 1.5f64).abs() > 1e-9 { (epstein(&f, 3, s), epstein(&b, 3, s)) } else { (f64::NAN, f64::NAN) };
        println!("{s:<7} {ha:<18.12} {za:<18.12} {:<7} {fa:<18.12} {ba:<18.12} {}", ha < za, if fa.is_nan() { "-".to_string() } else { (fa < ba).to_string() });
    }
    let _ = PI;
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(|s| s.as_str()) {
        Some("control") => control(),
        Some("toy") => toy(),
        Some("obstruct") => obstruct(),
        Some("dualtoy") => dualtoy(),
        Some("refine3") => refine3(),
        Some("lattice") => lattice_case(args.get(2).and_then(|s| s.parse().ok()).unwrap_or(3)),
        Some("epstein") => epstein_case(),
        _ => eprintln!("usage: frustopt <control|toy|obstruct|lattice D|epstein>"),
    }
}
