//! F15-H (H1): dump of the interval operations of src/interval.rs on random and edge-case inputs, for an
//! independent check in exact rationals (add, sub, mul, div, scale, sqr, recip, neg, abs, ball, powi) and in Arb
//! (sqrt, exp, exp_slow, ln, constants). One line per evaluation: op, inputs and output as f64 bit patterns (hex).
//!   ivdump N SEED [planted]
//! "planted" corrupts a few outputs on purpose (control: the checker must flag them).
use frustopt::interval::{exp_fast, exp_point, ln2, ln_point, pi, pi_series, Iv};

struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        self.0
    }
    fn unif(&mut self) -> f64 {
        (self.next() >> 11) as f64 / (1u64 << 53) as f64
    }
    fn pick<T: Copy>(&mut self, v: &[T]) -> T {
        v[(self.next() % v.len() as u64) as usize]
    }
}

fn h(x: f64) -> String {
    format!("{:016x}", x.to_bits())
}

/// a random finite f64 from one of several regimes
fn rnd(r: &mut Rng) -> f64 {
    let s = if r.next() & 1 == 0 { 1.0 } else { -1.0 };
    match r.next() % 10 {
        0 => s * r.unif() * 1e3,
        1 => s * (r.unif() * 600.0 - 300.0).exp2(),
        2 => s * (r.unif() * 2090.0 - 1074.0).exp2(), // full range incl. subnormals
        3 => s * f64::from_bits(r.next() % (1u64 << 52)), // subnormal
        4 => r.pick(&[0.0, -0.0, 1.0, -1.0, 0.5, 2.0, f64::MIN_POSITIVE, f64::MAX, -f64::MAX, f64::EPSILON]),
        5 => s * (r.unif() * 4.0),
        6 => s * (1.0 + (r.next() % 1024) as f64 * f64::EPSILON),
        7 => s * f64::from_bits(r.next() & 0x7fef_ffff_ffff_ffff), // random bits (finite)
        8 => s * (r.unif() * 40.0).round() / 8.0, // exact dyadics, ties in products
        _ => s * r.unif() * 1e-3,
    }
}

fn rnd_iv(r: &mut Rng) -> Iv {
    let a = rnd(r);
    let k = r.next() % 4;
    let b = match k {
        0 => a,
        1 => a.next_up(),
        2 => a + rnd(r).abs() * if r.next() & 1 == 0 { 1.0 } else { 1e-12 },
        _ => rnd(r),
    };
    let (lo, hi) = if a <= b { (a, b) } else { (b, a) };
    if !(lo.is_finite() && hi.is_finite()) {
        return Iv { lo: -1.0, hi: 1.0 };
    }
    Iv { lo, hi }
}

