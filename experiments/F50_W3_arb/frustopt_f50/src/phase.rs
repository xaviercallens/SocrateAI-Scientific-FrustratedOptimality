//! F11 Stage E (Tier X): lattice ground states of Gaussian-mixture potentials in dimension 3.
//!
//! Potential f(r^2) = sum_k w_k exp(-pi alpha_k r^2). Energy of a covolume-one lattice L:
//! E(L) = sum_{x in L, x != 0} f(|x|^2) = C + V(L), where the lattice-independent constant C comes from the
//! terms with alpha_k < 1, which are evaluated on the dual lattice by Poisson summation (dual-scale evaluation):
//!   sum_{x != 0} e^{-pi alpha |x|^2} = alpha^{-3/2} sum_{y in L*, y != 0} e^{-pi |y|^2 / alpha} + alpha^{-3/2} - 1.
//! V is a sum over non-zero vectors only (no cancellation against the "1" of theta), with a RELATIVE truncation:
//! vectors with pi beta (|y|^2 - min|y|^2) > TCUT are dropped (each weighs < e^{-TCUT} times the largest term).
//!
//! Coordinates: L(S) = exp(S) L for S symmetric traceless, S = sum t_i E_i with the Frobenius-orthonormal basis
//! E1 = diag(1,1,-2)/sqrt6, E2 = diag(1,-1,0)/sqrt2, E3 = (xy), E4 = (xz), E5 = (yz) (off-diagonal entries 1/sqrt2),
//! the convention of F9-H2 (hess.py). Gradient and Hessian are analytic; the dual lattice moves as exp(-S) L*.
//! Every number here is floating point (Tier X).

use std::f64::consts::PI;

pub type M3 = [[f64; 3]; 3];
pub type V5 = [f64; 5];
pub type M5 = [[f64; 5]; 5];

/// Relative truncation exponent (see module doc).
pub const TCUT: f64 = 50.0;

#[derive(Clone, Debug)]
pub struct Potential {
    /// (weight w, scale alpha): f(r^2) = sum w e^{-pi alpha r^2}
    pub terms: Vec<(f64, f64)>,
}

impl Potential {
    /// f_a(r^2) = e^{-pi a r^2} + a^{-3/2} e^{-pi r^2 / a}  (PREREG object).
    pub fn two_scale(a: f64) -> Self {
        Potential { terms: vec![(1.0, a), (a.powf(-1.5), 1.0 / a)] }
    }
    /// f_{a,w}(r^2) = e^{-pi a r^2} + w e^{-pi r^2 / a}  (E3 family).
    pub fn family(a: f64, w: f64) -> Self {
        Potential { terms: vec![(1.0, a), (w, 1.0 / a)] }
    }
    pub fn single(alpha: f64) -> Self {
        Potential { terms: vec![(1.0, alpha)] }
    }
    /// Lattice-independent constant C of E = C + V.
    pub fn constant(&self) -> f64 {
        self.terms.iter().filter(|t| t.1 < 1.0).map(|&(w, al)| w * (al.powf(-1.5) - 1.0)).sum()
    }
}

// ---------------------------------------------------------------- small linear algebra

pub fn mmul(a: &M3, b: &M3) -> M3 {
    let mut c = [[0.0; 3]; 3];
    for i in 0..3 {
        for j in 0..3 {
            c[i][j] = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j];
        }
    }
    c
}
pub fn tr3(a: &M3) -> M3 {
    let mut t = [[0.0; 3]; 3];
    for i in 0..3 {
        for j in 0..3 {
            t[j][i] = a[i][j];
        }
    }
    t
}
pub fn det3(m: &M3) -> f64 {
    m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
}
pub fn inv3(m: &M3) -> M3 {
    let d = det3(m);
    let mut r = [[0.0; 3]; 3];
    for i in 0..3 {
        for j in 0..3 {
            let (i1, i2) = ((j + 1) % 3, (j + 2) % 3);
            let (j1, j2) = ((i + 1) % 3, (i + 2) % 3);
            r[i][j] = (m[i1][j1] * m[i2][j2] - m[i1][j2] * m[i2][j1]) / d;
        }
    }
    r
}
/// Gram matrix of the basis rows of x.
pub fn gram(x: &M3) -> M3 {
    mmul(x, &tr3(x))
}
/// Basis rows of the dual lattice: (x^{-1})^T.
pub fn dual_basis(x: &M3) -> M3 {
    tr3(&inv3(x))
}
/// Lower Cholesky factor of a 3x3 Gram matrix: its rows form a basis with that Gram matrix.
pub fn basis_from_gram(g: &M3) -> Option<M3> {
    let mut l = [[0.0; 3]; 3];
    for i in 0..3 {
        for j in 0..=i {
            let mut s = g[i][j];
            for k in 0..j {
                s -= l[i][k] * l[j][k];
            }
            if i == j {
                if !(s > 0.0) || !s.is_finite() {
                    return None;
                }
                l[i][i] = s.sqrt();
            } else {
                l[i][j] = s / l[j][j];
            }
        }
    }
    Some(l)
}
pub fn m3_from_vec(g: &[f64]) -> M3 {
    [[g[0], g[1], g[2]], [g[3], g[4], g[5]], [g[6], g[7], g[8]]]
}
/// Rescale the basis to covolume one.
pub fn unit_basis(x: &M3) -> M3 {
    let s = det3(x).abs().powf(-1.0 / 3.0);
    let mut y = *x;
    for r in y.iter_mut() {
        for v in r.iter_mut() {
            *v *= s;
        }
    }
    y
}

