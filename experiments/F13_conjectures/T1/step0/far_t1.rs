// F12-H4 far-zone certificate: rigorous branch and bound over normalised reduced Gram matrices (g11 = 1).
// Interval arithmetic: f64, every operation rounded to nearest then widened by one ulp outward (next_down/next_up),
// the scheme of F11 interval.rs. exp is bounded below by (1 + x/2^20)^(2^20); cube roots are checked by cubing.
// Coverage is by construction: depth-first bisection of the root box, a box is either certified or split.
// usage: far A0 ZTAU ZPERP EPS_UPPER MAXBOX [sample.bin SAMPLE_EVERY]
use std::io::Write;
use std::ops::{Add, Mul, Sub};

fn dn(x: f64) -> f64 { x.next_down() }
fn up(x: f64) -> f64 { x.next_up() }

#[derive(Clone, Copy, Debug)]
struct I { lo: f64, hi: f64 }
impl I {
    fn pt(x: f64) -> I { I { lo: x, hi: x } }
    fn amax(self) -> f64 { self.lo.abs().max(self.hi.abs()) }
    fn sq(self) -> I { self * self }
}
impl Add for I { type Output = I; fn add(self, o: I) -> I { I { lo: dn(self.lo + o.lo), hi: up(self.hi + o.hi) } } }
impl Sub for I { type Output = I; fn sub(self, o: I) -> I { I { lo: dn(self.lo - o.hi), hi: up(self.hi - o.lo) } } }
impl Mul for I {
    type Output = I;
    fn mul(self, o: I) -> I {
        let (a, b, c, d) = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi);
        I { lo: dn(a.min(b).min(c.min(d))), hi: up(a.max(b).max(c.max(d))) }
    }
}
impl Mul<f64> for I { type Output = I; fn mul(self, o: f64) -> I { self * I::pt(o) } }
impl Add<f64> for I { type Output = I; fn add(self, o: f64) -> I { self + I::pt(o) } }
impl Sub<f64> for I { type Output = I; fn sub(self, o: f64) -> I { self - I::pt(o) } }

fn wide(x: f64, k: usize) -> I { let (mut lo, mut hi) = (x, x); for _ in 0..k { lo = dn(lo); hi = up(hi); } I { lo, hi } }

fn exp_lower(x: f64) -> f64 {
    // (1 + x/n)^n <= e^x for x > -n, n = 2^20; x / 2^20 is exact
    if x < -700.0 { return 0.0; }
    let mut y = dn(1.0 + x / 1048576.0);
    assert!(y > 0.5);
    for _ in 0..20 { y = dn(y * y); }
    y
}

// det and adjugate entries (A00, A11, A22, A01, A02, A12) of [[1,g12,g13],[g12,g22,g23],[g13,g23,g33]]
fn det_adj(g: &[I; 5]) -> (I, [I; 6]) {
    let (g22, g33, g12, g13, g23) = (g[0], g[1], g[2], g[3], g[4]);
    let d = g22 * g33 + (g12 * g13 * g23) * 2.0 - g23.sq() - g22 * g13.sq() - g33 * g12.sq();
    let a = [g22 * g33 - g23.sq(), g33 - g13.sq(), g22 - g12.sq(), g13 * g23 - g12 * g33, g12 * g23 - g13 * g22, g12 * g13 - g23];
    (d, a)
}

struct Chart { g0: [f64; 5], cd: [[[I; 3]; 3]; 3], co: [[[I; 3]; 3]; 3] } // cd[i][j][a], co[i][j][ab] ab = (01,02,12)

struct Ctx { n0: I, t0: I, cm_hi: f64, eps_up: f64, scale_hi: [f64; 5], zbox: [f64; 5], vp: Vec<[f64; 3]>, vd1: Vec<[f64; 3]>, vd2: Vec<[f64; 3]>, charts: Vec<Chart> }

