//! Frustration of a scale family.
//!
//! For a family (E_alpha) of positive objectives on a set X, with m_alpha = inf_X E_alpha,
//! the relative frustration profile of x is r_x(alpha) = log E_alpha(x) - log m_alpha >= 0,
//! its frustration is F(x) = sup_alpha r_x(alpha), and the frustration index of the family is
//! Phi = inf_X F. Phi = 0 (attained) iff a universal optimum exists.
//!
//! Lattice case: E_alpha(L) = theta_L(alpha) on covolume-one lattices. Dual scale:
//! r_L(alpha) = r_{L*}(1/alpha), hence F(L) = max(sup_{alpha>=1} r_L, sup_{alpha>=1} r_{L*})
//! and only alpha >= 1 is ever evaluated.

use crate::lattice::{dual, gram_from_params, nparams, params_from_gram, shortest, theta_direct};
use crate::linalg::{normalize_det1, Mat};
use crate::nm::{minimize, Rng};

pub fn geometric_grid(lo: f64, hi: f64, n: usize) -> Vec<f64> {
    (0..n).map(|i| lo * (hi / lo).powf(i as f64 / (n - 1) as f64)).collect()
}

fn log_theta_params(p: &[f64], d: usize, alpha: f64) -> f64 {
    let g = gram_from_params(p, d);
    let t = theta_direct(&g, d, alpha);
    if t.is_finite() { t.ln() } else { 1e6 }
}

pub struct InnerMin {
    pub alpha: f64,
    pub log_m: f64,
    pub gram: Mat,
    pub min_norm: f64,
    pub kissing: usize,
}

/// m_alpha = min over covolume-one lattices of theta_L(alpha), for alpha >= 1, by multi-start
/// Nelder-Mead (candidates, warm start from the previous alpha, seeded random starts).
pub fn inner_minima(d: usize, grid: &[f64], candidates: &[Mat], random_starts: usize, seed: u64) -> Vec<InnerMin> {
    let n = nparams(d);
    let mut rng = Rng::new(seed);
    let cand_p: Vec<Vec<f64>> = candidates.iter().map(|g| params_from_gram(g, d)).collect();
    let mut prev: Option<Vec<f64>> = None;
    let mut out = Vec::new();
    for &alpha in grid {
        assert!(alpha >= 1.0);
        let mut starts = cand_p.clone();
        if let Some(p) = &prev {
            starts.push(p.clone());
        }
        for _ in 0..random_starts {
            let base = &cand_p[(rng.next_u64() as usize) % cand_p.len()];
            starts.push(base.iter().map(|v| v + 0.4 * rng.sym()).collect());
        }
        let mut best: Option<(Vec<f64>, f64)> = None;
        for s in starts {
            let mut f = |p: &[f64]| log_theta_params(p, d, alpha);
            let r = minimize(&mut f, &s, 0.15, 400 * (n + 1), 1e-15);
            if best.as_ref().map_or(true, |b| r.f < b.1) {
                best = Some((r.x, r.f));
            }
        }
        let (p, f) = best.unwrap();
        let g = gram_from_params(&p, d);
        let (mn, k) = shortest(&g, d);
        prev = Some(p);
        out.push(InnerMin { alpha, log_m: f, gram: g, min_norm: mn, kissing: k });
    }
    out
}

/// Profile r_L(alpha) on the grid (alpha >= 1) for L and for its dual L*.
pub fn profile(g: &Mat, d: usize, inner: &[InnerMin]) -> (Vec<f64>, Vec<f64>) {
    let gd = dual(g, d);
    let mut a = Vec::new();
    let mut b = Vec::new();
    for im in inner {
        a.push(theta_direct(g, d, im.alpha).ln() - im.log_m);
        b.push(theta_direct(&gd, d, im.alpha).ln() - im.log_m);
    }
    (a, b)
}

/// F(L) = max over the grid of max(r_L(alpha), r_{L*}(alpha)), i.e. sup over alpha in [1/A, A].
pub fn frustration(g: &Mat, d: usize, inner: &[InnerMin]) -> f64 {
    let (a, b) = profile(g, d, inner);
    a.iter().chain(b.iter()).cloned().fold(f64::NEG_INFINITY, f64::max)
}

