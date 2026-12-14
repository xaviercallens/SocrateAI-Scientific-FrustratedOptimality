//! Small dense linear algebra on row-major `d x d` matrices stored in `Vec<f64>`.

pub type Mat = Vec<f64>;

#[inline]
pub fn at(m: &Mat, d: usize, i: usize, j: usize) -> f64 {
    m[i * d + j]
}

pub fn identity(d: usize) -> Mat {
    let mut m = vec![0.0; d * d];
    for i in 0..d {
        m[i * d + i] = 1.0;
    }
    m
}

pub fn matmul(a: &Mat, b: &Mat, d: usize) -> Mat {
    let mut c = vec![0.0; d * d];
    for i in 0..d {
        for k in 0..d {
            let aik = a[i * d + k];
            for j in 0..d {
                c[i * d + j] += aik * b[k * d + j];
            }
        }
    }
    c
}

pub fn transpose(a: &Mat, d: usize) -> Mat {
    let mut t = vec![0.0; d * d];
    for i in 0..d {
        for j in 0..d {
            t[j * d + i] = a[i * d + j];
        }
    }
    t
}

/// Lower Cholesky factor `L` with `G = L L^T`. Returns `None` if `G` is not positive definite.
pub fn cholesky_lower(g: &Mat, d: usize) -> Option<Mat> {
    let mut l = vec![0.0; d * d];
    for i in 0..d {
        for j in 0..=i {
            let mut s = g[i * d + j];
            for k in 0..j {
                s -= l[i * d + k] * l[j * d + k];
            }
            if i == j {
                if !(s > 0.0) || !s.is_finite() {
                    return None;
                }
                l[i * d + i] = s.sqrt();
            } else {
                l[i * d + j] = s / l[j * d + j];
            }
        }
    }
    Some(l)
}

pub fn det_spd(g: &Mat, d: usize) -> Option<f64> {
    let l = cholesky_lower(g, d)?;
    let mut p = 1.0;
    for i in 0..d {
        p *= l[i * d + i];
    }
    Some(p * p)
}

/// Inverse by Gauss-Jordan with partial pivoting.
pub fn inverse(a: &Mat, d: usize) -> Option<Mat> {
    let mut m = a.clone();
    let mut inv = identity(d);
    for c in 0..d {
        let mut p = c;
        for r in c + 1..d {
            if m[r * d + c].abs() > m[p * d + c].abs() {
                p = r;
            }
        }
        if m[p * d + c].abs() < 1e-300 {
            return None;
        }
        if p != c {
            for j in 0..d {
                m.swap(p * d + j, c * d + j);
                inv.swap(p * d + j, c * d + j);
            }
        }
        let piv = m[c * d + c];
        for j in 0..d {
            m[c * d + j] /= piv;
            inv[c * d + j] /= piv;
        }
        for r in 0..d {
            if r != c {
                let f = m[r * d + c];
                if f != 0.0 {
                    for j in 0..d {
                        m[r * d + j] -= f * m[c * d + j];
                        inv[r * d + j] -= f * inv[c * d + j];
                    }
                }
            }
        }
    }
    Some(inv)
}

/// Scale a positive definite Gram matrix to determinant one (covolume one).
pub fn normalize_det1(g: &Mat, d: usize) -> Mat {
    let det = det_spd(g, d).expect("Gram matrix must be positive definite");
    let s = det.powf(-1.0 / d as f64);
    g.iter().map(|x| x * s).collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn inverse_roundtrip() {
        let g = vec![2.0, 1.0, 1.0, 1.0, 2.0, 1.0, 1.0, 1.0, 2.0];
        let gi = inverse(&g, 3).unwrap();
        let p = matmul(&g, &gi, 3);
        for i in 0..3 {
            for j in 0..3 {
                let e = if i == j { 1.0 } else { 0.0 };
                assert!((p[i * 3 + j] - e).abs() < 1e-14);
            }
        }
        assert!((det_spd(&g, 3).unwrap() - 4.0).abs() < 1e-13);
    }
}