fn vecs(n: i32) -> Vec<[i32; 3]> {
    fn gcd(a: i32, b: i32) -> i32 { if b == 0 { a.abs() } else { gcd(b, a % b) } }
    let mut out = vec![];
    for a in -n..=n { for b in -n..=n { for c in -n..=n {
        if (a, b, c) == (0, 0, 0) { continue; }
        let first = if a != 0 { a } else if b != 0 { b } else { c };
        if first < 0 || gcd(gcd(a, b), c) != 1 { continue; }
        out.push([a, b, c]);
    } } }
    out
}

fn passes(q: &mut Vec<f64>, cx: &Ctx) -> bool {
    q.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let mut tot = 0.0;
    for &qj in q.iter().take(8) {
        let e = dn(cx.n0.lo - qj);
        let x = if e >= 0.0 { dn(cx.t0.lo * e) } else { dn(cx.t0.hi * e) };
        tot = dn(tot + exp_lower(x));
    }
    if std::env::var("F13_DEBUG").is_ok() { eprintln!("passes: q(8 smallest) {:?} tot/8 {:e}", &q[..q.len().min(8)], tot * 0.125); }
    dn(tot * 0.125) > up(up(1.0 + cx.eps_up) * (1.0 + 1e-12))
}

// 1 infeasible, 2 far criterion, 3 inside the near zone of an mcc chart, 0 undecided
fn eval(lo: &[f64; 5], hi: &[f64; 5], cx: &Ctx) -> u8 {
    let g: [I; 5] = std::array::from_fn(|i| I { lo: lo[i], hi: hi[i] });
    let (g22, g33, g12, g13, g23) = (g[0], g[1], g[2], g[3], g[4]);
    let (d, a) = det_adj(&g);
    // necessary conditions for a Minkowski-reduced form with g11 = 1, g12 >= 0, g13 >= 0
    if g33.hi < g22.lo { return 1; }
    let g23min = if g23.lo <= 0.0 && g23.hi >= 0.0 { 0.0 } else { g23.lo.abs().min(g23.hi.abs()) };
    if g23min > g22.hi * 0.5 { return 1; }
    if dn(g22.lo * g33.lo) > up(cx.cm_hi * d.hi) { return 1; }
    for s1 in [1.0, -1.0] { for s2 in [1.0, -1.0] {
        let m3 = g22 + g13 * (2.0 * s1) + g23 * (2.0 * s2) + g12 * (2.0 * s1 * s2) + 1.0;
        if m3.hi < 0.0 { return 1; }
    } }
    // mean-value forms
    let c: [f64; 5] = std::array::from_fn(|i| 0.5 * (lo[i] + hi[i]));
    let dl: [f64; 5] = std::array::from_fn(|i| up((hi[i] - c[i]).max(c[i] - lo[i])));
    let gc: [I; 5] = std::array::from_fn(|i| I::pt(c[i]));
    let (dc, ac) = det_adj(&gc);
    let mut slack = up(a[1].amax() * dl[0]);
    slack = up(slack + up(a[2].amax() * dl[1]));
    slack = up(slack + up(2.0 * a[3].amax() * dl[2]));
    slack = up(slack + up(2.0 * a[4].amax() * dl[3]));
    slack = up(slack + up(2.0 * a[5].amax() * dl[4]));
    let dlo = d.lo.max(dn(dc.lo - slack));
    if dlo <= 1e-3 { return 0; }
    let mut cb = dlo.cbrt() * (1.0 - 1e-14);
    while up(up(cb * cb) * cb) > dlo { cb *= 1.0 - 1e-12; }
    let cb2 = dn(cb * cb);
    let mut q: Vec<f64> = Vec::with_capacity(80);
    for v in &cx.vp {
        let num = I::pt(v[0] * v[0]) + g22 * (v[1] * v[1]) + g33 * (v[2] * v[2]) + g12 * (2.0 * v[0] * v[1]) + g13 * (2.0 * v[0] * v[2]) + g23 * (2.0 * v[1] * v[2]);
        q.push(up(num.hi / cb));
    }
    let dual = |w: &[f64; 3]| -> f64 {
        let (w1, w2, w3) = (w[0], w[1], w[2]);
        let pc = ac[0] * (w1 * w1) + ac[1] * (w2 * w2) + ac[2] * (w3 * w3) + ac[3] * (2.0 * w1 * w2) + ac[4] * (2.0 * w1 * w3) + ac[5] * (2.0 * w2 * w3);
        let gr = [g33 * (w1 * w1) + (w3 * w3) - g13 * (2.0 * w1 * w3),
                  g22 * (w1 * w1) + (w2 * w2) - g12 * (2.0 * w1 * w2),
                  g12 * (-2.0 * w3 * w3) - g33 * (2.0 * w1 * w2) + g23 * (2.0 * w1 * w3) + g13 * (2.0 * w2 * w3),
                  g13 * (-2.0 * w2 * w2) + g23 * (2.0 * w1 * w2) - g22 * (2.0 * w1 * w3) + g12 * (2.0 * w2 * w3),
                  g23 * (-2.0 * w1 * w1) + g13 * (2.0 * w1 * w2) + g12 * (2.0 * w1 * w3) - (2.0 * w2 * w3)];
        let mut nh = pc.hi;
        for i in 0..5 { nh = up(nh + up(gr[i].amax() * dl[i])); }
        up(nh / cb2)
    };
    for w in &cx.vd1 { q.push(dual(w)); }
    let mut q1 = q.clone();
    if passes(&mut q1, cx) { return 2; }
    for w in &cx.vd2 { q.push(dual(w)); }
    if passes(&mut q, cx) { return 2; }
    // near-zone charts: K = N0 C G C^T - I, S = log(I+K) - trace part, |S - K0| entrywise <= rem
    let gm = [I::pt(1.0), g22, g33];
    let go = [g12, g13, g23];
    for ch in &cx.charts {
        if (0..5).any(|i| (c[i] - ch.g0[i]).abs() > 0.25) { continue; }
        let mut k = [[I::pt(0.0); 3]; 3];
        let mut k2 = 0.0;
        for i in 0..3 { for j in i..3 {
            let mut s = I::pt(0.0);
            for m in 0..3 { s = s + ch.cd[i][j][m] * gm[m] + ch.co[i][j][m] * go[m]; }
            k[i][j] = cx.n0 * s - (if i == j { 1.0 } else { 0.0 });
            let am = k[i][j].amax();
            k2 = up(k2 + up(am * am) * (if i == j { 1.0 } else { 2.0 }));
        } }
        let kk = up(k2.sqrt());
        if kk >= 0.5 { continue; }
        let rem = up(up(kk * kk) / dn(2.0 * dn(1.0 - kk)));
        let cm = [up(up((k[2][2] * 2.0 - k[0][0] - k[1][1]).amax() / 3.0) + rem),
                  up((k[0][0] - k[1][1]).amax() + 2.0 * rem),
                  up(k[0][1].amax() + rem), up(k[0][2].amax() + rem), up(k[1][2].amax() + rem)];
        if (0..5).all(|i| up(up(cx.t0.hi * cx.scale_hi[i]) * cm[i]) <= cx.zbox[i]) { return 3; }
    }
    0
}