/// Unit symmetric traceless basis E1..E5 (Frobenius-orthonormal).
pub fn ebasis() -> [M3; 5] {
    let s6 = 6f64.sqrt();
    let h = 1.0 / 2f64.sqrt();
    [
        [[1.0 / s6, 0.0, 0.0], [0.0, 1.0 / s6, 0.0], [0.0, 0.0, -2.0 / s6]],
        [[h, 0.0, 0.0], [0.0, -h, 0.0], [0.0, 0.0, 0.0]],
        [[0.0, h, 0.0], [h, 0.0, 0.0], [0.0, 0.0, 0.0]],
        [[0.0, 0.0, h], [0.0, 0.0, 0.0], [h, 0.0, 0.0]],
        [[0.0, 0.0, 0.0], [0.0, 0.0, h], [0.0, h, 0.0]],
    ]
}

/// exp of a symmetric 3x3 matrix by scaling and squaring of the Taylor series.
pub fn expm_sym(s: &M3) -> M3 {
    let nrm: f64 = s.iter().flatten().map(|v| v * v).sum::<f64>().sqrt();
    let mut k = 0;
    while nrm / (1u64 << k) as f64 > 0.01 {
        k += 1;
    }
    let sc = 1.0 / (1u64 << k) as f64;
    let a: M3 = [[s[0][0] * sc, s[0][1] * sc, s[0][2] * sc], [s[1][0] * sc, s[1][1] * sc, s[1][2] * sc], [s[2][0] * sc, s[2][1] * sc, s[2][2] * sc]];
    let mut r = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]];
    let mut term = r;
    for n in 1..14 {
        term = mmul(&term, &a);
        for i in 0..3 {
            for j in 0..3 {
                term[i][j] /= n as f64;
                r[i][j] += term[i][j];
            }
        }
    }
    for _ in 0..k {
        r = mmul(&r, &r);
    }
    r
}

/// Symmetric eigen-decomposition by cyclic Jacobi (n <= 5). Returns (eigenvalues ascending, eigenvectors as rows).
pub fn eig_sym5(h: &M5) -> (V5, M5) {
    let n = 5;
    let mut a = *h;
    let mut v = [[0.0; 5]; 5];
    for i in 0..n {
        v[i][i] = 1.0;
    }
    for _sweep in 0..100 {
        let mut off = 0.0;
        for i in 0..n {
            for j in i + 1..n {
                off += a[i][j] * a[i][j];
            }
        }
        let scale: f64 = (0..n).map(|i| a[i][i] * a[i][i]).sum::<f64>() + off;
        if off <= 1e-34 * scale || off == 0.0 {
            break;
        }
        for p in 0..n {
            for q in p + 1..n {
                if a[p][q] == 0.0 {
                    continue;
                }
                let theta = (a[q][q] - a[p][p]) / (2.0 * a[p][q]);
                let t = theta.signum() / (theta.abs() + (theta * theta + 1.0).sqrt());
                let t = if theta == 0.0 { 1.0 } else { t };
                let c = 1.0 / (t * t + 1.0).sqrt();
                let s = t * c;
                for k in 0..n {
                    let akp = a[k][p];
                    let akq = a[k][q];
                    a[k][p] = c * akp - s * akq;
                    a[k][q] = s * akp + c * akq;
                }
                for k in 0..n {
                    let apk = a[p][k];
                    let aqk = a[q][k];
                    a[p][k] = c * apk - s * aqk;
                    a[q][k] = s * apk + c * aqk;
                }
                for k in 0..n {
                    let vkp = v[k][p];
                    let vkq = v[k][q];
                    v[k][p] = c * vkp - s * vkq;
                    v[k][q] = s * vkp + c * vkq;
                }
            }
        }
    }
    let mut idx: Vec<usize> = (0..n).collect();
    idx.sort_by(|&i, &j| a[i][i].partial_cmp(&a[j][j]).unwrap_or(std::cmp::Ordering::Equal));
    let mut lam = [0.0; 5];
    let mut vecs = [[0.0; 5]; 5];
    for (r, &i) in idx.iter().enumerate() {
        lam[r] = a[i][i];
        for k in 0..n {
            vecs[r][k] = v[k][i];
        }
    }
    (lam, vecs)
}

