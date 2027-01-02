//! F11 Stage C1: outward-rounded interval arithmetic on f64 (no dependency).
//!
//! Soundness argument (Tier C): every basic f64 operation (+, -, *, /, sqrt) is IEEE 754 round-to-nearest, so the
//! computed result differs from the exact real result by at most half an ulp (or lies in the subnormal grid with
//! error at most half a subnormal ulp). Taking `next_down` of the rounded lower end and `next_up` of the rounded
//! upper end therefore yields an interval that contains the exact result. Any NaN collapses the interval to the
//! entire line, so comparisons on it fail (a failed comparison never closes a box).
//!
//! `exp` and `ln` are NOT taken from libm: they are evaluated from first principles in this interval arithmetic
//! (range reduction with an interval enclosure of ln 2, Taylor/atanh series with an explicit remainder bound),
//! so their enclosure property follows from the series remainder lemmas stated at each function. `pi` and `ln 2`
//! are enclosed by series (Machin, sum 1/(k 2^k)) with explicit remainders.

use std::ops::{Add, Div, Mul, Neg, Sub};

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Iv {
    pub lo: f64,
    pub hi: f64,
}

#[inline]
fn dn(x: f64) -> f64 {
    x.next_down()
}
#[inline]
fn up(x: f64) -> f64 {
    x.next_up()
}

impl Iv {
    pub const ENTIRE: Iv = Iv { lo: f64::NEG_INFINITY, hi: f64::INFINITY };
    #[inline]
    pub fn point(x: f64) -> Iv {
        Iv { lo: x, hi: x }
    }
    #[inline]
    pub fn new(lo: f64, hi: f64) -> Iv {
        let r = Iv { lo, hi };
        r.fix()
    }
    /// Interval [mid - rad, mid + rad] rounded outwards.
    pub fn ball(mid: f64, rad: f64) -> Iv {
        Iv::new(dn(mid - rad), up(mid + rad))
    }
    pub const ZERO: Iv = Iv { lo: 0.0, hi: 0.0 };
    pub const ONE: Iv = Iv { lo: 1.0, hi: 1.0 };
    #[inline]
    fn fix(self) -> Iv {
        if self.lo.is_nan() || self.hi.is_nan() || self.lo > self.hi {
            Iv::ENTIRE
        } else {
            self
        }
    }
    #[inline]
    pub fn mid(&self) -> f64 {
        if self.lo.is_finite() && self.hi.is_finite() {
            0.5 * self.lo + 0.5 * self.hi
        } else {
            f64::NAN
        }
    }
    /// An upper bound of max(|x|) over the interval.
    #[inline]
    pub fn mag(&self) -> f64 {
        self.lo.abs().max(self.hi.abs())
    }
    /// A lower bound of min(|x|).
    pub fn mig(&self) -> f64 {
        if self.lo > 0.0 {
            self.lo
        } else if self.hi < 0.0 {
            -self.hi
        } else {
            0.0
        }
    }
    pub fn width(&self) -> f64 {
        self.hi - self.lo
    }
    /// Certainly > 0 (true for every point of the interval).
    #[inline]
    pub fn pos(&self) -> bool {
        self.lo > 0.0
    }
    /// Certainly self > other.
    #[inline]
    pub fn gt(&self, o: &Iv) -> bool {
        self.lo > o.hi
    }
    #[inline]
    pub fn lt(&self, o: &Iv) -> bool {
        self.hi < o.lo
    }
    pub fn contains(&self, x: f64) -> bool {
        self.lo <= x && x <= self.hi
    }
    pub fn hull(&self, o: &Iv) -> Iv {
        Iv { lo: self.lo.min(o.lo), hi: self.hi.max(o.hi) }.fix()
    }
    /// Symmetric interval [-r, r] with r >= mag(self) (used to enclose an error term).
    pub fn sym(r: f64) -> Iv {
        Iv { lo: -r, hi: r }
    }
    pub fn sqr(self) -> Iv {
        if self.lo >= 0.0 {
            Iv::new(dn(self.lo * self.lo), up(self.hi * self.hi)).clamp0()
        } else if self.hi <= 0.0 {
            Iv::new(dn(self.hi * self.hi), up(self.lo * self.lo)).clamp0()
        } else {
            let m = self.mag();
            Iv::new(0.0, up(m * m))
        }
    }
    #[inline]
    fn clamp0(self) -> Iv {
        // squares are >= 0
        Iv { lo: self.lo.max(0.0), hi: self.hi }
    }
    pub fn sqrt(self) -> Iv {
        if !(self.lo >= 0.0) {
            return Iv::ENTIRE;
        }
        Iv::new(dn(self.lo.sqrt()).max(0.0), up(self.hi.sqrt()))
    }
    pub fn recip(self) -> Iv {
        if self.lo > 0.0 || self.hi < 0.0 {
            Iv::new(dn(1.0 / self.hi), up(1.0 / self.lo))
        } else {
            Iv::ENTIRE
        }
    }
    pub fn abs(self) -> Iv {
        Iv { lo: self.mig(), hi: self.mag() }
    }
    /// Multiply by a point value (exact f64 scalar).
    #[inline]
    pub fn scale(self, s: f64) -> Iv {
        if s >= 0.0 {
            Iv::new(dn(self.lo * s), up(self.hi * s))
        } else {
            Iv::new(dn(self.hi * s), up(self.lo * s))
        }
    }
    pub fn exp(self) -> Iv {
        Iv::new(exp_fast(self.lo).lo, exp_fast(self.hi).hi)
    }
    /// Same enclosure property with the slower all-interval Horner scheme (cross-check).
    pub fn exp_slow(self) -> Iv {
        Iv::new(exp_point(self.lo).lo, exp_point(self.hi).hi)
    }
    pub fn ln(self) -> Iv {
        if !(self.lo > 0.0) {
            if self.hi > 0.0 {
                return Iv { lo: f64::NEG_INFINITY, hi: ln_point(self.hi).hi };
            }
            return Iv::ENTIRE;
        }
        Iv::new(ln_point(self.lo).lo, ln_point(self.hi).hi)
    }
    /// x^n for integer n >= 0 (repeated multiplication).
    pub fn powi(self, n: u32) -> Iv {
        let mut r = Iv::ONE;
        for _ in 0..n {
            r = r * self;
        }
        r
    }
}

