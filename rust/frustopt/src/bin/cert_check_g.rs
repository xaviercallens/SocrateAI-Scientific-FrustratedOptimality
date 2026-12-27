//! F44 independent outward-rounded interval checker for Bohr-torus certificates (smooth + o2).
//!
//! Reference semantics: `experiments/F42_smooth_torus/E1/check_cert42.py`, extended to the six
//! materials of F44 (`nacl`, `cscl`, `zns`, `cb2d`, `cb2dshift`, `e8`). Does not share computation
//! code with `torus.rs` or `torus_g.rs`; recomputes coefficients, primes, tails, slack, dyadic box
//! geometry, trigonometric phases, and first-/second-order leaf bounds from scratch using only
//! `frustopt::interval::Iv` (outward-rounded IEEE-754 f64 intervals, zero external crates).
//!
//! Usage:
//!   cert_check_g <material> <cert.json> <s1> <s2> [--plant | drop_leaf | --sound]
//!
//! Exit codes (per CONSIGNE_AGY_controleur_rust.md):
//!   0 : strip certified (or --plant properly rejected, or --sound controls passed)
//!   1 : strip not certified (all pre-verdict controls passed, at least one leaf fails)
//!   2 : usage/parse error or control failure (PI, C0, C1, C2, C3, C5, C6)

use frustopt::interval::{self, Iv};
use std::env;
use std::fs;
use std::process;

// ============================================================================
// 1. Exact non-negative rationals & safe integer-to-Iv conversions
// ============================================================================

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct Rat {
    num: u128,
    den: u128,
}

fn gcd_u128(mut a: u128, mut b: u128) -> u128 {
    while b != 0 {
        let t = a % b;
        a = b;
        b = t;
    }
    a
}

impl Rat {
    fn new(num: u128, den: u128) -> Option<Self> {
        if den == 0 {
            return None;
        }
        let g = gcd_u128(num, den);
        Some(Rat { num: num / g, den: den / g })
    }

    fn parse(s: &str) -> Option<Self> {
        let s = s.trim();
        if s.is_empty() {
            return None;
        }
        let s = s.strip_prefix('+').unwrap_or(s);
        if s.starts_with('-') {
            return None;
        }
        if let Some((a, b)) = s.split_once('/') {
            let num: u128 = a.trim().parse().ok()?;
            let den: u128 = b.trim().parse().ok()?;
            return Rat::new(num, den);
        }
        if let Some((ip, fp)) = s.split_once('.') {
            if ip.is_empty() && fp.is_empty() {
                return None;
            }
            if !ip.bytes().all(|c| c.is_ascii_digit()) || !fp.bytes().all(|c| c.is_ascii_digit()) {
                return None;
            }
            let mut num: u128 = if ip.is_empty() { 0 } else { ip.parse().ok()? };
            let mut den: u128 = 1;
            for b in fp.bytes() {
                num = num.checked_mul(10)?.checked_add((b - b'0') as u128)?;
                den = den.checked_mul(10)?;
            }
            return Rat::new(num, den);
        }
        if !s.bytes().all(|c| c.is_ascii_digit()) {
            return None;
        }
        let num: u128 = s.parse().ok()?;
        Rat::new(num, 1)
    }

    fn lt(self, other: Self) -> bool {
        match (self.num.checked_mul(other.den), other.num.checked_mul(self.den)) {
            (Some(a), Some(b)) => a < b,
            _ => {
                let (mut n1, mut d1) = (self.num, self.den);
                let (mut n2, mut d2) = (other.num, other.den);
                let mut flip = false;
                loop {
                    let q1 = n1 / d1;
                    let q2 = n2 / d2;
                    if q1 != q2 {
                        return if flip { q1 > q2 } else { q1 < q2 };
                    }
                    let r1 = n1 % d1;
                    let r2 = n2 % d2;
                    if r1 == 0 && r2 == 0 {
                        return false;
                    }
                    if r1 == 0 {
                        return !flip;
                    }
                    if r2 == 0 {
                        return flip;
                    }
                    n1 = d1;
                    d1 = r1;
                    n2 = d2;
                    d2 = r2;
                    flip = !flip;
                }
            }
        }
    }

    fn avg(self, other: Self) -> Option<Self> {
        let g = gcd_u128(self.den, other.den);
        let fa = other.den / g;
        let fb = self.den / g;
        let num = self.num.checked_mul(fa)?.checked_add(other.num.checked_mul(fb)?)?;
        let den = self.den.checked_mul(fa)?.checked_mul(2)?;
        Rat::new(num, den)
    }

    fn half_diff(hi: Self, lo: Self) -> Option<Self> {
        let g = gcd_u128(hi.den, lo.den);
        let fa = lo.den / g;
        let fb = hi.den / g;
        let a = hi.num.checked_mul(fa)?;
        let b = lo.num.checked_mul(fb)?;
        if a < b {
            return None;
        }
        let den = hi.den.checked_mul(fa)?.checked_mul(2)?;
        Rat::new(a - b, den)
    }

    fn to_iv(self) -> Iv {
        u128_to_iv(self.num) / u128_to_iv(self.den)
    }
}

/// Exact outward-rounded enclosure of a u128 in f64 interval arithmetic.
#[inline]
fn u128_to_iv(v: u128) -> Iv {
    if v <= (1u128 << 53) {
        Iv::point(v as f64)
    } else {
        let f = v as f64;
        Iv::new(f.next_down(), f.next_up())
    }
}

/// Exact outward-rounded enclosure of an i128 in f64 interval arithmetic.
#[inline]
fn i128_to_iv(v: i128) -> Iv {
    if v >= 0 {
        u128_to_iv(v as u128)
    } else {
        -u128_to_iv(v.unsigned_abs())
    }
}

/// Exact 2^k as f64 for -1022 <= k <= 1023.
#[inline]
fn exact_pow2(k: i32) -> f64 {
    debug_assert!((-1022..=1023).contains(&k));
    f64::from_bits(((k + 1023) as u64) << 52)
}

/// Scale an interval by exact 2^e (arbitrary integer e), rounding outwards in subnormal/underflow range.
#[inline]
fn scale_pow2(mut x: Iv, mut e: i32) -> Iv {
    if x.lo == 0.0 && x.hi == 0.0 {
        return Iv::ZERO;
    }
    while e > 500 {
        x = x.scale(exact_pow2(500));
        e -= 500;
    }
    while e < -500 {
        x = x.scale(exact_pow2(-500));
        e += 500;
    }
    if e != 0 {
        x = x.scale(exact_pow2(e));
    }
    x
}

/// Rigorous enclosure of the exact dyadic rational `num / 2^shift` (num >= 0).
#[inline]
fn dyadic_to_iv(num: u128, shift: u32) -> Iv {
    if num == 0 {
        return Iv::ZERO;
    }
    if num <= (1u128 << 53) && shift <= 1000 {
        // Exact integer * exact normal power of two => exact in IEEE 754 f64.
        let v = (num as f64) * exact_pow2(-(shift as i32));
        return Iv::point(v);
    }
    let bits = 128 - num.leading_zeros();
    if bits <= 53 {
        scale_pow2(Iv::point(num as f64), -(shift as i32))
    } else {
        let drop = bits - 53;
        let lo_m = (num >> drop) as u64;
        let mask = (1u128 << drop) - 1;
        let hi_m = lo_m + if (num & mask) != 0 { 1 } else { 0 };
        let e = (drop as i32) - (shift as i32);
        scale_pow2(Iv::new(lo_m as f64, hi_m as f64), e)
    }
}

/// Multiply two non-negative finite intervals outward-rounded (2 muls instead of 4).
#[inline]
fn mul_nonneg(a: Iv, b: Iv) -> Iv {
    debug_assert!(a.lo >= 0.0 && b.lo >= 0.0);
    Iv::new((a.lo * b.lo).next_down().max(0.0), (a.hi * b.hi).next_up())
}

/// Rigorous enclosure of base^exp for base > 0 using interval ln and exp.
#[inline]
fn iv_pow(base: Iv, exp: Iv) -> Iv {
    (base.ln() * exp).exp()
}

/// Rigorous enclosure of n^{-s} for integer n >= 1.
#[inline]
fn n_pow_neg(n: usize, s: Iv) -> Iv {
    if n == 1 {
        Iv::ONE
    } else {
        (-(s * Iv::point(n as f64).ln())).exp()
    }
}

// ============================================================================
// 2. Rigorous interval cos/sin (NO libm): exact dyadic octant reduction + Taylor
// ============================================================================

/// Universal Lagrange remainders on |u| <= 0.786:
///   |R_cos| <= 0.786^18 / 18! = 2.067e-18 < 2.1e-18,
///   |R_sin| <= 0.786^19 / 19! = 8.550e-20 < 8.6e-20.
const REM_COS_MAX: f64 = 2.1e-18;
const REM_SIN_MAX: f64 = 8.6e-20;

/// Precomputed exact enclosures of 1/k! (for pure-Iv cross-check) and rounded alternating
/// Taylor coefficients C_k = fl((-1)^k/(2k)!), S_k = fl((-1)^k/(2k+1)!) for Higham-bounded fast Horner.
struct TrigTables {
    inv_fact: [Iv; 18],
    cos_f64: [f64; 9],
    sin_f64: [f64; 9],
}

impl TrigTables {
    fn new() -> Self {
        let mut inv_fact = [Iv::ONE; 18];
        let mut cos_f64 = [0.0f64; 9];
        let mut sin_f64 = [0.0f64; 9];
        let mut f = 1u64;
        cos_f64[0] = 1.0;
        for k in 1..18 {
            f *= k as u64;
            debug_assert!(f < (1u64 << 53)); // 17! < 2^53 is exact in f64
            inv_fact[k] = Iv::ONE / Iv::point(f as f64);
            let sign = if (k / 2) % 2 == 0 { 1.0 } else { -1.0 };
            if k % 2 == 0 {
                cos_f64[k / 2] = sign / (f as f64);
            } else {
                sin_f64[k / 2] = sign / (f as f64);
            }
        }
        TrigTables { inv_fact, cos_f64, sin_f64 }
    }

    /// Reference pure-interval Horner evaluation of (cos(u), sin(u)) on |u| <= 0.786.
    /// Used for wide intervals and as independent ground truth in `cos_sin_fast_vs_slow` unit test.
    fn cos_sin_small_slow(&self, u: Iv) -> (Iv, Iv) {
        let um = u.mag();
        if !um.is_finite() || um > 0.786 {
            return (Iv::new(-1.0, 1.0), Iv::new(-1.0, 1.0));
        }
        let u2 = u.sqr();
        let mut c = self.inv_fact[16];
        let mut s = self.inv_fact[17];
        for k in (0..8).rev() {
            let tc = if k % 2 == 0 { self.inv_fact[2 * k] } else { -self.inv_fact[2 * k] };
            let ts = if k % 2 == 0 { self.inv_fact[2 * k + 1] } else { -self.inv_fact[2 * k + 1] };
            c = tc + c * u2;
            s = ts + s * u2;
        }
        s = u * s;
        let c = c + Iv::sym(REM_COS_MAX);
        let s = s + Iv::sym(REM_SIN_MAX);
        (
            Iv::new(c.lo.max(-1.0), c.hi.min(1.0)),
            Iv::new(s.lo.max(-1.0), s.hi.min(1.0)),
        )
    }

    /// Fast rigorous enclosure of (cos(u), sin(u)) for narrow |u| <= 0.786 (same Higham eq. (5.3)
    /// principle as `interval::exp_fast`, cross-checked against `cos_sin_small_slow` over 50,000 points).
    ///
    /// Error proof at midpoint um with |um| <= 0.786 (u_mach = 2^-53, no FMA contraction in Rust):
    ///   - x2 = fl(um * um) has |x2 - um^2| <= u_mach * um^2 => |x2^k - um^{2k}| <= gamma_k * um^{2k}.
    ///   - |C_k - (-1)^k/(2k)!| <= u_mach / (2k)!; degree-8 Horner adds <= gamma_16 * sum |C_k| x2^k.
    ///   - Combined polynomial error <= (gamma_16 + gamma_8 + u_mach + O(u^2)) * cosh(0.786) < 3.70e-15.
    ///   - Lagrange remainder |R_cos| <= 2.1e-18; similarly for sin, total error < 2.52e-15.
    ///   - Variation over [u.lo, u.hi]: |cos'| <= 1, |sin'| <= 1 => <= rho = max(u.hi - um, um - u.lo).
    /// Taking base error 5.0e-15 (35%+ margin) and outward-rounded rho gives a strict enclosure.
    #[inline]
    fn cos_sin_small(&self, u: Iv) -> (Iv, Iv) {
        let um = u.mag();
        if !um.is_finite() || um > 0.786 {
            return (Iv::new(-1.0, 1.0), Iv::new(-1.0, 1.0));
        }
        let mid = u.mid();
        let rho = (u.hi - mid).next_up().max((mid - u.lo).next_up());
        if rho > 1e-6 {
            return self.cos_sin_small_slow(u);
        }
        let x2 = mid * mid;
        let cc = &self.cos_f64;
        let sc = &self.sin_f64;
        let mut c = cc[8];
        let mut s = sc[8];
        c = c * x2 + cc[7]; s = s * x2 + sc[7];
        c = c * x2 + cc[6]; s = s * x2 + sc[6];
        c = c * x2 + cc[5]; s = s * x2 + sc[5];
        c = c * x2 + cc[4]; s = s * x2 + sc[4];
        c = c * x2 + cc[3]; s = s * x2 + sc[3];
        c = c * x2 + cc[2]; s = s * x2 + sc[2];
        c = c * x2 + cc[1]; s = s * x2 + sc[1];
        c = c * x2 + cc[0]; s = s * x2 + sc[0];
        s *= mid;
        let err = (5.0e-15 + rho).next_up();
        (
            Iv::new((c - err).next_down().max(-1.0), (c + err).next_up().min(1.0)),
            Iv::new((s - err).next_down().max(-1.0), (s + err).next_up().min(1.0)),
        )
    }

