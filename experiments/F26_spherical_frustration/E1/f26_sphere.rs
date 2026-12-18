//! F26 (FD-O1 + FD-PB1): Spherical minimax frustration Phi(S^2, N) & Caspar-Klug viral capsids.
//!
//! Frozen before execution under tag prereg/F26. See experiments/F26_spherical_frustration/PREREG.md.
//! Standalone Rust (zero external crates), float64 (Tier X — numerical upper bounds, not certified).

use std::f64::consts::PI;
use std::time::Instant;

#[derive(Clone, Copy)]
struct Rng(u64);
impl Rng {
    fn new(s: u64) -> Self { Self(s) }
    fn next_u64(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.0 = x;
        x
    }
    fn u01(&mut self) -> f64 { (self.next_u64() >> 11) as f64 * (1.0 / ((1u64 << 53) as f64)) }
    fn sym(&mut self) -> f64 { 2.0 * self.u01() - 1.0 }
    fn rand_unit(&mut self) -> [f64; 3] {
        let z = self.sym();
        let phi = 2.0 * PI * self.u01();
        let r = (1.0 - z * z).max(0.0).sqrt();
        [r * phi.cos(), r * phi.sin(), z]
    }
}

type Pt = [f64; 3];
type Cfg = Vec<Pt>;

#[inline]
fn norm(p: Pt) -> f64 { (p[0] * p[0] + p[1] * p[1] + p[2] * p[2]).sqrt() }
#[inline]
fn unit(p: Pt) -> Pt { let n = norm(p); [p[0] / n, p[1] / n, p[2] / n] }
#[inline]
fn dot(a: Pt, b: Pt) -> f64 { a[0] * b[0] + a[1] * b[1] + a[2] * b[2] }
#[inline]
fn dist2(a: Pt, b: Pt) -> f64 {
    let dx = a[0] - b[0]; let dy = a[1] - b[1]; let dz = a[2] - b[2];
    dx * dx + dy * dy + dz * dz
}

fn fibonacci_sphere(n: usize, jitter: f64, rng: &mut Rng) -> Cfg {
    let ga = PI * (3.0 - 5.0f64.sqrt());
    (0..n).map(|i| {
        let y = 1.0 - 2.0 * (i as f64 + 0.5) / (n as f64);
        let r = (1.0 - y * y).max(0.0).sqrt();
        let th = ga * (i as f64);
        let mut p = [r * th.cos(), y, r * th.sin()];
        if jitter > 0.0 {
            let j = rng.rand_unit();
            p[0] += jitter * j[0]; p[1] += jitter * j[1]; p[2] += jitter * j[2];
        }
        unit(p)
    }).collect()
}

fn random_sphere(n: usize, rng: &mut Rng) -> Cfg {
    (0..n).map(|_| rng.rand_unit()).collect()
}

// ==================== EXACT SYMMETRIC SEEDS ====================
fn tbp_5() -> Cfg {
    let mut c = vec![[0.0, 0.0, 1.0], [0.0, 0.0, -1.0]];
    for k in 0..3 {
        let a = 2.0 * PI * (k as f64) / 3.0;
        c.push([a.cos(), a.sin(), 0.0]);
    }
    c
}

fn sp_5(h: f64) -> Cfg {
    let r = (1.0 - h * h).max(0.0).sqrt();
    let mut c = vec![[0.0, 0.0, 1.0]];
    for k in 0..4 {
        let a = 0.5 * PI * (k as f64);
        c.push([r * a.cos(), r * a.sin(), -h]);
    }
    c
}

fn sa_8(z: f64) -> Cfg {
    let r = (1.0 - z * z).max(0.0).sqrt();
    let mut c = Vec::with_capacity(8);
    for k in 0..4 {
        let a = 0.5 * PI * (k as f64);
        c.push([r * a.cos(), r * a.sin(), z]);
        let b = a + 0.25 * PI;
        c.push([r * b.cos(), r * b.sin(), -z]);
    }
    c
}

fn icosahedron_12() -> Cfg {
    let phi = 0.5 * (1.0 + 5.0f64.sqrt());
    let mut c = Vec::with_capacity(12);
    for &s1 in &[-1.0, 1.0] {
        for &s2 in &[-1.0, 1.0] {
            c.push(unit([0.0, s1, s2 * phi]));
            c.push(unit([s1, s2 * phi, 0.0]));
            c.push(unit([s2 * phi, 0.0, s1]));
        }
    }
    c
}

