//! Seconde implémentation (Rust, f64, sans dépendance) de la recherche F1-bis.
//! Z(s) = (65520/691) (zeta(s) zeta(s-11) - sum_{n<=N} tau(n) n^-s), N = 500.
//! zeta par Euler-Maclaurin (N=1000, 10 termes de Bernoulli ; valable pour t <= ~1500). RIEN ICI N'EST CERTIFIE :
//! l'arithmétique est en f64 ; la certification reste celle d'Arb (certify_ext.py).
//! Usage : leech_scan [t_max]   (défaut 200 ; zéros sur la sortie standard)
use std::ops::{Add, Div, Mul, Neg, Sub};

#[derive(Clone, Copy, Debug)]
struct C { re: f64, im: f64 }
impl C {
    fn new(re: f64, im: f64) -> C { C { re, im } }
    fn abs(self) -> f64 { self.re.hypot(self.im) }
}
impl Add for C { type Output = C; fn add(self, o: C) -> C { C::new(self.re + o.re, self.im + o.im) } }
impl Sub for C { type Output = C; fn sub(self, o: C) -> C { C::new(self.re - o.re, self.im - o.im) } }
impl Neg for C { type Output = C; fn neg(self) -> C { C::new(-self.re, -self.im) } }
impl Mul for C { type Output = C; fn mul(self, o: C) -> C { C::new(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re) } }
impl Mul<f64> for C { type Output = C; fn mul(self, k: f64) -> C { C::new(self.re * k, self.im * k) } }
impl Div for C { type Output = C; fn div(self, o: C) -> C {
    let d = o.re * o.re + o.im * o.im;
    C::new((self.re * o.re + self.im * o.im) / d, (self.im * o.re - self.re * o.im) / d) } }

/// n^(-s) pour n > 0 réel
fn rpow_neg(n: f64, s: C) -> C {
    let l = n.ln();
    let m = (-s.re * l).exp();
    let a = -s.im * l;
    C::new(m * a.cos(), m * a.sin())
}

// B_{2k}/(2k)! pour k = 1..=10
fn bern_coeffs() -> [f64; 10] {
    let b: [f64; 10] = [1.0/6.0, -1.0/30.0, 1.0/42.0, -1.0/30.0, 5.0/66.0, -691.0/2730.0, 7.0/6.0, -3617.0/510.0, 43867.0/798.0, -174611.0/330.0];
    let mut out = [0.0; 10];
    let mut fact = 1.0;
    for k in 1..=10usize {
        fact *= ((2 * k - 1) * (2 * k)) as f64;
        out[k - 1] = b[k - 1] / fact;
    }
    out
}

fn zeta(s: C, bc: &[f64; 10]) -> C {
    let n = 1000usize;
    let nf = n as f64;
    let mut sum = C::new(0.0, 0.0);
    for k in 1..n { sum = sum + rpow_neg(k as f64, s); }
    let nt = rpow_neg(nf, s);
    sum = sum + nt * nf / (s - C::new(1.0, 0.0)) + nt * 0.5;
    let mut poch = s;              // s (s+1) ... (s+2k-2)
    let mut pw = nt * (1.0 / nf);  // N^{-s-2k+1}
    for k in 1..=10usize {
        sum = sum + poch * pw * bc[k - 1];
        let a = s + C::new((2 * k - 1) as f64, 0.0);
        let b = s + C::new((2 * k) as f64, 0.0);
        poch = poch * a * b;
        pw = pw * (1.0 / (nf * nf));
    }
    sum
}

const NMAX: usize = 500;
fn tau_list() -> Vec<f64> {
    let mut c = vec![0i128; NMAX + 1];
    c[0] = 1;
    for n in 1..=NMAX { for _ in 0..24 { for k in (n..=NMAX).rev() { c[k] -= c[k - n]; } } }
    let mut t = vec![0f64; NMAX + 1];
    for n in 1..=NMAX { t[n] = c[n - 1] as f64; } // tau(n) = coefficient de q^(n-1) dans prod (1-q^k)^24
    t
}

struct Ctx { tau: Vec<f64>, bc: [f64; 10] }
fn z(cx: &Ctx, s: C) -> C {
    let mut ld = C::new(0.0, 0.0);
    for n in 1..=NMAX { ld = ld + rpow_neg(n as f64, s) * cx.tau[n]; }
    (zeta(s, &cx.bc) * zeta(s - C::new(11.0, 0.0), &cx.bc) - ld) * (65520.0 / 691.0)
}

fn newton(cx: &Ctx, mut s: C) -> Option<C> {
    for _ in 0..60 {
        let h = C::new(1e-6, 0.0);
        let f = z(cx, s);
        let d = (z(cx, s + h) - z(cx, s - h)) / (h * 2.0);
        let step = f / d;
        s = s - step;
        if step.abs() < 1e-13 { return Some(s); }
        if !s.re.is_finite() || s.re < 11.5 || s.re > 14.0 { return None; }
    }
    None
}

fn main() {
    let cx = Ctx { tau: tau_list(), bc: bern_coeffs() };
    assert_eq!(cx.tau[1], 1.0); assert_eq!(cx.tau[2], -24.0); assert_eq!(cx.tau[3], 252.0);
    // contrôle : |Z| petit au premier zéro certifié (Python/Arb)
    let z0 = C::new(12.384014946450079, 23.329959574805830);
    eprintln!("contrôle |Z(s1)| = {:.3e} (attendu ~1e-12)", z(&cx, z0).abs());
    let sig: Vec<f64> = (0..15).map(|i| 12.1 + 0.1 * i as f64).collect();
    let tmax: f64 = std::env::args().nth(1).and_then(|a| a.parse().ok()).unwrap_or(200.0);
    let ts: Vec<f64> = (1..=(tmax * 4.0) as usize).map(|j| 0.25 * j as f64).collect();
    let mut grid = vec![vec![0f64; ts.len()]; sig.len()];
    std::thread::scope(|sc| {
        for (row, &s0) in grid.iter_mut().zip(sig.iter()) {
            let cx = &cx; let ts = &ts;
            sc.spawn(move || { for (j, &t) in ts.iter().enumerate() { row[j] = z(cx, C::new(s0, t)).abs(); } });
        }
    });
    let mut roots: Vec<C> = vec![];
    for i in 0..sig.len() { for j in 1..ts.len() - 1 {
        let v = grid[i][j];
        let mut ismin = true;
        for di in [-1i32, 0, 1] { for dj in [-1i32, 0, 1] {
            if di == 0 && dj == 0 { continue; }
            let ii = i as i32 + di; if ii < 0 || ii >= sig.len() as i32 { continue; }
            if grid[ii as usize][(j as i32 + dj) as usize] < v { ismin = false; }
        } }
        if ismin {
            if let Some(r) = newton(&cx, C::new(sig[i], ts[j])) {
                if r.re > 12.0 && z(&cx, r).abs() < 1e-8 && roots.iter().all(|q| (*q - r).abs() > 1e-7) { roots.push(r); }
            }
        }
    } }
    roots.sort_by(|a, b| a.im.partial_cmp(&b.im).unwrap());
    for r in &roots { println!("{:.15} {:.15}", r.re, r.im); }
    eprintln!("{} zéros trouvés", roots.len());
}