    /// Exact dyadic phase reduction using bitmask & shift (zero 128-bit division):
    /// computes (cos(pi * num / 2^shift), sin(pi * num / 2^shift)).
    #[inline]
    fn cos_sin_pi_dyadic(&self, num: i128, shift: u32, pi: Iv) -> (Iv, Iv) {
        let (num_s, s_bits) = if shift < 2 {
            (num << (2 - shift), 2u32)
        } else {
            (num, shift)
        };
        debug_assert!(s_bits <= 125);
        // Power-of-two period 2^{s_bits + 1}: two's-complement bitmask equals rem_euclid exactly.
        let period_mask: u128 = (1u128 << (s_bits + 1)) - 1;
        let r: u128 = (num_s as u128) & period_mask;
        let q_shift = s_bits - 2;
        let q: u128 = 1u128 << q_shift; // 1/4 in units of 2^{-s_bits}
        let oct = (r >> q_shift) as u8; // 0..=7
        let rem = r & (q - 1);          // in [0, q)
        let arg_num = if (oct & 1) == 0 { rem } else { q - rem };
        let (ca, sa) = if arg_num == 0 {
            (Iv::ONE, Iv::ZERO)
        } else {
            let u = if arg_num <= (1u128 << 53) && s_bits <= 1000 {
                pi.scale((arg_num as f64) * exact_pow2(-(s_bits as i32)))
            } else {
                dyadic_to_iv(arg_num, s_bits) * pi
            };
            self.cos_sin_small(u)
        };
        match oct {
            0 => (ca, sa),
            1 => (sa, ca),
            2 => (-sa, ca),
            3 => (-ca, sa),
            4 => (-ca, -sa),
            5 => (-sa, -ca),
            6 => (sa, -ca),
            7 => (ca, -sa),
            _ => unreachable!(),
        }
    }

    /// Fast u64 path for exact non-negative dyadic phases when shift <= 50 (all F42/F44 leaves).
    #[inline]
    fn cos_sin_pi_dyadic_u64(&self, num: u64, shift: u32, inv_pow2: f64, pi: Iv) -> (Iv, Iv) {
        debug_assert!(shift >= 2 && shift <= 50);
        let period_mask: u64 = (1u64 << (shift + 1)) - 1;
        let r = num & period_mask;
        let q_shift = shift - 2;
        let q = 1u64 << q_shift;
        let oct = (r >> q_shift) as u8;
        let rem = r & (q - 1);
        let arg_num = if (oct & 1) == 0 { rem } else { q - rem };
        let (ca, sa) = if arg_num == 0 {
            (Iv::ONE, Iv::ZERO)
        } else {
            // arg_num <= 2^{48} < 2^{53} and inv_pow2 = 2^{-shift} >= 2^{-50}: product is exact!
            let u = pi.scale((arg_num as f64) * inv_pow2);
            self.cos_sin_small(u)
        };
        match oct {
            0 => (ca, sa),
            1 => (sa, ca),
            2 => (-sa, ca),
            3 => (-ca, sa),
            4 => (-ca, -sa),
            5 => (-sa, -ca),
            6 => (sa, -ca),
            7 => (ca, -sa),
            _ => unreachable!(),
        }
    }

    /// General radian interval (cos(x), sin(x)) without libm (used for --sound C6 heights t*ln(n)).
    fn cos_sin_rad(&self, x: Iv, pi: Iv) -> (Iv, Iv) {
        if !x.lo.is_finite() || !x.hi.is_finite() || x.width() > 1.5 {
            return (Iv::new(-1.0, 1.0), Iv::new(-1.0, 1.0));
        }
        let half_pi = pi.scale(0.5);
        let k_f = (x.mid() / (std::f64::consts::PI * 0.5)).round();
        if !k_f.is_finite() || k_f.abs() > 1e15 {
            return (Iv::new(-1.0, 1.0), Iv::new(-1.0, 1.0));
        }
        let k = k_f as i64;
        let r = x - half_pi.scale(k as f64);
        if r.mag() > 0.786 {
            return (Iv::new(-1.0, 1.0), Iv::new(-1.0, 1.0));
        }
        let (cr, sr) = self.cos_sin_small(r);
        match k.rem_euclid(4) {
            0 => (cr, sr),
            1 => (-sr, cr),
            2 => (-cr, -sr),
            3 => (sr, -cr),
            _ => unreachable!(),
        }
    }
}

// ============================================================================
// 3. Materials: exact integer coefficients, tails, and C2 lower-bound tails
// ============================================================================

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Material {
    NaCl,
    CsCl,
    ZnS,
    Cb2D,
    Cb2DShift,
    E8,
    // F46/F47 additions (producer: Claude; V2 by agy still owed). All are subsets of Z^3 in the stated coordinates,
    // so they reuse the Z^3 enumeration and the Z^3 tail scaled by q_max = max |q(x)|.
    Cs,       // simple cubic Z^3, q = 1
    Fcc,      // D3 = {x in Z^3 : x1+x2+x3 even}, q = 1
    Bcc,      // all coordinates of equal parity (doubled coordinates), q = 1
    Cuprite,  // Cu2O, coordinates x4, seen from an O site: O +2, Cu -1
    PerovA,   // ideal cubic perovskite ABO3, coordinates x2, origin A: by parity sum, 0 -> +2, 3 -> +4, 2 -> -2
    PerovB,   // same, origin B
    PerovO,   // same, origin O
    Wurtzite, // F48 ideal wurtzite ZnS (c/a = sqrt(8/3), u = 3/8), integer norm n = 72|x|^2 = 8(D1^2-D1D2+D2^2)+3D3^2
    // F49 addition (producer: Claude; V2 by another family owed): alternating sum of Z^6, a(n) = (-1)^n r6(n), abscissa 3.
    // Coefficients here by Jacobi's divisor formula (the search binary uses convolution of r2 instead).
    Z6Alt,
}

impl Material {
    fn parse(s: &str) -> Option<Self> {
        match s {
            "nacl" => Some(Material::NaCl),
            "cscl" => Some(Material::CsCl),
            "zns" => Some(Material::ZnS),
            "cb2d" => Some(Material::Cb2D),
            "cb2dshift" => Some(Material::Cb2DShift),
            "e8" => Some(Material::E8),
            "cs" => Some(Material::Cs),
            "fcc" => Some(Material::Fcc),
            "bcc" => Some(Material::Bcc),
            "cuprite" => Some(Material::Cuprite),
            "perovA" => Some(Material::PerovA),
            "perovB" => Some(Material::PerovB),
            "perovO" => Some(Material::PerovO),
            "wurtzite" => Some(Material::Wurtzite),
            "z6alt" => Some(Material::Z6Alt),
            _ => None,
        }
    }

    fn name(self) -> &'static str {
        match self {
            Material::NaCl => "nacl",
            Material::CsCl => "cscl",
            Material::ZnS => "zns",
            Material::Cb2D => "cb2d",
            Material::Cb2DShift => "cb2dshift",
            Material::E8 => "e8",
            Material::Cs => "cs",
            Material::Fcc => "fcc",
            Material::Bcc => "bcc",
            Material::Cuprite => "cuprite",
            Material::PerovA => "perovA",
            Material::PerovB => "perovB",
            Material::PerovO => "perovO",
            Material::Wurtzite => "wurtzite",
            Material::Z6Alt => "z6alt",
        }
    }

    /// max |q(x)| over the sites; the Z^3 tail and the C2 lower bound are both scaled by it.
    fn q_max(self) -> f64 {
        match self {
            Material::Cuprite => 2.0,
            Material::PerovA | Material::PerovB | Material::PerovO => 4.0,
            _ => 1.0,
        }
    }

    /// Parity offset of the three perovskite origins.
    fn perov_offset(self) -> (i64, i64, i64) {
        match self {
            Material::PerovA => (0, 0, 0),
            Material::PerovB => (1, 1, 1),
            Material::PerovO => (1, 1, 0),
            _ => unreachable!(),
        }
    }

    /// Minimum abscissa of absolute convergence (exact rational).
    fn s_min(self) -> Rat {
        match self {
            Material::NaCl | Material::CsCl | Material::ZnS => Rat { num: 3, den: 2 },
            Material::Cs | Material::Fcc | Material::Bcc | Material::Cuprite | Material::PerovA | Material::PerovB | Material::PerovO | Material::Wurtzite => Rat { num: 3, den: 2 },
            Material::Cb2D | Material::Cb2DShift => Rat { num: 1, den: 1 },
            Material::E8 => Rat { num: 4, den: 1 },
            Material::Z6Alt => Rat { num: 3, den: 1 },
        }
    }

    /// Reference sigma for C2 tail check (in addition to s1).
    fn s_ref(self) -> (Rat, &'static str) {
        match self {
            Material::NaCl | Material::CsCl | Material::ZnS => (Rat { num: 11, den: 5 }, "2.2"),
            Material::Cs | Material::Fcc | Material::Bcc | Material::Cuprite | Material::PerovA | Material::PerovB | Material::PerovO | Material::Wurtzite => (Rat { num: 11, den: 5 }, "2.2"),
            Material::Cb2D | Material::Cb2DShift => (Rat { num: 3, den: 2 }, "1.5"),
            Material::E8 => (Rat { num: 9, den: 2 }, "4.5"),
            Material::Z6Alt => (Rat { num: 7, den: 2 }, "3.5"),
        }
    }
}

fn primes_up_to(m: usize) -> Vec<usize> {
    let mut pr = Vec::new();
    for p in 2..=m {
        let mut is_p = true;
        let mut q = 2usize;
        while q * q <= p {
            if p % q == 0 {
                is_p = false;
                break;
            }
            q += 1;
        }
        if is_p {
            pr.push(p);
        }
    }
    pr
}

/// Point charge q(x, y, z) for every Z^3-embedded cubic material (single charge per Z^3 site).
#[inline]
fn z3_site_charge(mat: Material, x: i64, y: i64, z: i64) -> i128 {
    match mat {
        Material::Cs => 1,
        Material::Fcc => {
            if (x + y + z).rem_euclid(2) == 0 { 1 } else { 0 }
        }
        Material::Bcc => {
            if x.rem_euclid(2) == y.rem_euclid(2) && y.rem_euclid(2) == z.rem_euclid(2) { 1 } else { 0 }
        }
        Material::Cuprite => {
            match (x.rem_euclid(4), y.rem_euclid(4), z.rem_euclid(4)) {
                (0, 0, 0) | (2, 2, 2) => 2,
                (1, 1, 1) | (3, 3, 1) | (3, 1, 3) | (1, 3, 3) => -1,
                _ => 0,
            }
        }
        Material::PerovA | Material::PerovB | Material::PerovO => {
            let (o1, o2, o3) = mat.perov_offset();
            match (x + o1).rem_euclid(2) + (y + o2).rem_euclid(2) + (z + o3).rem_euclid(2) {
                0 => 2,
                3 => 4,
                2 => -2,
                _ => 0,
            }
        }
        Material::NaCl => {
            if (x + y + z).rem_euclid(2) == 0 { 1 } else { -1 }
        }
        Material::CsCl => {
            let ex = x.rem_euclid(2) == 0;
            let ey = y.rem_euclid(2) == 0;
            let ez = z.rem_euclid(2) == 0;
            if ex && ey && ez {
                1
            } else if !ex && !ey && !ez {
                -1
            } else {
                0
            }
        }
        Material::ZnS => {
            let ex = x.rem_euclid(2) == 0;
            let ey = y.rem_euclid(2) == 0;
            let ez = z.rem_euclid(2) == 0;
            if ex && ey && ez {
                if (x.div_euclid(2) + y.div_euclid(2) + z.div_euclid(2)).rem_euclid(2) == 0 {
                    1
                } else {
                    0
                }
            } else if !ex && !ey && !ez {
                if ((x - 1).div_euclid(2) + (y - 1).div_euclid(2) + (z - 1).div_euclid(2))
                    .rem_euclid(2)
                    == 0
                {
                    -1
                } else {
                    0
                }
            } else {
                0
            }
        }
        _ => unreachable!(),
    }
}

const WURTZITE_OFFSETS: [(i64, i64, i64, i128); 4] = [
    (0, 0, 0, 1),
    (1, 2, 4, 1),
    (0, 0, 3, -1),
    (1, 2, 7, -1),
];

/// Independent exact integer coefficient enumerator for all 15 materials.
fn exact_coefs(mat: Material, n_max: usize) -> Vec<i128> {
    let mut a = vec![0i128; n_max + 1];
    match mat {
        Material::NaCl | Material::CsCl | Material::ZnS | Material::Cs | Material::Fcc | Material::Bcc | Material::Cuprite | Material::PerovA | Material::PerovB | Material::PerovO => {
            let r = (n_max as f64).sqrt() as i64 + 1;
            for x in -r..=r {
                let x2 = x * x;
                if x2 > n_max as i64 {
                    continue;
                }
                for y in -r..=r {
                    let xy = x2 + y * y;
                    if xy > n_max as i64 {
                        continue;
                    }
                    for z in -r..=r {
                        let n = xy + z * z;
                        if n <= 0 || n as usize > n_max {
                            continue;
                        }
                        a[n as usize] += z3_site_charge(mat, x, y, z);
                    }
                }
            }
        }
        Material::Wurtzite => {
            // n = 8(D1^2 - D1*D2 + D2^2) + 3*D3^2 <= n_max implies 6*D_i^2 <= n_max (i=1,2) and 3*D3^2 <= n_max.
            let r1 = ((n_max as f64 / 6.0).sqrt() / 3.0) as i64 + 3;
            let r3 = ((n_max as f64 / 3.0).sqrt() / 8.0) as i64 + 3;
            for m1 in -r1..=r1 {
                for m2 in -r1..=r1 {
                    for m3 in -r3..=r3 {
                        for &(o1, o2, o3, q) in &WURTZITE_OFFSETS {
                            let d1 = 3 * m1 + o1;
                            let d2 = 3 * m2 + o2;
                            let d3 = 8 * m3 + o3;
                            let n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3;
                            if n > 0 && (n as usize) <= n_max {
                                a[n as usize] += q;
                            }
                        }
                    }
                }
            }
        }
        Material::Cb2D | Material::Cb2DShift => {
            let r = (n_max as f64).sqrt() as i64 + 1;
            for x in -r..=r {
                let x2 = x * x;
                if x2 > n_max as i64 {
                    continue;
                }
                for y in -r..=r {
                    let n = x2 + y * y;
                    if n <= 0 || n as usize > n_max {
                        continue;
                    }
                    let c: i128 = match mat {
                        Material::Cb2D => {
                            if n % 2 == 0 { 1 } else { -1 }
                        }
                        Material::Cb2DShift => {
                            if n % 2 == 0 { -3 } else { 1 }
                        }
                        _ => unreachable!(),
                    };
                    a[n as usize] += c;
                }
            }
        }
        Material::E8 => {
            let m_max = n_max / 2;
            let mut sig3 = vec![0i128; m_max + 1];
            for d in 1..=m_max {
                let d3 = (d as i128) * (d as i128) * (d as i128);
                let mut mult = d;
                while mult <= m_max {
                    sig3[mult] += d3;
                    mult += d;
                }
            }
            for m in 1..=m_max {
                a[2 * m] = 240 * sig3[m];
            }
        }
        Material::Z6Alt => {
            let r6 = r6_jacobi(n_max);
            for n in 1..=n_max {
                a[n] = if n % 2 == 0 { r6[n] as i128 } else { -(r6[n] as i128) };
            }
        }
    }
    a
}