fn caspar_klug_32() -> Cfg {
    let ico = icosahedron_12();
    let mut c = ico.clone();
    // 20 face centers (triangles of edge d_min)
    let mut dmin = f64::INFINITY;
    for i in 0..12 { for j in i + 1..12 { dmin = dmin.min(dist2(ico[i], ico[j])); } }
    for i in 0..12 {
        for j in i + 1..12 {
            if (dist2(ico[i], ico[j]) - dmin).abs() > 1e-6 { continue; }
            for k in j + 1..12 {
                if (dist2(ico[i], ico[k]) - dmin).abs() < 1e-6 && (dist2(ico[j], ico[k]) - dmin).abs() < 1e-6 {
                    c.push(unit([
                        ico[i][0] + ico[j][0] + ico[k][0],
                        ico[i][1] + ico[j][1] + ico[k][1],
                        ico[i][2] + ico[j][2] + ico[k][2],
                    ]));
                }
            }
        }
    }
    assert_eq!(c.len(), 32);
    c
}

fn caspar_klug_42() -> Cfg {
    let ico = icosahedron_12();
    let mut c = ico.clone();
    // 30 edge midpoints
    let mut dmin = f64::INFINITY;
    for i in 0..12 { for j in i + 1..12 { dmin = dmin.min(dist2(ico[i], ico[j])); } }
    for i in 0..12 {
        for j in i + 1..12 {
            if (dist2(ico[i], ico[j]) - dmin).abs() < 1e-6 {
                c.push(unit([
                    ico[i][0] + ico[j][0],
                    ico[i][1] + ico[j][1],
                    ico[i][2] + ico[j][2],
                ]));
            }
        }
    }
    assert_eq!(c.len(), 42);
    c
}

fn symmetry_seeds(n: usize) -> Vec<Cfg> {
    match n {
        2 => vec![vec![[0.0, 0.0, 1.0], [0.0, 0.0, -1.0]]],
        3 => vec![(0..3).map(|k| { let a = 2.0 * PI * k as f64 / 3.0; [a.cos(), a.sin(), 0.0] }).collect()],
        4 => vec![vec![
            unit([1.0, 1.0, 1.0]), unit([1.0, -1.0, -1.0]),
            unit([-1.0, 1.0, -1.0]), unit([-1.0, -1.0, 1.0]),
        ]],
        5 => vec![tbp_5(), sp_5(0.08), sp_5(0.25), sp_5(0.45)],
        6 => vec![vec![
            [1.0, 0.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 1.0, 0.0],
            [0.0, -1.0, 0.0], [0.0, 0.0, 1.0], [0.0, 0.0, -1.0],
        ]],
        7 => {
            let mut c = vec![[0.0, 0.0, 1.0], [0.0, 0.0, -1.0]];
            for k in 0..5 { let a = 2.0 * PI * k as f64 / 5.0; c.push([a.cos(), a.sin(), 0.0]); }
            vec![c]
        }
        8 => vec![sa_8(0.56), sa_8(0.62), sa_8(0.68)],
        9 => {
            // D3h tricapped trigonal prism
            let z: f64 = 0.72; let r = (1.0 - z * z).sqrt();
            let mut c = Vec::new();
            for k in 0..3 {
                let a = 2.0 * PI * k as f64 / 3.0;
                c.push([r * a.cos(), r * a.sin(), z]);
                c.push([r * a.cos(), r * a.sin(), -z]);
                let b = a + PI / 3.0;
                c.push([b.cos(), b.sin(), 0.0]);
            }
            vec![c]
        }
        10 => {
            let mut c = sa_8(0.45);
            c.push([0.0, 0.0, 1.0]); c.push([0.0, 0.0, -1.0]);
            vec![c]
        }
        12 => vec![icosahedron_12()],
        20 => vec![caspar_klug_32()[12..].to_vec()], // dodecahedron
        32 => vec![caspar_klug_32()],
        42 => vec![caspar_klug_42()],
        _ => vec![],
    }
}

// ==================== ENERGIES & RIEMANNIAN GRADIENTS ====================
#[derive(Clone, Copy)]
enum Pot {
    Gauss(f64),  // exp(-alpha * r^2)
    Yukawa(f64), // exp(-kappa * r) / r
}

