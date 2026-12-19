//! Deterministic branch-and-bound on the Bohr torus (F33 tool). For Z(s)=sum a(n) n^-s on Re s=sigma it bounds
//! min over theta of |sum_{n<=M} a(n) n^-sigma e^{-i K(n).theta}| from below (K = prime exponents), subtracts the
//! absolute tail sum_{M<n<=N}|a| n^-sigma + Z^3 tail beyond N. Lower bound > 0 => no zero with Re s = sigma (tier X: f64, not interval).
//! Usage: torus <material> <M> <N> <sigma_lo> <sigma_hi> <step> [node_cap]
use std::f64::consts::PI;
fn coefs(kind: &str, n_max: usize) -> Vec<f64> {
    let r = (n_max as f64).sqrt() as i64 + 1; let mut a = vec![0f64; n_max + 1];
    let cosr = |m: i64, q: i64| (2.0 * PI * (m.rem_euclid(q) as f64) / q as f64).cos();
    for x in -r..=r { for y in -r..=r { for z in -r..=r {
        let n = x * x + y * y + z * z; if n == 0 || n as usize > n_max { continue; }
        let ev = |v: i64| v.rem_euclid(2) == 0;
        let c = match kind {
            "nacl" => if (x + y + z).rem_euclid(2) == 0 { 1.0 } else { -1.0 },
            "col" => if (x + y).rem_euclid(2) == 0 { 1.0 } else { -1.0 },
            "tri3" => cosr(x + y + z, 3), "pent" => cosr(x + 2 * y + 3 * z, 5), "pent2" => cosr(x + y + 2 * z, 5),
            "cscl" => if ev(x) && ev(y) && ev(z) { 1.0 } else if !ev(x) && !ev(y) && !ev(z) { -1.0 } else { 0.0 },
            "zns" => if ev(x) && ev(y) && ev(z) && (x / 2 + y / 2 + z / 2).rem_euclid(2) == 0 { 1.0 }
                     else if !ev(x) && !ev(y) && !ev(z) && ((x - 1) / 2 + (y - 1) / 2 + (z - 1) / 2).rem_euclid(2) == 0 { -1.0 } else { 0.0 },
            _ => panic!("material"),
        }; a[n as usize] += c; } } }
    a
}
fn primes(m: usize) -> Vec<usize> { (2..=m).filter(|p| (2..*p).take_while(|q| q * q <= *p).all(|q| p % q != 0)).collect() }
fn tail_z3(sig: f64, n: f64) -> f64 { let r = n.sqrt(); let h = 3f64.sqrt() / 2.0;
    (r / (r - h)).powf(2.0 * sig) * 4.0 * PI * (r - h).powf(3.0 - 2.0 * sig) / (2.0 * sig - 3.0) }
struct P { w: Vec<f64>, k: Vec<Vec<f64>>, slack: f64 }
fn lower(p: &P, c: &[f64], h: &[f64]) -> f64 { // |Z(c)| - sup variation over box
    let (mut re, mut im, mut var) = (0.0, 0.0, 0.0);
    for (i, w) in p.w.iter().enumerate() { let ph: f64 = p.k[i].iter().zip(c).map(|(k, t)| k * t).sum();
        re += w * ph.cos(); im -= w * ph.sin(); var += w.abs() * p.k[i].iter().zip(h).map(|(k, hh)| k * hh).sum::<f64>(); }
    (re * re + im * im).sqrt() - var - p.slack }
fn main() {
    let a: Vec<String> = std::env::args().collect(); let mat = &a[1]; let m: usize = a[2].parse().unwrap(); let nn: usize = a[3].parse().unwrap();
    let (lo, hi, st): (f64, f64, f64) = (a[4].parse().unwrap(), a[5].parse().unwrap(), a[6].parse().unwrap());
    let cap: usize = a.get(7).map(|s| s.parse().unwrap()).unwrap_or(3_000_000);
    let pad: f64 = a.get(8).map(|s| s.parse().unwrap()).unwrap_or(0.0); let cert_dir: Option<String> = a.get(9).cloned();
    let co = coefs(mat, nn); let pr = primes(m); let mut s = lo;
    while s <= hi + 1e-9 {
        let mut w = vec![]; let mut k = vec![];
        for n in 1..=m { if co[n].abs() > 1e-9 { w.push(co[n] * (n as f64).powf(-s));
            let mut v = vec![0.0; pr.len()]; let mut r = n; for (j, p) in pr.iter().enumerate() { while r % p == 0 { v[j] += 1.0; r /= p; } } k.push(v); } }
        let mid: f64 = (m + 1..=nn).map(|n| co[n].abs() * (n as f64).powf(-s)).sum();
        let p = P { w, k, slack: mid + tail_z3(s, nn as f64) + 1e-7 + pad };
        let d = pr.len(); let mut stack = vec![(vec![PI; d], vec![PI; d], Vec::<u32>::new())]; let mut leaves: Vec<Vec<u32>> = vec![]; let (mut nodes, mut best_ub, mut open) = (0usize, f64::INFINITY, 0usize);
        // symmetry: Z(-theta)=conj Z(theta) so |Z| even: no reduction used (safe).
        while let Some((c, h, path)) = stack.pop() {
            nodes += 1; if nodes > cap { open = stack.len() + 1; break; }
            let lb = lower(&p, &c, &h); let ctr = lower(&p, &c, &vec![0.0; d]) + p.slack; if ctr < best_ub { best_ub = ctr; }
            if lb > 0.0 { leaves.push(path); continue; }
            // split dimension with largest effect
            let (mut bj, mut bv) = (0, -1.0); for j in 0..d { let e: f64 = p.w.iter().enumerate().map(|(i, w)| w.abs() * p.k[i][j]).sum::<f64>() * h[j]; if e > bv { bv = e; bj = j; } }
            if h[bj] < 1e-4 { open += 1; continue; }
            for sg in [-1.0, 1.0] { let mut c2 = c.clone(); let mut h2 = h.clone(); h2[bj] = h[bj] / 2.0; c2[bj] = c[bj] + sg * h2[bj]; let mut p2 = path.clone(); p2.push((bj as u32) * 2 + if sg > 0.0 { 1 } else { 0 }); stack.push((c2, h2, p2)); }
        }
        let verdict = if open == 0 && nodes <= cap { "CERT_NO_ZERO(f64)" } else { "UNDECIDED" };
        println!("{} sigma={:.4} {} nodes={} open={} min|Ztrunc| centre={:.4} slack={:.4}", mat, s, verdict, nodes, open, best_ub, p.slack);
        if let (Some(dir), true) = (&cert_dir, open == 0 && nodes <= cap) {
            let body: Vec<String> = leaves.iter().map(|l| format!("[{}]", l.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(","))).collect();
            let js = format!("{{\"material\":\"{}\",\"M\":{},\"N\":{},\"sigma_search\":{},\"pad\":{},\"dim\":{},\"primes\":{:?},\"leaves\":[{}]}}", mat, m, nn, s, pad, d, pr, body.join(","));
            std::fs::write(format!("{}/cert_{}_{:.3}.json", dir, mat, s), js).unwrap();
        }
        s += st;
    }
}