// ---------------------------------------------------------------- reduction and enumeration

/// LLL reduction (delta = 0.99) of the basis rows, in place; then sort rows by norm.
pub fn lll(x: &mut M3) {
    let dot = |a: &[f64; 3], b: &[f64; 3]| a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    let mut k = 1;
    let mut guard = 0;
    while k < 3 && guard < 10_000 {
        guard += 1;
        // Gram-Schmidt
        let mut bs = *x;
        let mut mu = [[0.0; 3]; 3];
        for i in 0..3 {
            for j in 0..i {
                mu[i][j] = dot(&x[i], &bs[j]) / dot(&bs[j], &bs[j]);
                for c in 0..3 {
                    bs[i][c] -= mu[i][j] * bs[j][c];
                }
            }
        }
        for j in (0..k).rev() {
            let q = mu[k][j].round();
            if q != 0.0 {
                for c in 0..3 {
                    x[k][c] -= q * x[j][c];
                }
                for l in 0..=j {
                    mu[k][l] -= q * if l == j { 1.0 } else { mu[j][l] };
                }
            }
        }
        let bk = dot(&bs[k], &bs[k]);
        let bk1 = dot(&bs[k - 1], &bs[k - 1]);
        if bk >= (0.99 - mu[k][k - 1] * mu[k][k - 1]) * bk1 {
            k += 1;
        } else {
            x.swap(k, k - 1);
            k = if k > 1 { k - 1 } else { 1 };
        }
    }
    let mut rows = [x[0], x[1], x[2]];
    rows.sort_by(|a, b| dot(a, a).partial_cmp(&dot(b, b)).unwrap());
    // keep orientation (det > 0)
    if det3(&rows) < 0.0 {
        for c in 0..3 {
            rows[2][c] = -rows[2][c];
        }
    }
    *x = rows;
}

/// Call f(z, y, q) for every non-zero integer vector z with q = |y|^2 <= r2, y = sum z_i x_i (Fincke-Pohst).
pub fn enum_vectors<F: FnMut(&[i64; 3], &[f64; 3], f64)>(x: &M3, r2: f64, f: &mut F) {
    let g = gram(x);
    let l = match basis_from_gram(&g) {
        Some(l) => l,
        None => return,
    };
    // G = R^T R with R = L^T upper triangular; q(z) = sum_i (R_ii z_i + sum_{j>i} R_ij z_j)^2
    let r = tr3(&l);
    let tol = r2 * (1.0 + 1e-12);
    let rho2 = tol.sqrt();
    let z2max = (rho2 / r[2][2]).floor() as i64;
    for z2 in -z2max..=z2max {
        let t2 = r[2][2] * z2 as f64;
        let rem2 = tol - t2 * t2;
        if rem2 < 0.0 {
            continue;
        }
        let c1 = r[1][2] * z2 as f64;
        let s1 = rem2.sqrt();
        let lo1 = ((-c1 - s1) / r[1][1]).ceil() as i64;
        let hi1 = ((s1 - c1) / r[1][1]).floor() as i64;
        for z1 in lo1..=hi1 {
            let t1 = r[1][1] * z1 as f64 + c1;
            let rem1 = rem2 - t1 * t1;
            if rem1 < 0.0 {
                continue;
            }
            let c0 = r[0][1] * z1 as f64 + r[0][2] * z2 as f64;
            let s0 = rem1.sqrt();
            let lo0 = ((-c0 - s0) / r[0][0]).ceil() as i64;
            let hi0 = ((s0 - c0) / r[0][0]).floor() as i64;
            for z0 in lo0..=hi0 {
                if z0 == 0 && z1 == 0 && z2 == 0 {
                    continue;
                }
                let z = [z0, z1, z2];
                let mut y = [0.0; 3];
                for c in 0..3 {
                    y[c] = z0 as f64 * x[0][c] + z1 as f64 * x[1][c] + z2 as f64 * x[2][c];
                }
                let q = y[0] * y[0] + y[1] * y[1] + y[2] * y[2];
                if q <= r2 {
                    f(&z, &y, q);
                }
            }
        }
    }
}

