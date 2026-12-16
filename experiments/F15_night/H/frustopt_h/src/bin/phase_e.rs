//! F11 Stage E driver (Tier X). Usage:
//!   phase_e ref OUT                         energies, gradients, Hessian spectra of FCC/BCC/mcc (two-scale f_a) and single Gaussians
//!   phase_e ac OUT                          bisection of D(a) = V_a(FCC) - V_a(mcc) (metric E) + sign scan on [1, 30]
//!   phase_e scan OUT a_lo a_hi da NRAND SEED   E2 multistart phase diagram (appends; resumes after the last a in OUT)
//!   phase_e family OUT NRAND SEED           E3 coarse (a, w) grid
//!   phase_e controls OUT NRAND SEED         single-Gaussian (Luo-Wei regime), a = 1, mirror a < 1
use frustopt::phase::*;
use std::io::Write;

fn arr(v: &[f64]) -> String {
    format!("[{}]", v.iter().map(|x| format!("{:.17e}", x)).collect::<Vec<_>>().join(","))
}
fn gram_flat(x: &M3) -> Vec<f64> {
    gram(x).iter().flatten().cloned().collect()
}
fn out(path: &str) -> std::fs::File {
    std::fs::OpenOptions::new().create(true).append(true).open(path).unwrap()
}
fn phases_json(ph: &[Phase]) -> String {
    let items: Vec<String> = ph
        .iter()
        .map(|p| {
            format!(
                "{{\"name\":\"{}\",\"aut\":{},\"V\":{:.17e},\"E\":{:.17e},\"hits\":{},\"grad_rel\":{:.3e},\"hess_over_V\":{},\"gram\":{},\"norms\":{}}}",
                p.name, p.aut, p.best.v, p.best.v + p.best.c, p.hits, p.best.grad_rel, arr(&p.best.hess_eig), arr(&gram_flat(&p.best.x)),
                arr(&norm_list(&p.best.x, 12))
            )
        })
        .collect();
    format!("[{}]", items.join(","))
}

fn failed_json(f: &[(f64, f64)]) -> String {
    format!("[{}]", f.iter().map(|(g, v)| format!("[{:.3e},{:.17e}]", g, v)).collect::<Vec<_>>().join(","))
}

fn refs(path: &str) {
    let mut f = out(path);
    for &a in &[1.0, 1.327, 2.0, 3.0, 6.0, 9.0, 10.0, 10.7, 10.8, 12.0, 16.0, 24.0, 30.0, 40.0] {
        let p = Potential::two_scale(a);
        for (name, g) in [("FCC", gram_fcc1()), ("BCC", gram_bcc1()), ("mcc", gram_mcc())] {
            let e = eval(&basis_of(&g), &p, true);
            let mut h = e.h;
            for r in h.iter_mut() { for v in r.iter_mut() { *v /= e.v; } }
            let (lam, _) = eig_sym5(&h);
            let gn = e.g.iter().map(|v| v * v).sum::<f64>().sqrt() / e.v;
            writeln!(f, "{{\"kind\":\"two_scale\",\"a\":{a},\"lat\":\"{name}\",\"V\":{:.17e},\"E\":{:.17e},\"grad_rel\":{gn:.3e},\"hess_over_V\":{},\"npts\":{}}}",
                     e.v, e.v + e.c, arr(&lam), e.npts).unwrap();
        }
    }
    for &al in &[0.25, 0.5, 0.8, 1.0, 1.25, 2.0, 4.0] {
        let p = Potential::single(al);
        for (name, g) in [("FCC", gram_fcc1()), ("BCC", gram_bcc1()), ("mcc", gram_mcc())] {
            let v = value(&basis_of(&g), &p);
            writeln!(f, "{{\"kind\":\"single\",\"alpha\":{al},\"lat\":\"{name}\",\"V\":{:.17e},\"E\":{:.17e}}}", v, v + p.constant()).unwrap();
        }
    }
}

