//! Epstein zeta function of a covolume-one lattice at real s, by Riemann's dual-scale splitting:
//!
//! pi^{-s} Gamma(s) Z_L(s) = -1/s + 1/(s - d/2)
//!     + sum_{x in L, x != 0} Gamma(s, pi|x|^2) (pi|x|^2)^{-s}
//!     + sum_{y in L*, y != 0} Gamma(d/2 - s, pi|y|^2) (pi|y|^2)^{s - d/2},
//!
//! where Z_L(s) = sum_{x != 0} |x|^{-2s}. Valid for all real s != 0, d/2 (analytic continuation).

use crate::lattice::{dual, enumerate};
use crate::linalg::Mat;
use std::f64::consts::PI;

/// ln Gamma(x) for x > 0 (Lanczos, g = 7, n = 9).
pub fn ln_gamma(x: f64) -> f64 {
    const C: [f64; 9] = [
        0.999_999_999_999_809_9, 676.520_368_121_885_1, -1_259.139_216_722_402_8,
        771.323_428_777_653_1, -176.615_029_162_140_6, 12.507_343_278_686_905,
        -0.138_571_095_265_720_12, 9.984_369_578_019_572e-6, 1.505_632_735_149_311_6e-7,
    ];
    if x < 0.5 {
        return (PI / (PI * x).sin()).abs().ln() - ln_gamma(1.0 - x);
    }
    let x = x - 1.0;
    let mut a = C[0];
    let t = x + 7.5;
    for (i, &c) in C.iter().enumerate().skip(1) {
        a += c / (x + i as f64);
    }
    0.5 * (2.0 * PI).ln() + (x + 0.5) * t.ln() - t + a.ln()
}

/// Gamma(x) for real x not a non-positive integer.
pub fn gamma(x: f64) -> f64 {
    if x < 0.5 {
        PI / ((PI * x).sin() * gamma(1.0 - x))
    } else {
        ln_gamma(x).exp()
    }
}

/// Upper incomplete gamma Gamma(a, x) for real a and x > 0.
pub fn upper_gamma(a: f64, x: f64) -> f64 {
    assert!(x > 0.0);
    if x > a + 1.0 {
        // continued fraction (modified Lentz), valid for all real a when x > 0
        let tiny = 1e-300;
        let mut b = x + 1.0 - a;
        let mut c = 1.0 / tiny;
        let mut dd = 1.0 / b;
        let mut h = dd;
        for i in 1..10_000 {
            let an = -(i as f64) * (i as f64 - a);
            b += 2.0;
            dd = an * dd + b;
            if dd.abs() < tiny { dd = tiny; }
            c = b + an / c;
            if c.abs() < tiny { c = tiny; }
            dd = 1.0 / dd;
            let del = dd * c;
            h *= del;
            if (del - 1.0).abs() < 1e-16 { break; }
        }
        (-x + a * x.ln()).exp() * h
    } else {
        if a <= 0.0 {
            // x <= a + 1 <= 1: recurrence Gamma(a, x) = (Gamma(a + 1, x) - x^a e^{-x}) / a
            // (a = 0 exactly would need E1 by series; it cannot occur here since then x <= 1 < a + 1 fails only for a > 0)
            assert!(a != 0.0, "Gamma(0, x) with x <= 1 is not handled");
            return (upper_gamma(a + 1.0, x) - (-x + a * x.ln()).exp()) / a;
        }
        // here a > 0; use Gamma(a) - gamma(a, x), with the series for gamma(a, x)
        let mut sum = 1.0 / a;
        let mut term = sum;
        let mut ap = a;
        for _ in 0..10_000 {
            ap += 1.0;
            term *= x / ap;
            sum += term;
            if term.abs() < sum.abs() * 1e-17 { break; }
        }
        gamma(a) - sum * (-x + a * x.ln()).exp()
    }
}

/// Z_L(s) for a covolume-one Gram matrix g, real s with s != 0, d/2.
pub fn epstein(g: &Mat, d: usize, s: f64) -> f64 {
    let half = d as f64 / 2.0;
    let r2 = 40.0 / PI;
    let mut s1 = 0.0;
    enumerate(g, d, r2, &mut |q| {
        if q > 1e-12 {
            let x = PI * q;
            s1 += upper_gamma(s, x) * x.powf(-s);
        }
    });
    let gd = dual(g, d);
    let mut s2 = 0.0;
    enumerate(&gd, d, r2, &mut |q| {
        if q > 1e-12 {
            let x = PI * q;
            s2 += upper_gamma(half - s, x) * x.powf(s - half);
        }
    });
    let lam = -1.0 / s + 1.0 / (s - half) + s1 + s2;
    PI.powf(s) / gamma(s) * lam
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::lattice::gram_zd;

    #[test]
    fn gamma_values() {
        assert!((gamma(0.5) - PI.sqrt()).abs() < 1e-14);
        assert!((gamma(5.0) - 24.0).abs() < 1e-11);
        assert!((upper_gamma(1.0, 2.0) - (-2f64).exp()).abs() < 1e-15);
        // Gamma(0, x) = E1(x) = -euler_gamma - ln x - sum_{k>=1} (-x)^k / (k k!)
        let x: f64 = 1.5;
        let mut e1 = -0.5772156649015329 - x.ln();
        let mut term = 1.0;
        for k in 1..60 {
            term *= -x / k as f64;
            e1 -= term / k as f64;
        }
        assert!((upper_gamma(0.0, x) - e1).abs() < 1e-14, "{} {}", upper_gamma(0.0, x), e1);
        // recurrence Gamma(a+1, x) = a Gamma(a, x) + x^a e^{-x}, across both branches
        for &(a, x) in &[(2.5, 1.0), (1.5, 3.0), (-1.5, 3.0), (-0.3, 4.0), (4.2, 3.5), (-0.4, 0.3), (-1.7, 0.2)] {
            let lhs = upper_gamma(a + 1.0, x);
            let rhs = a * upper_gamma(a, x) + f64::powf(x, a) * (-x).exp();
            assert!(((lhs - rhs) / lhs).abs() < 1e-12, "a={a} x={x}: {lhs} {rhs}");
        }
    }

    #[test]
    fn epstein_z2_controls() {
        let g = gram_zd(2);
        // Z_{Z^2}(2) = 4 zeta(2) beta(2)
        let z2 = 4.0 * 1.6449340668482264 * 0.915965594177219;
        let v = epstein(&g, 2, 2.0);
        assert!(((v - z2) / z2).abs() < 1e-10, "{v} vs {z2}");
        // Z_{Z^2}(1/2) = 4 zeta(1/2) beta(1/2) (analytic continuation, negative)
        let zh = 4.0 * (-1.4603545088095868) * 0.6676914571896092;
        let v = epstein(&g, 2, 0.5);
        assert!(((v - zh) / zh).abs() < 1e-10, "{v} vs {zh}");
    }
}