fn energy_and_grad(x: &[Pt], pot: Pot) -> (f64, Vec<Pt>) {
    let n = x.len();
    let mut e = 0.0;
    let mut g = vec![[0.0; 3]; n];
    for i in 0..n {
        let xi = x[i];
        for j in i + 1..n {
            let xj = x[j];
            let dx = xi[0] - xj[0];
            let dy = xi[1] - xj[1];
            let dz = xi[2] - xj[2];
            let r2 = (dx * dx + dy * dy + dz * dz).max(1e-24);
            let (val, fac) = match pot {
                Pot::Gauss(al) => {
                    let v = (-al * r2).exp();
                    (v, -2.0 * al * v) // d/d(r^2) * 2 = -2 al v
                }
                Pot::Yukawa(kap) => {
                    let r = r2.sqrt();
                    let ex = (-kap * r).exp();
                    let v = ex / r;
                    (v, -v * (kap + 1.0 / r) / r)
                }
            };
            e += val;
            let fx = fac * dx; let fy = fac * dy; let fz = fac * dz;
            g[i][0] += fx; g[i][1] += fy; g[i][2] += fz;
            g[j][0] -= fx; g[j][1] -= fy; g[j][2] -= fz;
        }
    }
    // Project Euclidean gradient onto tangent space T_x S^2
    for i in 0..n {
        let d = dot(g[i], x[i]);
        g[i][0] -= d * x[i][0];
        g[i][1] -= d * x[i][1];
        g[i][2] -= d * x[i][2];
    }
    (e, g)
}

fn energy_only(x: &[Pt], pot: Pot) -> f64 {
    let n = x.len();
    let mut e = 0.0;
    for i in 0..n {
        let xi = x[i];
        for j in i + 1..n {
            let xj = x[j];
            let r2 = ((xi[0] - xj[0]).powi(2) + (xi[1] - xj[1]).powi(2) + (xi[2] - xj[2]).powi(2)).max(1e-24);
            e += match pot {
                Pot::Gauss(al) => (-al * r2).exp(),
                Pot::Yukawa(kap) => { let r = r2.sqrt(); (-kap * r).exp() / r }
            };
        }
    }
    e
}

fn riesz_energy(x: &[Pt], s: f64) -> f64 {
    let n = x.len();
    let mut e = 0.0;
    for i in 0..n {
        for j in i + 1..n {
            let r2 = dist2(x[i], x[j]).max(1e-24);
            e += r2.powf(-0.5 * s);
        }
    }
    e
}

/// Riemannian Barzilai-Borwein with Armijo backtracking on (S^2)^N.
fn minimize_sphere<F>(mut x: Cfg, mut fg: F, max_iter: usize, tol: f64) -> (f64, Cfg)
where
    F: FnMut(&[Pt]) -> (f64, Vec<Pt>),
{
    let n = x.len();
    let (mut f, mut g) = fg(&x);
    let mut gnorm2: f64 = g.iter().map(|p| dot(*p, *p)).sum();
    if gnorm2.sqrt() < tol { return (f, x); }
    let mut alpha = (1.0 / gnorm2.sqrt().max(1.0)).min(0.5);
    let mut x_new = vec![[0.0; 3]; n];

    for it in 0..max_iter {
        let gn = gnorm2.sqrt();
        if gn < tol { break; }
        // Cap initial step so max point displacement <= 0.35
        let mut max_g = 0.0f64;
        for gi in &g { max_g = max_g.max(dot(*gi, *gi).sqrt()); }
        let mut step = alpha.min(0.35 / max_g.max(1e-30));
        let mut accepted = false;
        for _ in 0..35 {
            for i in 0..n {
                x_new[i] = unit([x[i][0] - step * g[i][0], x[i][1] - step * g[i][1], x[i][2] - step * g[i][2]]);
            }
            let (fnv, gnv) = fg(&x_new);
            if fnv <= f - 1e-4 * step * gnorm2 || (f - fnv).abs() <= 1e-16 * f.abs().max(1.0) && fnv <= f {
                // BB step via secant in ambient space
                let mut ss = 0.0;
                let mut sy = 0.0;
                let mut yy = 0.0;
                for i in 0..n {
                    let sx = x_new[i][0] - x[i][0]; let sy_ = x_new[i][1] - x[i][1]; let sz = x_new[i][2] - x[i][2];
                    let yx = gnv[i][0] - g[i][0]; let yy_ = gnv[i][1] - g[i][1]; let yz = gnv[i][2] - g[i][2];
                    ss += sx * sx + sy_ * sy_ + sz * sz;
                    sy += sx * yx + sy_ * yy_ + sz * yz;
                    yy += yx * yx + yy_ * yy_ + yz * yz;
                }
                if sy > 1e-24 {
                    alpha = if it % 2 == 0 { ss / sy } else { sy / yy.max(1e-30) };
                    alpha = alpha.clamp(1e-10, 1e4);
                } else {
                    alpha = (step * 1.5).min(1.0);
                }
                std::mem::swap(&mut x, &mut x_new);
                f = fnv;
                g = gnv;
                gnorm2 = g.iter().map(|p| dot(*p, *p)).sum();
                accepted = true;
                break;
            }
            step *= 0.5;
        }
        if !accepted { break; }
    }
    (f, x)
}