/// Squared minimal norm of the lattice with basis rows x.
pub fn min_norm(x: &M3) -> f64 {
    let g = gram(x);
    let b = g[0][0].min(g[1][1]).min(g[2][2]);
    let mut m = f64::INFINITY;
    enum_vectors(x, b * (1.0 + 1e-9), &mut |_, _, q| m = m.min(q));
    m
}

/// Sorted squared norms of the first k non-zero vectors.
pub fn norm_list(x: &M3, k: usize) -> Vec<f64> {
    let m = min_norm(x);
    let mut r2 = 2.0 * m;
    loop {
        let mut qs = Vec::new();
        enum_vectors(x, r2, &mut |_, _, q| qs.push(q));
        if qs.len() >= k + 30 {
            qs.sort_by(|a, b| a.partial_cmp(b).unwrap());
            qs.truncate(k);
            return qs;
        }
        r2 *= 1.5;
    }
}

// ---------------------------------------------------------------- energy, gradient, Hessian

#[derive(Clone, Copy, Default)]
struct Acc {
    s: f64,
    c: f64,
}
impl Acc {
    #[inline]
    fn add(&mut self, x: f64) {
        let t = self.s + x;
        if self.s.abs() >= x.abs() {
            self.c += (self.s - t) + x;
        } else {
            self.c += (x - t) + self.s;
        }
        self.s = t;
    }
    fn val(&self) -> f64 {
        self.s + self.c
    }
}

#[derive(Clone, Debug)]
pub struct Eval {
    /// lattice-dependent part V (sum over non-zero vectors)
    pub v: f64,
    /// constant C (E = C + V)
    pub c: f64,
    pub g: V5,
    pub h: M5,
    pub npts: usize,
}

/// V, gradient and (if `hess`) Hessian of S -> V(exp(S) L) at S = 0, for the lattice with basis rows x.
pub fn eval(x: &M3, pot: &Potential, hess: bool) -> Eval {
    let eb = ebasis();
    let xd = dual_basis(x);
    let (m, md) = (min_norm(x), min_norm(&xd));
    let mut v = Acc::default();
    let mut g = [Acc::default(); 5];
    let mut h = [[Acc::default(); 5]; 5];
    let mut npts = 0;
    for &(w, al) in &pot.terms {
        if w == 0.0 {
            continue;
        }
        // direct on L for alpha >= 1, on L* at scale 1/alpha otherwise
        let (basis, beta, wt, sgn, mm) = if al >= 1.0 { (x, al, w, 1.0, m) } else { (&xd, 1.0 / al, w * al.powf(-1.5), -1.0, md) };
        let r2 = mm + TCUT / (PI * beta);
        enum_vectors(basis, r2, &mut |_, y, q| {
            npts += 1;
            let e = wt * (-PI * beta * q).exp();
            v.add(e);
            let fp = -PI * beta * e;
            let fpp = PI * beta * PI * beta * e;
            let mut ey = [[0.0; 3]; 5];
            let mut dq = [0.0; 5];
            for i in 0..5 {
                for r in 0..3 {
                    ey[i][r] = eb[i][r][0] * y[0] + eb[i][r][1] * y[1] + eb[i][r][2] * y[2];
                }
                dq[i] = 2.0 * sgn * (y[0] * ey[i][0] + y[1] * ey[i][1] + y[2] * ey[i][2]);
                g[i].add(fp * dq[i]);
            }
            if hess {
                for i in 0..5 {
                    for j in i..5 {
                        let d2 = 4.0 * (ey[i][0] * ey[j][0] + ey[i][1] * ey[j][1] + ey[i][2] * ey[j][2]);
                        h[i][j].add(fpp * dq[i] * dq[j] + fp * d2);
                    }
                }
            }
        });
    }
    let mut gv = [0.0; 5];
    let mut hv = [[0.0; 5]; 5];
    for i in 0..5 {
        gv[i] = g[i].val();
        for j in i..5 {
            hv[i][j] = h[i][j].val();
            hv[j][i] = hv[i][j];
        }
    }
    Eval { v: v.val(), c: pot.constant(), g: gv, h: hv, npts }
}