/// F49. The two constants of the bounds 8 n^2 <= r6(n) <= (5 pi^2 / 2) n^2 (n >= 1), used by `TailC2Data::lower_bound` and by
/// `tail_upper`. They are named so that the unit tests compare the same numbers with r6(n)/n^2 (V2 by agy, 27 Dec 2026: with
/// the literals written twice, a lower constant changed to 14 in the code was seen by no test).
const Z6ALT_LOWER: f64 = 8.0;
const Z6ALT_UPPER_OVER_PI2: f64 = 2.5;

/// r6(n) for n <= n_max by Jacobi's formula r6(n) = 16 sum_{d|n} chi(n/d) d^2 - 4 sum_{d|n} chi(d) d^2, chi = chi_{-4}.
/// (F49. The unit test `z6alt_coefficients_and_tail` compares it with the direct count of points of Z^6.)
fn r6_jacobi(n_max: usize) -> Vec<u128> {
    let chi = |d: usize| -> i128 {
        match d % 4 {
            1 => 1,
            3 => -1,
            _ => 0,
        }
    };
    let mut acc = vec![0i128; n_max + 1];
    for d in 1..=n_max {
        let d2 = (d as i128) * (d as i128);
        let mut n = d;
        let mut e = 1usize;
        while n <= n_max {
            acc[n] += (16 * chi(e) - 4 * chi(d)) * d2;
            n += d;
            e += 1;
        }
    }
    let mut out = vec![0u128; n_max + 1];
    for n in 1..=n_max {
        assert!(acc[n] > 0, "r6({}) must be positive", n);
        out[n] = acc[n] as u128;
    }
    out
}

/// Rigorous enclosure of zeta(3) = sum_{k>=1} 1/k^3 by exact partial sum + integral comparison:
///   1/(2*(K+1)^2) < sum_{k>K} 1/k^3 < 1/(2*K^2).
fn zeta3_iv() -> Iv {
    const K: usize = 10_000;
    let mut s = Iv::ZERO;
    for k in (1..=K).rev() {
        let kf = Iv::point(k as f64);
        let k3 = kf * kf * kf;
        s = s + Iv::ONE / k3;
    }
    let k_lo = Iv::point((K + 1) as f64);
    let k_hi = Iv::point(K as f64);
    let rem_lo = (Iv::ONE / (k_lo * k_lo).scale(2.0)).lo;
    let rem_hi = (Iv::ONE / (k_hi * k_hi).scale(2.0)).hi;
    s + Iv::new(rem_lo, rem_hi)
}

/// Rigorous upper bound of sum_{n > N} |a(n)| n^{-sigma} for each material.
fn tail_upper(mat: Material, sig: Iv, n_max: usize, pi: Iv, zeta3: Iv) -> Iv {
    match mat {
        Material::NaCl | Material::CsCl | Material::ZnS | Material::Cs | Material::Fcc | Material::Bcc | Material::Cuprite | Material::PerovA | Material::PerovB | Material::PerovO => {
            let r = Iv::point(n_max as f64).sqrt();
            let h = Iv::point(3.0).sqrt().scale(0.5);
            let rmh = r - h;
            let two_s = sig.scale(2.0);
            let factor = iv_pow(r / rmh, two_s);
            let pwr = iv_pow(rmh, Iv::point(3.0) - two_s);
            (factor * pi.scale(4.0) * pwr / (two_s - Iv::point(3.0))).scale(mat.q_max())
        }
        Material::Wurtzite => {
            // Ideal wurtzite (c/a = sqrt(8/3), u = 3/8), integer norm n = 72|x|^2.
            // Transitive Voronoi tessellation of the 4-site basis: physical cell volume sqrt(2)/4,
            // exact covering radius h = sqrt(41/96). In scaled coordinates x_tilde = sqrt(72) x:
            // cell volume = 72^(3/2) * sqrt(2)/4 = 216 (exact integer), covering radius h_tilde = sqrt(123)/2.
            let r = Iv::point(n_max as f64).sqrt();
            let h = Iv::point(123.0).sqrt().scale(0.5);
            if r.lo <= h.hi {
                return Iv::ENTIRE;
            }
            let rmh = r - h;
            let two_s = sig.scale(2.0);
            let factor = iv_pow(r / rmh, two_s);
            let pwr = iv_pow(rmh, Iv::point(3.0) - two_s);
            factor * pi.scale(4.0) * pwr / (two_s - Iv::point(3.0)).scale(216.0)
        }
        Material::Cb2D | Material::Cb2DShift => {
            let mult = if mat == Material::Cb2D { 1.0 } else { 3.0 };
            let r = Iv::point(n_max as f64).sqrt();
            let h = Iv::point(2.0).sqrt().scale(0.5);
            let rmh = r - h;
            let two_s = sig.scale(2.0);
            let factor = iv_pow(r / rmh, two_s);
            let pwr = iv_pow(rmh, Iv::point(2.0) - two_s);
            (factor * pi.scale(2.0) * pwr / (two_s - Iv::point(2.0))).scale(mult)
        }
        Material::E8 => {
            let m0 = (n_max / 2) as f64;
            let two_neg_s = iv_pow(Iv::point(2.0), -sig);
            let m0_pwr = iv_pow(Iv::point(m0), Iv::point(4.0) - sig);
            (two_neg_s * zeta3 * m0_pwr / (sig - Iv::point(4.0))).scale(240.0)
        }
        Material::Z6Alt => {
            // r6(n) <= (16 + 4) n^2 sum_{e odd} e^-2 = (5 pi^2 / 2) n^2: in Jacobi's formula each of the two divisor sums is
            // at most n^2 sum_{e odd} e^-2 = n^2 pi^2 / 8 in absolute value. And sum_{n > N} n^(2-sig) <= N^(3-sig)/(sig-3).
            // (V2, agy: for the second sum and n even the step was missing. Write n = 2^a m with m odd: the d that count are
            // the divisors of m, and sum_{d|m} d^2 = m^2 sum_{f|m} f^-2 < m^2 pi^2/8 <= n^2 pi^2/8. For the first sum the e
            // that count are the odd e = n/d, so it is n^2 |sum chi(e)/e^2| < n^2 pi^2/8 directly.)
            let pwr = iv_pow(Iv::point(n_max as f64), Iv::point(3.0) - sig);
            (pi * pi).scale(Z6ALT_UPPER_OVER_PI2) * pwr / (sig - Iv::point(3.0))
        }
    }
}

/// Precomputed exact counts on N < n <= 2N for C2 lower-bound tail check.
/// Note (V2 hardening): `c2_qmax` is derived directly by scanning `|z3_site_charge|` over a full 4x4x4
/// period supercell rather than calling `Material::q_max()`, so any mutation of `Material::q_max()`
/// (such as setting `q_max = 1.0` for perovskite or cuprite) is caught by C2 instead of scaling both sides down.
struct TailC2Data {
    counts: Vec<(usize, u128)>,
    n_max: usize,
    mat: Material,
    c2_qmax: u128,
}

impl TailC2Data {
    fn build(mat: Material, n_max: usize) -> Self {
        let two_n = 2 * n_max;
        let mut counts = Vec::new();
        let mut c2_qmax: u128 = 1;
        match mat {
            Material::NaCl | Material::CsCl | Material::ZnS | Material::Cs | Material::Fcc | Material::Bcc | Material::Cuprite | Material::PerovA | Material::PerovB | Material::PerovO => {
                let mut qm: u128 = 0;
                for x in 0..4i64 {
                    for y in 0..4i64 {
                        for z in 0..4i64 {
                            let aq = z3_site_charge(mat, x, y, z).unsigned_abs();
                            if aq > qm {
                                qm = aq;
                            }
                        }
                    }
                }
                c2_qmax = qm.max(1);
                let mut cnt = vec![0u64; n_max + 1];
                let r = (two_n as f64).sqrt() as i64 + 1;
                for x in -r..=r {
                    let x2 = x * x;
                    if x2 > two_n as i64 {
                        continue;
                    }
                    for y in -r..=r {
                        let xy = x2 + y * y;
                        if xy > two_n as i64 {
                            continue;
                        }
                        for z in -r..=r {
                            let n = (xy + z * z) as usize;
                            if n > n_max && n <= two_n {
                                cnt[n - n_max - 1] += 1;
                            }
                        }
                    }
                }
                for (i, &c) in cnt.iter().enumerate() {
                    if c > 0 {
                        counts.push((n_max + 1 + i, (c as u128) * c2_qmax));
                    }
                }
            }
            Material::Wurtzite => {
                let mut cnt = vec![0u64; n_max + 1];
                let r1 = ((two_n as f64 / 6.0).sqrt() / 3.0) as i64 + 3;
                let r3 = ((two_n as f64 / 3.0).sqrt() / 8.0) as i64 + 3;
                for m1 in -r1..=r1 {
                    for m2 in -r1..=r1 {
                        for m3 in -r3..=r3 {
                            for &(o1, o2, o3, _) in &WURTZITE_OFFSETS {
                                let d1 = 3 * m1 + o1;
                                let d2 = 3 * m2 + o2;
                                let d3 = 8 * m3 + o3;
                                let n = 8 * (d1 * d1 - d1 * d2 + d2 * d2) + 3 * d3 * d3;
                                if n > n_max as i64 && n <= two_n as i64 {
                                    cnt[(n as usize) - n_max - 1] += 1;
                                }
                            }
                        }
                    }
                }
                for (i, &c) in cnt.iter().enumerate() {
                    if c > 0 {
                        counts.push((n_max + 1 + i, c as u128));
                    }
                }
            }
            Material::Cb2D | Material::Cb2DShift => {
                let mult: u128 = if mat == Material::Cb2D { 1 } else { 3 };
                let mut cnt = vec![0u64; n_max + 1];
                let r = (two_n as f64).sqrt() as i64 + 1;
                for x in -r..=r {
                    let x2 = x * x;
                    if x2 > two_n as i64 {
                        continue;
                    }
                    for y in -r..=r {
                        let n = (x2 + y * y) as usize;
                        if n > n_max && n <= two_n {
                            cnt[n - n_max - 1] += 1;
                        }
                    }
                }
                for (i, &c) in cnt.iter().enumerate() {
                    if c > 0 {
                        counts.push((n_max + 1 + i, (c as u128) * mult));
                    }
                }
            }
            Material::E8 => {
                let m0 = n_max / 2;
                let m_hi = n_max;
                let mut sig3 = vec![0u128; m_hi + 1];
                for d in 1..=m_hi {
                    let d3 = (d as u128) * (d as u128) * (d as u128);
                    let mut mult = d;
                    while mult <= m_hi {
                        sig3[mult] += d3;
                        mult += d;
                    }
                }
                for m in (m0 + 1)..=m_hi {
                    counts.push((2 * m, 240u128 * sig3[m]));
                }
            }
            Material::Z6Alt => {
                let r6 = r6_jacobi(two_n);
                for n in (n_max + 1)..=two_n {
                    counts.push((n, r6[n]));
                }
            }
        }
        TailC2Data { counts, n_max, mat, c2_qmax }
    }

