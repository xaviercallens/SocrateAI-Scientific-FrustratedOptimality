//! Lattices given by Gram matrices: parameterisation of covolume-one lattices, Fincke-Pohst
//! enumeration, theta series with dual-scale evaluation, shortest vectors, classical examples.

use crate::linalg::{at, cholesky_lower, inverse, normalize_det1, transpose, Mat};
use std::f64::consts::PI;

/// Truncation exponent: lattice points with pi*alpha*|x|^2 > T are dropped (each weighs < e^-T).
pub const TRUNC_T: f64 = 40.0;
/// Enumeration budget; beyond it the lattice is treated as degenerate (value +infinity).
pub const MAX_POINTS: usize = 3_000_000;

/// Enumerate all integer vectors z with z^T G z <= r2 and call `f(q)` with q = z^T G z.
/// Returns false if the budget was exceeded.
pub fn enumerate<F: FnMut(f64)>(g: &Mat, d: usize, r2: f64, f: &mut F) -> bool {
    let l = match cholesky_lower(g, d) {
        Some(l) => l,
        None => return false,
    };
    let r = transpose(&l, d); // G = R^T R, R upper triangular
    let mut z = vec![0i64; d];
    let mut count = 0usize;
    fn rec<F: FnMut(f64)>(
        i: isize, d: usize, r: &Mat, r2: f64, partial: f64, z: &mut Vec<i64>,
        count: &mut usize, f: &mut F,
    ) -> bool {
        if i < 0 {
            *count += 1;
            if *count > MAX_POINTS {
                return false;
            }
            f(partial);
            return true;
        }
        let iu = i as usize;
        let mut c = 0.0;
        for j in iu + 1..d {
            c += at(r, d, iu, j) * z[j] as f64;
        }
        let rii = at(r, d, iu, iu);
        let rho2 = r2 - partial;
        if rho2 < 0.0 {
            return true;
        }
        let rho = rho2.sqrt();
        let lo = ((-c - rho) / rii).ceil() as i64;
        let hi = ((rho - c) / rii).floor() as i64;
        for zi in lo..=hi {
            z[iu] = zi;
            let t = rii * zi as f64 + c;
            let p = partial + t * t;
            if p <= r2 * (1.0 + 1e-15) {
                if !rec(i - 1, d, r, r2, p, z, count, f) {
                    return false;
                }
            }
        }
        z[iu] = 0;
        true
    }
    rec(d as isize - 1, d, &r, r2, 0.0, &mut z, &mut count, f)
}

/// theta_L(alpha) = sum over x in L of exp(-pi alpha |x|^2), by direct summation.
pub fn theta_direct(g: &Mat, d: usize, alpha: f64) -> f64 {
    let r2 = TRUNC_T / (PI * alpha);
    let mut s = 0.0;
    let ok = enumerate(g, d, r2, &mut |q| s += (-PI * alpha * q).exp());
    if ok { s } else { f64::INFINITY }
}

/// Dual-scale evaluation for a covolume-one lattice: direct sum for alpha >= 1,
/// and theta_L(alpha) = alpha^{-d/2} theta_{L*}(1/alpha) for alpha < 1.
pub fn theta(g: &Mat, d: usize, alpha: f64) -> f64 {
    if alpha >= 1.0 {
        theta_direct(g, d, alpha)
    } else {
        let gi = inverse(g, d).expect("singular Gram");
        alpha.powf(-(d as f64) / 2.0) * theta_direct(&gi, d, 1.0 / alpha)
    }
}

pub fn dual(g: &Mat, d: usize) -> Mat {
    inverse(g, d).expect("singular Gram")
}

/// Squared minimum norm and kissing number (number of minimal vectors).
pub fn shortest(g: &Mat, d: usize) -> (f64, usize) {
    let mut bound = f64::INFINITY;
    for i in 0..d {
        bound = bound.min(g[i * d + i]);
    }
    let mut qs = Vec::new();
    enumerate(g, d, bound * (1.0 + 1e-9), &mut |q| {
        if q > 1e-12 {
            qs.push(q)
        }
    });
    let m = qs.iter().cloned().fold(f64::INFINITY, f64::min);
    let k = qs.iter().filter(|&&q| q <= m * (1.0 + 1e-7)).count();
    (m, k)
}

/// Number of parameters of a covolume-one lattice in dimension d.
pub fn nparams(d: usize) -> usize {
    d * (d + 1) / 2 - 1
}

/// Parameters -> Gram matrix of determinant one. Lower-triangular basis matrix B with
/// diag exp(p_0..p_{d-2}) and last diagonal entry fixing det B = 1; off-diagonals follow.
pub fn gram_from_params(p: &[f64], d: usize) -> Mat {
    let mut b = vec![0.0; d * d];
    let mut k = 0;
    let mut logsum = 0.0;
    for i in 0..d - 1 {
        b[i * d + i] = p[k].exp();
        logsum += p[k];
        k += 1;
    }
    b[(d - 1) * d + (d - 1)] = (-logsum).exp();
    for i in 1..d {
        for j in 0..i {
            b[i * d + j] = p[k];
            k += 1;
        }
    }
    // G = B B^T (rows of B are basis vectors)
    let bt = transpose(&b, d);
    crate::linalg::matmul(&b, &bt, d)
}