fn dfun(a: f64) -> f64 {
    let p = Potential::two_scale(a);
    value(&basis_of(&gram_fcc1()), &p) - value(&basis_of(&gram_mcc()), &p)
}

fn ac(path: &str) {
    let mut f = out(path);
    // sign scan on [1, 30], step 0.05 (as F9-H2 it02)
    let mut changes = Vec::new();
    let mut prev = dfun(1.0);
    let mut npos = 0;
    for i in 1..=580 {
        let a = 1.0 + 0.05 * i as f64;
        let d = dfun(a);
        if d > 0.0 { npos += 1; }
        if d.signum() != prev.signum() { changes.push(a); }
        prev = d;
    }
    writeln!(f, "{{\"kind\":\"sign_scan\",\"grid\":\"1+0.05i, i=1..580\",\"positive\":{npos},\"sign_changes_at\":{}}}", arr(&changes)).unwrap();
    let (mut lo, mut hi) = (10.0f64, 11.5f64);
    assert!(dfun(lo) < 0.0 && dfun(hi) > 0.0);
    let mut it = 0;
    while hi - lo > 4.0 * f64::EPSILON * hi && it < 200 {
        let m = 0.5 * (lo + hi);
        let d = dfun(m);
        if d < 0.0 { lo = m } else if d > 0.0 { hi = m } else { lo = m; hi = m; }
        it += 1;
    }
    writeln!(f, "{{\"kind\":\"a_c\",\"lo\":{lo:.17e},\"hi\":{hi:.17e},\"mid\":{:.17e},\"iters\":{it},\"D_lo\":{:.6e},\"D_hi\":{:.6e}}}",
             0.5 * (lo + hi), dfun(lo), dfun(hi)).unwrap();
}

fn last_a(path: &str) -> Option<f64> {
    let s = std::fs::read_to_string(path).ok()?;
    let line = s.lines().filter(|l| l.contains("\"kind\":\"scan\"")).last()?;
    let i = line.find("\"a\":")? + 4;
    let j = line[i..].find(',')? + i;
    line[i..j].parse().ok()
}

fn scan(path: &str, lo: f64, hi: f64, da: f64, nrand: usize, seed: u64) {
    let done = last_a(path);
    let n = ((hi - lo) / da).round() as usize;
    for i in 0..=n {
        let a = lo + da * i as f64;
        if let Some(d) = done { if a <= d + 1e-12 { continue; } }
        let t0 = std::time::Instant::now();
        let (ph, failed) = multistart_stats(&Potential::two_scale(a), nrand, seed + i as u64);
        let mut f = out(path);
        writeln!(f, "{{\"kind\":\"scan\",\"a\":{a},\"nrand\":{nrand},\"seed\":{},\"secs\":{:.2},\"failed\":{},\"phases\":{}}}", seed + i as u64, t0.elapsed().as_secs_f64(), failed_json(&failed), phases_json(&ph)).unwrap();
    }
}

fn family(path: &str, nrand: usize, seed: u64) {
    // w = u * a^{-3/2}; u = 1 is the self-dual f_a
    let r#as = [2.0, 6.0, 12.0, 16.0, 24.0, 40.0];
    let us = [0.0, 0.1, 0.5, 0.8, 0.9, 0.95, 1.05, 1.1, 1.25, 2.0, 10.0];
    let s = std::fs::read_to_string(path).unwrap_or_default();
    let mut k = 0u64;
    for &a in &r#as {
        for &u in &us {
            k += 1;
            let tag = format!("\"a\":{a},\"u\":{u},");
            if s.contains(&tag) { continue; }
            let w = u * f64::powf(a, -1.5);
            let t0 = std::time::Instant::now();
            let pot = Potential::family(a, w);
            let (ph, failed) = multistart_stats(&pot, nrand, seed + k);
            let refv: Vec<String> = [("FCC", gram_fcc1()), ("BCC", gram_bcc1()), ("mcc", gram_mcc())].iter()
                .map(|(n, g)| format!("\"{n}\":{:.17e}", value(&basis_of(g), &pot))).collect();
            let mut f = out(path);
            writeln!(f, "{{\"kind\":\"family\",{tag}\"w\":{w:.17e},\"nrand\":{nrand},\"seed\":{},\"secs\":{:.2},\"refV\":{{{}}},\"failed\":{},\"phases\":{}}}", seed + k, t0.elapsed().as_secs_f64(), refv.join(","), failed_json(&failed), phases_json(&ph)).unwrap();
        }
    }
}