    /// Rigorous lower bound of the true/majorant tail (exact sum on N < n <= 2N + rigorous integral beyond 2N).
    fn lower_bound(&self, sig: Iv, pi: Iv) -> Iv {
        let mut s_exact = Iv::ZERO;
        for &(n, c) in &self.counts {
            s_exact = s_exact + u128_to_iv(c) * n_pow_neg(n, sig);
        }
        let two_n = (2 * self.n_max) as f64;
        let beyond = match self.mat {
            Material::NaCl | Material::CsCl | Material::ZnS | Material::Cs | Material::Fcc | Material::Bcc | Material::Cuprite | Material::PerovA | Material::PerovB | Material::PerovO => {
                let h = Iv::point(3.0).sqrt().scale(0.5);
                let u0 = Iv::point(two_n).sqrt() + h.scale(2.0);
                let two_s = sig.scale(2.0);
                let t1 = iv_pow(u0, Iv::point(3.0) - two_s) / (two_s - Iv::point(3.0));
                let t2 = h.scale(2.0) * iv_pow(u0, Iv::point(2.0) - two_s) / (two_s - Iv::point(2.0));
                let t3 = h.sqr() * iv_pow(u0, Iv::ONE - two_s) / (two_s - Iv::ONE);
                (pi.scale(4.0) * (t1 - t2 + t3)).scale(self.c2_qmax as f64)
            }
            Material::Wurtzite => {
                let h = Iv::point(123.0).sqrt().scale(0.5);
                let u0 = Iv::point(two_n).sqrt() + h.scale(2.0);
                let two_s = sig.scale(2.0);
                let t1 = iv_pow(u0, Iv::point(3.0) - two_s) / (two_s - Iv::point(3.0));
                let t2 = h.scale(2.0) * iv_pow(u0, Iv::point(2.0) - two_s) / (two_s - Iv::point(2.0));
                let t3 = h.sqr() * iv_pow(u0, Iv::ONE - two_s) / (two_s - Iv::ONE);
                pi.scale(4.0) * (t1 - t2 + t3) / Iv::point(216.0)
            }
            Material::Cb2D | Material::Cb2DShift => {
                let mult = if self.mat == Material::Cb2D { 1.0 } else { 3.0 };
                let h = Iv::point(2.0).sqrt().scale(0.5);
                let u0 = Iv::point(two_n).sqrt() + h.scale(2.0);
                let two_s = sig.scale(2.0);
                let t1 = iv_pow(u0, Iv::point(2.0) - two_s) / (two_s - Iv::point(2.0));
                let t2 = h * iv_pow(u0, Iv::ONE - two_s) / (two_s - Iv::ONE);
                (pi.scale(2.0) * (t1 - t2)).scale(mult)
            }
            Material::E8 => {
                let n1 = Iv::point((self.n_max + 1) as f64);
                let two_neg_s = iv_pow(Iv::point(2.0), -sig);
                let pwr = iv_pow(n1, Iv::point(4.0) - sig);
                (two_neg_s * pwr / (sig - Iv::point(4.0))).scale(240.0)
            }
            Material::Z6Alt => {
                // r6(n) >= 8 n^2: 16 sum_{e|n} chi(e)/e^2 >= 16 (1 - 1/9 - 1/49 - 1/121 - 1/44) = 715028/53361 > 13.39 (the
                // last term bounds the e = 3 mod 4, e >= 15, by an integral) and 4 |sum_{d|n} chi(d) d^2| <= 4 n^2 pi^2/8
                // < 4.94 n^2; 13.39 - 4.94 = 8.45. (The comment said "> 13.4" until V2 by agy: the value is 13.39982.)
                // sum_{n > 2N} n^(2-sig) >= (2N+1)^(3-sig)/(sig-3).
                let n1 = Iv::point((2 * self.n_max + 1) as f64);
                (iv_pow(n1, Iv::point(3.0) - sig) / (sig - Iv::point(3.0))).scale(Z6ALT_LOWER)
            }
        };
        s_exact + beyond
    }
}

// ============================================================================
// 4. Minimal strict JSON parser for cert.json (zero external dependencies)
// ============================================================================

struct CertData {
    material: String,
    m: usize,
    n: usize,
    dim: usize,
    primes: Vec<usize>,
    smooth: bool,
    o2: bool,
    leaves: Vec<Vec<u32>>,
}

struct JsonParser<'a> {
    b: &'a [u8],
    i: usize,
}

impl<'a> JsonParser<'a> {
    fn new(b: &'a [u8]) -> Self {
        JsonParser { b, i: 0 }
    }

    fn skip_ws(&mut self) {
        while self.i < self.b.len() && matches!(self.b[self.i], b' ' | b'\t' | b'\r' | b'\n') {
            self.i += 1;
        }
    }

    fn peek(&mut self) -> Option<u8> {
        self.skip_ws();
        self.b.get(self.i).copied()
    }

    fn expect(&mut self, ch: u8) -> Result<(), String> {
        self.skip_ws();
        if self.b.get(self.i) == Some(&ch) {
            self.i += 1;
            Ok(())
        } else {
            Err(format!("expected '{}' at byte {}", ch as char, self.i))
        }
    }

