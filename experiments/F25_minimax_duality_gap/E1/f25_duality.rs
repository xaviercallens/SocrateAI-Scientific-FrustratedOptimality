//! F25 (FD-O2): 3D minimax duality gap (Sion failure) & geodesic convexity on SL_3(R)/SL_3(Z).
//!
//! Frozen before execution under tag prereg/F25. See experiments/F25_minimax_duality_gap/PREREG.md.
//! Links against rust/frustopt (float64, TRUNC_T = 40.0 — Tier X; no certification).

extern crate frustopt;

use frustopt::lattice::{dual, gram_bcc, gram_fcc, gram_from_params, gram_zd, params_from_gram, shortest, theta_direct};
use frustopt::linalg::{det_spd, normalize_det1, Mat};
use frustopt::nm::{minimize, Rng};
use std::time::Instant;

const D: usize = 3;
const A_MAX: f64 = 8.0;

/// Unit-covolume BCT(c) Gram matrix: basis (1,0,0), (0,1,0), (1/2, 1/2, c/2), det = (c/2)^2.
/// c = 1 -> BCC, c = sqrt(2) -> FCC, c = 2^(1/4) -> m.c.c. (isodual).
fn gram_bct(c: f64) -> Mat {
    let g = vec![
        1.0, 0.0, 0.5,
        0.0, 1.0, 0.5,
        0.5, 0.5, 0.5 + 0.25 * c * c,
    ];
    normalize_det1(&g, D)
}

/// r_L(alpha) = log theta_L(alpha) - log m_alpha for alpha >= 1 (using m_alpha = theta_FCC(alpha)).
fn log_theta_safe(g: &Mat, alpha: f64) -> f64 {
    let t = theta_direct(g, D, alpha);
    if t.is_finite() && t > 0.0 { t.ln() } else { 1e9 }
}

/// Symmetric kernel K(L, alpha) = 0.5 * (r_L(alpha) + r_{L*}(alpha)) for alpha >= 1.
fn sym_kernel(g: &Mat, gd: &Mat, alpha: f64, log_m: f64) -> f64 {
    0.5 * (log_theta_safe(g, alpha) + log_theta_safe(gd, alpha)) - log_m
}

/// 3x3 symmetric Jacobi eigendecomposition: returns (eigenvalues, eigenvectors column-major v[row*3+col]).
fn jacobi_sym3(a_in: &[f64]) -> ([f64; 3], [f64; 9]) {
    let mut a = [0.0; 9];
    a.copy_from_slice(&a_in[..9]);
    let mut v = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0];
    for _ in 0..80 {
        let mut p = 0;
        let mut q = 1;
        let mut mx = a[1].abs();
        if a[2].abs() > mx { p = 0; q = 2; mx = a[2].abs(); }
        if a[5].abs() > mx { p = 1; q = 2; mx = a[5].abs(); }
        if mx < 1e-16 { break; }
        let app = a[p * 3 + p];
        let aqq = a[q * 3 + q];
        let apq = a[p * 3 + q];
        let tau = (aqq - app) / (2.0 * apq);
        let t = if tau >= 0.0 {
            1.0 / (tau + (1.0 + tau * tau).sqrt())
        } else {
            -1.0 / (-tau + (1.0 + tau * tau).sqrt())
        };
        let c = 1.0 / (1.0 + t * t).sqrt();
        let s = t * c;
        for r in 0..3 {
            if r != p && r != q {
                let arp = a[r * 3 + p];
                let arq = a[r * 3 + q];
                a[r * 3 + p] = c * arp - s * arq;
                a[p * 3 + r] = a[r * 3 + p];
                a[r * 3 + q] = s * arp + c * arq;
                a[q * 3 + r] = a[r * 3 + q];
            }
        }
        a[p * 3 + p] = app - t * apq;
        a[q * 3 + q] = aqq + t * apq;
        a[p * 3 + q] = 0.0;
        a[q * 3 + p] = 0.0;
        for r in 0..3 {
            let vrp = v[r * 3 + p];
            let vrq = v[r * 3 + q];
            v[r * 3 + p] = c * vrp - s * vrq;
            v[r * 3 + q] = s * vrp + c * vrq;
        }
    }
    ([a[0], a[4], a[8]], v)
}

fn matmul3(a: &[f64], b: &[f64]) -> [f64; 9] {
    let mut c = [0.0; 9];
    for i in 0..3 {
        for j in 0..3 {
            c[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j];
        }
    }
    c
}