impl Add for Iv {
    type Output = Iv;
    #[inline]
    fn add(self, o: Iv) -> Iv {
        Iv::new(dn(self.lo + o.lo), up(self.hi + o.hi))
    }
}
impl Sub for Iv {
    type Output = Iv;
    #[inline]
    fn sub(self, o: Iv) -> Iv {
        Iv::new(dn(self.lo - o.hi), up(self.hi - o.lo))
    }
}
impl Neg for Iv {
    type Output = Iv;
    #[inline]
    fn neg(self) -> Iv {
        Iv { lo: -self.hi, hi: -self.lo }
    }
}
impl Mul for Iv {
    type Output = Iv;
    #[inline]
    fn mul(self, o: Iv) -> Iv {
        let a = self.lo * o.lo;
        let b = self.lo * o.hi;
        let c = self.hi * o.lo;
        let d = self.hi * o.hi;
        if a.is_nan() || b.is_nan() || c.is_nan() || d.is_nan() {
            // 0 * inf: the true set of products is still determined, but we stay conservative
            return Iv::ENTIRE;
        }
        Iv::new(dn(a.min(b).min(c.min(d))), up(a.max(b).max(c.max(d))))
    }
}
impl Div for Iv {
    type Output = Iv;
    fn div(self, o: Iv) -> Iv {
        if !(o.lo > 0.0 || o.hi < 0.0) {
            return Iv::ENTIRE;
        }
        let a = self.lo / o.lo;
        let b = self.lo / o.hi;
        let c = self.hi / o.lo;
        let d = self.hi / o.hi;
        if a.is_nan() || b.is_nan() || c.is_nan() || d.is_nan() {
            return Iv::ENTIRE;
        }
        Iv::new(dn(a.min(b).min(c.min(d))), up(a.max(b).max(c.max(d))))
    }
}
impl Add<f64> for Iv {
    type Output = Iv;
    fn add(self, o: f64) -> Iv {
        self + Iv::point(o)
    }
}
impl Mul<f64> for Iv {
    type Output = Iv;
    fn mul(self, o: f64) -> Iv {
        self.scale(o)
    }
}

/// ln 2 enclosure: ln 2 = sum_{k>=1} 1/(k 2^k); the tail after K terms is <= sum_{k>K} 2^-k/(K+1) = 2^-K/(K+1).
pub fn ln2() -> Iv {
    let k_max = 70u32;
    let mut s = Iv::ZERO;
    let mut p = Iv::ONE; // 2^-k, exact (powers of two)
    for k in 1..=k_max {
        p = p.scale(0.5);
        s = s + p / Iv::point(k as f64);
    }
    let tail = up(2f64.powi(-(k_max as i32)) / (k_max as f64 + 1.0) * 1.0000001);
    s + Iv::new(0.0, tail)
}