/// V only (cheaper).
pub fn value(x: &M3, pot: &Potential) -> f64 {
    let xd = dual_basis(x);
    let (m, md) = (min_norm(x), min_norm(&xd));
    let mut v = Acc::default();
    for &(w, al) in &pot.terms {
        if w == 0.0 {
            continue;
        }
        let (basis, beta, wt, mm) = if al >= 1.0 { (x, al, w, m) } else { (&xd, 1.0 / al, w * al.powf(-1.5), md) };
        let r2 = mm + TCUT / (PI * beta);
        enum_vectors(basis, r2, &mut |_, _, q| v.add(wt * (-PI * beta * q).exp()));
    }
    v.val()
}

/// Move the lattice: rows x_i -> exp(S) x_i, S = sum t_i E_i; then LLL and covolume renormalisation.
pub fn step(x: &M3, t: &V5) -> M3 {
    let eb = ebasis();
    let mut s = [[0.0; 3]; 3];
    for k in 0..5 {
        for i in 0..3 {
            for j in 0..3 {
                s[i][j] += t[k] * eb[k][i][j];
            }
        }
    }
    let e = expm_sym(&s);
    let mut y = mmul(x, &e); // row r: sum_c x[r][c] e[c][j] = (e x_r)_j since e symmetric
    y = unit_basis(&y);
    lll(&mut y);
    y
}

// ---------------------------------------------------------------- local minimisation

#[derive(Clone, Debug)]
pub struct LocalMin {
    pub x: M3,
    pub v: f64,
    pub c: f64,
    /// |grad ln V| at the end
    pub grad_rel: f64,
    /// eigenvalues of Hess V / V at the end (ascending)
    pub hess_eig: V5,
    pub iters: usize,
    pub converged: bool,
}

/// Saddle-free Newton on ln V over covolume-one lattices with backtracking line search.
pub fn minimize(x0: &M3, pot: &Potential, gtol: f64, max_iter: usize) -> LocalMin {
    let mut x = *x0;
    lll(&mut x);
    let mut escapes = 0;
    let mut iters = 0;
    let mut converged = false;
    for it in 0..max_iter {
        iters = it + 1;
        let e = eval(&x, pot, true);
        let f = e.v.ln();
        let mut gf = [0.0; 5];
        for i in 0..5 {
            gf[i] = e.g[i] / e.v;
        }
        let mut hf = [[0.0; 5]; 5];
        for i in 0..5 {
            for j in 0..5 {
                hf[i][j] = e.h[i][j] / e.v - gf[i] * gf[j];
            }
        }
        let gn = gf.iter().map(|v| v * v).sum::<f64>().sqrt();
        let (lam, u) = eig_sym5(&hf);
        let lmax = lam.iter().map(|l| l.abs()).fold(0.0, f64::max);
        if gn < gtol {
            if lam[0] < -1e-6 * lmax && escapes < 4 {
                // saddle: try both directions along the most negative eigenvector
                escapes += 1;
                let mut best: Option<(M3, f64)> = None;
                for &sg in &[1.0, -1.0] {
                    for &len in &[0.05, 0.02, 0.005] {
                        let mut d = [0.0; 5];
                        for k in 0..5 {
                            d[k] = sg * len * u[0][k];
                        }
                        let xn = step(&x, &d);
                        let fv = value(&xn, pot).ln();
                        if fv < f && best.as_ref().map_or(true, |b| fv < b.1) {
                            best = Some((xn, fv));
                        }
                    }
                }
                if let Some((xn, _)) = best {
                    x = xn;
                    continue;
                }
            }
            converged = true;
            break;
        }
        let floor = 1e-8 * lmax + 1e-14;
        let mut d = [0.0; 5];
        for r in 0..5 {
            let c: f64 = (0..5).map(|k| u[r][k] * gf[k]).sum();
            let l = lam[r].abs().max(floor);
            for k in 0..5 {
                d[k] -= c / l * u[r][k];
            }
        }
        let dn = d.iter().map(|v| v * v).sum::<f64>().sqrt();
        if dn > 0.25 {
            for v in d.iter_mut() {
                *v *= 0.25 / dn;
            }
        }
        let slope: f64 = (0..5).map(|k| gf[k] * d[k]).sum();
        let mut t = 1.0;
        let mut accepted = false;
        for _ in 0..40 {
            let mut dt = d;
            for v in dt.iter_mut() {
                *v *= t;
            }
            let xn = step(&x, &dt);
            let fv = value(&xn, pot).ln();
            if fv <= f + 1e-4 * t * slope && fv < f {
                x = xn;
                accepted = true;
                break;
            }
            t *= 0.5;
        }
        if !accepted {
            // ln V cannot decrease at float resolution: near a non-degenerate minimum, accept the full Newton step
            // if it reduces the gradient norm (Newton on the gradient), otherwise stop.
            if lam[0] > 0.0 {
                let xn = step(&x, &d);
                let en = eval(&xn, pot, false);
                let gnn = en.g.iter().map(|v| v * v).sum::<f64>().sqrt() / en.v;
                if gnn < 0.5 * gn {
                    x = xn;
                    continue;
                }
            }
            converged = gn < 1e-7;
            break;
        }
    }
    let e = eval(&x, pot, true);
    let mut hv = [[0.0; 5]; 5];
    let mut gf = [0.0; 5];
    for i in 0..5 {
        gf[i] = e.g[i] / e.v;
        for j in 0..5 {
            hv[i][j] = e.h[i][j] / e.v;
        }
    }
    let (lam, _) = eig_sym5(&hv);
    LocalMin { x, v: e.v, c: e.c, grad_rel: gf.iter().map(|v| v * v).sum::<f64>().sqrt(), hess_eig: lam, iters, converged }
}