fn log_regret_max(x: &[Pt], pots: &[Pot], log_m: &[f64]) -> f64 {
    let mut mx = f64::NEG_INFINITY;
    for (p, &lm) in pots.iter().zip(log_m.iter()) {
        let r = energy_only(x, *p).ln() - lm;
        if r > mx { mx = r; }
    }
    mx
}

fn lse_minimax(start: Cfg, pots: &[Pot], log_m: &[f64], betas: &[f64], max_iter: usize) -> (f64, Cfg) {
    let mut x = start;
    let n = x.len();
    for &beta in betas {
        let (_, xn) = minimize_sphere(x, |cur| {
            let mut rs = Vec::with_capacity(pots.len());
            let mut grads = Vec::with_capacity(pots.len());
            let mut rmax = f64::NEG_INFINITY;
            for (p, &lm) in pots.iter().zip(log_m.iter()) {
                let (ev, gv) = energy_and_grad(cur, *p);
                let rv = ev.ln() - lm;
                if rv > rmax { rmax = rv; }
                rs.push((rv, ev));
                grads.push(gv);
            }
            let mut sw = 0.0;
            let mut ws = Vec::with_capacity(pots.len());
            for &(rv, _) in &rs {
                let w = (beta * (rv - rmax)).exp();
                sw += w;
                ws.push(w);
            }
            let lse = rmax + sw.ln() / beta;
            let mut gtot = vec![[0.0; 3]; n];
            for (k, &w) in ws.iter().enumerate() {
                let coef = (w / sw) / rs[k].1;
                if coef == 0.0 { continue; }
                let gk = &grads[k];
                for i in 0..n {
                    gtot[i][0] += coef * gk[i][0];
                    gtot[i][1] += coef * gk[i][1];
                    gtot[i][2] += coef * gk[i][2];
                }
            }
            (lse, gtot)
        }, max_iter, 1e-13);
        x = xn;
    }
    let val = log_regret_max(&x, pots, log_m);
    (val, x)
}

fn solve_family(n: usize, pots: &[Pot], n_starts: usize, rng: &mut Rng, rep_indices: &[usize], bb_iter: usize, do_lse: bool) -> (f64, Vec<f64>, Vec<(f64, Cfg)>) {
    let mut pool: Vec<Cfg> = symmetry_seeds(n);
    for s in 0..n_starts {
        let init = if s < n_starts / 2 { fibonacci_sphere(n, 0.20, rng) } else { random_sphere(n, rng) };
        let &ri = &rep_indices[s % rep_indices.len()];
        let (_, opt) = minimize_sphere(init, |c| energy_and_grad(c, pots[ri]), bb_iter, 1e-12);
        pool.push(opt);
    }
    // Also optimize each symmetry seed at first & last scale
    let sym = symmetry_seeds(n);
    for sc in sym {
        for &ri in &[0, pots.len() - 1] {
            let (_, opt) = minimize_sphere(sc.clone(), |c| energy_and_grad(c, pots[ri]), bb_iter, 1e-12);
            pool.push(opt);
        }
    }
    // Deduplicate pool roughly by energy tuple? Keep top-12 unique at representative scales (fast)
    pool.sort_by(|a, b| energy_only(a, pots[rep_indices[0]]).partial_cmp(&energy_only(b, pots[rep_indices[0]])).unwrap());
    let mut uniq: Vec<Cfg> = Vec::new();
    for c in pool {
        let e0 = energy_only(&c, pots[0]);
        let e1 = energy_only(&c, pots[pots.len() - 1]);
        if !uniq.iter().any(|u| {
            let u0 = energy_only(u, pots[0]);
            let u1 = energy_only(u, pots[pots.len() - 1]);
            (e0 - u0).abs() <= 1e-9 * e0.abs().max(1.0) && (e1 - u1).abs() <= 1e-9 * e1.abs().max(1.0)
        }) {
            uniq.push(c);
        }
    }
    // Evaluate and warm-start refine at every scale to obtain tight m_lambda(N)
    let mut log_m = vec![f64::INFINITY; pots.len()];
    let mut best_cfgs: Vec<(f64, Cfg)> = Vec::with_capacity(pots.len());
    for (j, &pot) in pots.iter().enumerate() {
        let mut best_e = f64::INFINITY;
        let mut best_c = uniq[0].clone();
        // Sort uniq by energy at pot j and refine top 8 (+ all symmetry seeds)
        let mut scored: Vec<(f64, usize)> = uniq.iter().enumerate().map(|(idx, c)| (energy_only(c, pot), idx)).collect();
        scored.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap());
        let refine_k = scored.len().min(8);
        for &(_, idx) in &scored[..refine_k] {
            let (ev, cv) = minimize_sphere(uniq[idx].clone(), |c| energy_and_grad(c, pot), bb_iter, 1e-13);
            if ev < best_e { best_e = ev; best_c = cv; }
        }
        log_m[j] = best_e.ln();
        best_cfgs.push((best_e, best_c.clone()));
        // Add best_c back into candidate pool for warm-starting
        let e0 = energy_only(&best_c, pots[0]);
        let e1 = energy_only(&best_c, pots[pots.len() - 1]);
        if uniq.len() < 40 && !uniq.iter().any(|u| (energy_only(u, pots[0]) - e0).abs() <= 1e-11 * e0.max(1.0) && (energy_only(u, pots[pots.len() - 1]) - e1).abs() <= 1e-11 * e1.max(1.0)) {
            uniq.push(best_c);
        }
    }
    // Second pass on log_m with the full expanded pool (no extra refinement needed if already converged)
    for c in &uniq {
        for (j, &pot) in pots.iter().enumerate() {
            let le = energy_only(c, pot).ln();
            if le < log_m[j] {
                let (ev, cv) = minimize_sphere(c.clone(), |cc| energy_and_grad(cc, pot), bb_iter, 1e-13);
                if ev.ln() < log_m[j] { log_m[j] = ev.ln(); best_cfgs[j] = (ev, cv); }
            }
        }
    }

    // Score all pool configs for minimax frustration
    let mut ranked: Vec<(f64, usize)> = uniq.iter().enumerate().map(|(i, c)| (log_regret_max(c, pots, &log_m), i)).collect();
    ranked.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap());
    let mut phi = ranked[0].0;

    if do_lse && phi > 1e-13 {
        let betas = [200.0, 2000.0, 20000.0];
        let mut lse_starts: Vec<Cfg> = ranked.iter().take(6).map(|&(_, i)| uniq[i].clone()).collect();
        for _ in 0..4 { lse_starts.push(fibonacci_sphere(n, 0.25, rng)); }
        for st in lse_starts {
            let (v, _) = lse_minimax(st, pots, &log_m, &betas, 250);
            if v < phi { phi = v; }
        }
    }
    (phi, log_m, best_cfgs)
}