/// atan(x) for |x| < 1 by the alternating series; the error after the term of index K is bounded by the next term
/// |x|^(2K+3)/(2K+3) (alternating series with decreasing terms).
fn atan_series(x: Iv, kmax: u32) -> Iv {
    let x2 = x * x;
    let mut s = Iv::ZERO;
    let mut p = x; // x^(2k+1)
    for k in 0..=kmax {
        let t = p / Iv::point((2 * k + 1) as f64);
        if k % 2 == 0 {
            s = s + t;
        } else {
            s = s - t;
        }
        p = p * x2;
    }
    let r = (p.abs() / Iv::point((2 * kmax + 3) as f64)).hi;
    s + Iv::sym(up(r))
}

/// pi enclosure used by the certifier: [f64 PI, next_up(f64 PI)] (one ulp). Checked in Arb at 300 bits
/// (check_constants.py: pi - PI = 1.2246e-16 > 0, next_up(PI) - pi = 3.2162e-16 > 0) and, internally, consistent
/// with the Machin series enclosure `pi_series` (unit test).
pub fn pi() -> Iv {
    Iv { lo: std::f64::consts::PI, hi: std::f64::consts::PI.next_up() }
}

/// Cody-Waite split ln 2 = LN2_HI + LN2_LO + eps, LN2_HI with 32 significant bits (k * LN2_HI exact for |k| < 2^21),
/// 0 < eps < 2e-26 (Arb, check_constants.py: eps = 1.1612e-26).
pub const LN2_HI: f64 = f64::from_bits(0x3FE62E42FEE00000);
pub const LN2_LO: f64 = f64::from_bits(0x3DEA39EF35793C76);
pub const LN2_EPS: f64 = 2e-26;

/// k ln 2 for an integer-valued f64 k, |k| < 2^20.
fn kln2(k: f64) -> Iv {
    let a = Iv::point(k * LN2_HI); // exact
    let b = Iv::point(k) * Iv::point(LN2_LO);
    let c = Iv::sym(k.abs() * LN2_EPS * 1.0000001);
    a + b + c
}

/// pi enclosure by Machin: pi = 16 atan(1/5) - 4 atan(1/239) (independent cross-check of `pi`).
pub fn pi_series() -> Iv {
    let a = atan_series(Iv::ONE / Iv::point(5.0), 30);
    let b = atan_series(Iv::ONE / Iv::point(239.0), 10);
    a.scale(16.0) - b.scale(4.0)
}


/// 2^k as an exact f64 (normal range only: -1022 <= k <= 1023).
fn pow2(k: i32) -> f64 {
    debug_assert!((-1022..=1023).contains(&k));
    f64::from_bits(((k + 1023) as u64) << 52)
}

/// Enclosure of exp(v) for an exact f64 v.
/// Range reduction v = k ln2 + r, k = round(v / ln2) (float choice), r enclosed with the interval ln 2, |r| <= 0.35.
/// exp(r) = sum_{n<=N} r^n/n! + R, |R| <= |r|^(N+1)/(N+1)! * e^|r| <= |r|^(N+1)/(N+1)! * 1.5 (Lagrange).
/// Then multiply by 2^k (two exact powers of two; outward rounding covers the subnormal range).
pub fn exp_point(v: f64) -> Iv {
    if v.is_nan() {
        return Iv::ENTIRE;
    }
    if v == f64::NEG_INFINITY {
        return Iv::ZERO;
    }
    if v > 709.0 {
        // e^709 = 8.218e307 > 8e307 (and exp is increasing)
        return Iv { lo: if v == f64::INFINITY { f64::INFINITY } else { 8.0e307 }, hi: f64::INFINITY };
    }
    if v < -720.0 {
        // e^v < e^-720 < 2.2e-308 = f64::MIN_POSITIVE
        return Iv { lo: 0.0, hi: f64::MIN_POSITIVE };
    }
    let k = (v / std::f64::consts::LN_2).round();
    // r = ((v - k LN2_HI) - k LN2_LO) - k eps: v - k LN2_HI first (both exact, the difference is small)
    let r = (Iv::point(v) - Iv::point(k * LN2_HI)) - Iv::point(k) * Iv::point(LN2_LO) - Iv::sym(k.abs() * LN2_EPS * 1.0000001);
    const N: usize = 16;
    let mut p = Iv::ONE;
    for n in (1..=N).rev() {
        p = Iv::ONE + (r * p) / Iv::point(n as f64);
    }
    // remainder
    let rm = r.mag();
    let mut fact = 1.0f64;
    for n in 1..=(N + 1) {
        fact *= n as f64; // exact up to 17! < 2^53? 17! = 3.56e14 < 9e15: exact
    }
    let rem = up(up(rm.powi((N + 1) as i32) * 1.0000001) / fact * 1.5);
    let p = p + Iv::sym(rem);
    let ki = k as i32;
    let k1 = ki / 2;
    let k2 = ki - k1;
    let res = p.scale(pow2(k1)).scale(pow2(k2));
    Iv::new(res.lo.max(0.0), res.hi)
}