pub struct OuterMin {
    pub phi: f64,
    pub gram: Mat,
    pub evals: usize,
}

/// Phi = min over covolume-one lattices of F(L), by multi-start Nelder-Mead on the max function.
pub fn frustration_index(d: usize, inner: &[InnerMin], starts_gram: &[Mat], random_starts: usize, seed: u64) -> OuterMin {
    let n = nparams(d);
    let mut rng = Rng::new(seed);
    let mut starts: Vec<Vec<f64>> = starts_gram.iter().map(|g| params_from_gram(g, d)).collect();
    let base = starts.clone();
    for _ in 0..random_starts {
        let b = &base[(rng.next_u64() as usize) % base.len()];
        starts.push(b.iter().map(|v| v + 0.3 * rng.sym()).collect());
    }
    let mut best: Option<(Vec<f64>, f64)> = None;
    let mut evals = 0;
    for s in starts {
        let mut f = |p: &[f64]| {
            let g = gram_from_params(p, d);
            let v = frustration(&g, d, inner);
            if v.is_finite() { v } else { 1e6 }
        };
        let r = minimize(&mut f, &s, 0.1, 600 * (n + 1), 1e-13);
        evals += r.evals;
        if best.as_ref().map_or(true, |b| r.f < b.1) {
            best = Some((r.x, r.f));
        }
    }
    let (p, f) = best.unwrap();
    OuterMin { phi: f, gram: gram_from_params(&p, d), evals }
}

/// Rescale to covolume one (helper for named lattices).
pub fn unit(g: &Mat, d: usize) -> Mat {
    normalize_det1(g, d)
}

/// Generic minimax with an additive deficit, for families where m_alpha may vanish:
/// Phi = min_x max_t [E_t(x) - m_t], m_t computed numerically.
pub fn additive_minimax<F: Fn(&[f64], f64) -> f64>(e: &F, dim: usize, grid: &[f64], x0: &[f64]) -> (f64, Vec<f64>, Vec<f64>) {
    let ms: Vec<f64> = grid
        .iter()
        .map(|&t| {
            let mut f = |x: &[f64]| e(x, t);
            minimize(&mut f, x0, 1.0, 4000 * (dim + 1), 1e-16).f
        })
        .collect();
    let mut f = |x: &[f64]| grid.iter().zip(&ms).map(|(&t, &m)| e(x, t) - m).fold(f64::NEG_INFINITY, f64::max);
    let r = minimize(&mut f, x0, 1.0, 4000 * (dim + 1), 1e-15);
    (r.f, r.x, ms)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::lattice::{gram_hex, gram_zd};

    #[test]
    fn toy_exact_minimax() {
        // E_t(x) = (1-t)|x-a|^2 + t|x-b|^2, a=(0,0), b=(3,1): Phi = |a-b|^2/4 = 2.5 at (1.5, 0.5).
        let e = |x: &[f64], t: f64| (1.0 - t) * (x[0] * x[0] + x[1] * x[1]) + t * ((x[0] - 3.0).powi(2) + (x[1] - 1.0).powi(2));
        let grid: Vec<f64> = (0..=100).map(|i| i as f64 / 100.0).collect();
        let (phi, x, _) = additive_minimax(&e, 2, &grid, &[0.3, -0.2]);
        assert!((phi - 2.5).abs() < 1e-6, "{phi}");
        assert!((x[0] - 1.5).abs() < 1e-3 && (x[1] - 0.5).abs() < 1e-3);
    }

    #[test]
    fn hexagonal_has_zero_frustration_in_2d() {
        let grid = geometric_grid(1.0, 8.0, 9);
        let cands = vec![unit(&gram_hex(), 2), unit(&gram_zd(2), 2)];
        let inner = inner_minima(2, &grid, &cands, 2, 7);
        let f_hex = frustration(&cands[0], 2, &inner);
        let f_sq = frustration(&cands[1], 2, &inner);
        assert!(f_hex.abs() < 1e-9, "{f_hex}");
        assert!(f_sq > 1e-3, "{f_sq}");
    }
}