fn controls(path: &str, nrand: usize, seed: u64) {
    let mut f = out(path);
    for (k, &al) in [0.25, 0.5, 0.8, 1.25, 2.0, 4.0, 8.0].iter().enumerate() {
        let ph = multistart(&Potential::single(al), nrand, seed + k as u64);
        writeln!(f, "{{\"kind\":\"single\",\"alpha\":{al},\"phases\":{}}}", phases_json(&ph)).unwrap();
    }
    let ph = multistart(&Potential::two_scale(1.0), nrand, seed + 100);
    writeln!(f, "{{\"kind\":\"a1\",\"a\":1,\"phases\":{}}}", phases_json(&ph)).unwrap();
    for (k, &a) in [2.0, 12.0, 16.0, 30.0].iter().enumerate() {
        // f_{1/a} through the generic code (terms (1, 1/a) and (a^{3/2}, a)); E_{1/a} = a^{3/2} E_a
        let ph = multistart(&Potential::two_scale(1.0 / a), nrand, seed + 200 + k as u64);
        let ph2 = multistart(&Potential::two_scale(a), nrand, seed + 300 + k as u64);
        writeln!(f, "{{\"kind\":\"mirror\",\"a\":{a},\"inv_a_best\":\"{}\",\"a_best\":\"{}\",\"E_inv\":{:.17e},\"E_a_times_a32\":{:.17e},\"phases_inv\":{}}}",
                 ph[0].name, ph2[0].name, ph[0].best.v + ph[0].best.c, f64::powf(a, 1.5) * (ph2[0].best.v + ph2[0].best.c), phases_json(&ph)).unwrap();
    }
}

/// Robustness of the global search: other start distribution (reduced | gauss) at a list of a.
fn probe(path: &str, sampler: &str, nrand: usize, seed: u64, alist: &str) {
    let smp = if sampler == "gauss" { Sampler::Gauss } else { Sampler::Reduced };
    for (k, a) in alist.split(',').map(|t| t.parse::<f64>().unwrap()).enumerate() {
        let t0 = std::time::Instant::now();
        let (ph, failed) = multistart_with(&Potential::two_scale(a), nrand, seed + k as u64, smp);
        let mut f = out(path);
        writeln!(f, "{{\"kind\":\"scan\",\"a\":{a},\"sampler\":\"{sampler}\",\"nrand\":{nrand},\"seed\":{},\"secs\":{:.2},\"failed\":{},\"phases\":{}}}",
                 seed + k as u64, t0.elapsed().as_secs_f64(), failed_json(&failed), phases_json(&ph)).unwrap();
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let p = |i: usize| a[i].parse::<f64>().unwrap();
    match a.get(1).map(|s| s.as_str()) {
        Some("ref") => refs(&a[2]),
        Some("ac") => ac(&a[2]),
        Some("scan") => scan(&a[2], p(3), p(4), p(5), p(6) as usize, p(7) as u64),
        Some("family") => family(&a[2], p(3) as usize, p(4) as u64),
        Some("probe") => probe(&a[2], &a[3], p(4) as usize, p(5) as u64, &a[6]),
        Some("controls") => controls(&a[2], p(3) as usize, p(4) as u64),
        _ => eprintln!("usage: see source"),
    }
}