/// 1/n! rounded to nearest (n = 0..=16); each |C - 1/n!| <= u/n! with u = 2^-53.
const INV_FACT: [f64; 17] = {
    let mut c = [1.0f64; 17];
    let mut f = 1.0f64;
    let mut n = 1;
    while n < 17 {
        f *= n as f64; // n! exact for n <= 18
        c[n] = 1.0 / f;
        n += 1;
    }
    c
};

/// Enclosure of exp(v) for an exact f64 v, faster variant used by `Iv::exp`.
/// Same range reduction as `exp_point` (r enclosed in an interval of radius rho around its float midpoint rm,
/// |r| <= 0.3466 + tiny). The degree-16 Taylor polynomial is evaluated at rm by plain f64 Horner (no FMA).
/// Error bound (Tier C, Higham, Accuracy and Stability of Numerical Algorithms, eq. (5.3)): with rounded
/// coefficients C_n, |fl(P(rm)) - sum C_n rm^n| <= gamma_32 sum |C_n| |rm|^n and |sum (C_n - 1/n!) rm^n| <= u e^|rm|,
/// so |fl(P) - T16(rm)| <= (gamma_32 (1+u) + u) e^0.35 <= 34.5 u * 1.42 < 5.5e-15.
/// Taylor remainder |exp(rm) - T16(rm)| <= 0.35^17/17! * 1.42 < 1e-22.
/// Variation over the r interval: |exp(r) - exp(rm)| <= e^0.36 rho <= 1.44 rho.
pub fn exp_fast(v: f64) -> Iv {
    if v.is_nan() || v > 709.0 || v < -720.0 || v == f64::NEG_INFINITY {
        return exp_point(v);
    }
    let k = (v / std::f64::consts::LN_2).round();
    let r = (Iv::point(v) - Iv::point(k * LN2_HI)) - Iv::point(k) * Iv::point(LN2_LO) - Iv::sym(k.abs() * LN2_EPS * 1.0000001);
    let rm = r.mid();
    let rho = (r.hi - rm).max(rm - r.lo);
    let mut p = INV_FACT[16];
    for n in (0..16).rev() {
        p = p * rm + INV_FACT[n];
    }
    let err = 5.5e-15 + 1e-22 + 1.44 * rho * 1.0000001;
    let ki = k as i32;
    let k1 = ki / 2;
    let k2 = ki - k1;
    let e = Iv::new((p - err).next_down(), (p + err).next_up());
    let res = e.scale(pow2(k1)).scale(pow2(k2));
    Iv::new(res.lo.max(0.0), res.hi)
}

