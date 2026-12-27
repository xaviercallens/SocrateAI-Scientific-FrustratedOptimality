// Article 2, step 3: controls S1-S6 and predictions D1-D3 of PREREG_STEP3.md, in Rust only, exact. Written with AI assistance.
// Usage: analyse <orders.txt> <rows.txt> <leech_row.txt>     (orders.txt: "name | order | h" per lattice)
// Eigenvalues: a claimed integer eigenvalue x is accepted when det(N - x) = 0 modulo 12 primes near 2^61 whose product
// exceeds twice the Hadamard bound of the determinant (< 2^648): the determinant is then exactly 0.
use std::collections::HashMap;
const N: usize = 24;
fn mulmod(a: u64, b: u64, p: u64) -> u64 { ((a as u128 * b as u128) % p as u128) as u64 }
fn powmod(mut a: u64, mut e: u64, p: u64) -> u64 { let mut r = 1; a %= p; while e > 0 { if e & 1 == 1 { r = mulmod(r, a, p); } a = mulmod(a, a, p); e >>= 1; } r }
fn is_prime(n: u64) -> bool {       // Miller-Rabin with the first 12 primes as bases: deterministic below 3.3e24
    if n < 2 { return false; }
    for q in [2u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37] { if n % q == 0 { return n == q; } }
    let (mut d, mut s) = (n - 1, 0); while d % 2 == 0 { d /= 2; s += 1; }
    'a: for a in [2u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37] {
        let mut x = powmod(a, d, n); if x == 1 || x == n - 1 { continue; }
        for _ in 0..s - 1 { x = mulmod(x, x, n); if x == n - 1 { continue 'a; } }
        return false;
    }
    true
}
fn det_mod(m: &[[i64; N]; N], lam: i64, p: u64) -> u64 {
    let mut a = [[0u64; N]; N];
    for i in 0..N { for j in 0..N { let v = m[i][j] as i128 - if i == j { lam as i128 } else { 0 }; a[i][j] = v.rem_euclid(p as i128) as u64; } }
    let mut det = 1u64;
    for c in 0..N {
        let Some(r) = (c..N).find(|&r| a[r][c] != 0) else { return 0 };
        if r != c { a.swap(r, c); det = p - det; }
        det = mulmod(det, a[c][c], p); let inv = powmod(a[c][c], p - 2, p);
        for r2 in c + 1..N { let f = mulmod(a[r2][c], inv, p); if f != 0 { for k in c..N { a[r2][k] = (a[r2][k] + p - mulmod(f, a[c][k], p)) % p; } } }
    }
    det
}
fn spectrum_ok(m: &[[i64; N]; N], cl: &[i64], primes: &[u64]) -> bool { cl.iter().all(|&l| primes.iter().all(|&p| det_mod(m, l, p) == 0)) }
fn ranks(x: &[f64]) -> Vec<f64> {
    let mut s: Vec<usize> = (0..x.len()).collect(); s.sort_by(|&a, &b| x[a].partial_cmp(&x[b]).unwrap());
    let mut r = vec![0.0; x.len()]; let mut k = 0;
    while k < s.len() { let mut e = k; while e + 1 < s.len() && x[s[e + 1]] == x[s[k]] { e += 1; } for t in k..=e { r[s[t]] = (k + e) as f64 / 2.0 + 1.0; } k = e + 1; }
    r
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let norm = |s: &str| { let mut t: Vec<&str> = s.split_whitespace().collect(); t.sort(); t.join(" ") };
    let (mut names, mut ord, mut h) = (Vec::new(), Vec::new(), Vec::new());
    for l in std::fs::read_to_string(&a[1]).unwrap().lines() { let f: Vec<&str> = l.split('|').map(|x| x.trim()).collect(); names.push(norm(f[0])); ord.push(f[1].parse::<u128>().unwrap()); h.push(f[2].parse::<i64>().unwrap()); }
    assert!(names.len() == N);
    let idx: HashMap<String, usize> = names.iter().cloned().enumerate().map(|(i, n)| (n, i)).collect();
    let mut m = [[0i64; N]; N]; let mut seen = [false; N]; let mut fails = Vec::new();
    for file in [&a[2], &a[3]] { for l in std::fs::read_to_string(file).unwrap().lines() {
        let f: Vec<&str> = l.split('|').map(|x| x.trim()).collect();
        if f[1].starts_with("skipped") { continue; }
        let i = idx[&norm(f[0])]; assert!(!seen[i]); seen[i] = true;
        let entries = f.iter().find(|x| x.contains('=')).unwrap();
        for e in entries.split(';') { let kv: Vec<&str> = e.split('=').collect(); m[i][idx[&norm(kv[0])]] = kv[1].trim().parse().unwrap(); }
    } }
    let mut check = |name: &str, ok: bool, detail: String| { println!("[{}] {} {}", if ok { "PASS" } else { "FAIL" }, name, detail); if !ok { fails.push(name.to_string()); } };
    check("all 24 rows present (Leech row enumerated, not deduced)", seen.iter().all(|&x| x), String::new());
    let tot = (1i64 << 23) + (1 << 11) - 1;
    check("S1 every row adds up to 8390655", (0..N).all(|i| m[i].iter().sum::<i64>() == tot), "24 rows".into());
    let bad = (0..N).flat_map(|i| (0..N).map(move |j| (i, j))).filter(|&(i, j)| (m[i][j] as u128).checked_mul(ord[j]).unwrap() != (m[j][i] as u128).checked_mul(ord[i]).unwrap()).count();
    check("S2 mass symmetry on all 576 ordered pairs", bad == 0, format!("{} pairs fail", bad));
    let cl: [i64; N] = [8390655, 4192830, 2098332, 1049832, 533160, 519120, 268560, 244800, 145152, 126000, 99792, 91152, 89640, 69552, 51552, 45792, 35640, 21600, 17280, 5040, -7920, -16128, -48528, -98280];
    let mut primes = Vec::new(); let mut c = (1u64 << 61) - 1; while primes.len() < 12 { if is_prime(c) { primes.push(c); } c -= 2; }
    let bits: f64 = primes.iter().map(|&p| (p as f64).log2()).sum();
    let distinct = { let mut v = cl.to_vec(); v.sort(); v.dedup(); v.len() == N };
    check("S3 the 24 values of Chenevier-Lannes are the eigenvalues, exactly", distinct && bits > 650.0 && spectrum_ok(&m, &cl, &primes), format!("12 primes, product 2^{:.0} > 2^649; trace {} = sum {}", bits, (0..N).map(|i| m[i][i]).sum::<i64>(), cl.iter().sum::<i64>()));
    check("S3b a wrong value is rejected (4192831)", !primes.iter().all(|&p| det_mod(&m, 4192831, p) == 0), String::new());
    let v2: Vec<i64> = h.iter().map(|&x| 691 * x - 2730).collect();
    check("S4 eigenvector h - 2730/691 for 4192830", (0..N).all(|i| (0..N).map(|j| m[i][j] as i128 * v2[j] as i128).sum::<i128>() == 4192830i128 * v2[i] as i128), String::new());
    let adj: Vec<Vec<usize>> = (0..N).map(|i| (0..N).filter(|&j| j != i && m[i][j] > 0).collect()).collect();
    let dist = |s: usize| -> Vec<usize> { let mut d = vec![usize::MAX; N]; d[s] = 0; let mut q = vec![s]; let mut k = 0; while k < q.len() { let u = q[k]; k += 1; for &v in &adj[u] { if d[v] == usize::MAX { d[v] = d[u] + 1; q.push(v); } } } d };
    let (le, a1, a3) = (idx["none"], idx[&norm(&"A1 ".repeat(24))], idx[&norm(&"A3 ".repeat(8))]);
    let diam = (0..N).map(|i| *dist(i).iter().max().unwrap()).max().unwrap();
    check("S5 Leech adjacent to 24 A1 only; diameter 5", adj[le] == vec![a1] && diam == 5, format!("diameter {}; N(Leech, Leech) = {}, N(Leech, 24 A1) = {}", diam, m[le][le], m[le][a1]));
    let mut m2 = m; m2.swap(3, 7);
    check("S6 negative control: two rows swapped changes the spectrum", !spectrum_ok(&m2, &cl, &primes), String::new());
    let (da, dl) = (dist(a3), dist(le));
    println!("\n{:<28} {:>3} {:>8} {:>9}", "lattice", "h", "d(8 A3)", "d(Leech)");
    let mut o: Vec<usize> = (0..N).collect(); o.sort_by_key(|&i| (h[i], ord[i]));
    for &i in &o { println!("{:<28.28} {:>3} {:>8} {:>9}", names[i], h[i], da[i], dl[i]); }
    // D1: F = 1 - mu, mu proportional to 1/order, so F(L1) > F(L2) iff order(L1) > order(L2)
    let v1: Vec<(usize, usize)> = (0..N).flat_map(|i| (0..N).map(move |j| (i, j))).filter(|&(i, j)| da[i] < da[j] && ord[i] > ord[j]).collect();
    let rooted: Vec<usize> = (0..N).filter(|&i| i != le).collect();
    let (ra, rb) = (ranks(&rooted.iter().map(|&i| dl[i] as f64).collect::<Vec<_>>()), ranks(&rooted.iter().map(|&i| h[i] as f64).collect::<Vec<_>>()));
    let n = ra.len() as f64; let (ma, mb) = (ra.iter().sum::<f64>() / n, rb.iter().sum::<f64>() / n);
    let rho = ra.iter().zip(&rb).map(|(x, y)| (x - ma) * (y - mb)).sum::<f64>() / (ra.iter().map(|x| (x - ma).powi(2)).sum::<f64>() * rb.iter().map(|y| (y - mb).powi(2)).sum::<f64>()).sqrt();
    let depth = [0i64, 2, 3, 9, 10, 8, 12, 7, 13, 14, 16, 6, 18, 22, 25, 5, 30, 46, 4];     // deepest first (PREREG_STEP3, D3)
    let dep = |x: i64| depth.iter().position(|&y| y == x).unwrap();
    let v3 = rooted.iter().flat_map(|&i| rooted.iter().map(move |&j| (i, j))).filter(|&(i, j)| dl[i] < dl[j] && dep(h[i]) > dep(h[j])).count();
    println!("\nD1 (d to 8 A3 monotone in F): {} — {} violating pairs: {:?}", if v1.is_empty() { "held" } else { "refuted" }, v1.len(), v1.iter().map(|&(i, j)| format!("{} / {}", names[i], names[j])).collect::<Vec<_>>());
    println!("D2 (Spearman(d_Leech, h) >= 0.8): {} — rho = {:.4}", if rho >= 0.8 { "held" } else { "refuted" }, rho);
    println!("D3 (depth monotone in d_Leech): {} — {} violating pairs", if v3 == 0 { "held" } else { "refuted" }, v3);
    println!("CONTROLS: {}", if fails.is_empty() { "ALL PASS".to_string() } else { format!("FAILED {:?}", fails) });
    std::process::exit(if fails.is_empty() { 0 } else { 1 });
}