    fn parse_string(&mut self) -> Result<String, String> {
        self.expect(b'"')?;
        let mut out = String::new();
        while self.i < self.b.len() {
            let c = self.b[self.i];
            self.i += 1;
            match c {
                b'"' => return Ok(out),
                b'\\' => {
                    if self.i >= self.b.len() {
                        return Err("unterminated escape".into());
                    }
                    let e = self.b[self.i];
                    self.i += 1;
                    match e {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\u{0008}'),
                        b'f' => out.push('\u{000C}'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        _ => return Err(format!("unsupported escape \\{} at byte {}", e as char, self.i)),
                    }
                }
                c if c < 0x20 => return Err("control character in string".into()),
                c => out.push(c as char),
            }
        }
        Err("unterminated string".into())
    }

    fn parse_exact_uint(&mut self) -> Result<usize, String> {
        self.skip_ws();
        let start = self.i;
        if self.i >= self.b.len() || !self.b[self.i].is_ascii_digit() {
            return Err(format!("expected non-negative integer at byte {}", self.i));
        }
        if self.b[self.i] == b'0' {
            self.i += 1;
        } else {
            while self.i < self.b.len() && self.b[self.i].is_ascii_digit() {
                self.i += 1;
            }
        }
        if self.i < self.b.len() && matches!(self.b[self.i], b'.' | b'e' | b'E') {
            return Err(format!("expected integer, got float at byte {}", start));
        }
        let s = std::str::from_utf8(&self.b[start..self.i]).map_err(|_| "utf8 error")?;
        s.parse::<usize>().map_err(|_| format!("integer overflow at byte {}", start))
    }

    fn parse_bool(&mut self) -> Result<bool, String> {
        self.skip_ws();
        if self.b[self.i..].starts_with(b"true") {
            self.i += 4;
            Ok(true)
        } else if self.b[self.i..].starts_with(b"false") {
            self.i += 5;
            Ok(false)
        } else {
            Err(format!("expected boolean at byte {}", self.i))
        }
    }

    fn parse_uint_array(&mut self) -> Result<Vec<usize>, String> {
        self.expect(b'[')?;
        let mut v = Vec::new();
        if self.peek() == Some(b']') {
            self.i += 1;
            return Ok(v);
        }
        loop {
            v.push(self.parse_exact_uint()?);
            match self.peek() {
                Some(b',') => self.i += 1,
                Some(b']') => {
                    self.i += 1;
                    return Ok(v);
                }
                _ => return Err(format!("expected ',' or ']' at byte {}", self.i)),
            }
        }
    }

    fn parse_u32_array(&mut self) -> Result<Vec<u32>, String> {
        self.expect(b'[')?;
        let mut v = Vec::new();
        if self.peek() == Some(b']') {
            self.i += 1;
            return Ok(v);
        }
        loop {
            let x = self.parse_exact_uint()?;
            let x32 = u32::try_from(x).map_err(|_| "leaf symbol out of u32 range")?;
            v.push(x32);
            match self.peek() {
                Some(b',') => self.i += 1,
                Some(b']') => {
                    self.i += 1;
                    return Ok(v);
                }
                _ => return Err(format!("expected ',' or ']' at byte {}", self.i)),
            }
        }
    }

    fn parse_leaves(&mut self) -> Result<Vec<Vec<u32>>, String> {
        self.expect(b'[')?;
        let mut leaves = Vec::new();
        if self.peek() == Some(b']') {
            self.i += 1;
            return Ok(leaves);
        }
        loop {
            leaves.push(self.parse_u32_array()?);
            match self.peek() {
                Some(b',') => self.i += 1,
                Some(b']') => {
                    self.i += 1;
                    return Ok(leaves);
                }
                _ => return Err(format!("expected ',' or ']' in leaves at byte {}", self.i)),
            }
        }
    }

    fn skip_value(&mut self) -> Result<(), String> {
        match self.peek() {
            Some(b'"') => {
                let _ = self.parse_string()?;
                Ok(())
            }
            Some(b'{') => {
                self.i += 1;
                if self.peek() == Some(b'}') {
                    self.i += 1;
                    return Ok(());
                }
                loop {
                    let _ = self.parse_string()?;
                    self.expect(b':')?;
                    self.skip_value()?;
                    match self.peek() {
                        Some(b',') => self.i += 1,
                        Some(b'}') => {
                            self.i += 1;
                            return Ok(());
                        }
                        _ => return Err(format!("malformed object at byte {}", self.i)),
                    }
                }
            }
            Some(b'[') => {
                self.i += 1;
                if self.peek() == Some(b']') {
                    self.i += 1;
                    return Ok(());
                }
                loop {
                    self.skip_value()?;
                    match self.peek() {
                        Some(b',') => self.i += 1,
                        Some(b']') => {
                            self.i += 1;
                            return Ok(());
                        }
                        _ => return Err(format!("malformed array at byte {}", self.i)),
                    }
                }
            }
            Some(b't') if self.b[self.i..].starts_with(b"true") => {
                self.i += 4;
                Ok(())
            }
            Some(b'f') if self.b[self.i..].starts_with(b"false") => {
                self.i += 5;
                Ok(())
            }
            Some(b'n') if self.b[self.i..].starts_with(b"null") => {
                self.i += 4;
                Ok(())
            }
            Some(c) if c == b'-' || c.is_ascii_digit() => {
                if c == b'-' {
                    self.i += 1;
                }
                if self.i >= self.b.len() || !self.b[self.i].is_ascii_digit() {
                    return Err("invalid number".into());
                }
                if self.b[self.i] == b'0' {
                    self.i += 1;
                } else {
                    while self.i < self.b.len() && self.b[self.i].is_ascii_digit() {
                        self.i += 1;
                    }
                }
                if self.i < self.b.len() && self.b[self.i] == b'.' {
                    self.i += 1;
                    if self.i >= self.b.len() || !self.b[self.i].is_ascii_digit() {
                        return Err("invalid fraction".into());
                    }
                    while self.i < self.b.len() && self.b[self.i].is_ascii_digit() {
                        self.i += 1;
                    }
                }
                if self.i < self.b.len() && matches!(self.b[self.i], b'e' | b'E') {
                    self.i += 1;
                    if self.i < self.b.len() && matches!(self.b[self.i], b'+' | b'-') {
                        self.i += 1;
                    }
                    if self.i >= self.b.len() || !self.b[self.i].is_ascii_digit() {
                        return Err("invalid exponent".into());
                    }
                    while self.i < self.b.len() && self.b[self.i].is_ascii_digit() {
                        self.i += 1;
                    }
                }
                Ok(())
            }
            _ => Err(format!("unexpected token at byte {}", self.i)),
        }
    }

    fn parse_cert(&mut self) -> Result<CertData, String> {
        self.expect(b'{')?;
        let mut material: Option<String> = None;
        let mut m: Option<usize> = None;
        let mut n: Option<usize> = None;
        let mut dim: Option<usize> = None;
        let mut primes: Option<Vec<usize>> = None;
        let mut smooth: Option<bool> = None;
        let mut o2: Option<bool> = None;
        let mut leaves: Option<Vec<Vec<u32>>> = None;
        let mut seen_keys = std::collections::HashSet::new();

        if self.peek() == Some(b'}') {
            return Err("empty certificate object".into());
        }
        loop {
            let key = self.parse_string()?;
            if !seen_keys.insert(key.clone()) {
                return Err(format!("duplicate JSON key '{}'", key));
            }
            self.expect(b':')?;
            match key.as_str() {
                "material" => material = Some(self.parse_string()?),
                "M" => m = Some(self.parse_exact_uint()?),
                "N" => n = Some(self.parse_exact_uint()?),
                "dim" => dim = Some(self.parse_exact_uint()?),
                "primes" => primes = Some(self.parse_uint_array()?),
                "smooth" => smooth = Some(self.parse_bool()?),
                "o2" => o2 = Some(self.parse_bool()?),
                "leaves" => leaves = Some(self.parse_leaves()?),
                _ => self.skip_value()?,
            }
            match self.peek() {
                Some(b',') => self.i += 1,
                Some(b'}') => {
                    self.i += 1;
                    break;
                }
                _ => return Err(format!("expected ',' or '}}' at byte {}", self.i)),
            }
        }
        self.skip_ws();
        if self.i != self.b.len() {
            return Err(format!("trailing bytes after JSON object at byte {}", self.i));
        }
        Ok(CertData {
            material: material.ok_or("missing 'material'")?,
            m: m.ok_or("missing 'M'")?,
            n: n.ok_or("missing 'N'")?,
            dim: dim.ok_or("missing 'dim'")?,
            primes: primes.ok_or("missing 'primes'")?,
            smooth: smooth.ok_or("missing 'smooth'")?,
            o2: o2.ok_or("missing 'o2'")?,
            leaves: leaves.ok_or("missing 'leaves'")?,
        })
    }
}

// ============================================================================
// 5. Exact Kraft = 1, prefix-free, and exact trie partition check (C1)
// ============================================================================

struct TreeCheckResult {
    kraft_eq_one: bool,
    prefix_free: bool,
    exact_partition: bool,
}

fn check_complete_tree(leaves: &[Vec<u32>], d: usize) -> TreeCheckResult {
    if d == 0 || leaves.is_empty() {
        return TreeCheckResult { kraft_eq_one: false, prefix_free: false, exact_partition: false };
    }

    let max_len = leaves.iter().map(|l| l.len()).max().unwrap_or(0);
    let kraft_eq_one = if max_len >= leaves.len() {
        false
    } else {
        let mut cnt = vec![0u128; max_len + 1];
        for l in leaves {
            cnt[l.len()] += 1;
        }
        let mut ok = true;
        for depth in (1..=max_len).rev() {
            if cnt[depth] % 2 != 0 {
                ok = false;
                break;
            }
            cnt[depth - 1] += cnt[depth] / 2;
        }
        ok && cnt[0] == 1
    };

    let mut sorted: Vec<&[u32]> = leaves.iter().map(|l| l.as_slice()).collect();
    sorted.sort_unstable();

    let mut prefix_free = true;
    for i in 0..sorted.len().saturating_sub(1) {
        let a = sorted[i];
        let b = sorted[i + 1];
        if b.len() >= a.len() && &b[..a.len()] == a {
            prefix_free = false;
            break;
        }
    }

    let max_sym = (2 * d) as u32;
    let symbols_valid = sorted.iter().all(|l| l.iter().all(|&e| e < max_sym));
    let exact_partition = if !symbols_valid {
        false
    } else {
        let mut stack = vec![(0usize, sorted.len(), 0usize)];
        let mut ok = true;
        while let Some((lo, hi, depth)) = stack.pop() {
            if hi - lo == 1 && sorted[lo].len() == depth {
                continue;
            }
            if (lo..hi).any(|i| sorted[i].len() == depth) {
                ok = false;
                break;
            }
            let first = sorted[lo][depth];
            if first % 2 != 0 {
                ok = false;
                break;
            }
            let j = first / 2;
            let s0 = 2 * j;
            let s1 = 2 * j + 1;
            let mut mid = lo;
            while mid < hi && sorted[mid][depth] == s0 {
                mid += 1;
            }
            if mid == lo || mid == hi {
                ok = false;
                break;
            }
            if (mid..hi).any(|i| sorted[i][depth] != s1) {
                ok = false;
                break;
            }
            stack.push((lo, mid, depth + 1));
            stack.push((mid, hi, depth + 1));
        }
        ok
    };

    TreeCheckResult { kraft_eq_one, prefix_free, exact_partition }
}

// ============================================================================
// 6. Contiguous CSR smooth sum & zero-allocation leaf evaluation
// ============================================================================

struct SmoothSum {
    nz_off: Vec<usize>, // length n_terms + 1
    nz_j: Vec<u16>,
    nz_k: Vec<u32>,
    w: Vec<Iv>,
    wabs: Vec<Iv>,
}

impl SmoothSum {
    fn len(&self) -> usize {
        self.w.len()
    }
}

struct EvalWorkspace {
    cs: Vec<Iv>,
    sn: Vec<Iv>,
    dre: Vec<Iv>,
    dim: Vec<Iv>,
    grad: Vec<Iv>,
    dj: Vec<u32>,
    b: Vec<u128>,
    c_u64: Vec<u64>,
    h_u64: Vec<u64>,
    c_i128: Vec<i128>,
    h_u128: Vec<u128>,
}

impl EvalWorkspace {
    fn new(n_terms: usize, d: usize) -> Self {
        EvalWorkspace {
            cs: vec![Iv::ZERO; n_terms],
            sn: vec![Iv::ZERO; n_terms],
            dre: vec![Iv::ZERO; d],
            dim: vec![Iv::ZERO; d],
            grad: vec![Iv::ZERO; d],
            dj: vec![0; d],
            b: vec![0; d],
            c_u64: vec![0; d],
            h_u64: vec![0; d],
            c_i128: vec![0; d],
            h_u128: vec![0; d],
        }
    }
}

/// Exact dyadic geometry (owned form used by --sound mode).
struct BoxGeom {
    c_num: Vec<i128>,
    h_num: Vec<u128>,
    shift: u32,
}

fn leaf_geometry_owned(path: &[u32], d: usize) -> Result<BoxGeom, String> {
    let mut dj = vec![0u32; d];
    let mut b = vec![0u128; d];
    for &e in path {
        let j = (e / 2) as usize;
        let side = (e % 2) as u128;
        dj[j] += 1;
        if dj[j] > 100 {
            return Err(format!("axis {} split depth {} exceeds exact dyadic limit 100", j, dj[j]));
        }
        b[j] = (b[j] << 1) | side;
    }
    let max_d = dj.iter().copied().max().unwrap_or(0);
    let mut c_num = vec![0i128; d];
    let mut h_num = vec![0u128; d];
    for j in 0..d {
        let sh = max_d - dj[j];
        c_num[j] = (((b[j] << 1) + 1) << sh) as i128;
        h_num[j] = 1u128 << sh;
    }
    Ok(BoxGeom { c_num, h_num, shift: max_d })
}

#[inline]
fn abs_z_upper(re: Iv, im: Iv) -> f64 {
    (Iv::point(re.mag()).sqr() + Iv::point(im.mag()).sqr()).sqrt().hi
}

#[inline]
fn abs_z_lower(re: Iv, im: Iv) -> f64 {
    (re.sqr() + im.sqr()).sqrt().lo
}

/// Fast zero-allocation leaf evaluator on the exact dyadic path.
fn evaluate_leaf(
    sum: &SmoothSum,
    path: &[u32],
    d: usize,
    pi: Iv,
    trig: &TrigTables,
    slack: Iv,
    ws: &mut EvalWorkspace,
) -> Result<(Iv, Option<Iv>), String> {
    ws.dj.fill(0);
    ws.b.fill(0);
    for &e in path {
        let j = (e / 2) as usize;
        let side = (e % 2) as u128;
        ws.dj[j] += 1;
        if ws.dj[j] > 100 {
            return Err(format!("axis {} split depth {} exceeds exact dyadic limit 100", j, ws.dj[j]));
        }
        ws.b[j] = (ws.b[j] << 1) | side;
    }
    let max_d = ws.dj.iter().copied().max().unwrap_or(0);

    // Fast u64 path when shift <= 45 (covers all practical trees with zero overflow: max k*c <= 60*d*2^46 << 2^64).
    if max_d <= 45 {
        let s_bits = max_d.max(2);
        let inv_pow2 = exact_pow2(-(s_bits as i32));
        for j in 0..d {
            let sh = s_bits - ws.dj[j];
            ws.c_u64[j] = (((ws.b[j] as u64) << 1) + 1) << sh;
            ws.h_u64[j] = 1u64 << sh;
        }
        let mut re = Iv::ZERO;
        let mut im = Iv::ZERO;
        let mut var = Iv::ZERO;
        let mut quad = Iv::ZERO;
        let n_terms = sum.len();
        for idx in 0..n_terms {
            let s0 = sum.nz_off[idx];
            let s1 = sum.nz_off[idx + 1];
            let mut ph_num: u64 = 0;
            let mut kh_num: u64 = 0;
            for p in s0..s1 {
                let j = sum.nz_j[p] as usize;
                let k = sum.nz_k[p] as u64;
                ph_num += k * ws.c_u64[j];
                kh_num += k * ws.h_u64[j];
            }
            let (cs, sn) = trig.cos_sin_pi_dyadic_u64(ph_num, s_bits, inv_pow2, pi);
            ws.cs[idx] = cs;
            ws.sn[idx] = sn;
            let wi = sum.w[idx];
            re = re + wi * cs;
            im = im - wi * sn;
            if kh_num > 0 {
                let khp = pi.scale((kh_num as f64) * inv_pow2);
                let wa = sum.wabs[idx];
                var = var + mul_nonneg(wa, khp);
                quad = quad + mul_nonneg(wa, khp.sqr());
            }
        }
        let lb1 = (re.sqr() + im.sqr()).sqrt() - var;
        if (lb1 - slack).lo > 0.0 {
            return Ok((lb1, None));
        }

        // Second-order pass using cached (cs, sn).
        let rx = re.mid();
        let iy = im.mid();
        let norm_iv = (Iv::point(rx).sqr() + Iv::point(iy).sqr()).sqrt();
        let (u_r, u_i) = if norm_iv.hi > 0.0 && norm_iv.hi.is_finite() {
            let den = Iv::point(norm_iv.hi);
            (Iv::point(rx) / den, Iv::point(iy) / den)
        } else {
            (Iv::ONE, Iv::ZERO)
        };
        ws.dre.fill(Iv::ZERO);
        ws.dim.fill(Iv::ZERO);
        for idx in 0..n_terms {
            let s0 = sum.nz_off[idx];
            let s1 = sum.nz_off[idx + 1];
            if s0 == s1 {
                continue;
            }
            let wi = sum.w[idx];
            let w_sn = wi * ws.sn[idx];
            let w_cs = wi * ws.cs[idx];
            for p in s0..s1 {
                let j = sum.nz_j[p] as usize;
                let kf = sum.nz_k[p] as f64;
                ws.dre[j] = ws.dre[j] - w_sn.scale(kf);
                ws.dim[j] = ws.dim[j] - w_cs.scale(kf);
            }
        }
        let mut lin = Iv::ZERO;
        for j in 0..d {
            let gj = u_r * ws.dre[j] + u_i * ws.dim[j];
            let hj = pi.scale((ws.h_u64[j] as f64) * inv_pow2);
            lin = lin + mul_nonneg(Iv::point(gj.mag()), hj);
        }
        let lb2 = u_r * re + u_i * im - lin - quad.scale(0.5);
        Ok((lb1, Some(lb2)))
    } else {
        // Arbitrary-depth fallback (46 <= max_d <= 100) using exact i128/u128.
        for j in 0..d {
            let sh = max_d - ws.dj[j];
            ws.c_i128[j] = (((ws.b[j] << 1) + 1) << sh) as i128;
            ws.h_u128[j] = 1u128 << sh;
        }
        let geom = BoxGeom {
            c_num: ws.c_i128.clone(),
            h_num: ws.h_u128.clone(),
            shift: max_d,
        };
        let (lb1, lb2, _, _) = evaluate_box_general(sum, &geom, pi, trig, Some(slack), ws);
        Ok((lb1, lb2))
    }
}

/// General box evaluator (exact i128 phases; used for --sound and depth > 45 fallback).
fn evaluate_box_general(
    sum: &SmoothSum,
    geom: &BoxGeom,
    pi: Iv,
    trig: &TrigTables,
    slack: Option<Iv>,
    ws: &mut EvalWorkspace,
) -> (Iv, Option<Iv>, Iv, Iv) {
    let d = geom.c_num.len();
    let mut re = Iv::ZERO;
    let mut im = Iv::ZERO;
    let mut var = Iv::ZERO;
    let mut quad = Iv::ZERO;
    let n_terms = sum.len();

    for idx in 0..n_terms {
        let s0 = sum.nz_off[idx];
        let s1 = sum.nz_off[idx + 1];
        let mut ph_num: i128 = 0;
        let mut kh_num: u128 = 0;
        for p in s0..s1 {
            let j = sum.nz_j[p] as usize;
            let k = sum.nz_k[p];
            ph_num += (k as i128) * geom.c_num[j];
            kh_num += (k as u128) * geom.h_num[j];
        }
        let (cs, sn) = trig.cos_sin_pi_dyadic(ph_num, geom.shift, pi);
        ws.cs[idx] = cs;
        ws.sn[idx] = sn;
        let wi = sum.w[idx];
        re = re + wi * cs;
        im = im - wi * sn;
        if kh_num > 0 {
            let khp = dyadic_to_iv(kh_num, geom.shift) * pi;
            let wa = sum.wabs[idx];
            var = var + mul_nonneg(wa, khp);
            quad = quad + mul_nonneg(wa, khp.sqr());
        }
    }

    let lb1 = (re.sqr() + im.sqr()).sqrt() - var;
    if let Some(sl) = slack {
        if (lb1 - sl).lo > 0.0 {
            return (lb1, None, re, im);
        }
    }

    let rx = re.mid();
    let iy = im.mid();
    let norm_iv = (Iv::point(rx).sqr() + Iv::point(iy).sqr()).sqrt();
    let (u_r, u_i) = if norm_iv.hi > 0.0 && norm_iv.hi.is_finite() {
        let den = Iv::point(norm_iv.hi);
        (Iv::point(rx) / den, Iv::point(iy) / den)
    } else {
        (Iv::ONE, Iv::ZERO)
    };

    ws.dre.fill(Iv::ZERO);
    ws.dim.fill(Iv::ZERO);
    for idx in 0..n_terms {
        let s0 = sum.nz_off[idx];
        let s1 = sum.nz_off[idx + 1];
        if s0 == s1 {
            continue;
        }
        let wi = sum.w[idx];
        let w_sn = wi * ws.sn[idx];
        let w_cs = wi * ws.cs[idx];
        for p in s0..s1 {
            let j = sum.nz_j[p] as usize;
            let kf = sum.nz_k[p] as f64;
            ws.dre[j] = ws.dre[j] - w_sn.scale(kf);
            ws.dim[j] = ws.dim[j] - w_cs.scale(kf);
        }
    }

    let mut lin = Iv::ZERO;
    for j in 0..d {
        let gj = u_r * ws.dre[j] + u_i * ws.dim[j];
        ws.grad[j] = gj;
        if geom.h_num[j] > 0 {
            let hj = dyadic_to_iv(geom.h_num[j], geom.shift) * pi;
            lin = lin + mul_nonneg(Iv::point(gj.mag()), hj);
        }
    }
    let lb2 = u_r * re + u_i * im - lin - quad.scale(0.5);
    (lb1, Some(lb2), re, im)
}

// ============================================================================
// 7. Formatting & deterministic PRNG for --sound mode
// ============================================================================

fn fmt_iv(iv: Iv, sig_digits: usize) -> String {
    if !iv.lo.is_finite() || !iv.hi.is_finite() {
        return format!("[{}, {}]", iv.lo, iv.hi);
    }
    let mid = iv.mid();
    let rad = ((iv.hi - mid).abs().max((mid - iv.lo).abs())).next_up();
    let am = mid.abs();
    if am == 0.0 || (am >= 1e-3 && am < 1e5) {
        let prec = if am == 0.0 {
            sig_digits
        } else {
            let exp = am.log10().floor() as i32;
            (sig_digits as i32 - 1 - exp).max(0) as usize
        };
        format!("[{:.prec$} +/- {:.2e}]", mid, rad, prec = prec)
    } else {
        format!("[{:.prec$e} +/- {:.2e}]", mid, rad, prec = sig_digits.saturating_sub(1))
    }
}

struct Rng(u64);

impl Rng {
    fn new(seed: u64) -> Self {
        Rng(seed)
    }
    fn next_u64(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.0 = x;
        x
    }
    fn next_usize(&mut self, bound: usize) -> usize {
        (self.next_u64() as usize) % bound
    }
    fn next_u128_below(&mut self, bound: u128) -> u128 {
        let hi = self.next_u64() as u128;
        let lo = self.next_u64() as u128;
        ((hi << 64) | lo) % bound
    }
    fn next_bit(&mut self) -> bool {
        (self.next_u64() & 1) != 0
    }
}

// ============================================================================
// 8. Main entrypoint
// ============================================================================

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Mode {
    Normal,
    Plant,
    DropLeaf,
    Sound,
}

fn check_pi() -> (Iv, bool) {
    let pi = interval::pi();
    let pi_s = interval::pi_series();
    let ok = pi_s.lo <= pi.lo
        && pi.hi <= pi_s.hi
        && pi.lo >= 3.141592653589793
        && pi.hi <= 3.141592653589794
        && pi_s.width() < 1e-13;
    (pi, ok)
}

fn control_line(name: &str, pass: bool, detail: &str) {
    let status = if pass { "pass" } else { "FAIL" };
    if detail.is_empty() {
        println!("control {}: {}", name, status);
    } else {
        println!("control {}: {} {}", name, status, detail);
    }
}

fn fail_control(name: &str) -> ! {
    println!("NO VERDICT: control failure in {}", name);
    process::exit(2);
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() != 5 && args.len() != 6 {
        eprintln!("usage: cert_check_g <nacl|cscl|zns|cb2d|cb2dshift|e8|cs|fcc|bcc|cuprite|perovA|perovB|perovO|wurtzite|z6alt> <cert.json> <s1> <s2> [--plant|drop_leaf|--sound]");
        process::exit(2);
    }
    let mat = match Material::parse(&args[1]) {
        Some(m) => m,
        None => {
            eprintln!("invalid material: {}", args[1]);
            process::exit(2);
        }
    };
    let cert_path = &args[2];
    let s1s = &args[3];
    let s2s = &args[4];
    let mode = if args.len() == 6 {
        match args[5].as_str() {
            "--plant" => Mode::Plant,
            "drop_leaf" => Mode::DropLeaf,
            "--sound" => Mode::Sound,
            other => {
                eprintln!("invalid mode: {}", other);
                process::exit(2);
            }
        }
    } else {
        Mode::Normal
    };

    let s1 = match Rat::parse(s1s) {
        Some(r) => r,
        None => {
            eprintln!("invalid s1: {}", s1s);
            process::exit(2);
        }
    };
    let s2 = match Rat::parse(s2s) {
        Some(r) => r,
        None => {
            eprintln!("invalid s2: {}", s2s);
            process::exit(2);
        }
    };
    let s_min = mat.s_min();
    if !(s_min.lt(s1) && s1.lt(s2)) {
        eprintln!("need {}/{} < s1 < s2 for {}", s_min.num, s_min.den, mat.name());
        process::exit(2);
    }
    let sm = s1.avg(s2).expect("rational midpoint");
    let hw = Rat::half_diff(s2, s1).expect("rational half-width");

    // Control PI
    let (pi, pi_ok) = check_pi();
    control_line("PI", pi_ok, &fmt_iv(pi, 16));
    if !pi_ok {
        fail_control("PI");
    }

    // Read and strictly parse cert.json
    let bytes = match fs::read(cert_path) {
        Ok(b) => b,
        Err(e) => {
            control_line("C0_cert_header", false, &format!("read error: {}", e));
            fail_control("C0_cert_header");
        }
    };
    let mut parser = JsonParser::new(&bytes);
    let cert = match parser.parse_cert() {
        Ok(c) => c,
        Err(e) => {
            control_line("C0_cert_header", false, &format!("parse error: {}", e));
            fail_control("C0_cert_header");
        }
    };

    let pr = if cert.m >= 2 { primes_up_to(cert.m) } else { Vec::new() };
    let d = pr.len();
    let c0_ok = cert.m >= 2
        && cert.n >= cert.m
        && cert.material == mat.name()
        && cert.dim == d
        && cert.primes == pr
        && cert.smooth
        && cert.o2;
    control_line(
        "C0_cert_header",
        c0_ok,
        &format!("{{'M': {}, 'N': {}, 'material': '{}'}}", cert.m, cert.n, cert.material),
    );
    if !c0_ok {
        fail_control("C0_cert_header");
    }

    // C1: complete tree check
    let leaves_slice: &[Vec<u32>] = if mode == Mode::DropLeaf {
        if cert.leaves.is_empty() {
            &[]
        } else {
            &cert.leaves[1..]
        }
    } else {
        &cert.leaves
    };
    let tc = check_complete_tree(leaves_slice, d);
    let c1_ok = tc.kraft_eq_one && tc.prefix_free && tc.exact_partition;
    let c1_name = if mode == Mode::DropLeaf { "C1_complete_tree_drop_leaf" } else { "C1_complete_tree" };
    control_line(
        c1_name,
        c1_ok,
        &format!(
            "{{'kraft_eq_one': {}, 'prefix_free': {}, 'leaves': {}, 'exact_partition': {}}}",
            tc.kraft_eq_one,
            tc.prefix_free,
            leaves_slice.len(),
            tc.exact_partition
        ),
    );
    if !c1_ok || mode == Mode::DropLeaf {
        fail_control(c1_name);
    }

    // Recompute exact integer coefficients independently
    let mut a = exact_coefs(mat, cert.n);
    if mode == Mode::Plant {
        if let Some(first_nz) = (1..=cert.n).find(|&n| a[n] != 0) {
            a[first_nz] = 0;
        } else {
            control_line("C3_planted_zero_not_certified", false, "no nonzero coefficient to plant");
            fail_control("C3_planted_zero_not_certified");
        }
    }

    let s1_iv = s1.to_iv();
    let s2_iv = s2.to_iv();
    let sm_iv = sm.to_iv();
    let hw_iv = hw.to_iv();
    let zeta3 = zeta3_iv();

    // C2: tail upper bound > rigorous lower bound of true tail at s_ref and s1
    let (s_ref_rat, s_ref_str) = mat.s_ref();
    let s_ref_iv = s_ref_rat.to_iv();
    let c2_data = TailC2Data::build(mat, cert.n);
    let t_ref = tail_upper(mat, s_ref_iv, cert.n, pi, zeta3);
    let l_ref = c2_data.lower_bound(s_ref_iv, pi);
    let t_s1 = tail_upper(mat, s1_iv, cert.n, pi, zeta3);
    let l_s1 = c2_data.lower_bound(s1_iv, pi);
    let c2_ok = t_ref.lo > l_ref.hi && t_s1.lo > l_s1.hi;
    control_line(
        "C2_tail_formula_exceeds_lower_bound_of_true_tail",
        c2_ok,
        &format!(
            "{{'tail_{}': '{}', 'lower_{}': '{}', 'tail_s1': '{}', 'lower_s1': '{}'}}",
            s_ref_str,
            fmt_iv(t_ref, 8),
            s_ref_str,
            fmt_iv(l_ref, 8),
            fmt_iv(t_s1, 8),
            fmt_iv(l_s1, 8)
        ),
    );
    if !c2_ok {
        fail_control("C2_tail_formula_exceeds_lower_bound_of_true_tail");
    }

    // Build contiguous CSR smooth sum S and non-smooth remainder NS
    let mut nz_off: Vec<usize> = vec![0];
    let mut nz_j: Vec<u16> = Vec::new();
    let mut nz_k: Vec<u32> = Vec::new();
    let mut w_vec: Vec<Iv> = Vec::new();
    let mut wabs_vec: Vec<Iv> = Vec::new();
    let mut smooth_ns: Vec<usize> = Vec::new();
    let mut nonsmooth_ns: Vec<usize> = Vec::new();
    let mut e_term = Iv::ZERO;
    let mut ns_sum = Iv::ZERO;

    for n in 1..=cert.n {
        if a[n] == 0 {
            continue;
        }
        let mut m = n;
        let start_nz = nz_j.len();
        for (j, &p) in pr.iter().enumerate() {
            let mut k = 0u32;
            while m % p == 0 {
                k += 1;
                m /= p;
            }
            if k > 0 {
                nz_j.push(j as u16);
                nz_k.push(k);
            }
        }
        let abs_a = u128_to_iv(a[n].unsigned_abs());
        let n_neg_s1 = n_pow_neg(n, s1_iv);
        if m == 1 {
            smooth_ns.push(n);
            if n > 1 {
                let e = abs_a * n_neg_s1 * Iv::point(n as f64).ln() * hw_iv;
                e_term = e_term + e;
            }
            let wi = i128_to_iv(a[n]) * n_pow_neg(n, sm_iv);
            w_vec.push(wi);
            wabs_vec.push(wi.abs());
            nz_off.push(nz_j.len());
        } else {
            nz_j.truncate(start_nz);
            nz_k.truncate(start_nz);
            nonsmooth_ns.push(n);
            ns_sum = ns_sum + abs_a * n_neg_s1;
        }
    }

    let sum = SmoothSum { nz_off, nz_j, nz_k, w: w_vec, wabs: wabs_vec };
    let slack = t_s1 + ns_sum + e_term;
    let trig = TrigTables::new();
    let mut ws = EvalWorkspace::new(sum.len(), d);

    // --sound mode: C5 & C6
    if mode == Mode::Sound {
        let mut rng = Rng::new(0x42_CAFE_BABE_1337u64);
        let mut boxes: Vec<BoxGeom> = Vec::new();
        let n_sample = 40usize.min(leaves_slice.len());
        for _ in 0..n_sample {
            let idx = rng.next_usize(leaves_slice.len());
            let mut g = match leaf_geometry_owned(&leaves_slice[idx], d) {
                Ok(g) => g,
                Err(e) => {
                    control_line("C5_bounds_below_point_values", false, &e);
                    fail_control("C5_bounds_below_point_values");
                }
            };
            g.shift += 10;
            for x in &mut g.c_num {
                *x <<= 10;
            }
            for x in &mut g.h_num {
                *x <<= 10;
            }
            boxes.push(g);
        }
        let d0: u32 = 30;
        let two_d0: u128 = 2u128 << d0;
        let scales = [8u128, 32u128, 128u128];
        for t in 0..30 {
            let sc = scales[t % 3];
            let c_num = (0..d).map(|_| rng.next_u128_below(two_d0 + 1) as i128).collect();
            let h_num = vec![two_d0 / (2 * sc); d];
            boxes.push(BoxGeom { c_num, h_num, shift: d0 });
        }

        let mut bad5 = 0usize;
        let zero_h = vec![0u128; d];
        let skip_o2 = Some(Iv::new(f64::NEG_INFINITY, f64::NEG_INFINITY));
        for bx in &boxes {
            let (lb1, lb2_opt, _, _) = evaluate_box_general(&sum, bx, pi, &trig, None, &mut ws);
            let lb2 = lb2_opt.expect("second order evaluated when slack is None");
            let grad_mid: Vec<f64> = ws.grad.iter().map(|g| g.mid()).collect();

            let mut pts: Vec<Vec<i128>> = Vec::with_capacity(27);
            pts.push(
                (0..d)
                    .map(|j| {
                        let h = bx.h_num[j] as i128;
                        if grad_mid[j] >= 0.0 { bx.c_num[j] - h } else { bx.c_num[j] + h }
                    })
                    .collect(),
            );
            for _ in 0..16 {
                pts.push(
                    (0..d)
                        .map(|j| {
                            let h = bx.h_num[j] as i128;
                            if rng.next_bit() { bx.c_num[j] + h } else { bx.c_num[j] - h }
                        })
                        .collect(),
                );
            }
            for _ in 0..10 {
                pts.push(
                    (0..d)
                        .map(|j| {
                            let step = (bx.h_num[j] >> 10) as i128;
                            let k = (rng.next_usize(2049) as i128) - 1024;
                            bx.c_num[j] + step * k
                        })
                        .collect(),
                );
            }
            for pt in pts {
                let pg = BoxGeom { c_num: pt, h_num: zero_h.clone(), shift: bx.shift };
                let (_, _, re, im) = evaluate_box_general(&sum, &pg, pi, &trig, skip_o2, &mut ws);
                let v = abs_z_upper(re, im);
                if lb1.lo > v || lb2.lo > v {
                    bad5 += 1;
                }
            }
        }
        control_line(
            "C5_bounds_below_point_values",
            bad5 == 0,
            &format!("{{'boxes': {}, 'violations': {}}}", boxes.len(), bad5),
        );
        if bad5 != 0 {
            fail_control("C5_bounds_below_point_values");
        }

        // C6: sigma-variation <= E at 40 points, slack decomposition, NS dominance at 5 heights t
        let w1: Vec<Iv> = smooth_ns.iter().map(|&n| i128_to_iv(a[n]) * n_pow_neg(n, s1_iv)).collect();
        let w2: Vec<Iv> = smooth_ns.iter().map(|&n| i128_to_iv(a[n]) * n_pow_neg(n, s2_iv)).collect();
        let sum_s1 = SmoothSum {
            nz_off: sum.nz_off.clone(),
            nz_j: sum.nz_j.clone(),
            nz_k: sum.nz_k.clone(),
            wabs: w1.iter().map(|x| x.abs()).collect(),
            w: w1,
        };
        let sum_s2 = SmoothSum {
            nz_off: sum.nz_off.clone(),
            nz_j: sum.nz_j.clone(),
            nz_k: sum.nz_k.clone(),
            wabs: w2.iter().map(|x| x.abs()).collect(),
            w: w2,
        };
        let mut bad6 = 0usize;
        for _ in 0..40 {
            let pt: Vec<i128> = (0..d).map(|_| rng.next_u128_below(two_d0 + 1) as i128).collect();
            let pg = BoxGeom { c_num: pt, h_num: zero_h.clone(), shift: d0 };
            let (_, _, re0, im0) = evaluate_box_general(&sum, &pg, pi, &trig, skip_o2, &mut ws);
            let (_, _, re1, im1) = evaluate_box_general(&sum_s1, &pg, pi, &trig, skip_o2, &mut ws);
            let (_, _, re2, im2) = evaluate_box_general(&sum_s2, &pg, pi, &trig, skip_o2, &mut ws);
            if abs_z_lower(re1 - re0, im1 - im0) > e_term.hi || abs_z_lower(re2 - re0, im2 - im0) > e_term.hi {
                bad6 += 1;
            }
        }
        let mut decomp = (slack - (ns_sum + t_s1 + e_term)).contains(0.0);
        let mut bad_ns = 0usize;
        if !nonsmooth_ns.is_empty() {
            for _ in 0..5 {
                let tt = Iv::point((1 + rng.next_usize(1_000_000)) as f64) / Iv::point(1000.0);
                let mut re = Iv::ZERO;
                let mut im = Iv::ZERO;
                for &n in &nonsmooth_ns {
                    let amp = i128_to_iv(a[n]) * n_pow_neg(n, s1_iv);
                    let ph = tt * Iv::point(n as f64).ln();
                    let (cs, sn) = trig.cos_sin_rad(ph, pi);
                    re = re + amp * cs;
                    im = im - amp * sn;
                }
                if abs_z_lower(re, im) > ns_sum.hi || !(abs_z_upper(re, im) > 0.0) {
                    bad_ns += 1;
                }
            }
            decomp = decomp && ns_sum.lo > 0.0 && bad_ns == 0;
        }
        let c6_ok = bad6 == 0 && e_term.lo > 0.0 && decomp;
        control_line(
            "C6_strip_term_bounds_sigma_variation",
            c6_ok,
            &format!(
                "{{'points': 40, 'violations': {}, 'E': '{}', 'slack_decomposition': {}}}",
                bad6,
                fmt_iv(e_term, 6),
                decomp
            ),
        );
        if !c6_ok {
            fail_control("C6_strip_term_bounds_sigma_variation");
        }
        process::exit(0);
    }

    // Normal or --plant mode: check every leaf in certificate order
    let mut ok = true;
    let mut n1 = 0usize;
    let mut n2 = 0usize;
    let mut worst: Option<Iv> = None;

    for leaf in leaves_slice {
        let (lb1, lb2_opt) = match evaluate_leaf(&sum, leaf, d, pi, &trig, slack, &mut ws) {
            Ok(v) => v,
            Err(e) => {
                control_line("C1_leaf_geometry", false, &e);
                fail_control("C1_leaf_geometry");
            }
        };
        let lb = match lb2_opt {
            None => {
                n1 += 1;
                lb1 - slack
            }
            Some(lb2) => {
                let margin = lb2 - slack;
                if margin.lo > 0.0 {
                    n2 += 1;
                    margin
                } else {
                    ok = false;
                    worst = Some(margin);
                    break;
                }
            }
        };
        if worst.map_or(true, |w| lb.lo < w.lo) {
            worst = Some(lb);
        }
    }

    let worst_str = match worst {
        Some(w) => fmt_iv(w, 8),
        None => "None".to_string(),
    };
    let cert_py_bool = if ok { "True" } else { "False" };
    println!(
        "{} strip [{},{}] M={} N={} terms={} slack={} leaves={} first_order={} second_order={} certified={} worst_lower_bound={}",
        mat.name(),
        s1s,
        s2s,
        cert.m,
        cert.n,
        sum.len(),
        fmt_iv(slack, 7),
        leaves_slice.len(),
        n1,
        n2,
        cert_py_bool,
        worst_str
    );

    if mode == Mode::Plant {
        control_line("C3_planted_zero_not_certified", !ok, "");
        if ok {
            fail_control("C3_planted_zero_not_certified");
        }
        process::exit(0);
    } else if ok {
        control_line("STRIP_CERTIFIED", true, "");
        process::exit(0);
    } else {
        control_line("STRIP_CERTIFIED", false, "");
        process::exit(1);
    }
}

// ============================================================================
// 9. Unit tests (`cargo test --bin cert_check_g`)
// ============================================================================

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pi_control_passes() {
        let (pi, ok) = check_pi();
        assert!(ok, "PI check failed: {:?}", pi);
    }

