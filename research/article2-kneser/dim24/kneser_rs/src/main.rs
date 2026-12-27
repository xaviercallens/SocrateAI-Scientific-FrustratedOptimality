// Article 2, step 3, second implementation, in Rust only (no PARI): rows of the matrix of 2-neighbours of the Niemeier
// lattices. Written with AI assistance. Exact integer arithmetic for every decision; floating point only guides the
// lattice reduction and the search for short vectors, and every vector kept is checked exactly (norm 2).
// Group used for the orbits on L/2L: the Weyl group only (reflections in the simple roots found here).
// Input: text file, per lattice one line with the name then 24 lines of 24 integers. Usage: kneser24 <grams.txt> [name]
use std::collections::{BTreeMap, HashSet};
const N: usize = 24;
type M = [[i64; N]; N];
fn gs(g: &M, upto: usize, mu: &mut [[f64; N]; N], b: &mut [f64; N]) {
    let mut r = [[0f64; N]; N];        // only row `upto` is recomputed: the rows before it are still valid (see lll)
    for i in upto..=upto {
        for j in 0..i {
            let mut s = g[i][j] as f64;
            for k in 0..j { s -= mu[j][k] * r[i][k]; }
            r[i][j] = s; mu[i][j] = s / b[j];
        }
        let mut s = g[i][i] as f64;
        for k in 0..i { s -= mu[i][k] * r[i][k]; }
        b[i] = s;
    }
}
fn addrow(g: &mut M, t: &mut M, i: usize, j: usize, q: i64) {
    for c in 0..N { t[i][c] += q * t[j][c]; g[i][c] += q * g[j][c]; }
    for c in 0..N { g[c][i] += q * g[c][j]; }
}
fn lll(g: &mut M) -> M {
    let mut t = [[0i64; N]; N];
    for i in 0..N { t[i][i] = 1; }
    let (mut mu, mut b) = ([[0f64; N]; N], [0f64; N]);
    gs(g, 0, &mut mu, &mut b);
    let mut k = 1;
    while k < N {       // invariant: rows 0..k-1 of (mu, b) are up to date; a swap at k only spoils rows k-1 and above
        gs(g, k, &mut mu, &mut b);
        for j in (0..k).rev() {
            let q = mu[k][j].round() as i64;
            if q != 0 { addrow(g, &mut t, k, j, -q); let qf = q as f64; for i in 0..j { mu[k][i] -= qf * mu[j][i]; } mu[k][j] -= qf; }
        }
        gs(g, k, &mut mu, &mut b);
        for j in 0..k { assert!(mu[k][j].abs() < 0.75, "size reduction lost precision"); }
        if b[k] >= (0.99 - mu[k][k - 1] * mu[k][k - 1]) * b[k - 1] { k += 1; } else {
            g.swap(k, k - 1); t.swap(k, k - 1);
            for c in 0..N { let x = g[c][k]; g[c][k] = g[c][k - 1]; g[c][k - 1] = x; }
            if k == 1 { gs(g, 0, &mut mu, &mut b); }
            k = if k > 1 { k - 1 } else { 1 };
        }
    }
    t
}
fn dot(g: &M, x: &[i64; N], y: &[i64; N]) -> i64 {
    let mut s = 0; for i in 0..N { if x[i] != 0 { let mut u = 0; for j in 0..N { u += g[i][j] * y[j]; } s += x[i] * u; } } s
}
fn rec(i: usize, q: &[[f64; N]; N], x: &mut [i64; N], rem: f64, g: &M, out: &mut Vec<[i64; N]>) {
    let mut u = 0f64;
    for j in i + 1..N { u += q[i][j] * x[j] as f64; }
    let z = (rem / q[i][i]).max(0.0).sqrt();
    let (lo, hi) = ((-z - u).ceil() as i64, (z - u).floor() as i64);
    for v in lo..=hi {
        x[i] = v;
        let d = v as f64 + u; let r2 = rem - q[i][i] * d * d;
        if i == 0 {
            if dot(g, x, x) == 2 { let f = x.iter().rev().find(|&&c| c != 0).unwrap(); if *f > 0 { out.push(*x); } }
        } else { rec(i - 1, q, x, r2, g, out); }
    }
    x[i] = 0;
}
/// vectors d = v mod 2 (coordinatewise) with d.G.d = 8, one of each pair +-d: d/2 runs over the roots of the 2-neighbour
/// of a rootless lattice L defined by the class of v (the roots of the neighbour are the u/2, u in v + 2L of norm 8)
fn rec2(i: usize, q: &[[f64; N]; N], par: &[i64; N], d: &mut [i64; N], rem: f64, g: &M, out: &mut Vec<[i64; N]>) {
    let mut u = 0f64;
    for j in i + 1..N { u += q[i][j] * d[j] as f64; }
    let z = (rem / q[i][i]).max(0.0).sqrt();
    let mut v = (-z - u).ceil() as i64; let hi = (z - u).floor() as i64;
    if v.rem_euclid(2) != par[i] { v += 1; }
    while v <= hi {
        d[i] = v; let e = v as f64 + u; let r2 = rem - q[i][i] * e * e;
        if i == 0 {
            if dot(g, d, d) == 8 { let f = d.iter().rev().find(|&&c| c != 0).unwrap(); if *f > 0 { out.push(*d); } }
        } else { rec2(i - 1, q, par, d, r2, g, out); }
        v += 2;
    }
    d[i] = 0;
}
/// all vectors of norm 8 (one of each pair): adds 1 to the counter of the class mod 2 of each; returns their number
fn rec3(i: usize, q: &[[f64; N]; N], x: &mut [i64; N], rem: f64, g: &M, cnt: &mut [u8], t0: &std::time::Instant) -> u64 {
    let mut u = 0f64;
    for j in i + 1..N { u += q[i][j] * x[j] as f64; }
    let z = (rem / q[i][i]).max(0.0).sqrt();
    let (lo, hi) = ((-z - u).ceil() as i64, (z - u).floor() as i64);
    let mut n = 0u64;
    for v in lo..=hi {
        x[i] = v;
        let d = v as f64 + u; let r2 = rem - q[i][i] * d * d;
        if i == 0 {
            if r2 < 1e-3 && dot(g, x, x) == 8 {
                let f = x.iter().rev().find(|&&c| c != 0).unwrap();
                if *f > 0 { let mut c = 0usize; for k in 0..N { if x[k].rem_euclid(2) == 1 { c |= 1 << k; } } cnt[c] += 1; n += 1; }
            }
        } else { n += rec3(i - 1, q, x, r2, g, cnt, t0); }
        if i == N - 3 { eprintln!("   x23 = {}, x22 = {}, x21 = {}: {} vectors so far in this branch, {:.0} s", x[N - 1], x[N - 2], v, n, t0.elapsed().as_secs_f64()); }
    }
    x[i] = 0;
    n
}
fn chol(g: &M) -> [[f64; N]; N] {
    let mut q = [[0f64; N]; N];
    for i in 0..N { for j in i..N { q[i][j] = g[i][j] as f64; } }
    for i in 0..N {
        for j in i + 1..N { q[j][i] = q[i][j]; q[i][j] /= q[i][i]; }
        for k in i + 1..N { for l in k..N { q[k][l] -= q[k][i] * q[i][l]; } }
    }
    q
}
/// half of the roots (norm 2) of the lattice with reduced Gram matrix g, one of each pair +-r
fn roots(g: &M) -> Vec<[i64; N]> {
    let mut q = [[0f64; N]; N];
    for i in 0..N { for j in i..N { q[i][j] = g[i][j] as f64; } }
    for i in 0..N {
        for j in i + 1..N { q[j][i] = q[i][j]; q[i][j] /= q[i][i]; }
        for k in i + 1..N { for l in k..N { q[k][l] -= q[k][i] * q[i][l]; } }
    }
    let mut out = Vec::new(); let mut x = [0i64; N];
    rec(N - 1, &q, &mut x, 2.0 + 1e-6, g, &mut out);
    out
}
/// name of the root system from half of the roots: components, and for each its size and Coxeter number
fn rootsys(g: &M, r: &[[i64; N]]) -> String { rootsys_scaled(g, r, 1) }
/// same, the vectors being given multiplied by 2 when scale = 4 (inner products are then 4 times too large)
fn rootsys_scaled(g: &M, r: &[[i64; N]], scale: i64) -> String {
    let m = r.len();
    if m == 0 { return "none".into(); }
    let gr: Vec<[i64; N]> = r.iter().map(|x| { let mut y = [0i64; N]; for i in 0..N { for j in 0..N { y[i] += g[i][j] * x[j]; } } y }).collect();
    let mut comp = vec![usize::MAX; m]; let mut names = Vec::new();
    let ip = |a: usize, b: usize| -> i64 { let mut s = 0; for i in 0..N { s += r[a][i] * gr[b][i]; } s };
    for s in 0..m {
        if comp[s] != usize::MAX { continue; }
        let mut stack = vec![s]; comp[s] = s; let mut size = 0usize; let mut deg = 0;
        while let Some(a) = stack.pop() {
            size += 1;
            for b in 0..m {
                if b == a { continue; }
                let v4 = ip(a, b); assert!(v4 % scale == 0); let v = v4 / scale;
                assert!(v.abs() <= 1, "two roots with inner product {}", v);
                if v != 0 { if a == s { deg += 1; } if comp[b] == usize::MAX { comp[b] = s; stack.push(b); } }
            }
        }
        let (cnt, h) = (2 * size, (deg + 4) / 2);       // deg = 2h - 4 roots at inner product 1 with a given root
        assert!(deg % 2 == 0 && cnt % h == 0);
        let rk = cnt / h;
        let nm = if h == rk + 1 { format!("A{}", rk) } else if rk >= 4 && h == 2 * rk - 2 { format!("D{}", rk) }
                 else if (cnt, h) == (72, 12) { "E6".into() } else if (cnt, h) == (126, 18) { "E7".into() }
                 else if (cnt, h) == (240, 30) { "E8".into() } else { panic!("unknown component {} roots, h = {}", cnt, h) };
        names.push((nm.clone(), rk));
    }
    assert!(names.iter().map(|x| x.1).sum::<usize>() == N, "root system of rank < 24: {:?}", names);
    let mut v: Vec<String> = names.into_iter().map(|x| x.0).collect(); v.sort(); v.join(" ")
}
fn find(p: &mut [u32], mut x: u32) -> u32 { while p[x as usize] != x { let gp = p[p[x as usize] as usize]; p[x as usize] = gp; x = gp; } x }
fn neighbour_name(g: &M, c: u32) -> String {
    let mut v = [0i64; N]; for i in 0..N { v[i] = (c >> i & 1) as i64; }
    let mut gc = [0i64; N]; for i in 0..N { for k in 0..N { gc[i] += g[i][k] * v[k]; } }
    let nrm = dot(g, &v, &v); assert!(nrm % 4 == 0);
    let j = (0..N).find(|&i| gc[i] % 2 != 0).expect("class in 2L");
    if nrm % 8 != 0 { v[j] += 2; }
    assert!(dot(g, &v, &v) % 8 == 0);
    let odd = |k: usize| gc[k].rem_euclid(2) == 1;
    // basis of L_c = {x : x.G.c even}, in doubled coordinates: 2e_k (+ 2e_j if (Gc)_k odd) for k != j, and 4e_j
    let mut b = [[0i64; N]; N];
    for k in 0..N { if k == j { b[k][j] = 4; } else { b[k][k] = 2; if odd(k) { b[k][j] = 2; } } }
    // coefficients of v on that basis, mod 2; w = sum of the basis vectors with odd coefficient; N = L_c + Z w/2
    let mut co = [0i64; N]; let mut s = 0;
    for k in 0..N { if k != j { co[k] = v[k].rem_euclid(2); if odd(k) { s += v[k]; } } }
    assert!((v[j] - s) % 2 == 0); co[j] = ((v[j] - s) / 2).rem_euclid(2);
    let kk = (0..N).find(|&k| co[k] == 1).expect("v in 2 L_c");
    let mut w = [0i64; N];
    for k in 0..N { if co[k] == 1 { for i in 0..N { w[i] += b[k][i]; } } }
    for i in 0..N { assert!(w[i] % 2 == 0); b[kk][i] = w[i] / 2; }
    let mut gn = [[0i64; N]; N];
    for a in 0..N { for bb in a..N { let d = dot(g, &b[a], &b[bb]); assert!(d % 4 == 0); gn[a][bb] = d / 4; gn[bb][a] = d / 4; } assert!(gn[a][a] % 2 == 0 && gn[a][a] > 0); }
    lll(&mut gn);
    rootsys(&gn, &roots(&gn))
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let txt = std::fs::read_to_string(&a[1]).unwrap(); let mut it = txt.lines();
    while let Some(name) = it.next() {
        let mut g = [[0i64; N]; N];
        for i in 0..N { let row: Vec<i64> = it.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect(); assert!(row.len() == N); for j in 0..N { g[i][j] = row[j]; } }
        if a.len() > 2 && a[2] != name { continue; }
        let t0 = std::time::Instant::now();
        let mut gred = g; let t = lll(&mut gred);
        let half = roots(&gred);
        let own = rootsys(&gred, &half);
        let mut toks: Vec<&str> = name.split_whitespace().collect(); toks.sort();
        assert!(own == toks.join(" "), "input lattice {} identified as {}", name, own);
        if half.is_empty() {
            // no roots, no reflections: direct enumeration of the isotropic classes in [lo, hi), no group used
            if a.len() == 4 && a[3] == "global" {
                // Rootless lattice of minimum 4, all classes at once. Lemma (uses only min L = 4): two vectors u, u' of norm 8
                // in the same class mod 2L, u' != +-u, are orthogonal [(u-u')/2 and (u+u')/2 are non-zero vectors of L, so
                // 16 - 2 u.u' >= 16 and 16 + 2 u.u' >= 16]. The roots u/2 of the neighbour are therefore pairwise orthogonal:
                // its root system is k A1, k = number of pairs +-u of norm 8 in the class. k = 0: no roots.
                assert!(dot(&gred, &{ let mut e = [0i64; N]; e[0] = 1; e }, &{ let mut e = [0i64; N]; e[0] = 1; e }) >= 4);
                let mut x = [0i64; N]; let mut none: Vec<[i64; N]> = Vec::new();
                rec(N - 1, &chol(&gred), &mut x, 2.0 + 1e-6, &gred, &mut none); assert!(none.is_empty());
                let mut cnt = vec![0u8; 1 << N]; let qc = chol(&gred);
                let total = rec3(N - 1, &qc, &mut x, 8.0 + 1e-6, &gred, &mut cnt, &t0);
                let mut row: BTreeMap<String, u64> = BTreeMap::new(); let mut iso = 0u64;
                for c in 1..(1u32 << N) {
                    let mut v = [0i64; N]; for i in 0..N { v[i] = (c >> i & 1) as i64; }
                    if dot(&gred, &v, &v) % 4 != 0 { assert!(cnt[c as usize] == 0); continue; }
                    iso += 1; let k = cnt[c as usize] as usize;
                    assert!(k == 0 || k == N, "class with {} pairs of norm 8", k);
                    *row.entry(if k == 0 { "none".to_string() } else { vec!["A1"; k].join(" ") }).or_insert(0) += 1;
                }
                assert!(iso == 8_390_655);
                let s: Vec<String> = row.iter().map(|(k, v)| format!("{}={}", k, v)).collect();
                println!("{} | global: {} pairs of norm 8 | {} | {:.0} s", name, total, s.join("; "), t0.elapsed().as_secs_f64());
                continue;
            }
            if a.len() < 5 { println!("{} | skipped: no roots (give `global`, or a range of classes to enumerate directly)", name); continue; }
            let (lo, hi): (u32, u32) = (a[3].parse().unwrap(), a[4].parse().unwrap());
            let mut row: BTreeMap<String, u64> = BTreeMap::new(); let mut iso = 0u64; let qc = chol(&gred);
            let slow = a.len() > 5;                     // any 6th argument: the general (slow) neighbour construction
            for c in lo.max(1)..hi {                    // classes written in the reduced basis (same lattice, same total)
                let mut v = [0i64; N]; for i in 0..N { v[i] = (c >> i & 1) as i64; }
                if dot(&gred, &v, &v) % 4 != 0 { continue; }
                iso += 1;
                let nm = if slow { neighbour_name(&gred, c) } else {
                    let mut out = Vec::new(); let mut d = [0i64; N];
                    rec2(N - 1, &qc, &v, &mut d, 8.0 + 1e-6, &gred, &mut out);
                    rootsys_scaled(&gred, &out, 4) };
                *row.entry(nm).or_insert(0) += 1;
                if iso % 500000 == 0 { eprintln!("   class {} of [{}, {}), {:.0} s", c, lo, hi, t0.elapsed().as_secs_f64()); }
            }
            let s: Vec<String> = row.iter().map(|(k, v)| format!("{}={}", k, v)).collect();
            println!("{} | direct range {} {} | isotropic {} | {} | {:.0} s", name, lo, hi, iso, s.join("; "), t0.elapsed().as_secs_f64());
            continue;
        }
        // roots in the original coordinates, positive ones for a generic functional, simple = not a sum of two positive
        let orig: Vec<[i64; N]> = half.iter().map(|y| { let mut x = [0i64; N]; for i in 0..N { for c in 0..N { x[c] += y[i] * t[i][c]; } } x }).collect();
        let f: Vec<i64> = (0..N).map(|i| 1_000_003 + 7919 * (i as i64) * (i as i64) + 104_729 * (i as i64)).collect();
        let pos: Vec<[i64; N]> = orig.iter().map(|x| { let mut gx = [0i64; N]; for i in 0..N { for k in 0..N { gx[i] += g[i][k] * x[k]; } }
            let v: i64 = (0..N).map(|i| f[i] * gx[i]).sum(); assert!(v != 0); if v > 0 { *x } else { let mut y = *x; for c in y.iter_mut() { *c = -*c; } y } }).collect();
        let set: HashSet<[i64; N]> = pos.iter().cloned().collect(); let mut sums: HashSet<[i64; N]> = HashSet::new();
        for x in &pos { for y in &pos { let mut z = [0i64; N]; for i in 0..N { z[i] = x[i] + y[i]; } if set.contains(&z) { sums.insert(z); } } }
        let simple: Vec<[i64; N]> = pos.iter().filter(|x| !sums.contains(*x)).cloned().collect();
        assert!(simple.len() == N, "{} simple roots", simple.len());
        let gens: Vec<(u32, u32)> = simple.iter().map(|x| { assert!(dot(&g, x, x) == 2);
            let mut m = 0u32; let mut fm = 0u32;
            for i in 0..N { if x[i].rem_euclid(2) == 1 { m |= 1 << i; } let mut gx = 0; for k in 0..N { gx += g[i][k] * x[k]; } if gx.rem_euclid(2) == 1 { fm |= 1 << i; } }
            (m, fm) }).collect();
        let n = 1usize << N; let mut p: Vec<u32> = (0..n as u32).collect();
        for c in 0..n as u32 { for &(m, fm) in &gens { if (c & fm).count_ones() % 2 == 1 { let (x, y) = (find(&mut p, c), find(&mut p, c ^ m)); if x != y { if x < y { p[y as usize] = x; } else { p[x as usize] = y; } } } } }
        let d: u32 = (0..N).filter(|&i| (g[i][i] / 2) % 2 != 0).map(|i| 1u32 << i).sum();
        let u: Vec<u32> = (0..N).map(|i| (i + 1..N).filter(|&j| g[i][j].rem_euclid(2) == 1).map(|j| 1u32 << j).sum()).collect();
        let mut size = vec![0u32; n]; let mut iso = 0u64;
        for c in 1..n as u32 {
            let mut hh = (c & d).count_ones(); let mut mm = c;
            while mm != 0 { let i = mm.trailing_zeros() as usize; hh += (c & u[i]).count_ones(); mm &= mm - 1; }
            if hh % 2 == 0 { let r = find(&mut p, c); size[r as usize] += 1; iso += 1; }
        }
        assert!(iso == 8_390_655, "isotropic classes {}", iso);
        let reps: Vec<u32> = (1..n as u32).filter(|&c| size[c as usize] > 0).collect();
        eprintln!("{}: {} half roots, {} Weyl orbits of isotropic classes, {:.0} s", name, half.len(), reps.len(), t0.elapsed().as_secs_f64());
        let mut row: BTreeMap<String, u64> = BTreeMap::new();
        for (i, &c) in reps.iter().enumerate() {
            *row.entry(neighbour_name(&g, c)).or_insert(0) += size[c as usize] as u64;
            if i > 0 && i % 20000 == 0 { eprintln!("   {}/{} orbits, {:.0} s", i, reps.len(), t0.elapsed().as_secs_f64()); }
        }
        assert!(row.values().sum::<u64>() == 8_390_655);
        let s: Vec<String> = row.iter().map(|(k, v)| format!("{}={}", k, v)).collect();
        println!("{} | orbits {} | {} | {:.0} s", name, reps.len(), s.join("; "), t0.elapsed().as_secs_f64());
    }
}