fn sym_pow3(a: &[f64], power: f64) -> [f64; 9] {
    let (ev, v) = jacobi_sym3(a);
    let mut out = [0.0; 9];
    for k in 0..3 {
        let lam = ev[k].powf(power);
        for i in 0..3 {
            for j in 0..3 {
                out[i * 3 + j] += lam * v[i * 3 + k] * v[j * 3 + k];
            }
        }
    }
    out
}

/// Affine-invariant Riemannian geodesic G(t) = G0^{1/2} (G0^{-1/2} G1 G0^{-1/2})^t G0^{1/2}.
fn spd_geodesic(g0: &[f64], g1: &[f64], t: f64) -> Mat {
    let g0_h = sym_pow3(g0, 0.5);
    let g0_mh = sym_pow3(g0, -0.5);
    let mid = matmul3(&matmul3(&g0_mh, g1), &g0_mh);
    let mid_t = sym_pow3(&mid, t);
    let res = matmul3(&matmul3(&g0_h, &mid_t), &g0_h);
    let mut m = res.to_vec();
    // enforce exact symmetry
    for i in 0..3 {
        for j in i + 1..3 {
            let avg = 0.5 * (m[i * 3 + j] + m[j * 3 + i]);
            m[i * 3 + j] = avg;
            m[j * 3 + i] = avg;
        }
    }
    m
}

/// Euclidean projection onto the probability simplex {w >= 0, sum w = 1} (Duchi et al. 2008).
fn project_simplex(v: &[f64]) -> Vec<f64> {
    let n = v.len();
    let mut u = v.to_vec();
    u.sort_by(|a, b| b.partial_cmp(a).unwrap());
    let mut cssv = 0.0;
    let mut rho = 0usize;
    for i in 0..n {
        cssv += u[i];
        let t = (cssv - 1.0) / ((i + 1) as f64);
        if u[i] - t > 0.0 {
            rho = i + 1;
        }
    }
    let mut sum_rho = 0.0;
    for i in 0..rho { sum_rho += u[i]; }
    let theta = (sum_rho - 1.0) / (rho as f64);
    v.iter().map(|&x| (x - theta).max(0.0)).collect()
}

