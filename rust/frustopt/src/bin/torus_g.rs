//! torus_g (F44): copy of torus.rs (F33/F42 tool) with exact witness materials and their own tails; torus.rs is unchanged.
//! Materials: cb2d  a(n)=(-1)^n r2(n) (2D checkerboard, abscissa 1, zeros on sigma=1);
//!   cb2dshift a(n)= r2(n) (n odd), -3 r2(n) (n even) = coefficients of (1-2^{2-s}) 4 zeta(s) beta(s) (zeros exactly on sigma=2, t=k T2);
//!   e8  a(n)=240 sigma3(n/2) (n even), Z = 240 2^-s zeta(s) zeta(s-3) (abscissa 4, Euler product: no zeros for sigma>4);
//!   z6alt (F49) a(n)=(-1)^n r6(n), Z = -16(1-2^{3-s})L(s,chi_-4)zeta(s-2) + 4(1-2^{1-s})zeta(s)L(s-2,chi_-4): a difference of two
//!     Euler products (abscissa 3); r6 by exact convolution of r2, checked at start against Jacobi's divisor formula;
//!   nacl, cscl, zns as torus.rs (3D lattice tail).
//! Deterministic branch-and-bound on the Bohr torus (F33 tool). For Z(s)=sum a(n) n^-s on Re s=sigma it bounds
//! min over theta of |sum_{n<=M} a(n) n^-sigma e^{-i K(n).theta}| from below (K = prime exponents), subtracts the
//! absolute tail sum_{M<n<=N}|a| n^-sigma + Z^3 tail beyond N. Lower bound > 0 => no zero with Re s = sigma (tier X: f64, not interval).
//! Usage: torus <material> <M> <N> <sigma_lo> <sigma_hi> <step> [node_cap] [pad] [cert_dir] [smooth] [o2]   (o2: second-order Taylor bound, max with first order; smooth: main sum over all M-smooth n <= N, slack over the non-smooth rest + Z^3 tail)
use std::f64::consts::PI;
fn coefs(kind: &str, n_max: usize) -> Vec<f64> {
    let r = (n_max as f64).sqrt() as i64 + 1; let mut a = vec![0f64; n_max + 1];
    if kind == "cb2d" || kind == "cb2dshift" {
        for x in -r..=r { for y in -r..=r { let n = x * x + y * y; if n == 0 || n as usize > n_max { continue; }
            a[n as usize] += if kind == "cb2d" { if n % 2 == 0 { 1.0 } else { -1.0 } } else if n % 2 == 0 { -3.0 } else { 1.0 }; } }
        return a;
    }
    if kind == "wurtzite" {   // F48: ideal wurtzite ZnS (c/a = sqrt(8/3), u = 3/8), integer norm n = 8(D1^2-D1D2+D2^2)+3D3^2
        let r1 = (n_max as f64).sqrt() as i64 / 2 + 3; let r3 = (n_max as f64 / 3.0).sqrt() as i64 / 8 + 3;
        for m1 in -r1..=r1 { for m2 in -r1..=r1 { for m3 in -r3..=r3 {
            for (o1, o2, o3, q) in [(0i64, 0i64, 0i64, 1.0f64), (1, 2, 4, 1.0), (0, 0, 3, -1.0), (1, 2, 7, -1.0)] {
                let (d1, d2, d3) = (3 * m1 + o1, 3 * m2 + o2, 8 * m3 + o3);
                let n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3;
                if n > 0 && n as usize <= n_max { a[n as usize] += q; } } } } }
        return a;
    }
    if kind == "z6alt" {
        let mut r2 = vec![0f64; n_max + 1];
        for x in -r..=r { for y in -r..=r { let n = (x * x + y * y) as usize; if n <= n_max { r2[n] += 1.0; } } }
        let conv = |u: &Vec<f64>, v: &Vec<f64>| { let mut w = vec![0f64; n_max + 1];
            for i in 0..=n_max { if u[i] != 0.0 { for j in 0..=(n_max - i) { w[i + j] += u[i] * v[j]; } } } w };
        let r4 = conv(&r2, &r2); let r6 = conv(&r4, &r2);
        let chi = |d: usize| -> f64 { match d % 4 { 1 => 1.0, 3 => -1.0, _ => 0.0 } };
        for n in 1..=n_max.min(3000) {   // Jacobi: r6(n) = 16 sum_{d|n} chi(n/d) d^2 - 4 sum_{d|n} chi(d) d^2 (all values exact in f64: below 2^53)
            let jac: f64 = (1..=n).filter(|d| n % d == 0).map(|d| (16.0 * chi(n / d) - 4.0 * chi(d)) * (d * d) as f64).sum();
            assert!(r6[n] == jac, "z6alt: convolution and Jacobi's formula differ at n = {}", n); }
        assert!(r6[1] == 12.0 && r6[2] == 60.0 && r6[3] == 160.0 && r6[4] == 252.0);
        for n in 1..=n_max { a[n] = if n % 2 == 0 { r6[n] } else { -r6[n] }; }
        return a;
    }
    if kind == "e8" {
        for n in (2..=n_max).step_by(2) { let m = n / 2; a[n] = 240.0 * (1..=m).filter(|d| m % d == 0).map(|d| (d * d * d) as f64).sum::<f64>(); }
        return a;
    }
    let cosr = |m: i64, q: i64| (2.0 * PI * (m.rem_euclid(q) as f64) / q as f64).cos();
    for x in -r..=r { for y in -r..=r { for z in -r..=r {
        let n = x * x + y * y + z * z; if n == 0 || n as usize > n_max { continue; }
        let ev = |v: i64| v.rem_euclid(2) == 0;
        let c = match kind {
            "nacl" => if (x + y + z).rem_euclid(2) == 0 { 1.0 } else { -1.0 },
            "cs" => 1.0,                                                        // F46: uncharged simple cubic Z^3
            "fcc" => if (x + y + z).rem_euclid(2) == 0 { 1.0 } else { 0.0 },    // F46: D3
            "bcc" => if (x.rem_euclid(2) == y.rem_euclid(2)) && (y.rem_euclid(2) == z.rem_euclid(2)) { 1.0 } else { 0.0 }, // F46: doubled coordinates
            "cuprite" => { let m = (x.rem_euclid(4), y.rem_euclid(4), z.rem_euclid(4)); // F47, coords x4, O origin: O +2, Cu -1
                match m { (0, 0, 0) | (2, 2, 2) => 2.0, (1, 1, 1) | (3, 3, 1) | (3, 1, 3) | (1, 3, 3) => -1.0, _ => 0.0 } }
            "perovA" | "perovB" | "perovO" => { let o = match kind { "perovA" => (0, 0, 0), "perovB" => (1, 1, 1), _ => (1, 1, 0) }; // F47, coords x2
                match (x + o.0).rem_euclid(2) + (y + o.1).rem_euclid(2) + (z + o.2).rem_euclid(2) { 0 => 2.0, 3 => 4.0, 2 => -2.0, _ => 0.0 } }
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
fn tail(kind: &str, sig: f64, n: f64) -> f64 {
    match kind {
        "cb2d" | "cb2dshift" => { let mult = if kind == "cb2d" { 1.0 } else { 3.0 }; let r = n.sqrt(); let h = 2f64.sqrt() / 2.0;
            mult * (r / (r - h)).powf(2.0 * sig) * 2.0 * PI * (r - h).powf(2.0 - 2.0 * sig) / (2.0 * sig - 2.0) }
        "e8" => { let m0 = (n / 2.0).floor(); 240.0 * 2f64.powf(-sig) * 1.2020569031595944  /* zeta(3) rounded UP (V2 finding, agy) */ * m0.powf(4.0 - sig) / (sig - 4.0) }
        // F49: r6(m) = 16 sum_{d|m} chi(m/d) d^2 - 4 sum_{d|m} chi(d) d^2 <= (16 + 4) m^2 sum_{e odd} e^-2 = (5 pi^2 / 2) m^2
        // (each sum is at most the sum of d^2 over the d with m/d odd, resp. d odd, and both are <= m^2 pi^2/8), and
        // sum_{m > N} m^{2-sig} <= N^{3-sig}/(sig-3) for sig > 3. 5 pi^2 / 2 = 24.674011... rounded up.
        // (V2, agy: for the second sum and m even, write m = 2^a m' with m' odd; the d that count divide m'.)
        "z6alt" => 24.67402 * n.powf(3.0 - sig) / (sig - 3.0),
        "wurtzite" => { let r = n.sqrt(); let h = 123f64.sqrt() / 2.0; // proven Voronoi covering radius sqrt(41/96)*sqrt(72), cell vol 216
            (r / (r - h)).powf(2.0 * sig) * 4.0 * PI * (r - h).powf(3.0 - 2.0 * sig) / (216.0 * (2.0 * sig - 3.0)) }
        "cuprite" => 2.0 * tail_z3(sig, n),
        "perovA" | "perovB" | "perovO" => 4.0 * tail_z3(sig, n),
        _ => tail_z3(sig, n),
    }
}
fn tail_z3(sig: f64, n: f64) -> f64 { let r = n.sqrt(); let h = 3f64.sqrt() / 2.0;
    (r / (r - h)).powf(2.0 * sig) * 4.0 * PI * (r - h).powf(3.0 - 2.0 * sig) / (2.0 * sig - 3.0) }
struct P { w: Vec<f64>, k: Vec<Vec<f64>>, slack: f64 }
fn lower(p: &P, c: &[f64], h: &[f64]) -> f64 { // |Z(c)| - sup variation over box
    let (mut re, mut im, mut var) = (0.0, 0.0, 0.0);
    for (i, w) in p.w.iter().enumerate() { let ph: f64 = p.k[i].iter().zip(c).map(|(k, t)| k * t).sum();
        re += w * ph.cos(); im -= w * ph.sin(); var += w.abs() * p.k[i].iter().zip(h).map(|(k, hh)| k * hh).sum::<f64>(); }
    (re * re + im * im).sqrt() - var - p.slack }
/// Second-order bound (option `o2`). With u = conj Z(c)/|Z(c)|, |Z(c+d)| >= Re(u Z(c+d)) = |Z(c)| + sum_j g_j d_j + R,
/// g_j = Re(u dZ/dtheta_j)(c), |R| <= 1/2 sum_i |w_i| (K_i.h)^2 for |d_j| <= h_j. Valid for any unit u; the max with `lower` is taken.
fn lower2(p: &P, c: &[f64], h: &[f64]) -> f64 {
    let d = c.len(); let (mut re, mut im, mut q) = (0.0, 0.0, 0.0); let mut gre = vec![0.0; d]; let mut gim = vec![0.0; d];
    for (i, w) in p.w.iter().enumerate() { let ph: f64 = p.k[i].iter().zip(c).map(|(k, t)| k * t).sum(); let (cs, sn) = (ph.cos(), ph.sin());
        re += w * cs; im -= w * sn;
        for j in 0..d { let kj = p.k[i][j]; if kj != 0.0 { gre[j] -= w * kj * sn; gim[j] -= w * kj * cs; } } // d/dtheta_j of w e^{-i ph}
        let kh: f64 = p.k[i].iter().zip(h).map(|(k, hh)| k * hh).sum(); q += 0.5 * w.abs() * kh * kh; }
    let a = (re * re + im * im).sqrt(); let (ur, ui) = if a > 0.0 { (re / a, -im / a) } else { (1.0, 0.0) };
    let lin: f64 = (0..d).map(|j| (ur * gre[j] - ui * gim[j]).abs() * h[j]).sum();
    a - lin - q - p.slack }
/// Soundness check of `lower` and `lower2`: on random boxes the bound must not exceed min |Z| - slack over sampled points
/// (centre, corners of random sign patterns, random interior points). Deterministic LCG; prints worst margin; panics on violation.
fn selftest_o2() {
    let mut st: u64 = 0x2545F4914F6CDD1D; let mut rnd = move || { st ^= st << 13; st ^= st >> 7; st ^= st << 17; (st >> 11) as f64 / (1u64 << 53) as f64 };
    let (m, nn, s) = (50usize, 3000usize, 2.315f64); let co = coefs("cscl", nn); let pr = primes(m); let d = pr.len();
    let mut w = vec![]; let mut k = vec![];
    for n in 1..=nn { if co[n].abs() > 1e-9 { let mut v = vec![0.0; d]; let mut r = n; for (j, p) in pr.iter().enumerate() { while r % p == 0 { v[j] += 1.0; r /= p; } }
        if r == 1 { w.push(co[n] * (n as f64).powf(-s)); k.push(v); } } }
    let p = P { w, k, slack: 0.0 }; let (mut worst1, mut worst2, mut wins) = (f64::INFINITY, f64::INFINITY, 0usize);
    for trial in 0..400 { let c: Vec<f64> = (0..d).map(|_| (2.0 * rnd() - 1.0) * PI).collect(); let scale = [0.3, 0.05, 0.01, 0.002][trial % 4];
        let h: Vec<f64> = (0..d).map(|_| rnd() * scale).collect(); let b1 = lower(&p, &c, &h); let b2 = lower2(&p, &c, &h); if b2 > b1 { wins += 1; }
        let mut mn = f64::INFINITY;
        for _ in 0..300 { let x: Vec<f64> = (0..d).map(|j| c[j] + if rnd() < 0.5 { (2.0 * rnd() - 1.0) * h[j] } else if rnd() < 0.5 { h[j] } else { -h[j] }).collect();
            let v = lower(&p, &x, &vec![0.0; d]); if v < mn { mn = v; } }
        worst1 = worst1.min(mn - b1); worst2 = worst2.min(mn - b2);
        assert!(b1 <= mn + 1e-12 && b2 <= mn + 1e-12, "bound exceeds sampled minimum: trial {} b1={} b2={} min={}", trial, b1, b2, mn); }
    println!("selftest-o2 OK: 400 boxes x 300 points, terms={}, dim={}, min(sampled-b1)={:.3e}, min(sampled-b2)={:.3e}, o2 tighter on {} boxes", p.w.len(), d, worst1, worst2, wins);
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a[1] == "selftest-o2" { selftest_o2(); return; }
    let mat = &a[1]; let m: usize = a[2].parse().unwrap(); let nn: usize = a[3].parse().unwrap();
    let (lo, hi, st): (f64, f64, f64) = (a[4].parse().unwrap(), a[5].parse().unwrap(), a[6].parse().unwrap());
    let cap: usize = a.get(7).map(|s| s.parse().unwrap()).unwrap_or(3_000_000);
    let pad: f64 = a.get(8).map(|s| s.parse().unwrap()).unwrap_or(0.0); let cert_dir: Option<String> = a.get(9).cloned();
    let flags: Vec<&str> = a.iter().skip(10).map(|x| x.as_str()).collect(); let smooth = flags.contains(&"smooth"); let o2 = flags.contains(&"o2");
    let co = coefs(mat, nn); let pr = primes(m); let mut s = lo;
    while s <= hi + 1e-9 {
        let mut w = vec![]; let mut k = vec![];
        let lim = if smooth { nn } else { m };
        for n in 1..=lim { if co[n].abs() > 1e-9 {
            let mut v = vec![0.0; pr.len()]; let mut r = n; for (j, p) in pr.iter().enumerate() { while r % p == 0 { v[j] += 1.0; r /= p; } }
            if r != 1 { continue; }          // keep only M-smooth n (all n <= M are M-smooth, so the old mode is unchanged)
            w.push(co[n] * (n as f64).powf(-s)); k.push(v); } }
        let in_s = |n: usize| -> bool { if n <= m { return true; } if !smooth { return false; } let mut r = n; for p in pr.iter() { while r % p == 0 { r /= p; } } r == 1 };
        let mid: f64 = (1..=nn).filter(|&n| !in_s(n)).map(|n| co[n].abs() * (n as f64).powf(-s)).sum();
        let p = P { w, k, slack: mid + tail(mat, s, nn as f64) + 1e-7 + pad };
        let d = pr.len(); let mut stack = vec![(vec![PI; d], vec![PI; d], Vec::<u32>::new())]; let mut leaves: Vec<Vec<u32>> = vec![]; let (mut nodes, mut best_ub, mut open) = (0usize, f64::INFINITY, 0usize);
        // symmetry: Z(-theta)=conj Z(theta) so |Z| even: no reduction used (safe).
        while let Some((c, h, path)) = stack.pop() {
            nodes += 1; if nodes > cap { open = stack.len() + 1; break; }
            let lb = if o2 { lower(&p, &c, &h).max(lower2(&p, &c, &h)) } else { lower(&p, &c, &h) }; let ctr = lower(&p, &c, &vec![0.0; d]) + p.slack; if ctr < best_ub { best_ub = ctr; }
            if lb > 0.0 { leaves.push(path); continue; }
            // split dimension with largest effect
            let (mut bj, mut bv) = (0, -1.0); for j in 0..d { let e: f64 = p.w.iter().enumerate().map(|(i, w)| w.abs() * p.k[i][j]).sum::<f64>() * h[j]; if e > bv { bv = e; bj = j; } }
            if h[bj] < 1e-4 { open += 1; continue; }
            for sg in [-1.0, 1.0] { let mut c2 = c.clone(); let mut h2 = h.clone(); h2[bj] = h[bj] / 2.0; c2[bj] = c[bj] + sg * h2[bj]; let mut p2 = path.clone(); p2.push((bj as u32) * 2 + if sg > 0.0 { 1 } else { 0 }); stack.push((c2, h2, p2)); }
        }
        let verdict = if open == 0 && nodes <= cap { "CERT_NO_ZERO(f64)" } else { "UNDECIDED" };
        let vol: f64 = leaves.iter().map(|l| 0.5f64.powi(l.len() as i32)).sum();
        println!("{} sigma={:.4} {} nodes={} open={} min|Ztrunc| centre={:.4} slack={:.4} certified_volume={:.6}", mat, s, verdict, nodes, open, best_ub, p.slack, vol);
        if let (Some(dir), true) = (&cert_dir, open == 0 && nodes <= cap) {
            let body: Vec<String> = leaves.iter().map(|l| format!("[{}]", l.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(","))).collect();
            let js = format!("{{\"material\":\"{}\",\"M\":{},\"N\":{},\"sigma_search\":{},\"pad\":{},\"dim\":{},\"primes\":{:?},\"smooth\":{},\"o2\":{},\"leaves\":[{}]}}", mat, m, nn, s, pad, d, pr, smooth, o2, body.join(","));
            std::fs::write(format!("{}/cert_{}_{:.4}.json", dir, mat, s), js).unwrap();
        }
        s += st;
    }
}