// ---------------------------------------------------------------- reference lattices and classification

pub fn gram_fcc1() -> M3 {
    let g = [[2.0, 1.0, 1.0], [1.0, 2.0, 1.0], [1.0, 1.0, 2.0]];
    let s = 4f64.powf(-1.0 / 3.0);
    let mut r = g;
    for row in r.iter_mut() {
        for v in row.iter_mut() {
            *v *= s;
        }
    }
    r
}
pub fn gram_bcc1() -> M3 {
    inv3(&gram_fcc1())
}
/// mcc = BCT(sqrt2, 2), exact Gram of det 1 (F7 refine3 / F9-H2 it01).
pub fn gram_mcc() -> M3 {
    let r = 2f64.sqrt();
    let (a, b) = ((1.0 + r) / 2.0, (r - 1.0) / 2.0);
    [[a, -0.5, 0.5], [-0.5, a, b], [0.5, b, a]]
}
pub fn basis_of(g: &M3) -> M3 {
    let mut x = basis_from_gram(g).expect("not PD");
    lll(&mut x);
    x
}

/// Number of lattice automorphisms (point group order, including -1), found by mapping the basis onto
/// vectors of the same norms and checking the Gram matrix (relative tolerance tol). Tier X.
pub fn aut_order(x: &M3, tol: f64) -> usize {
    let g = gram(x);
    let mut lists: Vec<Vec<[i64; 3]>> = vec![Vec::new(), Vec::new(), Vec::new()];
    let gmax = g[0][0].max(g[1][1]).max(g[2][2]);
    enum_vectors(x, gmax * (1.0 + 10.0 * tol), &mut |z, _, q| {
        for i in 0..3 {
            if (q - g[i][i]).abs() <= tol * g[i][i] {
                lists[i].push(*z);
            }
        }
    });
    let gz = |a: &[i64; 3], b: &[i64; 3]| -> f64 {
        let mut s = 0.0;
        for i in 0..3 {
            for j in 0..3 {
                s += a[i] as f64 * g[i][j] * b[j] as f64;
            }
        }
        s
    };
    let scale = gmax;
    let mut count = 0;
    for u0 in &lists[0] {
        for u1 in &lists[1] {
            if (gz(u0, u1) - g[0][1]).abs() > tol * scale {
                continue;
            }
            for u2 in &lists[2] {
                if (gz(u0, u2) - g[0][2]).abs() > tol * scale || (gz(u1, u2) - g[1][2]).abs() > tol * scale {
                    continue;
                }
                let d = u0[0] * (u1[1] * u2[2] - u1[2] * u2[1]) - u0[1] * (u1[0] * u2[2] - u1[2] * u2[0])
                    + u0[2] * (u1[0] * u2[1] - u1[1] * u2[0]);
                if d.abs() == 1 {
                    count += 1;
                }
            }
        }
    }
    count
}

/// Name by comparing the first 40 squared norms with FCC, BCC, mcc (max relative difference < tol).
pub fn classify(x: &M3, tol: f64) -> &'static str {
    let k = 40;
    let nl = norm_list(x, k);
    for (name, g) in [("FCC", gram_fcc1()), ("BCC", gram_bcc1()), ("mcc", gram_mcc())] {
        let r = norm_list(&basis_of(&g), k);
        let dmax = nl.iter().zip(r.iter()).map(|(a, b)| ((a - b) / b).abs()).fold(0.0, f64::max);
        if dmax < tol {
            return name;
        }
    }
    "other"
}

// ---------------------------------------------------------------- multistart over the reduced domain