/// Solve zero-sum matrix game: max_{w in Delta_m} min_{i} (A w)_i = min_{p in Delta_n} max_{j} (A^T p)_j
/// via Mirror-Prox / Chambolle-Pock PDHG on normalized A. Returns (lower_bound, upper_bound, w, p).
fn solve_matrix_game(a: &[Vec<f64>], iters: usize) -> (f64, f64, Vec<f64>, Vec<f64>) {
    let n = a.len();
    let m = a[0].len();
    let mut scale = 0.0f64;
    for row in a {
        for &val in row {
            scale = scale.max(val.abs());
        }
    }
    if scale == 0.0 {
        return (0.0, 0.0, vec![1.0 / m as f64; m], vec![1.0 / n as f64; n]);
    }
    // Scale entries to [0, 1]; operator norm <= sqrt(n * m), tighten via power iteration
    let mut v = vec![1.0 / (m as f64).sqrt(); m];
    let mut u = vec![0.0; n];
    let mut l_est = 1.0;
    for _ in 0..20 {
        for i in 0..n {
            let mut s = 0.0;
            for j in 0..m { s += a[i][j] * v[j]; }
            u[i] = s;
        }
        let nu = u.iter().map(|x| x * x).sum::<f64>().sqrt();
        if nu == 0.0 { break; }
        for i in 0..n { u[i] /= nu; }
        for j in 0..m {
            let mut s = 0.0;
            for i in 0..n { s += a[i][j] * u[i]; }
            v[j] = s;
        }
        let nv = v.iter().map(|x| x * x).sum::<f64>().sqrt();
        if nv == 0.0 { break; }
        l_est = nv;
        for j in 0..m { v[j] /= nv; }
    }
    let step = 0.9 / l_est;
    // Exponentiated gradient / Mirror-Prox (even sharper for simplices, O(1/T) with L_inf = scale!)
    // Use entropic Mirror-Prox: max_w min_p p^T A w
    let eta = 0.8 / scale;
    let mut w = vec![1.0 / m as f64; m];
    let mut p = vec![1.0 / n as f64; n];
    let mut w_avg = vec![0.0; m];
    let mut p_avg = vec![0.0; n];
    let mut best_lo = f64::NEG_INFINITY;
    let mut best_hi = f64::INFINITY;
    let mut best_w = w.clone();
    let mut best_p = p.clone();

    let mut aw = vec![0.0; n];
    let mut atp = vec![0.0; m];
    let mut w_h = vec![0.0; m];
    let mut p_h = vec![0.0; n];
    let _ = step;

    for it in 1..=iters {
        // Compute A w and A^T p
        for i in 0..n {
            let mut s = 0.0;
            for j in 0..m { s += a[i][j] * w[j]; }
            aw[i] = s;
        }
        for j in 0..m {
            let mut s = 0.0;
            for i in 0..n { s += a[i][j] * p[i]; }
            atp[j] = s;
        }
        // Half step: w ascends atp, p descends aw
        let mut mx_w = f64::NEG_INFINITY;
        for j in 0..m { mx_w = mx_w.max(eta * atp[j]); }
        let mut sw = 0.0;
        for j in 0..m { w_h[j] = w[j] * (eta * atp[j] - mx_w).exp(); sw += w_h[j]; }
        for j in 0..m { w_h[j] /= sw; }

        let mut mx_p = f64::NEG_INFINITY;
        for i in 0..n { mx_p = mx_p.max(-eta * aw[i]); }
        let mut sp = 0.0;
        for i in 0..n { p_h[i] = p[i] * (-eta * aw[i] - mx_p).exp(); sp += p_h[i]; }
        for i in 0..n { p_h[i] /= sp; }

        // Evaluate at half step
        for i in 0..n {
            let mut s = 0.0;
            for j in 0..m { s += a[i][j] * w_h[j]; }
            aw[i] = s;
        }
        for j in 0..m {
            let mut s = 0.0;
            for i in 0..n { s += a[i][j] * p_h[i]; }
            atp[j] = s;
        }
        // Full step from (w, p) using half-step gradients
        let mut mx_w = f64::NEG_INFINITY;
        for j in 0..m { mx_w = mx_w.max(eta * atp[j]); }
        let mut sw = 0.0;
        for j in 0..m { w[j] = w[j] * (eta * atp[j] - mx_w).exp(); sw += w[j]; }
        for j in 0..m { w[j] /= sw; }

        let mut mx_p = f64::NEG_INFINITY;
        for i in 0..n { mx_p = mx_p.max(-eta * aw[i]); }
        let mut sp = 0.0;
        for i in 0..n { p[i] = p[i] * (-eta * aw[i] - mx_p).exp(); sp += p[i]; }
        for i in 0..n { p[i] /= sp; }

        // Suffix average (second half weighting for fast convergence)
        let wt = if it > iters / 4 { 1.0 } else { 0.0 };
        if wt > 0.0 {
            for j in 0..m { w_avg[j] += w_h[j]; }
            for i in 0..n { p_avg[i] += p_h[i]; }
        }
        if it % 2000 == 0 || it == iters {
            let swa: f64 = w_avg.iter().sum();
            let spa: f64 = p_avg.iter().sum();
            if swa > 0.0 && spa > 0.0 {
                let mut lo = f64::INFINITY;
                for i in 0..n {
                    let mut s = 0.0;
                    for j in 0..m { s += a[i][j] * w_avg[j] / swa; }
                    lo = lo.min(s);
                }
                let mut hi = f64::NEG_INFINITY;
                for j in 0..m {
                    let mut s = 0.0;
                    for i in 0..n { s += a[i][j] * p_avg[i] / spa; }
                    hi = hi.max(s);
                }
                if lo > best_lo {
                    best_lo = lo;
                    best_w = w_avg.iter().map(|x| x / swa).collect();
                }
                if hi < best_hi {
                    best_hi = hi;
                    best_p = p_avg.iter().map(|x| x / spa).collect();
                }
                if best_hi - best_lo < 1e-11 {
                    break;
                }
            }
        }
    }
    let _ = project_simplex;
    (best_lo, best_hi, best_w, best_p)
}