fn main() {
    if std::env::args().nth(1).as_deref() == Some("ivdump") { ivdump(); return; }
    if std::env::args().nth(1).as_deref() == Some("evalbox") { evalbox(); return; }
    let args: Vec<String> = std::env::args().collect();
    let a0: f64 = args[1].parse().unwrap();
    let zt: f64 = args[2].parse().unwrap();
    let zp: f64 = args[3].parse().unwrap();
    let eps_up: f64 = args[4].parse().unwrap();
    let maxbox: u64 = args[5].parse::<f64>().unwrap() as u64;
    let mut sample = if args.len() > 7 { Some((std::io::BufWriter::new(std::fs::File::create(&args[6]).unwrap()), args[7].parse::<u64>().unwrap())) } else { None };
    assert!(a0 == a0.round());
    // constants with checked enclosures
    let sq2 = wide(2f64.sqrt(), 2); assert!(up(sq2.lo * sq2.lo) < 2.0 && dn(sq2.hi * sq2.hi) > 2.0);
    let n0 = (sq2 + 1.0) * 0.5;
    let pi = wide(std::f64::consts::PI, 1);                       // the f64 constant is the float nearest to pi
    let r4 = wide(0.5f64.sqrt().sqrt(), 4);                       // 2^(-1/4) = 1/a
    assert!(up(up(up(r4.lo * r4.lo)).powi(2)) < 0.5 && dn(dn(dn(r4.hi * r4.hi)).powi(2)) > 0.5);
    let r2 = wide(0.5f64.sqrt(), 2); assert!(up(r2.lo * r2.lo) < 0.5 && dn(r2.hi * r2.hi) > 0.5);   // 2^(-1/2) = 1/c
    let cm_hi = up(36.0 / dn(pi.lo * pi.lo));
    let p = (I::pt(2.0) - sq2) * 0.25;
    let scale_hi = [p.hi, (sq2 * 0.25).hi, (sq2 * 0.5).hi, r4.hi, r4.hi];
    let t0 = pi * a0;
    // charts: bases of mcc made of minimal vectors; coordinates in the basis B0 = (a,0,0),(0,a,0),(a/2,a/2,c/2)
    let (af, cf) = (2f64.powf(0.25), 2f64.sqrt());
    let b0 = [[af, 0.0, 0.0], [0.0, af, 0.0], [af / 2.0, af / 2.0, cf / 2.0]];
    let n0f = (1.0 + 2f64.sqrt()) / 2.0;
    let mut mv: Vec<[i64; 3]> = vec![];
    for s in [1i64, -1] { for n1 in [0i64, -1] { for n2 in [0i64, -1] { mv.push([s * n1, s * n2, s]); } } }
    let b0inv = [[r4, I::pt(0.0), I::pt(0.0)], [I::pt(0.0), r4, I::pt(0.0)], [I::pt(0.0) - r2, I::pt(0.0) - r2, r2 * 2.0]];
    let mut charts = vec![];
    for i in 0..8 { for j in 0..8 { for k in 0..8 {
        if i == j || j == k || i == k { continue; }
        let u = [mv[i], mv[j], mv[k]];
        let det = u[0][0] * (u[1][1] * u[2][2] - u[1][2] * u[2][1]) - u[0][1] * (u[1][0] * u[2][2] - u[1][2] * u[2][0]) + u[0][2] * (u[1][0] * u[2][1] - u[1][1] * u[2][0]);
        if det.abs() != 1 { continue; }
        // exact integer inverse (adjugate / det)
        let mut ui = [[0i64; 3]; 3];
        for r in 0..3 { for c in 0..3 {
            let (r1, r2_, c1, c2) = ((r + 1) % 3, (r + 2) % 3, (c + 1) % 3, (c + 2) % 3);
            ui[c][r] = (u[r1][c1] * u[r2_][c2] - u[r1][c2] * u[r2_][c1]) * det;
        } }
        for r in 0..3 { for c in 0..3 { let s: i64 = (0..3).map(|m| ui[r][m] * u[m][c]).sum(); assert!(s == (r == c) as i64); } }
        // float Gram (only to place the chart and to keep g12, g13 >= 0; not used in the certified bounds)
        let y: Vec<[f64; 3]> = u.iter().map(|r| std::array::from_fn(|c| (0..3).map(|m| r[m] as f64 * b0[m][c]).sum())).collect();
        let gf = |a: usize, b: usize| (0..3).map(|m| y[a][m] * y[b][m]).sum::<f64>() / n0f;
        if gf(0, 1) < -1e-9 || gf(0, 2) < -1e-9 { continue; }
        // C = B0^{-1} U^{-1}
        let mut cmat = [[I::pt(0.0); 3]; 3];
        for r in 0..3 { for c in 0..3 { for m in 0..3 { cmat[r][c] = cmat[r][c] + b0inv[r][m] * (ui[m][c] as f64); } } }
        let mut cd = [[[I::pt(0.0); 3]; 3]; 3]; let mut co = [[[I::pt(0.0); 3]; 3]; 3];
        let pairs = [(0usize, 1usize), (0, 2), (1, 2)];
        for r in 0..3 { for c in 0..3 {
            for m in 0..3 { cd[r][c][m] = cmat[r][m] * cmat[c][m]; }
            for (pi_, &(a, b)) in pairs.iter().enumerate() { co[r][c][pi_] = cmat[r][a] * cmat[c][b] + cmat[r][b] * cmat[c][a]; }
        } }
        charts.push(Chart { g0: [gf(1, 1), gf(2, 2), gf(0, 1), gf(0, 2), gf(1, 2)], cd, co });
    } } }
    let v1 = vecs(1); let v2 = vecs(2);
    let tof = |v: &[i32; 3]| [v[0] as f64, v[1] as f64, v[2] as f64];
    let cx = Ctx { n0, t0, cm_hi, eps_up, scale_hi, zbox: [zt, zp, zp, zp, zp],
        vp: v1.iter().map(tof).collect(), vd1: v1.iter().map(tof).collect(),
        vd2: v2.iter().filter(|v| v.iter().any(|x| x.abs() == 2)).map(tof).collect(), charts };
    // root box: contains every reduced form (g11 = 1) with det <= Dmax, i.e. N(L) >= N0 - gamma0
    let gam = up(up((8.0 * up(1.0 + eps_up)).ln() * (1.0 + 1e-15)) / t0.lo);
    let nlo = dn(n0.lo - gam);
    let dmax = up(1.0 / dn(dn(dn(nlo * nlo) * nlo) * (1.0 - 1e-15)));
    let r22 = (up(up(cm_hi * dmax).sqrt()) * 64.0).ceil() / 64.0;
    let r33 = (up(cm_hi * dmax) * 64.0).ceil() / 64.0;
    assert!(dn(r22 * r22) >= up(cm_hi * dmax) && r33 >= up(cm_hi * dmax));
    let root = ([1.0, 1.0, 0.0, 0.0, -r22 / 2.0], [r22, r33, 0.5, 0.5, r22 / 2.0]);
    println!("a0 = {} t0 in [{:.17}, {:.17}] N0 in [{:.17}, {:.17}] eps_up = {:e}", a0, t0.lo, t0.hi, n0.lo, n0.hi, eps_up);
    println!("gamma0 <= {:.8} Dmax <= {:.8} root lo {:?} hi {:?} charts {} vectors {}+{}+{}", gam, dmax, root.0, root.1, cx.charts.len(), cx.vp.len(), cx.vd1.len(), cx.vd2.len());
    let mut stack = vec![root];
    let mut cnt = [0u64; 4];
    let (mut nbox, mut minw, mut open) = (0u64, f64::INFINITY, 0u64);
    while let Some((lo, hi)) = stack.pop() {
        nbox += 1;
        let code = eval(&lo, &hi, &cx);
        if code > 0 {
            cnt[code as usize] += 1;
            if let Some((f, every)) = sample.as_mut() {
                if (cnt[1] + cnt[2] + cnt[3]) % *every == 0 {
                    for x in lo.iter().chain(hi.iter()) { f.write_all(&x.to_le_bytes()).unwrap(); }
                    f.write_all(&(code as f64).to_le_bytes()).unwrap();
                }
            }
            continue;
        }
        let mut j = 0; for i in 1..5 { if hi[i] - lo[i] > hi[j] - lo[j] { j = i; } }
        let w = hi[j] - lo[j];
        if w < 1e-7 || nbox > maxbox { open += 1; continue; }
        if w < minw { minw = w; }
        let mid = 0.5 * (lo[j] + hi[j]);
        assert!(lo[j] < mid && mid < hi[j]);
        let (mut h1, mut l2) = (hi, lo); h1[j] = mid; l2[j] = mid;
        stack.push((lo, h1)); stack.push((l2, hi));
    }
    println!("boxes evaluated {} leaves: infeasible {} far {} near-chart {} | open {} | smallest split width {:e}", nbox, cnt[1], cnt[2], cnt[3], open, minw);
    println!("FAR CERTIFICATE (machine intervals) {} for a0 = {}, near zone |tau| <= {}, others <= {}", if open == 0 { "PASSED" } else { "FAILED" }, a0, zt, zp);
}

