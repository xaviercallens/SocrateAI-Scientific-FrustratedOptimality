//! Nelder-Mead minimisation and a deterministic pseudo-random generator.

pub struct Rng(u64);
impl Rng {
    pub fn new(seed: u64) -> Self {
        Rng(seed.wrapping_mul(0x9E3779B97F4A7C15) | 1)
    }
    pub fn next_u64(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.0 = x;
        x
    }
    /// Uniform in [-1, 1).
    pub fn sym(&mut self) -> f64 {
        (self.next_u64() >> 11) as f64 / (1u64 << 53) as f64 * 2.0 - 1.0
    }
}

pub struct NmResult {
    pub x: Vec<f64>,
    pub f: f64,
    pub evals: usize,
}

/// Nelder-Mead with standard coefficients; restarts from the best point until no improvement.
pub fn minimize<F: FnMut(&[f64]) -> f64>(f: &mut F, x0: &[f64], step: f64, max_evals: usize, ftol: f64) -> NmResult {
    let n = x0.len();
    let mut best_x = x0.to_vec();
    let mut best_f = f(x0);
    let mut evals = 1;
    let mut cur_step = step;
    for _restart in 0..6 {
        let mut simplex: Vec<Vec<f64>> = vec![best_x.clone()];
        for i in 0..n {
            let mut v = best_x.clone();
            v[i] += cur_step;
            simplex.push(v);
        }
        let mut fv: Vec<f64> = simplex.iter().map(|v| f(v)).collect();
        evals += n + 1;
        while evals < max_evals {
            let mut idx: Vec<usize> = (0..=n).collect();
            idx.sort_by(|&a, &b| fv[a].partial_cmp(&fv[b]).unwrap_or(std::cmp::Ordering::Equal));
            simplex = idx.iter().map(|&i| simplex[i].clone()).collect();
            fv = idx.iter().map(|&i| fv[i]).collect();
            if (fv[n] - fv[0]).abs() <= ftol * (1.0 + fv[0].abs()) {
                break;
            }
            let mut c = vec![0.0; n];
            for v in &simplex[..n] {
                for k in 0..n {
                    c[k] += v[k] / n as f64;
                }
            }
            let pt = |t: f64| -> Vec<f64> { (0..n).map(|k| c[k] + t * (simplex[n][k] - c[k])).collect() };
            let xr = pt(-1.0);
            let fr = f(&xr);
            evals += 1;
            if fr < fv[0] {
                let xe = pt(-2.0);
                let fe = f(&xe);
                evals += 1;
                if fe < fr { simplex[n] = xe; fv[n] = fe; } else { simplex[n] = xr; fv[n] = fr; }
            } else if fr < fv[n - 1] {
                simplex[n] = xr;
                fv[n] = fr;
            } else {
                let (xc, fc) = if fr < fv[n] { let x = pt(-0.5); let v = f(&x); (x, v) } else { let x = pt(0.5); let v = f(&x); (x, v) };
                evals += 1;
                if fc < fv[n].min(fr) {
                    simplex[n] = xc;
                    fv[n] = fc;
                } else {
                    for i in 1..=n {
                        for k in 0..n {
                            simplex[i][k] = simplex[0][k] + 0.5 * (simplex[i][k] - simplex[0][k]);
                        }
                        fv[i] = f(&simplex[i]);
                    }
                    evals += n;
                }
            }
        }
        let mut ib = 0;
        for i in 1..=n {
            if fv[i] < fv[ib] {
                ib = i;
            }
        }
        let improved = fv[ib] < best_f - ftol * (1.0 + best_f.abs());
        if fv[ib] < best_f {
            best_f = fv[ib];
            best_x = simplex[ib].clone();
        }
        if !improved || evals >= max_evals {
            break;
        }
        cur_step *= 0.5;
    }
    NmResult { x: best_x, f: best_f, evals }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn rosenbrock() {
        let mut f = |x: &[f64]| (1.0 - x[0]).powi(2) + 100.0 * (x[1] - x[0] * x[0]).powi(2);
        let r = minimize(&mut f, &[-1.2, 1.0], 0.5, 20000, 1e-14);
        assert!((r.x[0] - 1.0).abs() < 1e-4 && (r.x[1] - 1.0).abs() < 1e-4, "{:?}", r.x);
    }
}