/// Best-response 5D Nelder-Mead minimizing sum_j w_j K(L, alpha_j) over SL_3(R)/SL_3(Z).
fn best_response_lattice(
    active: &[(usize, f64)],
    alphas: &[f64],
    log_m: &[f64],
    seeds: &[Vec<f64>],
    n_rand: usize,
    seed_rng: u64,
) -> (f64, Mat) {
    let mut rng = Rng::new(seed_rng);
    let mut starts: Vec<Vec<f64>> = seeds.to_vec();
    for _ in 0..n_rand {
        let base = &seeds[(rng.next_u64() as usize) % seeds.len()];
        starts.push(base.iter().map(|v| v + 0.30 * rng.sym()).collect());
    }
    let mut best_f = f64::INFINITY;
    let mut best_p = seeds[0].clone();
    for s in starts {
        let mut obj = |p: &[f64]| -> f64 {
            let g = gram_from_params(p, D);
            let gd = dual(&g, D);
            let mut tot = 0.0;
            for &(j, wj) in active {
                tot += wj * sym_kernel(&g, &gd, alphas[j], log_m[j]);
            }
            tot
        };
        let res = minimize(&mut obj, &s, 0.12, 1800, 1e-15);
        if res.f < best_f {
            best_f = res.f;
            best_p = res.x;
        }
    }
    (best_f, gram_from_params(&best_p, D))
}