    #[test]
    fn trig_known_exact_angles() {
        let trig = TrigTables::new();
        let pi = interval::pi();
        let s2 = Iv::point(2.0).sqrt().scale(0.5);
        let s3 = Iv::point(3.0).sqrt().scale(0.5);

        for k in -8i128..=16 {
            let (c, s) = trig.cos_sin_pi_dyadic(k, 2, pi);
            let km = k.rem_euclid(8);
            let (ec, es) = match km {
                0 => (Iv::ONE, Iv::ZERO),
                1 => (s2, s2),
                2 => (Iv::ZERO, Iv::ONE),
                3 => (-s2, s2),
                4 => (-Iv::ONE, Iv::ZERO),
                5 => (-s2, -s2),
                6 => (Iv::ZERO, -Iv::ONE),
                7 => (s2, -s2),
                _ => unreachable!(),
            };
            assert!(c.lo <= ec.hi && ec.lo <= c.hi, "cos({} pi/4): {:?} vs {:?}", k, c, ec);
            assert!(s.lo <= es.hi && es.lo <= s.hi, "sin({} pi/4): {:?} vs {:?}", k, s, es);
            assert!(c.width() < 2e-14 && s.width() < 2e-14);
            assert!((c.sqr() + s.sqr()).contains(1.0), "pythagoras failed at k={}", k);
        }

        let (c6, s6) = trig.cos_sin_rad(pi / Iv::point(6.0), pi);
        assert!(c6.lo <= s3.hi && s3.lo <= c6.hi && s6.contains(0.5));
        let (c3, s3_v) = trig.cos_sin_rad(pi / Iv::point(3.0), pi);
        assert!(c3.contains(0.5) && s3_v.lo <= s3.hi && s3.lo <= s3_v.hi);
    }