/// argument for exp: around multiples of ln 2 / 2 (range reduction edges), the overflow/underflow edges, and generic
fn rnd_exp_arg(r: &mut Rng) -> f64 {
    match r.next() % 6 {
        0 => {
            let k = (r.next() % 2100) as f64 - 1060.0;
            let t = (k + 0.5) * std::f64::consts::LN_2;
            let d = (r.next() % 64) as i64 - 32;
            let mut x = t;
            for _ in 0..d.abs() {
                x = if d > 0 { x.next_up() } else { x.next_down() };
            }
            x
        }
        1 => r.pick(&[709.0, 709.0f64.next_up(), 708.99, -720.0, -720.0f64.next_down(), -745.2, -708.4, 0.0, -0.0, 1e-300, -1e-300]),
        2 => r.unif() * 1430.0 - 720.0,
        3 => (r.unif() - 0.5) * 2.0,
        4 => -(r.unif() * 100.0),
        _ => rnd(r).clamp(-800.0, 800.0),
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let n: usize = a.get(1).map(|s| s.parse().unwrap()).unwrap_or(1000);
    let seed: u64 = a.get(2).map(|s| s.parse().unwrap()).unwrap_or(1);
    let planted = a.get(3).map(|s| s == "planted").unwrap_or(false);
    let mut r = Rng(0x9E37_79B9_7F4A_7C15 ^ seed.wrapping_mul(0x2545F4914F6CDD1D));
    let mut out = String::new();
    let mut nplant = 0;
    let mut emit = |op: &str, ins: &[f64], o: Iv, out: &mut String, r: &mut Rng| {
        let mut o = o;
        if planted && nplant < 12 && r.next() % 997 == 0 && o.lo.is_finite() && o.hi.is_finite() && o.lo < o.hi {
            // corrupt: shrink the output to its midpoint plus one side (an inward error)
            let m = 0.5 * o.lo + 0.5 * o.hi;
            if nplant % 2 == 0 {
                o.lo = m.next_up().min(o.hi);
            } else {
                o.hi = m.next_down().max(o.lo);
            }
            nplant += 1;
        }
        let s: Vec<String> = ins.iter().map(|x| h(*x)).collect();
        out.push_str(&format!("{} {} {} {}\n", op, s.join(" "), h(o.lo), h(o.hi)));
    };
    // constants
    emit("pi", &[], pi(), &mut out, &mut r);
    emit("pi_series", &[], pi_series(), &mut out, &mut r);
    emit("ln2", &[], ln2(), &mut out, &mut r);
    emit("sqrt2", &[], Iv::point(2.0).sqrt(), &mut out, &mut r);
    for _ in 0..n {
        let x = rnd_iv(&mut r);
        let y = rnd_iv(&mut r);
        let s = rnd(&mut r);
        emit("add", &[x.lo, x.hi, y.lo, y.hi], x + y, &mut out, &mut r);
        emit("sub", &[x.lo, x.hi, y.lo, y.hi], x - y, &mut out, &mut r);
        emit("mul", &[x.lo, x.hi, y.lo, y.hi], x * y, &mut out, &mut r);
        emit("div", &[x.lo, x.hi, y.lo, y.hi], x / y, &mut out, &mut r);
        emit("scale", &[x.lo, x.hi, s], x.scale(s), &mut out, &mut r);
        emit("addf", &[x.lo, x.hi, s], x + s, &mut out, &mut r);
        emit("sqr", &[x.lo, x.hi], x.sqr(), &mut out, &mut r);
        emit("recip", &[x.lo, x.hi], x.recip(), &mut out, &mut r);
        emit("neg", &[x.lo, x.hi], -x, &mut out, &mut r);
        emit("abs", &[x.lo, x.hi], x.abs(), &mut out, &mut r);
        emit("powi3", &[x.lo, x.hi], x.powi(3), &mut out, &mut r);
        let rad = rnd(&mut r).abs();
        emit("ball", &[s, rad], Iv::ball(s, rad), &mut out, &mut r);
        let xa = x.abs();
        emit("sqrt", &[xa.lo, xa.hi], xa.sqrt(), &mut out, &mut r);
        emit("ln", &[xa.lo, xa.hi], xa.ln(), &mut out, &mut r);
        let e1 = rnd_exp_arg(&mut r);
        let e2 = if r.next() & 1 == 0 { e1 } else { rnd_exp_arg(&mut r) };
        let (el, eh) = if e1 <= e2 { (e1, e2) } else { (e2, e1) };
        let ei = Iv { lo: el, hi: eh };
        emit("exp", &[el, eh], ei.exp(), &mut out, &mut r);
        emit("exp_slow", &[el, eh], ei.exp_slow(), &mut out, &mut r);
        let p = exp_fast(e1);
        emit("exp_fast_pt", &[e1], p, &mut out, &mut r);
        let p = exp_point(e1);
        emit("exp_point_pt", &[e1], p, &mut out, &mut r);
        let v = rnd(&mut r).abs();
        if v > 0.0 {
            emit("ln_pt", &[v], ln_point(v), &mut out, &mut r);
        }
        if out.len() > 1 << 20 {
            print!("{}", out);
            out.clear();
        }
    }
    print!("{}", out);
}