/// Deterministic xorshift generator (same as nm::Rng), uniform in [0, 1).
pub struct Rng(u64);
impl Rng {
    pub fn new(seed: u64) -> Self {
        Rng(seed.wrapping_mul(0x9E3779B97F4A7C15) | 1)
    }
    pub fn u(&mut self) -> f64 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.0 = x;
        (x >> 11) as f64 / (1u64 << 53) as f64
    }
}

/// Random Gram matrix (det 1) in the Minkowski-reduced root box of F8 DOMAIN.md, by rejection:
/// a in [0.65625, 1.54296875], b in [a, 2.375], 0 <= g12, g13 <= a/2, |g23| <= b/2, c = N/D >= b,
/// a + b + 2(s1 g13 + s2 g23 + s1 s2 g12) >= 0 for all signs, abc <= 3.65.
pub fn random_reduced_gram(rng: &mut Rng) -> M3 {
    loop {
        let a = 0.65625 + rng.u() * (1.54296875 - 0.65625);
        let b = a + rng.u() * (2.375 - a);
        let g12 = rng.u() * a / 2.0;
        let g13 = rng.u() * a / 2.0;
        let g23 = (2.0 * rng.u() - 1.0) * b / 2.0;
        let d = a * b - g12 * g12;
        if d <= 0.0 {
            continue;
        }
        let n = 1.0 + a * g23 * g23 + b * g13 * g13 - 2.0 * g12 * g13 * g23;
        let c = n / d;
        if c < b || a * b * c > 3.65 {
            continue;
        }
        let mut ok = true;
        for s1 in [-1.0, 1.0] {
            for s2 in [-1.0, 1.0] {
                if a + b + 2.0 * (s1 * g13 + s2 * g23 + s1 * s2 * g12) < 0.0 {
                    ok = false;
                }
            }
        }
        if !ok {
            continue;
        }
        let g = [[a, g12, g13], [g12, b, g23], [g13, g23, c]];
        if basis_from_gram(&g).is_some() {
            return g;
        }
    }
}

#[derive(Clone, Debug)]
pub struct Phase {
    pub name: &'static str,
    pub aut: usize,
    pub best: LocalMin,
    pub hits: usize,
}

/// Multistart: `nrand` random reduced starts plus the three seeds FCC, BCC, mcc. Distinct converged local minima
/// are merged by their first 40 squared norms (relative tolerance 1e-6); sorted by V ascending.
pub fn multistart(pot: &Potential, nrand: usize, seed: u64) -> Vec<Phase> {
    multistart_stats(pot, nrand, seed).0
}

/// Same as `multistart`, also returning the final |grad ln V| of the starts that did not converge.
pub fn multistart_stats(pot: &Potential, nrand: usize, seed: u64) -> (Vec<Phase>, Vec<(f64, f64)>) {
    multistart_with(pot, nrand, seed, Sampler::Reduced)
}

#[derive(Clone, Copy, Debug)]
pub enum Sampler {
    /// uniform rejection sampling of the reduced root box (default)
    Reduced,
    /// the start distribution of F9-H2 it07: lower-triangular basis [[e^p0,0,0],[p2,e^p1,0],[p3,p4,e^(-p0-p1)]], p ~ N(0, 0.45^2)
    Gauss,
}

/// Standard normal by Box-Muller.
pub fn normal(rng: &mut Rng) -> f64 {
    let u1 = rng.u().max(1e-300);
    let u2 = rng.u();
    (-2.0 * u1.ln()).sqrt() * (2.0 * PI * u2).cos()
}

pub fn random_gauss_basis(rng: &mut Rng, sd: f64) -> M3 {
    let p: Vec<f64> = (0..5).map(|_| sd * normal(rng)).collect();
    let mut x = [[p[0].exp(), 0.0, 0.0], [p[2], p[1].exp(), 0.0], [p[3], p[4], (-p[0] - p[1]).exp()]];
    lll(&mut x);
    x
}