    #[test]
    fn trig_fast_vs_slow_and_u64_equivalence() {
        let trig = TrigTables::new();
        let pi = interval::pi();
        let mut rng = Rng::new(0xDEAD_BEEF_1234_5678u64);
        // Cross-check Higham-bounded cos_sin_small against pure-Iv cos_sin_small_slow on 50,000 points.
        for _ in 0..50_000 {
            let u_val = -0.7854 + 1.5708 * ((rng.next_u64() >> 11) as f64 / (1u64 << 53) as f64);
            let u = Iv::new(u_val.next_down(), u_val.next_up());
            let (cf, sf) = trig.cos_sin_small(u);
            let (cs, ss) = trig.cos_sin_small_slow(u);
            assert!(cf.lo <= cs.hi && cs.lo <= cf.hi, "cos disjoint at {}: {:?} vs {:?}", u_val, cf, cs);
            assert!(sf.lo <= ss.hi && ss.lo <= sf.hi, "sin disjoint at {}: {:?} vs {:?}", u_val, sf, ss);
            assert!(cf.width() < 2e-14 && sf.width() < 2e-14);
        }
        // Cross-check u64 fast path against general i128 path.
        for _ in 0..5000 {
            let shift = (rng.next_usize(40) + 2) as u32;
            let inv_pow2 = exact_pow2(-(shift as i32));
            let num = rng.next_u64() & ((1u64 << 52) - 1);
            let (c1, s1) = trig.cos_sin_pi_dyadic_u64(num, shift, inv_pow2, pi);
            let (c2, s2) = trig.cos_sin_pi_dyadic(num as i128, shift, pi);
            assert_eq!(c1, c2);
            assert_eq!(s1, s2);
        }
    }

    #[test]
    fn trig_random_dyadic_angles_and_identities() {
        let trig = TrigTables::new();
        let pi = interval::pi();
        let mut rng = Rng::new(0x1234_5678_9ABC_DEF0u64);
        for _ in 0..2000 {
            let shift = (rng.next_usize(30) + 1) as u32;
            let raw = (rng.next_u64() as i128) - (1i128 << 62);
            let (c, s) = trig.cos_sin_pi_dyadic(raw, shift, pi);
            assert!((c.sqr() + s.sqr()).contains(1.0), "cos^2+sin^2 !ni 1 at raw={} shift={}", raw, shift);
            assert!(c.width() < 5e-14 && s.width() < 5e-14);

            let period = 1i128 << (shift + 1);
            let r = raw.rem_euclid(period) as f64 / (1u64 << shift) as f64;
            let theta = r * std::f64::consts::PI;
            assert!((c.mid() - theta.cos()).abs() < 1e-13, "cos mismatch: {} vs {}", c.mid(), theta.cos());
            assert!((s.mid() - theta.sin()).abs() < 1e-13, "sin mismatch: {} vs {}", s.mid(), theta.sin());
        }

        for _ in 0..500 {
            let a = (rng.next_usize(10_000) as i128) - 5000;
            let b = (rng.next_usize(10_000) as i128) - 5000;
            let (ca, sa) = trig.cos_sin_pi_dyadic(a, 10, pi);
            let (cb, sb) = trig.cos_sin_pi_dyadic(b, 10, pi);
            let (cab, sab) = trig.cos_sin_pi_dyadic(a + b, 10, pi);
            let rhs_c = ca * cb - sa * sb;
            let rhs_s = sa * cb + ca * sb;
            assert!(cab.lo <= rhs_c.hi && rhs_c.lo <= cab.hi);
            assert!(sab.lo <= rhs_s.hi && rhs_s.lo <= sab.hi);
        }
    }

    #[test]
    fn partition_valid_and_invalid_trees() {
        let good: Vec<Vec<Vec<u32>>> = vec![
            vec![vec![]],
            vec![vec![0], vec![1]],
            vec![vec![0, 2], vec![0, 3], vec![1]],
            vec![vec![2, 0], vec![2, 1], vec![3, 4], vec![3, 5]],
        ];
        for (idx, t) in good.iter().enumerate() {
            let r = check_complete_tree(t, 3);
            assert!(r.kraft_eq_one && r.prefix_free && r.exact_partition, "valid tree {} rejected", idx);
        }

        let bad: Vec<Vec<Vec<u32>>> = vec![
            vec![vec![0], vec![2]],
            vec![vec![0], vec![0], vec![1]],
            vec![vec![0]],
            vec![vec![0, 2], vec![0, 4], vec![1]],
            vec![vec![0, 0], vec![0, 1], vec![1], vec![1]],
            vec![vec![], vec![0]],
            vec![vec![6], vec![7]],
        ];
        for (idx, t) in bad.iter().enumerate() {
            let r = check_complete_tree(t, 3);
            assert!(!(r.kraft_eq_one && r.prefix_free && r.exact_partition), "invalid tree {} accepted", idx);
        }
        let r02 = check_complete_tree(&bad[0], 3);
        assert!(r02.kraft_eq_one && r02.prefix_free && !r02.exact_partition);
    }

    #[test]
    fn coefficients_first_terms_f46_f47_materials() {
        // Expected values for the charged materials come from the Python enumeration
        // experiments/F47_cristaux_charges/facts.py; cs, fcc and bcc are the standard r3(n), r_D3(n) and r_bcc(n)
        // counts and have no separate Python source. NOTE (first-filter finding): the same author wrote these charge
        // expressions here and in torus_g.rs in one commit, so for these seven materials the checker is not an
        // independent second opinion on the charge definition; agy's V2 must re-derive them.
        let cases: &[(&str, &[(usize, i128)])] = &[
            ("cs", &[(1, 6), (2, 12), (3, 8), (4, 6)]),
            ("fcc", &[(2, 12), (4, 6), (6, 24), (8, 12)]),
            ("bcc", &[(3, 8), (4, 6), (8, 12), (11, 24)]),
            ("cuprite", &[(3, -4), (11, -12), (12, 16), (16, 12)]),
            ("perovA", &[(2, -24), (3, 32), (4, 12), (6, -48)]),
            ("perovB", &[(1, -12), (3, 16), (4, 24), (5, -48)]),
            ("perovO", &[(1, 8), (2, -8), (4, -12), (5, 32)]),
        ];
        for (name, want) in cases {
            let mat = Material::parse(name).unwrap();
            let a = exact_coefs(mat, 40);
            for &(n, v) in *want {
                assert_eq!(a[n], v, "{} a({})", name, n);
            }
            // Discriminating zeros: without these, fcc and bcc are indistinguishable from cs, because the indices
            // above are exactly those where their coefficients coincide with r3(n) (first-filter finding).
            let must_vanish: &[usize] = match *name {
                "cs" => &[],
                // n = 7 is excluded on purpose: r3(7) = 0, so it vanishes for every material and discriminates nothing.
                "fcc" => &[1, 3, 5],
                "bcc" => &[1, 2, 5, 6],
                "cuprite" => &[1, 2, 4, 5],
                "perovA" => &[1, 5, 9],
                "perovB" => &[2, 6, 10],
                "perovO" => &[3, 11],
                _ => unreachable!(),
            };
            for &n in must_vanish {
                assert_eq!(a[n], 0, "{} a({}) must vanish", name, n);
            }
            if *name != "cs" && *name != "fcc" && *name != "bcc" {
                assert!(a.iter().any(|&c| c > 0) && a.iter().any(|&c| c < 0), "{} must change sign", name);
            }
        }
    }

    #[test]
    fn coefficients_first_terms_all_materials() {
        let nacl = exact_coefs(Material::NaCl, 16);
        assert_eq!(&nacl[1..=6], &[-6, 12, -8, 6, -24, 24]);

        let cscl = exact_coefs(Material::CsCl, 16);
        assert_eq!(&cscl[1..=12], &[0, 0, -8, 6, 0, 0, 0, 12, 0, 0, -24, 8]);

        let zns = exact_coefs(Material::ZnS, 16);
        assert_eq!(&zns[1..=16], &[0, 0, -4, 0, 0, 0, 0, 12, 0, 0, -12, 0, 0, 0, 0, 6]);

        let cb2d = exact_coefs(Material::Cb2D, 10);
        assert_eq!(&cb2d[1..=10], &[-4, 4, 0, 4, -8, 0, 0, 4, -4, 8]);

        let cb2ds = exact_coefs(Material::Cb2DShift, 10);
        assert_eq!(&cb2ds[1..=10], &[4, -12, 0, -12, 8, 0, 0, -12, 4, -24]);

        let e8 = exact_coefs(Material::E8, 10);
        assert_eq!(&e8[1..=10], &[0, 240, 0, 2160, 0, 6720, 0, 17520, 0, 30240]);
    }