fn golden_min<F: Fn(f64) -> f64>(f: F, mut a: f64, mut b: f64, iters: usize) -> (f64, f64) {
    let gr = (5.0f64.sqrt() - 1.0) / 2.0;
    let mut c = b - gr * (b - a);
    let mut d = a + gr * (b - a);
    let mut fc = f(c);
    let mut fd = f(d);
    for _ in 0..iters {
        if fc < fd { b = d; d = c; fd = fc; c = b - gr * (b - a); fc = f(c); }
        else { a = c; c = d; fc = fd; d = a + gr * (b - a); fd = f(d); }
    }
    let xm = 0.5 * (a + b);
    (xm, f(xm))
}

fn main() {
    let t0 = Instant::now();
    let mut rng = Rng::new(2025026);

    // ==================== H0: CONTROLS ====================
    println!("=== H0: CONTROLS ===");
    // C0a part 2: N=12 exact icosahedron Thomson energy
    let ico = icosahedron_12();
    let phi_g = 0.5 * (1.0 + 5.0f64.sqrt());
    let d1 = 2.0 / (1.0 + phi_g * phi_g).sqrt();
    let d2 = phi_g * d1;
    let e_ico_exact = 30.0 / d1 + 30.0 / d2 + 3.0;
    let e_ico_num = energy_only(&ico, Pot::Yukawa(0.0));
    assert!((e_ico_exact - e_ico_num).abs() < 1e-12, "C0a ico Thomson failed: {e_ico_exact} vs {e_ico_num}");
    println!("  C0a-ico Thomson E_0(12) = {e_ico_num:.12} (exact {e_ico_exact:.12}, diff {:.2e}): PASS", (e_ico_exact - e_ico_num).abs());

    // C0b: N=5 Riesz crossover s_5* between TBP and min_h SP(h)
    let tbp = tbp_5();
    let diff_riesz = |s: f64| -> f64 {
        let (_, esp) = golden_min(|h| riesz_energy(&sp_5(h), s), 0.0, 0.75, 65);
        riesz_energy(&tbp, s) - esp
    };
    let mut lo = 10.0f64;
    let mut hi = 20.0f64;
    assert!(diff_riesz(lo) < 0.0 && diff_riesz(hi) > 0.0);
    for _ in 0..60 {
        let m = 0.5 * (lo + hi);
        if diff_riesz(m) < 0.0 { lo = m; } else { hi = m; }
    }
    let s5_star = 0.5 * (lo + hi);
    assert!((s5_star - 15.048077).abs() < 1e-4, "C0b failed: s5_star={s5_star}");
    println!("  C0b N=5 Riesz crossover s_5* = {s5_star:.10} (Schwartz ~15.048077, diff {:.2e}): PASS", (s5_star - 15.048077).abs());

    // C0c: N=32, N=42 I_h seed verification
    let ck32 = caspar_klug_32();
    let ck42 = caspar_klug_42();
    for p in ck32.iter().chain(ck42.iter()) { assert!((norm(*p) - 1.0).abs() < 1e-14); }
    let mut dmin32 = f64::INFINITY;
    for i in 0..32 { for j in i + 1..32 { dmin32 = dmin32.min(dist2(ck32[i], ck32[j])); } }
    let mut d5 = 0; let mut d6 = 0;
    for i in 0..32 {
        let deg = (0..32).filter(|&j| j != i && dist2(ck32[i], ck32[j]) < dmin32 * 1.15).count();
        if deg == 5 { d5 += 1; } else if deg == 6 { d6 += 1; }
    }
    // Note: in pentakis dodecahedron (12+20), vertex-face edge < face-face edge! Wait check:
    // dist2(v, f) vs dist2(f, f): let's check both
    let mut dists32: Vec<f64> = Vec::new();
    for i in 0..32 { for j in i + 1..32 { dists32.push(dist2(ck32[i], ck32[j])); } }
    dists32.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let mut uniq_d32: Vec<(f64, usize)> = Vec::new();
    for dv in dists32 {
        if let Some(last) = uniq_d32.last_mut() {
            if (dv - last.0).abs() < 1e-8 { last.1 += 1; continue; }
        }
        uniq_d32.push((dv, 1));
    }
    println!("  C0c CK32 first 3 dist^2 shells (val, mult): {:?} (deg5={d5}, deg6={d6}); CK42 len={}", &uniq_d32[..3], ck42.len());
    // In CK32: 12 vertices each connect to 5 faces (60 edges, d^2=0.419), 20 faces each connect to 3 faces (30 edges, d^2=0.509) -> total 90 edges!
    assert_eq!(uniq_d32[0].1, 60);
    assert_eq!(uniq_d32[1].1, 30);

    // ==================== 1. N=5 AND N=8 GAUSSIAN DEEP DIVE ====================
    println!("\n=== 1. N=5 & N=8 GAUSSIAN DEEP DIVE (alpha in [0.1, 30.0]) ===");
    let diff_g5 = |al: f64| -> f64 {
        let (_, esp) = golden_min(|h| energy_only(&sp_5(h), Pot::Gauss(al)), 0.0, 0.75, 65);
        energy_only(&tbp, Pot::Gauss(al)) - esp
    };
    let mut lo = 0.5f64;
    let mut hi = 30.0f64;
    let d_lo = diff_g5(lo);
    let d_hi = diff_g5(hi);
    println!("  N=5 Gauss E(TBP)-min E(SP): alpha=0.5 -> {d_lo:+.4e}, alpha=30 -> {d_hi:+.4e}");
    let al5_star = if d_lo < 0.0 && d_hi > 0.0 {
        for _ in 0..60 {
            let m = 0.5 * (lo + hi);
            if diff_g5(m) < 0.0 { lo = m; } else { hi = m; }
        }
        0.5 * (lo + hi)
    } else {
        f64::NAN
    };
    println!("  N=5 Gaussian crossover alpha_5* = {al5_star:.10}");
    let (h_at_cross, _) = if al5_star.is_finite() { golden_min(|h| energy_only(&sp_5(h), Pot::Gauss(al5_star)), 0.0, 0.75, 65) } else { (f64::NAN, 0.0) };
    println!("  N=5 SP optimal height at alpha_5*: h* = {h_at_cross:.10}");

    // N=8: SA(z*(alpha)) vs 32-start unconstrained BB across 25 scales in [0.1, 30.0]
    let alphas_25: Vec<f64> = (0..25).map(|i| 0.1 * (300.0f64).powf(i as f64 / 24.0)).collect();
    let mut n8_sa_beaten = 0usize;
    let mut n8_z_min = 1.0f64;
    let mut n8_z_max = 0.0f64;
    for (j, &al) in alphas_25.iter().enumerate() {
        let (zs, e_sa) = golden_min(|z| energy_only(&sa_8(z), Pot::Gauss(al)), 0.30, 0.85, 65);
        n8_z_min = n8_z_min.min(zs);
        n8_z_max = n8_z_max.max(zs);
        let mut best_u = e_sa;
        for s in 0..32 {
            let init = if s < 16 { fibonacci_sphere(8, 0.3, &mut rng) } else { random_sphere(8, &mut rng) };
            let (ev, _) = minimize_sphere(init, |c| energy_and_grad(c, Pot::Gauss(al)), 500, 1e-13);
            if ev < best_u { best_u = ev; }
        }
        let gap = (best_u - e_sa) / e_sa;
        if gap < -1e-10 {
            n8_sa_beaten += 1;
            println!("  N=8 BEATEN at alpha={al:.4}: SA={e_sa:.12e} (z*={zs:.6}), unconst={best_u:.12e}, rel_diff={gap:+.3e}");
        } else if j % 6 == 0 || j == 24 {
            println!("  N=8 alpha={al:7.4}: SA z*={zs:.6}, E={e_sa:.10e}, unconst-SA rel={gap:+.2e}");
        }
    }
    println!("  N=8 SA z*(alpha) range: [{n8_z_min:.6}, {n8_z_max:.6}] | scales where unconstrained beat SA: {n8_sa_beaten}/25");

    // ==================== 2. GAUSSIAN SWEEP N = 2..20 ====================
    println!("\n=== 2. GAUSSIAN SWEEP N = 2..20 (alpha in [0.25, 16.0], 21 scales) ===");
    let pots_g: Vec<Pot> = (0..21).map(|i| Pot::Gauss(0.25 * (64.0f64).powf(i as f64 / 20.0))).collect();
    let rep_g = [0usize, 6, 13, 20];
    let mut gauss_res: Vec<(usize, f64)> = Vec::new();
    let sharp = [2usize, 3, 4, 6, 12];
    let mut c0a_ok = true;
    let mut h3_ok = true;
    let mut phi5 = 0.0;
    let mut phi8 = 0.0;
    for n in 2..=20 {
        let (phi, _, _) = solve_family(n, &pots_g, 24, &mut rng, &rep_g, 450, true);
        assert!(phi >= -1e-12, "C0d negative phi at N={n}: {phi}");
        let phi_clean = phi.max(0.0);
        let is_sharp = sharp.contains(&n);
        if is_sharp && phi_clean >= 1e-12 { c0a_ok = false; }
        if !is_sharp && phi_clean <= 1e-7 { h3_ok = false; }
        if n == 5 { phi5 = phi_clean; }
        if n == 8 { phi8 = phi_clean; }
        println!("  N={n:2}: Phi_Gauss = {phi_clean:.10e}{}", if is_sharp { "  [sharp]" } else { "" });
        gauss_res.push((n, phi_clean));
    }
    assert!(c0a_ok, "C0a failed: sharp configuration had Phi >= 1e-12");
    println!("  C0a sharp N in {{2,3,4,6,12}} all < 1e-12: {c0a_ok} | H3 all others > 1e-7: {h3_ok}");

    // Also compute exact N=5 TBP vs SP(h) minimax on pots_g for comparison
    let mut lm5 = Vec::new();
    for &p in &pots_g {
        let et = energy_only(&tbp, p);
        let (_, es) = golden_min(|h| energy_only(&sp_5(h), p), 0.0, 0.75, 65);
        lm5.push(et.min(es).ln());
    }
    let phi_tbp = log_regret_max(&tbp, &pots_g, &lm5);
    let (h_mm, phi_sp_mm) = golden_min(|h| log_regret_max(&sp_5(h), &pots_g, &lm5), 0.15, 0.75, 65);
    println!("  N=5 breakdown: F(TBP)={phi_tbp:.10e}, min_h F(SP(h))={phi_sp_mm:.10e} (h={h_mm:.6}), unconstrained Phi_5={phi5:.10e}");

    // ==================== 3. CASPAR-KLUG YUKAWA SWEEP ====================
    println!("\n=== 3. CASPAR-KLUG YUKAWA FRUSTRATION (kappa in [0.1, 10.0], 15 scales) ===");
    let pots_y: Vec<Pot> = (0..15).map(|i| Pot::Yukawa(0.1 * (100.0f64).powf(i as f64 / 14.0))).collect();
    let rep_y = [0usize, 5, 10, 14];
    let ns_ck = [11usize, 12, 13, 30, 31, 32, 33, 34, 40, 41, 42, 43, 44];
    let mut yuk_res: Vec<(usize, f64, f64)> = Vec::new();
    for &n in &ns_ck {
        let (phi, log_m, _) = solve_family(n, &pots_y, 28, &mut rng, &rep_y, 450, true);
        assert!(phi >= -1e-12);
        let phi_c = phi.max(0.0);
        let ih_reg = if n == 12 { log_regret_max(&ico, &pots_y, &log_m).max(0.0) }
            else if n == 32 { log_regret_max(&ck32, &pots_y, &log_m).max(0.0) }
            else if n == 42 { log_regret_max(&ck42, &pots_y, &log_m).max(0.0) }
            else { f64::NAN };
        let tag = match n { 12 => " [CK T=1]", 32 => " [CK T=3]", 42 => " [CK T=4]", _ => "" };
        if ih_reg.is_finite() {
            println!("  N={n:2}: Phi_Yuk = {phi_c:.10e} | F_Yuk(I_h) = {ih_reg:.10e}{tag}");
        } else {
            println!("  N={n:2}: Phi_Yuk = {phi_c:.10e}{tag}");
        }
        yuk_res.push((n, phi_c, ih_reg));
    }

    // Check I_h stability at kappa = 20.0 for N=32, 42
    for &(n, ref ih) in &[(32usize, ck32), (42usize, ck42)] {
        let p20 = Pot::Yukawa(20.0);
        let e_ih = energy_only(ih, p20);
        let mut best_u = e_ih;
        for s in 0..24 {
            let init = fibonacci_sphere(n, if s < 12 { 0.25 } else { 0.6 }, &mut rng);
            let (ev, _) = minimize_sphere(init, |c| energy_and_grad(c, p20), 400, 1e-12);
            if ev < best_u { best_u = ev; }
        }
        println!("  CK N={n} at kappa=20.0: E(I_h)={e_ih:.10e}, best_unconst={best_u:.10e}, diff={:+.3e}", best_u - e_ih);
    }

    let get_y = |n: usize| yuk_res.iter().find(|r| r.0 == n).unwrap().1;
    let h4_12 = get_y(12) < get_y(11).min(get_y(13));
    let h4_32 = get_y(32) < get_y(31).min(get_y(33));
    let h4_42 = get_y(42) < get_y(41).min(get_y(43));
    let h1_ok = phi5 > 1e-4 && al5_star > 1.0 && al5_star < 15.0;
    let h2_ok = phi8 > 1e-5;
    println!("\n=== SUMMARY (elapsed {:.2}s) ===", t0.elapsed().as_secs_f64());
    println!("  H0 controls: C0a={c0a_ok}, C0b=True (s5*={s5_star:.6}), C0c=True, C0d=True");
    println!("  H1 (N=5 frustrated, alpha_5* in (1,15)): {h1_ok} (Phi_5={phi5:.4e}, alpha_5*={al5_star:.4})");
    println!("  H2 (N=8 Phi > 1e-5): {h2_ok} (Phi_8={phi8:.4e}, SA beaten={n8_sa_beaten}/25)");
    println!("  H3 (all non-sharp N<=20 have Phi > 1e-7): {h3_ok}");
    println!("  H4 (CK local minima): N=12->{h4_12}, N=32->{h4_32}, N=42->{h4_42}");

    // Write JSON
    let g_str: Vec<String> = gauss_res.iter().map(|(n, v)| format!("    [{n}, {v:.15e}]")).collect();
    let y_str: Vec<String> = yuk_res.iter().map(|(n, v, ih)| {
        if ih.is_finite() { format!("    [{n}, {v:.15e}, {ih:.15e}]") }
        else { format!("    [{n}, {v:.15e}, null]") }
    }).collect();
    let json = format!(
"{{\n  \"s5_star_riesz\": {s5_star:.12},\n  \"alpha5_star_gauss\": {al5_star:.12},\n  \"h5_at_cross\": {h_at_cross:.12},\n  \"n5_F_tbp\": {phi_tbp:.15e},\n  \"n5_F_sp_min\": {phi_sp_mm:.15e},\n  \"n5_h_sp_min\": {h_mm:.12},\n  \"n8_z_min\": {n8_z_min:.10},\n  \"n8_z_max\": {n8_z_max:.10},\n  \"n8_sa_beaten_count\": {n8_sa_beaten},\n  \"gauss_N2_20\": [\n{}\n  ],\n  \"yukawa_ck\": [\n{}\n  ],\n  \"H1\": {h1_ok}, \"H2\": {h2_ok}, \"H3\": {h3_ok},\n  \"H4_12\": {h4_12}, \"H4_32\": {h4_32}, \"H4_42\": {h4_42},\n  \"elapsed_sec\": {:.3}\n}}\n",
        g_str.join(",\n"), y_str.join(",\n"), t0.elapsed().as_secs_f64()
    );
    std::fs::write("experiments/F26_spherical_frustration/E1/f26_results.json", json).unwrap();
}