/// Gram matrix (any positive definite) -> parameters of its covolume-one rescaling.
pub fn params_from_gram(g: &Mat, d: usize) -> Vec<f64> {
    let g1 = normalize_det1(g, d);
    let l = cholesky_lower(&g1, d).expect("not positive definite");
    let mut p = Vec::with_capacity(nparams(d));
    for i in 0..d - 1 {
        p.push(l[i * d + i].ln());
    }
    for i in 1..d {
        for j in 0..i {
            p.push(l[i * d + j]);
        }
    }
    p
}

// ---------- classical lattices (Gram matrices, not normalised) ----------

pub fn gram_zd(d: usize) -> Mat {
    crate::linalg::identity(d)
}

/// Root lattice A_d (Cartan matrix).
pub fn gram_a(d: usize) -> Mat {
    let mut g = vec![0.0; d * d];
    for i in 0..d {
        g[i * d + i] = 2.0;
        if i + 1 < d {
            g[i * d + i + 1] = -1.0;
            g[(i + 1) * d + i] = -1.0;
        }
    }
    g
}

/// Root lattice D_d, d >= 3 (Cartan matrix; D_3 = A_3 = FCC).
pub fn gram_d(d: usize) -> Mat {
    let mut g = vec![0.0; d * d];
    for i in 0..d {
        g[i * d + i] = 2.0;
    }
    // chain 0-1-...-(d-2), and node d-1 attached to node d-3
    for i in 0..d - 2 {
        g[i * d + i + 1] = -1.0;
        g[(i + 1) * d + i] = -1.0;
    }
    let a = d - 3;
    let b = d - 1;
    g[a * d + b] = -1.0;
    g[b * d + a] = -1.0;
    g
}

pub fn gram_hex() -> Mat {
    vec![2.0, -1.0, -1.0, 2.0]
}
pub fn gram_fcc() -> Mat {
    vec![2.0, 1.0, 1.0, 1.0, 2.0, 1.0, 1.0, 1.0, 2.0]
}
pub fn gram_bcc() -> Mat {
    inverse(&gram_fcc(), 3).unwrap()
}

/// Root lattice E_d for d = 6, 7, 8 (Cartan matrix, Bourbaki numbering).
pub fn gram_e(d: usize) -> Mat {
    let mut g = vec![0.0; d * d];
    for i in 0..d {
        g[i * d + i] = 2.0;
    }
    let mut edge = |a: usize, b: usize| {
        g[a * d + b] = -1.0;
        g[b * d + a] = -1.0;
    };
    // Bourbaki: 1-3-4-5-6-(7-8), 2-4  (0-based: 0-2-3-4-5-..., 1-3)
    edge(0, 2);
    edge(1, 3);
    for i in 2..d - 1 {
        edge(i, i + 1);
    }
    g
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::linalg::det_spd;

    #[test]
    fn param_roundtrip() {
        for d in 2..=5 {
            let g = normalize_det1(&gram_a(d), d);
            let p = params_from_gram(&g, d);
            let g2 = gram_from_params(&p, d);
            for i in 0..d * d {
                assert!((g[i] - g2[i]).abs() < 1e-12, "d={d}");
            }
            assert!((det_spd(&g2, d).unwrap() - 1.0).abs() < 1e-12);
        }
    }

    #[test]
    fn kissing_numbers() {
        assert_eq!(shortest(&gram_hex(), 2).1, 6);
        assert_eq!(shortest(&gram_fcc(), 3).1, 12);
        assert_eq!(shortest(&gram_bcc(), 3).1, 8);
        assert_eq!(shortest(&gram_d(4), 4).1, 24);
        assert_eq!(shortest(&gram_d(5), 5).1, 40);
        assert_eq!(shortest(&gram_e(6), 6).1, 72);
        assert_eq!(shortest(&gram_e(7), 7).1, 126);
        assert_eq!(shortest(&gram_e(8), 8).1, 240);
        assert!((det_spd(&gram_e(8), 8).unwrap() - 1.0).abs() < 1e-9);
    }

    #[test]
    fn dual_scale_identity() {
        // theta_L(2) computed directly equals 2^{-d/2} theta_{L*}(1/2) computed directly.
        for (g, d) in [(gram_hex(), 2), (gram_fcc(), 3), (gram_d(4), 4), (gram_a(4), 4)] {
            let g = normalize_det1(&g, d);
            let gi = dual(&g, d);
            let lhs = theta_direct(&g, d, 2.0);
            let rhs = 2f64.powf(-(d as f64) / 2.0) * theta_direct(&gi, d, 0.5);
            assert!(((lhs - rhs) / lhs).abs() < 1e-12, "d={d} {lhs} {rhs}");
        }
    }

    #[test]
    fn z1_theta_known_value() {
        // theta_Z(1) = pi^{1/4} / Gamma(3/4)
        let g = vec![1.0];
        let v = theta_direct(&g, 1, 1.0);
        assert!((v - 1.086434811213308).abs() < 1e-14);
    }
}