fn main() {
    let t0 = Instant::now();
    let fcc = normalize_det1(&gram_fcc(), D);
    let bcc = normalize_det1(&gram_bcc(), D);
    let sc = normalize_det1(&gram_zd(D), D);
    let mcc = gram_bct(2.0f64.powf(0.25));

    // ==================== H0: CONTROLS ====================
    println!("=== H0: CONTROLS ===");
    assert_eq!(shortest(&fcc, D).1, 12);
    assert_eq!(shortest(&bcc, D).1, 8);
    assert_eq!(shortest(&sc, D).1, 6);
    assert_eq!(shortest(&mcc, D).1, 8);
    let mcc_d = dual(&mcc, D);
    for &al in &[1.0, 1.327, 2.0, 4.0] {
        let diff = (theta_direct(&mcc, D, al) - theta_direct(&mcc_d, D, al)).abs();
        assert!(diff < 1e-13, "mcc isodual failed at alpha={al}: {diff}");
    }
    assert!((det_spd(&mcc, D).unwrap() - 1.0).abs() < 1e-13);
    println!("  C0a (FCC/BCC/SC/mcc kissing, det=1, mcc isodual): PASS");

    let seed_grams = vec![
        fcc.clone(), bcc.clone(), sc.clone(), mcc.clone(),
        gram_bct(1.08), gram_bct(1.14), gram_bct(1.25), gram_bct(1.33),
    ];
    let seed_params: Vec<Vec<f64>> = seed_grams.iter().map(|g| params_from_gram(g, D)).collect();

    // C0b: verify FCC minimizes theta_L(alpha) on 15 test scales in [1, 8]
    let mut max_fcc_gap = 0.0f64;
    let mut rng_c = Rng::new(42);
    for k in 0..15 {
        let al = 1.0 * A_MAX.powf(k as f64 / 14.0);
        let tfcc = theta_direct(&fcc, D, al).ln();
        let mut best = tfcc;
        for sp in &seed_params {
            let mut obj = |p: &[f64]| log_theta_safe(&gram_from_params(p, D), al);
            let r = minimize(&mut obj, sp, 0.12, 1600, 1e-15);
            if r.f < best { best = r.f; }
        }
        for _ in 0..7 {
            let base = &seed_params[(rng_c.next_u64() as usize) % seed_params.len()];
            let st: Vec<f64> = base.iter().map(|v| v + 0.35 * rng_c.sym()).collect();
            let mut obj = |p: &[f64]| log_theta_safe(&gram_from_params(p, D), al);
            let r = minimize(&mut obj, &st, 0.12, 1600, 1e-15);
            if r.f < best { best = r.f; }
        }
        max_fcc_gap = max_fcc_gap.max(tfcc - best);
    }
    assert!(max_fcc_gap < 1e-13, "C0b failed: max_fcc_gap={max_fcc_gap:e}");
    println!("  C0b (FCC == m_alpha on 15 scales in [1, 8], max gap={max_fcc_gap:.3e}): PASS");

    // C0c: F(mcc) via fine golden-section refinement around [1.0, 2.5]
    let r_mcc = |al: f64| log_theta_safe(&mcc, al) - log_theta_safe(&fcc, al);
    let mut best_al_mcc = 1.0;
    let mut f_mcc = 0.0;
    for k in 0..2000 {
        let al = 1.0 + 2.0 * (k as f64) / 2000.0;
        let v = r_mcc(al);
        if v > f_mcc { f_mcc = v; best_al_mcc = al; }
    }
    // Golden-section refine
    let mut ga = best_al_mcc - 0.005;
    let mut gb = best_al_mcc + 0.005;
    let gr = (5.0f64.sqrt() - 1.0) / 2.0;
    for _ in 0..60 {
        let c = gb - gr * (gb - ga);
        let d = ga + gr * (gb - ga);
        if r_mcc(c) > r_mcc(d) { gb = d; } else { ga = c; }
    }
    best_al_mcc = 0.5 * (ga + gb);
    f_mcc = r_mcc(best_al_mcc);
    assert!((f_mcc - 6.8454e-4).abs() < 2e-7, "C0c failed: f_mcc={f_mcc:.10e}");
    println!("  C0c (F(mcc) = {f_mcc:.10e} at alpha = {best_al_mcc:.8}): PASS");

    // C0d: geodesic check along Bain arc BCT(1) -> BCT(sqrt(2))
    let bct1 = gram_bct(1.0);
    let bct_r2 = gram_bct(2.0f64.sqrt());
    let g0_chk = spd_geodesic(&bct1, &bct_r2, 0.0);
    let g1_chk = spd_geodesic(&bct1, &bct_r2, 1.0);
    let gh_chk = spd_geodesic(&bct1, &bct_r2, 0.5);
    let mut err_geo = 0.0f64;
    for i in 0..9 {
        err_geo = err_geo.max((g0_chk[i] - bct1[i]).abs());
        err_geo = err_geo.max((g1_chk[i] - bct_r2[i]).abs());
    }
    let err_det = (det_spd(&gh_chk, D).unwrap() - 1.0).abs();
    // Note: BCT(c) basis has off-diagonal entries 0.5 (not diagonal), so check G(0.5) isometry vs mcc via theta!
    let err_mcc_th = (theta_direct(&gh_chk, D, 1.327) - theta_direct(&mcc, D, 1.327)).abs();
    let mut max_raw_diff = 0.0f64;
    for i in 0..9 { max_raw_diff = max_raw_diff.max((gh_chk[i] - mcc[i]).abs()); }
    assert!(err_geo < 1e-12 && err_det < 1e-12 && err_mcc_th < 1e-12,
        "C0d failed: err_geo={err_geo:e} err_det={err_det:e} err_mcc_th={err_mcc_th:e}");
    println!("  C0d (geodesic endpoints={err_geo:.2e}, det={err_det:.2e}, |theta(G(0.5))-theta(mcc)|={err_mcc_th:.2e}, max|G(0.5)-mcc|={max_raw_diff:.2e}): PASS");

    // ==================== 1. TWO-LATTICE BOUND U_FB & F(FCC) ====================
    println!("\n=== 1. TWO-LATTICE BOUND U_FB = 0.5 * sup r_BCC(alpha) ===");
    let r_bcc = |al: f64| log_theta_safe(&bcc, al) - log_theta_safe(&fcc, al);
    let mut best_al_bcc = 1.0;
    let mut f_fcc = 0.0;
    for k in 0..4000 {
        let al = 1.0 + 3.0 * (k as f64) / 4000.0;
        let v = r_bcc(al);
        if v > f_fcc { f_fcc = v; best_al_bcc = al; }
    }
    let mut ga = best_al_bcc - 0.005;
    let mut gb = best_al_bcc + 0.005;
    for _ in 0..60 {
        let c = gb - gr * (gb - ga);
        let d = ga + gr * (gb - ga);
        if r_bcc(c) > r_bcc(d) { gb = d; } else { ga = c; }
    }
    best_al_bcc = 0.5 * (ga + gb);
    f_fcc = r_bcc(best_al_bcc);
    let u_fb = 0.5 * f_fcc;
    let k_mcc_at_albcc = r_mcc(best_al_bcc);
    let k_fcc_at_almcc = 0.5 * r_bcc(best_al_mcc);
    println!("  F(FCC) = sup r_BCC = {f_fcc:.10e} at alpha* = {best_al_bcc:.8}");
    println!("  U_FB = 0.5 * F(FCC) = {u_fb:.10e}  (compare F(mcc) = {f_mcc:.10e}, U_FB - F(mcc) = {:.10e})", u_fb - f_mcc);
    println!("  At alpha_bcc*: K(FCC)={u_fb:.10e}, K(mcc)={k_mcc_at_albcc:.10e}");
    println!("  At alpha_mcc*: K(FCC)={k_fcc_at_almcc:.10e}, K(mcc)={f_mcc:.10e}");

    // ==================== 2. k=1 (2-ATOM SYMMETRIC) DUAL Phi_3^(dual, 2) ====================
    println!("\n=== 2. 2-ATOM SYMMETRIC DUAL Phi_3^(dual, 2) = sup_alpha inf_L K(L, alpha) ===");
    let n_grid = 101usize;
    let alphas: Vec<f64> = (0..n_grid).map(|i| A_MAX.powf(i as f64 / (n_grid - 1) as f64)).collect();
    let log_m: Vec<f64> = alphas.iter().map(|&al| log_theta_safe(&fcc, al)).collect();

    // Scan BCT family c in [1, sqrt(2)] (81 points) + full 5D check on top scales
    let n_bct = 81usize;
    let mut bct_grams: Vec<(String, Mat)> = Vec::new();
    for i in 0..n_bct {
        let c = 1.0 * 2.0f64.sqrt().powf(i as f64 / (n_bct - 1) as f64);
        bct_grams.push((format!("BCT({c:.5})"), gram_bct(c)));
    }
    bct_grams.push(("FCC".to_string(), fcc.clone()));
    bct_grams.push(("BCC".to_string(), bcc.clone()));
    bct_grams.push(("SC".to_string(), sc.clone()));
    bct_grams.push(("mcc".to_string(), mcc.clone()));

    let mut lattices = bct_grams;
    let mut k_mat: Vec<Vec<f64>> = lattices.iter().map(|(_, g)| {
        let gd = dual(g, D);
        (0..n_grid).map(|j| sym_kernel(g, &gd, alphas[j], log_m[j])).collect()
    }).collect();

    let mut best_2_val = -1.0f64;
    let mut best_2_j = 0usize;
    let mut best_2_lat = 0usize;
    for j in 0..n_grid {
        let mut mn = f64::INFINITY;
        let mut mi = 0;
        for i in 0..lattices.len() {
            if k_mat[i][j] < mn { mn = k_mat[i][j]; mi = i; }
        }
        if mn > best_2_val { best_2_val = mn; best_2_j = j; best_2_lat = mi; }
    }
    // Refine alpha* continuously around alphas[best_2_j] using BCT-min + check 5D NM at best_al_bcc & alpha*
    let eval_g2_5d = |al: f64, seed_id: u64| -> (f64, Mat) {
        let lm = log_theta_safe(&fcc, al);
        best_response_lattice(&[(0, 1.0)], &[al], &[lm], &seed_params, 20, seed_id)
    };
    let (g2_at_grid, g_g2) = eval_g2_5d(alphas[best_2_j], 1001);
    let (g2_at_albcc, g_albcc) = eval_g2_5d(best_al_bcc, 1002);
    // Fine golden-section on alpha around best_al_bcc using 5D oracle? First check on [1.0, 2.0] with 51 dense points via BCT
    let mut fine_al = best_al_bcc;
    let mut fine_v = 0.0f64;
    for k in 0..400 {
        let al = 1.05 + 1.0 * (k as f64) / 400.0;
        let lm = log_theta_safe(&fcc, al);
        let mut mn = f64::INFINITY;
        for (_, g) in &lattices {
            let gd = dual(g, D);
            let v = sym_kernel(g, &gd, al, lm);
            if v < mn { mn = v; }
        }
        if v_gt(mn, fine_v) { fine_v = mn; fine_al = al; }
    }
    let (g2_fine_5d, g_fine_5d) = eval_g2_5d(fine_al, 1003);
    println!("  Grid best j={best_2_j} (alpha={:.6}): min_BCT={best_2_val:.10e} ({}), min_5D={g2_at_grid:.10e} (kiss={})",
        alphas[best_2_j], lattices[best_2_lat].0, shortest(&g_g2, D).1);
    println!("  At alpha_bcc*={best_al_bcc:.8}: min_5D={g2_at_albcc:.10e} (kiss={})", shortest(&g_albcc, D).1);
    println!("  Fine BCT peak alpha={fine_al:.8}: min_BCT={fine_v:.10e}, min_5D={g2_fine_5d:.10e} (kiss={})", shortest(&g_fine_5d, D).1);
    let phi_dual_2 = g2_at_albcc.max(g2_fine_5d).max(g2_at_grid);

    // ==================== 3. FULL ZERO-SUM GAME + 5D CUTTING-PLANE ORACLE ====================
    println!("\n=== 3. FULL DUAL Phi_3^(dual) VIA ZERO-SUM GAME + 5D CUTTING-PLANE ORACLE ===");
    // Add alpha_bcc* and alpha_mcc* to the grid? Keep exact 101-pt grid plus note alpha_bcc*
    let mut game_lo = 0.0;
    let mut game_hi = 0.0;
    let mut game_w = vec![];
    for round in 1..=10 {
        let (lo, hi, w, _p) = solve_matrix_game(&k_mat, 120_000);
        game_lo = lo;
        game_hi = hi;
        game_w = w;
        let active: Vec<(usize, f64)> = game_w.iter().enumerate().filter(|&(_, &wj)| wj > 1e-6).map(|(j, &wj)| (j, wj)).collect();
        let (br_val, br_g) = best_response_lattice(&active, &alphas, &log_m, &seed_params, 25, 2000 + round);
        let viol = lo - br_val;
        println!("  Round {round:2}: game=[{lo:.10e}, {hi:.10e}] | active_atoms={} | 5D_BR={br_val:.10e} | viol={viol:.3e}",
            active.len());
        if viol < 1e-10 {
            break;
        }
        let gd = dual(&br_g, D);
        let row: Vec<f64> = (0..n_grid).map(|j| sym_kernel(&br_g, &gd, alphas[j], log_m[j])).collect();
        k_mat.push(row);
        lattices.push((format!("BR_r{round}"), br_g));
    }
    let mut top_atoms: Vec<(usize, f64, f64)> = game_w.iter().enumerate()
        .filter(|&(_, &wj)| wj > 1e-4)
        .map(|(j, &wj)| (j, alphas[j], wj))
        .collect();
    top_atoms.sort_by(|a, b| b.2.partial_cmp(&a.2).unwrap());
    println!("  Optimal dual measure support (weight > 1e-4): {:?}",
        top_atoms.iter().map(|&(j, al, w)| format!("j={j} alpha={al:.5} w={w:.4}")).collect::<Vec<_>>());
    let phi_dual_game = 0.5 * (game_lo + game_hi);

    // Also evaluate continuous 2-atom game? Check primal F(L) over grid
    let mut f_mcc_grid = 0.0f64;
    for j in 0..n_grid { f_mcc_grid = f_mcc_grid.max(log_theta_safe(&mcc, alphas[j]) - log_m[j]); }

    // C0e: monotonicity
    let c0e_ok = phi_dual_2 <= u_fb + 1e-9 && phi_dual_game <= u_fb + 1e-9 && phi_dual_game <= f_mcc + 1e-9 && phi_dual_2 <= phi_dual_game + 5e-6;
    println!("  C0e (duality ordering: dual_2={phi_dual_2:.8e}, dual_game={phi_dual_game:.8e}, U_FB={u_fb:.8e}, F(mcc)={f_mcc:.8e}): {c0e_ok}");

    let delta_gap = f_mcc - phi_dual_game;
    let delta_gap_vs_ufb = f_mcc - u_fb;
    println!("  H1 Duality gap: F(mcc) - Phi_dual_game = {delta_gap:.10e} ({:.2}% of F(mcc))", 100.0 * delta_gap / f_mcc);
    println!("  H1 Two-lattice gap: F(mcc) - U_FB      = {delta_gap_vs_ufb:.10e} ({:.2}% of F(mcc))", 100.0 * delta_gap_vs_ufb / f_mcc);
    println!("  H2 2-atom vs full dual: |dual_game - dual_2| = {:.3e} (grid dual_2={best_2_val:.10e}, |dual_game - best_2_val|={:.3e})",
        (phi_dual_game - phi_dual_2).abs(), (phi_dual_game - best_2_val).abs());

    // ==================== 4. GEODESIC CONVEXITY TEST ====================
    println!("\n=== 4. GEODESIC CONVEXITY ON Sym_3^++(R) (det=1) ===");
    let test_alphas = [1.0, 1.327, 2.0, 4.0, 8.0];
    let mut rng_g = Rng::new(2025025);
    let mut rand_pairs: Vec<(Mat, Mat, Mat)> = Vec::new();
    let bases = [&fcc, &bcc, &sc, &mcc];
    let base_p: Vec<Vec<f64>> = bases.iter().map(|g| params_from_gram(g, D)).collect();
    for _ in 0..500 {
        let p0_b = &base_p[(rng_g.next_u64() as usize) % base_p.len()];
        let p1_b = &base_p[(rng_g.next_u64() as usize) % base_p.len()];
        let p0: Vec<f64> = p0_b.iter().map(|v| v + 0.35 * rng_g.sym()).collect();
        let p1: Vec<f64> = p1_b.iter().map(|v| v + 0.35 * rng_g.sym()).collect();
        let g0 = gram_from_params(&p0, D);
        let g1 = gram_from_params(&p1, D);
        let gm = spd_geodesic(&g0, &g1, 0.5);
        rand_pairs.push((g0, g1, gm));
    }
    for &al in &test_alphas {
        let mut viol_lt = 0usize;
        let mut viol_ltm1 = 0usize;
        let mut max_v_lt = 0.0f64;
        let mut max_v_ltm1 = 0.0f64;
        for (g0, g1, gm) in &rand_pairs {
            let t0v = theta_direct(g0, D, al);
            let t1v = theta_direct(g1, D, al);
            let tmv = theta_direct(gm, D, al);
            if !(t0v.is_finite() && t1v.is_finite() && tmv.is_finite()) { continue; }
            let d_lt = tmv.ln() - 0.5 * (t0v.ln() + t1v.ln());
            if d_lt > 1e-12 { viol_lt += 1; max_v_lt = max_v_lt.max(d_lt); }
            let d_m1 = (tmv - 1.0).ln() - 0.5 * ((t0v - 1.0).ln() + (t1v - 1.0).ln());
            if d_m1 > 1e-12 { viol_ltm1 += 1; max_v_ltm1 = max_v_ltm1.max(d_m1); }
        }
        // Bain arc BCT(1) -> BCT(sqrt(2)) midpoint = G(0.5)
        let tb0 = theta_direct(&bct1, D, al);
        let tb1 = theta_direct(&bct_r2, D, al);
        let tbm = theta_direct(&gh_chk, D, al);
        let bain_lt = tbm.ln() - 0.5 * (tb0.ln() + tb1.ln());
        let bain_m1 = (tbm - 1.0).ln() - 0.5 * ((tb0 - 1.0).ln() + (tb1 - 1.0).ln());
        println!("  alpha={al:5.3}: rand_viol log(theta)={viol_lt:3}/500 (max={max_v_lt:.3e}) | log(theta-1)={viol_ltm1:3}/500 (max={max_v_ltm1:.3e}) | Bain log(th)={bain_lt:+.3e} log(th-1)={bain_m1:+.3e}");
    }

    // Write JSON summary
    let json = format!(
"{{\n  \"F_mcc\": {:.15e},\n  \"alpha_mcc\": {:.12},\n  \"F_mcc_grid\": {:.15e},\n  \"F_FCC\": {:.15e},\n  \"alpha_bcc\": {:.12},\n  \"U_FB\": {:.15e},\n  \"phi_dual_2_grid_bct\": {:.15e},\n  \"phi_dual_2_5d\": {:.15e},\n  \"phi_dual_game_lo\": {:.15e},\n  \"phi_dual_game_hi\": {:.15e},\n  \"phi_dual_game\": {:.15e},\n  \"delta_gap\": {:.15e},\n  \"delta_gap_pct\": {:.6},\n  \"delta_gap_vs_U_FB\": {:.15e},\n  \"C0e_ok\": {},\n  \"elapsed_sec\": {:.3}\n}}\n",
        f_mcc, best_al_mcc, f_mcc_grid, f_fcc, best_al_bcc, u_fb, best_2_val, phi_dual_2,
        game_lo, game_hi, phi_dual_game, delta_gap, 100.0 * delta_gap / f_mcc,
        delta_gap_vs_ufb, c0e_ok, t0.elapsed().as_secs_f64()
    );
    std::fs::write("experiments/F25_minimax_duality_gap/E1/f25_results.json", json).unwrap();
    println!("\n=== SUMMARY (elapsed {:.2}s) ===", t0.elapsed().as_secs_f64());
}

fn v_gt(a: f64, b: f64) -> bool { a.is_finite() && a > b }