/// Enclosure of ln(v) for an exact finite f64 v > 0.
/// v = m 2^e exactly with m in [1/sqrt2, sqrt2]; ln m = 2 atanh(s), s = (m-1)/(m+1), |s| <= 0.1716;
/// 2 atanh(s) = 2 sum_{k>=0} s^(2k+1)/(2k+1); tail after k = K is <= 2|s|^(2K+3)/((2K+3)(1-s^2)).
pub fn ln_point(v: f64) -> Iv {
    if !(v > 0.0) || !v.is_finite() {
        if v == f64::INFINITY {
            return Iv { lo: 709.0, hi: f64::INFINITY };
        }
        return Iv::ENTIRE;
    }
    let mut x = v;
    let mut e: i32 = 0;
    if x < f64::MIN_POSITIVE {
        x *= pow2(60);
        e -= 60;
    }
    let bits = x.to_bits();
    let ex = ((bits >> 52) & 0x7ff) as i32 - 1023;
    let m_bits = (bits & 0x000f_ffff_ffff_ffff) | (1023u64 << 52);
    let mut m = f64::from_bits(m_bits); // in [1, 2), exact
    e += ex;
    if m > std::f64::consts::SQRT_2 {
        m *= 0.5; // exact
        e += 1;
    }
    let mi = Iv::point(m);
    let s = (mi - Iv::ONE) / (mi + Iv::ONE);
    let s2 = s * s;
    const K: u32 = 14;
    let mut sum = Iv::ZERO;
    let mut p = s;
    for k in 0..=K {
        sum = sum + p / Iv::point((2 * k + 1) as f64);
        p = p * s2;
    }
    let sm = s.mag();
    let tail = up(up(up(sm.powi((2 * K + 3) as i32) * 1.0000001) / ((2 * K + 3) as f64)) / (1.0 - 0.03));
    let lnm = (sum + Iv::sym(tail)).scale(2.0);
    lnm + kln2(e as f64)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn constants_enclose_reference_values() {
        // f64 PI is below the true pi; next_up(PI) is above it.
        let p = pi_series();
        assert!(p.lo <= std::f64::consts::PI.next_up() && p.hi >= std::f64::consts::PI);
        assert!(p.width() < 1e-13);
        let pt = pi();
        assert!(pt.lo >= p.lo && pt.hi <= p.hi);
        let l = ln2();
        assert!(kln2(1.0).lo >= l.lo && kln2(1.0).hi <= l.hi);
        // f64 LN_2 = 0.693147180559945286..., true 0.693147180559945309...
        assert!(l.lo <= std::f64::consts::LN_2.next_up() && l.hi >= std::f64::consts::LN_2);
        assert!(l.width() < 1e-13);
    }

    #[test]
    fn exp_fast_vs_slow() {
        let mut st = 0x1234567u64;
        for _ in 0..50000 {
            st ^= st << 13;
            st ^= st >> 7;
            st ^= st << 17;
            let x = -715.0 + 1420.0 * ((st >> 11) as f64 / (1u64 << 53) as f64);
            let a = exp_fast(x);
            let b = exp_point(x);
            assert!(a.lo <= b.hi && b.lo <= a.hi, "disjoint at {}", x);
            if x > -700.0 {
                assert!(a.width() <= 4e-14 * a.hi, "{} {:?}", x, a);
            }
        }
    }

    #[test]
    fn exact_cases() {
        let e0 = exp_point(0.0);
        assert!(e0.contains(1.0) && e0.width() < 1e-14);
        let l1 = ln_point(1.0);
        assert!(l1.contains(0.0) && l1.width() < 1e-14);
        let l2 = ln_point(2.0);
        assert!(l2.contains(std::f64::consts::LN_2) || l2.contains(std::f64::consts::LN_2.next_up()));
        // exp(ln 8) must contain 8 (composition)
        let x = ln_point(8.0);
        let y = x.exp();
        assert!(y.contains(8.0), "{:?}", y);
        // e^1: f64 E = 2.718281828459045091 (below true 2.718281828459045235)
        let e1 = exp_point(1.0);
        assert!(e1.contains(std::f64::consts::E.next_up()) || e1.contains(std::f64::consts::E));
        assert!(e1.width() < 3e-14);
        // underflow region stays an enclosure of a positive number
        let t = exp_point(-800.0);
        assert!(t.lo == 0.0 && t.hi > 0.0);
        let s = Iv::point(2.0).sqrt();
        assert!(s.contains(std::f64::consts::SQRT_2) && s.sqr().contains(2.0));
    }

    #[test]
    fn exp_log_roundtrip_random() {
        // property check (self-consistency): ln(exp(x)) contains x, exp(ln y) contains y
        let mut st = 0x9E3779B97F4A7C15u64;
        for _ in 0..20000 {
            st ^= st << 13;
            st ^= st >> 7;
            st ^= st << 17;
            let u = (st >> 11) as f64 / (1u64 << 53) as f64;
            let x = -700.0 + 1400.0 * u;
            let e = exp_point(x);
            assert!(e.width() <= 64.0 * f64::EPSILON * e.hi, "exp width {:?}", e);
            let back = e.ln();
            assert!(back.contains(x), "x={} back={:?}", x, back);
            let y = (u * 60.0 - 30.0).exp2();
            let l = ln_point(y);
            assert!(l.exp().contains(y));
        }
    }
}