// ---------------------------------------------------------------------------------------------------------------
// F13-T1 step 0 (added; eval/passes/main logic above unchanged): property-test dump and unit tests of the interval
// type I and of the scalar outward-rounded operations used by the far zone.
// usage: far_t1 ivdump N OUT   -> N lines per operation, hex floats, checked in Arb by check_far_iv_arb.py
// ---------------------------------------------------------------------------------------------------------------
struct Rng(u64);
impl Rng {
    fn u(&mut self) -> f64 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; (self.0 >> 11) as f64 / (1u64 << 53) as f64 }
    // random float with random sign and exponent in [-e, e]
    fn f(&mut self, e: f64) -> f64 { let s = if self.u() < 0.5 { -1.0 } else { 1.0 }; s * (1.0 + self.u()) * ((self.u() * 2.0 - 1.0) * e).exp2() }
    fn iv(&mut self, e: f64) -> I {
        let a = self.f(e);
        let k = self.u();
        let b = if k < 0.2 { a } else if k < 0.6 { a + a.abs() * self.u() * 1e-3 } else { self.f(e) };
        I { lo: a.min(b), hi: a.max(b) }
    }
}
fn h(x: f64) -> String { format!("{:016x}", x.to_bits()) }
// the cube-root step of eval(), copied verbatim
fn cube_root_lower(dlo: f64) -> (f64, f64) {
    let mut cb = dlo.cbrt() * (1.0 - 1e-14);
    while up(up(cb * cb) * cb) > dlo { cb *= 1.0 - 1e-12; }
    let cb2 = dn(cb * cb);
    (cb, cb2)
}
fn ivdump() {
    let a: Vec<String> = std::env::args().collect();
    let n: usize = a[2].parse().unwrap();
    let mut f = std::io::BufWriter::new(std::fs::File::create(&a[3]).unwrap());
    let mut r = Rng(0x9E3779B97F4A7C15);
    for i in 0..n {
        let e = if i % 3 == 0 { 60.0 } else { 4.0 };
        let (x, y) = (r.iv(e), r.iv(e));
        let s = x + y; writeln!(f, "add {} {} {} {} {} {}", h(x.lo), h(x.hi), h(y.lo), h(y.hi), h(s.lo), h(s.hi)).unwrap();
        let s = x - y; writeln!(f, "sub {} {} {} {} {} {}", h(x.lo), h(x.hi), h(y.lo), h(y.hi), h(s.lo), h(s.hi)).unwrap();
        let s = x * y; writeln!(f, "mul {} {} {} {} {} {}", h(x.lo), h(x.hi), h(y.lo), h(y.hi), h(s.lo), h(s.hi)).unwrap();
        let c = r.f(e);
        let s = x * c; writeln!(f, "mul {} {} {} {} {} {}", h(x.lo), h(x.hi), h(c), h(c), h(s.lo), h(s.hi)).unwrap();
        let s = x + c; writeln!(f, "add {} {} {} {} {} {}", h(x.lo), h(x.hi), h(c), h(c), h(s.lo), h(s.hi)).unwrap();
        let s = x - c; writeln!(f, "sub {} {} {} {} {} {}", h(x.lo), h(x.hi), h(c), h(c), h(s.lo), h(s.hi)).unwrap();
        // exp_lower on the range used (t0 (N0 - q) with t0 <= 76, q in (0, 10]) and beyond
        let xe = if i % 2 == 0 { -720.0 + 800.0 * r.u() } else { -2.0 + 4.0 * r.u() };
        writeln!(f, "explo {} {}", h(xe), h(exp_lower(xe))).unwrap();
        // cube root lower bound and its square, for dlo in (1e-3, 10)
        let d = (1e-3f64).max(10.0 * r.u());
        let (cb, cb2) = cube_root_lower(d);
        writeln!(f, "cbrt {} {} {}", h(d), h(cb), h(cb2)).unwrap();
        // scalar outward ops of eval/passes/dual: up(a/b), dn(a/b), up(sqrt), dn(a*b), up(a*b), dn(a-b), up(a+b)
        let (p, q) = (r.f(e).abs(), r.f(e).abs());
        writeln!(f, "scal {} {} {} {} {} {} {} {} {}", h(p), h(q), h(up(p / q)), h(dn(p / q)), h(up(p.sqrt())), h(dn(p * q)), h(up(p * q)), h(dn(p - q)), h(up(p + q))).unwrap();
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn mul_sign_cases() {
        let cases = [((-2.0, 3.0), (-5.0, 7.0), (-15.0, 21.0)), ((2.0, 3.0), (-5.0, -1.0), (-15.0, -2.0)),
                     ((-3.0, -2.0), (-5.0, -1.0), (2.0, 15.0)), ((0.0, 0.0), (-5.0, 7.0), (0.0, 0.0))];
        for ((a, b), (c, d), (lo, hi)) in cases {
            let p = I { lo: a, hi: b } * I { lo: c, hi: d };
            assert!(p.lo <= lo && p.hi >= hi, "{:?}", p);
            assert!(p.lo >= lo.next_down().next_down() && p.hi <= hi.next_up().next_up(), "too wide {:?}", p);
        }
    }
    #[test]
    fn add_sub_enclose_exact() {
        // two-sum: exact x + y = s + err; the enclosure must contain it
        let mut r = Rng(42);
        for _ in 0..100000 {
            let (x, y) = (r.f(50.0), r.f(50.0));
            let s = x + y; let bb = s - x; let err = (x - (s - bb)) + (y - bb);
            let iv = I::pt(x) + I::pt(y);
            assert!(iv.lo <= s && s <= iv.hi);
            if err > 0.0 { assert!(iv.hi > s); } if err < 0.0 { assert!(iv.lo < s); }
            let d = I::pt(x) - I::pt(-y);
            assert!(d.lo <= s && s <= d.hi);
        }
    }
    #[test]
    fn exp_lower_is_below_exp_and_monotone() {
        let mut prev = 0.0;
        let mut x = -710.0;
        while x < 700.0 {
            let e = exp_lower(x);
            assert!(e <= x.exp() * (1.0 + 1e-15) || x.exp().is_infinite(), "x {} {} {}", x, e, x.exp());
            assert!(e >= prev, "not monotone at {}", x);
            assert!(e >= 0.0);
            prev = e;
            x += 0.0137;
        }
        assert_eq!(exp_lower(-800.0), 0.0);
        assert!(exp_lower(0.0) <= 1.0 && exp_lower(0.0) > 1.0 - 1e-9);
    }
    #[test]
    fn cube_root_lower_cubes_below() {
        let mut r = Rng(7);
        for _ in 0..100000 {
            let d = 1e-3 + 10.0 * r.u();
            let (cb, cb2) = cube_root_lower(d);
            assert!(cb > 0.0 && up(up(cb * cb) * cb) <= d && cb2 <= cb * cb && (cb - d.cbrt()).abs() < 1e-11 * d.cbrt());
        }
    }
    #[test]
    fn det_adj_identity_and_inverse() {
        let g = [I::pt(1.3), I::pt(1.5), I::pt(0.2), I::pt(0.1), I::pt(-0.3)];
        let (d, a) = det_adj(&g);
        // G * adj G = det I (float check at the midpoints)
        let gm = [[1.0, 0.2, 0.1], [0.2, 1.3, -0.3], [0.1, -0.3, 1.5]];
        let am = [[a[0].lo, a[3].lo, a[4].lo], [a[3].lo, a[1].lo, a[5].lo], [a[4].lo, a[5].lo, a[2].lo]];
        for i in 0..3 { for j in 0..3 {
            let s: f64 = (0..3).map(|k| gm[i][k] * am[k][j]).sum();
            let t = if i == j { d.lo } else { 0.0 };
            assert!((s - t).abs() < 1e-12, "{} {} {} {}", i, j, s, t);
        } }
        assert!(d.lo <= d.hi && d.hi - d.lo < 1e-14);
    }
    #[test]
    fn passes_rejects_mcc_like_and_accepts_short() {
        let n0 = (wide(2f64.sqrt(), 2) + 1.0) * 0.5;
        let cx = Ctx { n0, t0: wide(std::f64::consts::PI, 1) * 24.0, cm_hi: 4.0, eps_up: 8.27e-8, scale_hi: [0.0; 5], zbox: [0.0; 5],
                       vp: vec![], vd1: vec![], vd2: vec![], charts: vec![] };
        // 8 vectors exactly at N0: (1/8) sum = 1 < 1 + eps: must not pass
        let mut q = vec![n0.hi; 8];
        assert!(!passes(&mut q, &cx));
        // one vector well below N0 - gamma0 (gamma0 ~ 0.0276 at a0 = 24): passes
        let mut q = vec![n0.lo - 0.03];
        assert!(passes(&mut q, &cx));
        let mut q = vec![n0.lo - 0.02];
        assert!(!passes(&mut q, &cx));
    }
}

// F13-T1 diagnostic: evaluate one box with the far.rs context at a0 = 24 (same constants as main) and print the code.
// usage: far_t1 evalbox lo0..lo4 hi0..hi4   (hex floats or decimals)
fn evalbox() {
    let a: Vec<String> = std::env::args().collect();
    let pf = |s: &str| -> f64 { if let Some(h) = s.strip_prefix("0x") { f64::from_bits(u64::from_str_radix(h, 16).unwrap()) } else { s.parse().unwrap() } };
    let lo: [f64; 5] = std::array::from_fn(|i| pf(&a[2 + i]));
    let hi: [f64; 5] = std::array::from_fn(|i| pf(&a[7 + i]));
    let sq2 = wide(2f64.sqrt(), 2);
    let n0 = (sq2 + 1.0) * 0.5;
    let pi = wide(std::f64::consts::PI, 1);
    let cm_hi = up(36.0 / dn(pi.lo * pi.lo));
    let v1 = vecs(1); let v2 = vecs(2);
    let tof = |v: &[i32; 3]| [v[0] as f64, v[1] as f64, v[2] as f64];
    let cx = Ctx { n0, t0: pi * 24.0, cm_hi, eps_up: 8.27e-8, scale_hi: [0.0; 5], zbox: [0.0; 5],
        vp: v1.iter().map(tof).collect(), vd1: v1.iter().map(tof).collect(),
        vd2: v2.iter().filter(|v| v.iter().any(|x| x.abs() == 2)).map(tof).collect(), charts: vec![] };
    println!("lo {:?} hi {:?} code {}", lo, hi, eval(&lo, &hi, &cx));
}