    #[test]
    fn zeta3_enclosure_accuracy() {
        let z3 = zeta3_iv();
        assert!(z3.contains(1.2020569031595943), "zeta3={:?}", z3);
        assert!(z3.lo > 1.20205690315 && z3.hi < 1.20205690317);
        assert!(z3.width() < 1e-11);
    }

    #[test]
    fn tails_exceed_direct_sums_and_c2_lower_bounds() {
        let pi = interval::pi();
        let z3 = zeta3_iv();
        // (material, sigma, n_cut, n_big). The seven F46/F47 materials need a larger n_cut. History: q_max used to
        // multiply both sides of the C2 control, which therefore could not see it, and the direct-sum leg below was
        // then its only automated guard. Since the V2 hardening the C2 side takes its own `c2_qmax` from a scan of the
        // site charges (see TailC2Data and the test `c2_qmax_independent_of_material_helper`), so q_max now has two
        // guards. The n_cut remark stands: at 200 the tail dominates any partial sum, at 2000 it does not.
        let cases = [
            (Material::NaCl, Rat::parse("2.2").unwrap(), 200usize, 2000usize),
            (Material::CsCl, Rat::parse("2.31").unwrap(), 200, 2000),
            (Material::ZnS, Rat::parse("2.2").unwrap(), 200, 2000),
            (Material::Cb2D, Rat::parse("1.5").unwrap(), 200, 2000),
            (Material::Cb2DShift, Rat::parse("2.1").unwrap(), 200, 2000),
            (Material::E8, Rat::parse("4.5").unwrap(), 200, 2000),
            (Material::Cs, Rat::parse("2.24").unwrap(), 2000, 20000),
            (Material::Fcc, Rat::parse("1.99").unwrap(), 2000, 20000),
            (Material::Bcc, Rat::parse("2.31").unwrap(), 2000, 20000),
            (Material::Cuprite, Rat::parse("2.1").unwrap(), 2000, 20000),
            (Material::PerovA, Rat::parse("2.45").unwrap(), 2000, 20000),
            (Material::PerovB, Rat::parse("1.97").unwrap(), 2000, 20000),
            (Material::PerovO, Rat::parse("2.01").unwrap(), 2000, 20000),
            // agy's wurtzite case (its tail is the proven Voronoi bound; sizes as chosen by agy)
            (Material::Wurtzite, Rat::parse("2.2").unwrap(), 500, 5000),
            // F49 (producer code, V2 owed)
            (Material::Z6Alt, Rat::parse("3.6").unwrap(), 2000, 20000),
        ];

        for &(mat, s_rat, nc, nb) in &cases {
            let s = s_rat.to_iv();
            let tu = tail_upper(mat, s, nc, pi, z3);
            let c2 = TailC2Data::build(mat, nc);
            let tl = c2.lower_bound(s, pi);
            assert!(tu.lo > tl.hi, "{}: tail upper {:?} <= C2 lower {:?}", mat.name(), tu, tl);

            let a = exact_coefs(mat, nb);
            let mut direct = Iv::ZERO;
            for n in (nc + 1)..=nb {
                if a[n] != 0 {
                    direct = direct + u128_to_iv(a[n].unsigned_abs()) * n_pow_neg(n, s);
                }
            }
            assert!(
                tu.lo > direct.hi,
                "{}: tail upper {:?} <= direct sum ({}..={}) {:?}",
                mat.name(),
                tu,
                nc + 1,
                nb,
                direct
            );
        }
    }

    /// F49. Jacobi's formula against the direct count of the points of Z^6 (norm <= 40), the first values, the sign rule,
    /// the two bounds 8 n^2 <= r6(n) <= (5 pi^2 / 2) n^2 used by the tail and by C2, and three tail mutants that the
    /// direct-sum leg must see at n_cut = 2000 (constant halved; exponent of n off by one; constant divided by 4).
    /// Margin of the bound (LL-43): r6(n)/n^2 has mean value pi^3/2 = 15.50, so the bound exceeds the true tail by a
    /// factor about 1.59. A mutant that keeps the constant above pi^3/2 is therefore NOT seen by any direct sum: the
    /// constant 2 pi^2 = 19.74 (second divisor sum of Jacobi's formula forgotten) is such a case, measured here as
    /// 0.3440 against a direct sum of 0.2589 over 2001..400000. It is unproven term by term but not a wrong tail.
    #[test]
    fn z6alt_coefficients_and_tail() {
        let nb = 40usize;
        let mut direct = vec![0u128; nb + 1];
        let r = 6i64;
        for a in -r..=r { for b in -r..=r { for c in -r..=r { for d in -r..=r { for e in -r..=r { for f in -r..=r {
            let n = (a * a + b * b + c * c + d * d + e * e + f * f) as usize;
            if n >= 1 && n <= nb { direct[n] += 1; }
        } } } } } }
        let jac = r6_jacobi(20000);
        assert_eq!(&jac[1..=nb], &direct[1..=nb]);
        assert_eq!(&jac[1..=8], &[12, 60, 160, 252, 312, 544, 960, 1020]);
        let co = exact_coefs(Material::Z6Alt, 12);
        assert_eq!(&co[1..=6], &[-12, 60, -160, 252, -312, 544]);
        let pi = interval::pi();
        let c_up = (pi * pi).scale(Z6ALT_UPPER_OVER_PI2).lo;
        let (mut rmin, mut rmax) = (f64::INFINITY, 0f64);
        for n in 1..=20000usize {
            let q = jac[n] as f64 / (n as f64 * n as f64);
            rmin = rmin.min(q);
            rmax = rmax.max(q);
        }
        assert!(rmin >= Z6ALT_LOWER && rmax <= c_up, "r6(n)/n^2 in [{}, {}], bounds {} and {}", rmin, rmax, Z6ALT_LOWER, c_up);
        // The lower constant is not far above what is needed: 12 = r6(1) is already below 14 (a mutant of V2).
        assert!(rmin < 12.5);
        let z3 = zeta3_iv();
        let s = Rat::parse("3.6").unwrap().to_iv();
        let (nc, big) = (2000usize, 400000usize);
        let jb = r6_jacobi(big);
        let mut dsum = Iv::ZERO;
        for n in (nc + 1)..=big {
            dsum = dsum + u128_to_iv(jb[n]) * n_pow_neg(n, s);
        }
        let tu = tail_upper(Material::Z6Alt, s, nc, pi, z3);
        assert!(tu.lo > dsum.hi);
        let nf = Iv::point(nc as f64);
        let m_const = (pi * pi).scale(1.25) * iv_pow(nf, Iv::point(3.0) - s) / (s - Iv::point(3.0));
        let unseen = (pi * pi).scale(2.0) * iv_pow(nf, Iv::point(3.0) - s) / (s - Iv::point(3.0));
        assert!(unseen.lo > dsum.hi, "the 2 pi^2 constant is documented as not seen by the direct sum");
        let m_exp = (pi * pi).scale(2.5) * iv_pow(nf, Iv::point(2.0) - s) / (s - Iv::point(3.0));
        let m_quarter = tu.scale(0.25);
        for (name, m) in [("halved", m_const), ("exponent", m_exp), ("quarter", m_quarter)] {
            assert!(m.hi < dsum.lo, "tail mutant '{}' not seen: {:?} vs direct {:?}", name, m, dsum);
        }
    }

    /// F49, after the cross-family reading (V2 by agy, 27 Dec 2026). Four mutants of the z6alt lines passed every test:
    /// N replaced by N + 1 in the upper tail (unsound at small N: the tail was tested at N = 2000 only, where the margin
    /// 5/pi of the constant hides it); the lower constant 8 replaced by 14; the C2 data emptied; `s_min` 3 replaced by 2.
    /// The second is covered by the named constants and the test above; the three others here.
    #[test]
    fn z6alt_guards_found_by_v2() {
        assert_eq!(Material::Z6Alt.s_min(), Rat { num: 3, den: 1 });
        assert_eq!(Material::Z6Alt.s_ref().0, Rat { num: 7, den: 2 });
        assert!(Material::parse("z6alt") == Some(Material::Z6Alt) && Material::Z6Alt.name() == "z6alt");
        let pi = interval::pi();
        let z3 = zeta3_iv();
        // Upper tail at small N and large sigma, where the first omitted term carries the sum.
        let jac = r6_jacobi(4000);
        for &(nc, s_rat) in &[(2usize, Rat { num: 8, den: 1 }), (3, Rat { num: 6, den: 1 }), (5, Rat { num: 9, den: 2 }), (10, Rat { num: 18, den: 5 })] {
            let s = s_rat.to_iv();
            let mut dsum = Iv::ZERO;
            for n in (nc + 1)..=4000usize {
                dsum = dsum + u128_to_iv(jac[n]) * n_pow_neg(n, s);
            }
            let tu = tail_upper(Material::Z6Alt, s, nc, pi, z3);
            assert!(tu.lo > dsum.hi, "z6alt tail upper at N = {}: {:?} <= direct {:?}", nc, tu, dsum);
        }
        // The C2 lower bound is neither empty nor above a direct sum: at N = 2000, sigma = 3.6.
        let s = Rat { num: 18, den: 5 }.to_iv();
        let c2 = TailC2Data::build(Material::Z6Alt, 2000);
        assert_eq!(c2.counts.len(), 2000);
        let tl = c2.lower_bound(s, pi);
        let tu = tail_upper(Material::Z6Alt, s, 2000, pi, z3);
        assert!(tl.lo > tu.scale(0.4).hi, "C2 lower bound {:?} is below 0.4 x tail upper {:?}", tl, tu);
        let jb = r6_jacobi(400000);
        let mut dsum = Iv::ZERO;
        for n in 2001..=400000usize {
            dsum = dsum + u128_to_iv(jb[n]) * n_pow_neg(n, s);
        }
        assert!(tl.hi < dsum.lo, "C2 lower bound {:?} exceeds the direct sum {:?}", tl, dsum);
        // No direct sum sees a lower constant between 8 and about 14.5 (r6(n)/n^2 has mean pi^3/2 = 15.50, and the least
        // value 10.33 is reached at isolated n). So the value is also compared with the formula written with the named
        // constant: a literal typed at the use site is then seen. This restates the code; it proves nothing about 8.
        let mut s_exact = Iv::ZERO;
        for n in 2001..=4000usize {
            s_exact = s_exact + u128_to_iv(jb[n]) * n_pow_neg(n, s);
        }
        let want = s_exact + (iv_pow(Iv::point(4001.0), Iv::point(3.0) - s) / (s - Iv::point(3.0))).scale(Z6ALT_LOWER);
        assert!((tl.lo - want.lo).abs() < 1e-12 && (tl.hi - want.hi).abs() < 1e-12, "C2 lower bound {:?}, formula {:?}", tl, want);
    }

    #[test]
    fn wurtzite_coefficients_and_c2_guard() {
        let a = exact_coefs(Material::Wurtzite, 2000);
        let want: &[(usize, i128)] = &[
            (27, -4),
            (72, 12),
            (75, -1),
            (99, -9),
            (144, 6),
            (147, -6),
            (171, -9),
            (192, 2),
        ];
        for &(n, v) in want {
            assert_eq!(a[n], v, "wurtzite a({})", n);
        }
        // Mod-8 separation: Zn sites only on n == 0 mod 8 (a(n) >= 0), S sites only on n == 3 mod 8 (a(n) <= 0).
        for (n, &v) in a.iter().enumerate().skip(1) {
            if v != 0 {
                match n % 8 {
                    0 => assert!(v > 0, "Zn shell n={} has v={}", n, v),
                    3 => assert!(v < 0, "S shell n={} has v={}", n, v),
                    r => panic!("unexpected nonempty wurtzite shell n={} (mod 8 = {})", n, r),
                }
            }
        }
        // At N = 20000, sigma = 2.2, C2 lower bound catches a halved wurtzite tail upper bound.
        let pi = interval::pi();
        let z3 = zeta3_iv();
        let s = Rat::parse("2.2").unwrap().to_iv();
        let tu = tail_upper(Material::Wurtzite, s, 20_000, pi, z3);
        let tl = TailC2Data::build(Material::Wurtzite, 20_000).lower_bound(s, pi);
        assert!(tu.lo > tl.hi);
        assert!(tu.scale(0.5).hi < tl.lo, "C2 must reject a halved wurtzite tail at N=20000");
    }

    #[test]
    fn c2_qmax_independent_of_material_helper() {
        assert_eq!(TailC2Data::build(Material::Cuprite, 100).c2_qmax, 2);
        assert_eq!(TailC2Data::build(Material::PerovA, 100).c2_qmax, 4);
        assert_eq!(TailC2Data::build(Material::PerovB, 100).c2_qmax, 4);
        assert_eq!(TailC2Data::build(Material::PerovO, 100).c2_qmax, 4);
        assert_eq!(TailC2Data::build(Material::Cs, 100).c2_qmax, 1);
    }

    #[test]
    fn json_parser_rejects_mutants() {
        // Float M rejected
        let bad_float_m = br#"{"material":"cscl","M":13.0,"N":20000,"dim":6,"primes":[2,3,5,7,11,13],"smooth":true,"o2":true,"leaves":[[]]}"#;
        assert!(JsonParser::new(bad_float_m).parse_cert().is_err());
        // Duplicate key rejected
        let bad_dup = br#"{"material":"cscl","material":"zns","M":13,"N":20000,"dim":6,"primes":[2,3,5,7,11,13],"smooth":true,"o2":true,"leaves":[[]]}"#;
        assert!(JsonParser::new(bad_dup).parse_cert().is_err());
        // Valid minimal cert accepted
        let good = br#"{"material":"cb2d","M":3,"N":100,"dim":2,"primes":[2,3],"smooth":true,"o2":true,"leaves":[[0],[1]]}"#;
        let c = JsonParser::new(good).parse_cert().unwrap();
        assert_eq!(c.material, "cb2d");
        assert_eq!(c.leaves.len(), 2);
    }
}