pub fn multistart_with(pot: &Potential, nrand: usize, seed: u64, sampler: Sampler) -> (Vec<Phase>, Vec<(f64, f64)>) {
    let mut failed = Vec::new();
    let mut rng = Rng::new(seed);
    let mut starts: Vec<M3> = vec![basis_of(&gram_fcc1()), basis_of(&gram_bcc1()), basis_of(&gram_mcc())];
    for _ in 0..nrand {
        starts.push(match sampler {
            Sampler::Reduced => basis_of(&random_reduced_gram(&mut rng)),
            Sampler::Gauss => random_gauss_basis(&mut rng, 0.45),
        });
    }
    let mut phases: Vec<(Vec<f64>, Phase)> = Vec::new();
    for (k, x0) in starts.iter().enumerate() {
        let r = minimize(x0, pot, 1e-11, 300);
        if !r.converged || !r.v.is_finite() {
            failed.push((r.grad_rel, r.v));
            continue;
        }
        let nl = norm_list(&r.x, 40);
        let found = phases.iter_mut().find(|(n, _)| n.iter().zip(nl.iter()).all(|(a, b)| ((a - b) / b).abs() < 1e-6));
        let is_rand = k >= 3;
        match found {
            Some((_, p)) => {
                if is_rand {
                    p.hits += 1;
                }
                if r.grad_rel < p.best.grad_rel {
                    p.best = r;
                }
            }
            None => {
                let name = classify(&r.x, 1e-6);
                let aut = aut_order(&r.x, 1e-7);
                phases.push((nl, Phase { name, aut, best: r, hits: if is_rand { 1 } else { 0 } }));
            }
        }
    }
    let mut out: Vec<Phase> = phases.into_iter().map(|p| p.1).collect();
    out.sort_by(|a, b| a.best.v.partial_cmp(&b.best.v).unwrap());
    (out, failed)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn fd_check(pot: &Potential, g: &M3) {
        let x = basis_of(g);
        let e = eval(&x, pot, true);
        let hs = e.h.iter().flatten().map(|v| v.abs()).fold(e.v, f64::max);
        let h = 1e-5;
        for i in 0..5 {
            let mut tp = [0.0; 5];
            tp[i] = h;
            let mut tm = [0.0; 5];
            tm[i] = -h;
            let vp = eval(&step(&x, &tp), pot, true);
            let vm = eval(&step(&x, &tm), pot, true);
            let gfd = (vp.v - vm.v) / (2.0 * h);
            assert!((gfd - e.g[i]).abs() < 1e-7 * hs, "grad {i}: {gfd} vs {}", e.g[i]);
            for j in 0..5 {
                let hfd = (vp.g[j] - vm.g[j]) / (2.0 * h);
                // gradient at the moved lattice is in the moved frame; first order agreement suffices here
                assert!((hfd - e.h[i][j]).abs() < 1e-6 * hs, "hess {i}{j}: {hfd} vs {}", e.h[i][j]);
            }
        }
    }

    #[test]
    fn grad_hess_finite_differences() {
        let mut rng = Rng::new(3);
        let g = random_reduced_gram(&mut rng);
        fd_check(&Potential::two_scale(2.0), &g);
        fd_check(&Potential::family(1.5, 0.3), &g);
        fd_check(&Potential::single(0.7), &g);
    }

    #[test]
    fn dual_scale_route_agrees_with_direct_sum() {
        // alpha < 1 term through L* equals the direct sum over L (alpha = 0.8 needs a large direct radius, still cheap)
        let x = basis_of(&gram_mcc());
        let al = 0.8f64;
        let mut direct = 0.0;
        enum_vectors(&x, 60.0 / (PI * al), &mut |_, _, q| direct += (-PI * al * q).exp());
        let p = Potential::single(al);
        let viaduct = value(&x, &p) + p.constant();
        assert!(((direct - viaduct) / direct).abs() < 1e-13, "{direct} {viaduct}");
    }

    #[test]
    fn self_dual_potential_ties_fcc_bcc_and_mcc_is_critical() {
        for &a in &[1.0, 3.0, 16.0] {
            let p = Potential::two_scale(a);
            let vf = value(&basis_of(&gram_fcc1()), &p);
            let vb = value(&basis_of(&gram_bcc1()), &p);
            assert!(((vf - vb) / vf).abs() < 1e-13, "a={a}");
            let e = eval(&basis_of(&gram_mcc()), &p, false);
            let gn = e.g.iter().map(|v| v * v).sum::<f64>().sqrt() / e.v;
            assert!(gn < 1e-11, "a={a} grad {gn}");
        }
    }

    #[test]
    fn aut_orders() {
        assert_eq!(aut_order(&basis_of(&gram_fcc1()), 1e-9), 48);
        assert_eq!(aut_order(&basis_of(&gram_bcc1()), 1e-9), 48);
        assert_eq!(aut_order(&basis_of(&gram_mcc()), 1e-9), 16);
        assert_eq!(classify(&basis_of(&gram_mcc()), 1e-9), "mcc");
    }

    #[test]
    fn single_gaussian_finds_fcc() {
        let ph = multistart(&Potential::single(2.0), 6, 11);
        assert_eq!(ph[0].name, "FCC");
    }
}
