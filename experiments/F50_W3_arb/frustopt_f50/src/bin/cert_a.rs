//! F13-T1 driver: certificate of Phi_a >= Phi*(a) on reduced lattices for all a in [alo, ahi] (see src/certa.rs).
//!   cert_a run alo=.. ahi=.. [k=10 s=0 R=4 cut=1e-15 shift=0 maxboxes=.. maxsec=.. threads=2 out=PATH nolocal=1 daloc=..]
//!   cert_a sweep a0=.. a1=.. w=.. wmin=.. log=PATH [same options]  : adaptive cover of [a0, a1] by intervals, appends
//!        one JSON line per attempted interval to log (resumable: intervals already certified in the log are skipped)
use frustopt::cert::*;
use frustopt::certa::*;
use frustopt::interval::{pi, Iv};
use std::collections::HashMap;
use std::io::Write;

// for each representative of US, bases (coordinates in the H4 basis B0) of minimal vectors of mcc with that Gram matrix
// (found by search, checked in the unit test near_charts_map_reps_to_identity)
pub const NEAR_U: [[[[i64; 3]; 3]; 2]; 3] = [
    [[[0, 0, 1], [1, 1, -1], [0, -1, 1]], [[0, 0, 1], [1, 1, -1], [-1, 0, 1]]],
    [[[0, 0, 1], [0, -1, 1], [1, 1, -1]], [[0, 0, 1], [-1, 0, 1], [1, 1, -1]]],
    [[[0, 0, 1], [0, -1, 1], [-1, 0, 1]], [[0, 0, 1], [-1, 0, 1], [0, -1, 1]]],
];
const US: [[[i64; 3]; 3]; 3] = [
    [[-1, -1, 0], [0, 1, -1], [0, 1, 0]],
    [[-1, 0, -1], [0, -1, 1], [0, 0, 1]],
    [[-1, 0, 0], [0, -1, 0], [0, 0, -1]],
];

fn args() -> (String, HashMap<String, String>) {
    let a: Vec<String> = std::env::args().collect();
    let cmd = a.get(1).cloned().unwrap_or_default();
    let mut m = HashMap::new();
    for s in &a[2..] {
        if let Some((k, v)) = s.split_once('=') {
            m.insert(k.to_string(), v.to_string());
        }
    }
    (cmd, m)
}
fn getf(m: &HashMap<String, String>, k: &str, d: f64) -> f64 {
    m.get(k).map(|v| v.parse().unwrap()).unwrap_or(d)
}

/// Root box for A = [alo, ahi] (lemma R in RESULT.md): every Minkowski-reduced covolume-one Gram matrix with
/// g11 >= g11lo lies in it; reduced forms with g11 < g11lo satisfy Phi_a >= ln 2 - pi a g11 > Phi*(a) on A.
fn root_for(alo: f64, ahi: f64, ps_lo: f64, ps_hi: f64) -> (Bx, f64) {
    let mut g = 308.0 / 256.0; // decrease by 1/256 until the exclusion holds at both endpoints (concavity, lemma A3)
    loop {
        let ok = [(alo, ps_lo), (ahi, ps_hi)].iter().all(|&(a, ps)| (Iv::point(2.0).ln() - pi() * Iv::point(a) * Iv::point(g)).lo > ps);
        if ok {
            break;
        }
        g -= 1.0 / 256.0;
    }
    let m2 = (Iv::point(36.0) / pi().sqr()).hi; // (6/pi)^2 upper
    let mut g22 = ((m2 / g).sqrt() * 64.0).ceil() / 64.0;
    while !((Iv::point(g) * Iv::point(g22).sqr()).lo >= m2) {
        g22 += 1.0 / 64.0;
    }
    // g11 <= (6/pi)^{2/3} = 1.5394 < 1.54296875 ; 0 <= g12, g13 <= g11/2 <= 0.7697 < 0.7734375 ; |g23| <= g22/2
    assert!((Iv::point(1.54296875).powi(3)).lo > m2);
    let lo = [g, g, 0.0, 0.0, -g22 / 2.0];
    let hi = [1.54296875, g22, 0.7734375, 0.7734375, g22 / 2.0];
    for x in lo.iter().chain(hi.iter()) {
        assert!((x * 1024.0).fract() == 0.0);
    }
    ((lo, hi), g)
}

fn local_boxes(t: &S1A, k: i32, verbose: bool) -> (Vec<Bx>, bool, f64) {
    local_boxes_at(t, k, verbose, mcc_reps(&US))
}

/// F15-W: basin boxes at the FCC/BCC chart points; the local test is NOT required to pass on the whole box here:
/// a box inside a basin box is a leaf only if Hess_p Phi_a is certified PD on it for all a in A, otherwise it is split
/// (so the whole basin box is covered by PD leaves, Phi_a is convex on it, and the rep is its minimiser).
fn basin_boxes(t: &S1A, k: i32) -> (Vec<Bx>, bool) {
    let mut boxes = vec![];
    let mut ok = true;
    for (name, p) in cubic_reps() {
        let mut lo = [0.0; 5];
        let mut hi = [0.0; 5];
        for j in 0..5 {
            let wj = t.root_hi[j] - t.root_lo[j];
            let hj = wj / 2f64.powi(k);
            let v = t.root_lo[j] + ((p[j].mid() - t.root_lo[j]) / hj).round() * hj;
            lo[j] = v - hj;
            hi[j] = v + hj;
            if !(p[j].lo > lo[j] + hj / 4.0 && p[j].hi < hi[j] - hj / 4.0) {
                ok = false;
            }
        }
        eprintln!("basin {} p*~{:?} box half-widths {:?}", name, p.map(|x| x.mid()), [0, 1, 2, 3, 4].map(|j| (hi[j] - lo[j]) / 2.0));
        boxes.push((lo, hi));
    }
    (boxes, ok)
}

fn local_boxes_at(t: &S1A, k: i32, verbose: bool, reps: Vec<[Iv; 5]>) -> (Vec<Bx>, bool, f64) {
    let mut boxes = vec![];
    let mut all_ok = true;
    let mut mumin = f64::INFINITY;
    for p in reps {
        let mut lo = [0.0; 5];
        let mut hi = [0.0; 5];
        let mut inner = true;
        for j in 0..5 {
            let wj = t.root_hi[j] - t.root_lo[j];
            let hj = wj / 2f64.powi(k);
            let v = t.root_lo[j] + ((p[j].mid() - t.root_lo[j]) / hj).round() * hj;
            lo[j] = v - hj;
            hi[j] = v + hj;
            if !(p[j].lo > lo[j] + hj / 4.0 && p[j].hi < hi[j] - hj / 4.0) {
                inner = false;
            }
        }
        let mu = t.local_test_a(&(lo, hi));
        if verbose {
            eprintln!("rep p*~{:?} half-widths {:?} interior {} Hess PD for all a: {:?}", p.map(|x| x.mid()), [0, 1, 2, 3, 4].map(|j| (hi[j] - lo[j]) / 2.0), inner, mu);
        }
        if mu.is_none() || !inner {
            all_ok = false;
        } else {
            mumin = mumin.min(mu.unwrap());
        }
        boxes.push((lo, hi));
    }
    (boxes, all_ok, mumin)
}

/// one interval; returns a JSON line
fn run_one(alo: f64, ahi: f64, m: &HashMap<String, String>) -> (bool, String) {
    let shift = getf(m, "shift", 0.0);
    let r = getf(m, "R", 4.0) as i32;
    let cut = getf(m, "cut", 1e-15);
    let k = getf(m, "k", 10.0) as i32;
    let ps_lo = (phistar(alo) + Iv::point(shift)).hi;
    let ps_hi = (phistar(ahi) + Iv::point(shift)).hi;
    let (rt, g11lo) = root_for(alo, ahi, ps_lo, ps_hi);
    let mut t = S1A::new(alo, ahi, shift, r, cut, rt.0, rt.1);
    t.da_loc = getf(m, "daloc", 1.0 / 64.0);
    t.inner.local_sub = getf(m, "s", 0.0) as u32;
    if let Some(zs) = m.get("near") {
        // near=a0,Zt,Zp,xi : H4 near zone box (cert_near.py) and/or centre region (centre_only.py) certified at a0 <= alo
        let v: Vec<f64> = zs.split(',').map(|x| x.parse().unwrap()).collect();
        assert!(v[0] <= alo, "the near certificate must be at a0 <= alo");
        t.near = Some((pi() * Iv::point(v[0]), [v[1], v[2], v[2], v[2], v[2]], v[3]));
        let reps = mcc_reps(&US);
        for (ri, us) in NEAR_U.iter().enumerate() {
            for u in us.iter() {
                let cm = chart_c(u);
                t.charts.push((reps[ri].map(|x| x.mid()), cm));
            }
        }
    }
    let mut local_ok = true;
    let mut lmu = f64::NAN;
    if !m.contains_key("nolocal") {
        let (lb, ok, mu) = local_boxes(&t, k, true);
        local_ok = ok;
        lmu = mu;
        t.local = lb.clone();
        t.inner.local = vec![]; // local boxes are handled by S1A::process before delegating
    }
    if let Some(sg) = m.get("sball") {
        // sball=num/den : radius sigma0 certified by w2/w2s_basin.py on A (must be the same A or larger)
        let (n, d) = sg.split_once('/').unwrap();
        t.sigma0 = (Iv::point(n.parse().unwrap()) / Iv::point(d.parse().unwrap())).lo;
        t.scharts = cubic_charts();
        t.asplit = getf(m, "asplit", 0.0) as u32;
        t.azone_r = getf(m, "azr", 0.0);
        t.athr = getf(m, "athr", 1e-5);
        t.azone = cubic_reps().iter().map(|(_, p)| p.map(|x| x.mid())).collect();
        eprintln!("S-ball basins at the 7 BCC/FCC chart points, sigma0 = {}", t.sigma0);
    }
    if let Some(path) = m.get("wbasin") {
        // lines "BOX name lo0,..,lo4,hi0,..,hi4" printed by w2/w2_basin.py after "W2 BASIN CERTIFIED"
        let txt = std::fs::read_to_string(path).unwrap();
        for l in txt.lines().filter(|l| l.starts_with("BOX ")) {
            let v: Vec<f64> = l.split_whitespace().nth(2).unwrap().split(',').map(|x| x.parse().unwrap()).collect();
            t.wbasin.push(([v[0], v[1], v[2], v[3], v[4]], [v[5], v[6], v[7], v[8], v[9]]));
        }
        eprintln!("wbasin: {} boxes from {}", t.wbasin.len(), path);
        t.asplit = getf(m, "asplit", 0.0) as u32;
        t.azone_r = getf(m, "azr", 0.0);
        t.athr = getf(m, "athr", 1e-5);
        t.azone = cubic_reps().iter().map(|(_, p)| p.map(|x| x.mid())).collect();
    }
    if let Some(kb) = m.get("bcck") {
        assert!(m.contains_key("nolocal"), "basin boxes replace the mcc local boxes");
        let (bb, ok) = basin_boxes(&t, kb.parse().unwrap());
        assert!(ok, "rep not interior to its basin box");
        t.local = bb;
        t.inner.local = vec![];
        t.asplit = getf(m, "asplit", 0.0) as u32;
        t.azone_r = getf(m, "azr", 0.0);
        t.athr = getf(m, "athr", 1e-5);
        t.azone = cubic_reps().iter().map(|(_, p)| p.map(|x| x.mid())).collect();
    }
    if !local_ok {
        let line = format!("{{\"alo\": {}, \"ahi\": {}, \"complete\": false, \"reason\": \"local test failed\", \"k\": {}}}", alo, ahi, k);
        return (false, line);
    }
    // F15-W probe: replace the root box by a small box (NOT a certificate of anything; diagnostics only)
    let mut rt = rt;
    let probe = m.get("probe").cloned();
    if let Some(pz) = &probe {
        let v: Vec<f64> = pz.split(',').map(|x| x.parse().unwrap()).collect();
        // the dyadic cell of the real root grid that contains v[0..5] and has width >= 2 v[5] (aligned probe)
        let mut lo = [0.0; 5];
        let mut hi = [0.0; 5];
        for j in 0..5 {
            let wj = rt.1[j] - rt.0[j];
            let mut n = 0;
            while wj / 2f64.powi(n + 1) >= 2.0 * v[5] {
                n += 1;
            }
            let st = wj / 2f64.powi(n);
            let k = ((v[j] - rt.0[j]) / st).floor();
            lo[j] = rt.0[j] + k * st;
            hi[j] = rt.0[j] + (k + 1.0) * st;
        }
        eprintln!("probe cell {:?} {:?}", lo, hi);
        rt = (lo, hi);
    }
    let cfg = RunCfg {
        root: rt,
        minwidth: getf(m, "minwidth", 2f64.powi(-34)),
        maxdepth: getf(m, "maxdepth", 100.0) as usize,
        maxboxes: getf(m, "maxboxes", 3e6) as u64,
        threads: getf(m, "threads", 2.0) as usize,
        checkpoint: m.get("ckpt").cloned(),
        tag: format!("{}_{}", alo, ahi),
        sample_closed: getf(m, "sample", 0.0) as usize,
        max_seconds: getf(m, "maxsec", 1e12),
    };
    if let Some(bs) = m.get("diagbox") {
        let v: Vec<f64> = bs.split(',').map(|x| x.parse().unwrap()).collect();
        let b: Bx = ([v[0], v[1], v[2], v[3], v[4]], [v[5], v[6], v[7], v[8], v[9]]);
        std::env::set_var("W_DIAG", "1");
        let o = t.process(&b);
        println!("diag outcome {:?}", o);
        return (false, String::from("{}"));
    }
    let out = run(&t, &cfg);
    let st = &out.stats;
    let line = format!(
        "{{\"alo\": {}, \"ahi\": {}, \"probe\": {:?}, \"complete\": {}, \"shift\": {}, \"k\": {}, \"g11lo\": {}, \"root\": [{:?},{:?}], \"phistar_lo_hi\": {:e}, \"phistar_hi_hi\": {:e}, \"local_min_mu\": {:e}, \"closed\": {}, \"infeasible\": {}, \"local\": {}, \"evaluated\": {}, \"failed\": {}, \"open\": {}, \"open_vol\": {:e}, \"covered\": \"{}/2^{}\", \"seconds\": {:.1}, \"basin_leaves\": {}, \"asplit_closed\": {}, \"asplit\": {}, \"azr\": {}}}",
        alo, ahi, probe.is_some(), out.complete, shift, k, g11lo, rt.0, rt.1, ps_lo, ps_hi, lmu, st.closed, st.infeasible, st.local, st.evaluated, st.failed,
        out.open_boxes, out.open_fraction, out.covered_num, out.depth_levels, out.seconds,
        t.n_basin.load(std::sync::atomic::Ordering::Relaxed), t.n_asplit_closed.load(std::sync::atomic::Ordering::Relaxed), t.asplit, t.azone_r
    );
    if let Some(p) = m.get("out") {
        let os: Vec<String> = out.frontier.iter().take(200).map(|b| format!("[{:?},{:?}]", b.0, b.1)).collect();
        let cs: Vec<String> = out.closed_sample.iter().map(|(b, v)| format!("[{:?},{:?},{:e}]", b.0, b.1, v)).collect();
        std::fs::write(p, format!("{{\"run\": {}, \"open_sample\": [{}], \"closed_sample\": [{}]}}\n", line, os.join(","), cs.join(","))).unwrap();
    }
    (out.complete, line)
}

fn main() {
    let (cmd, m) = args();
    match cmd.as_str() {
        "run" => {
            let alo = getf(&m, "alo", 16.0);
            let ahi = getf(&m, "ahi", alo);
            let (_, line) = run_one(alo, ahi, &m);
            println!("{}", line);
        }
        "sweep" => {
            let a0 = getf(&m, "a0", 16.0);
            let a1 = getf(&m, "a1", 24.0);
            let mut w = getf(&m, "w", 1.0);
            let wmin = getf(&m, "wmin", 1.0 / 256.0);
            let wmax = getf(&m, "wmax", 4.0);
            let logp = m.get("log").expect("log=").clone();
            // resume: read certified intervals
            let mut done: Vec<(f64, f64)> = vec![];
            if let Ok(s) = std::fs::read_to_string(&logp) {
                for l in s.lines() {
                    if l.contains("\"complete\": true") {
                        let g = |key: &str| -> f64 {
                            let i = l.find(key).unwrap() + key.len();
                            l[i..].split(|c| c == ',' || c == '}').next().unwrap().trim().parse().unwrap()
                        };
                        done.push((g("\"alo\":"), g("\"ahi\":")));
                    }
                }
            }
            let mut a = a0;
            loop {
                // skip over certified intervals that start at a
                let mut moved = true;
                while moved {
                    moved = false;
                    for &(l, h) in &done {
                        if l <= a && h > a {
                            a = h;
                            moved = true;
                        }
                    }
                }
                if a >= a1 {
                    break;
                }
                let ahi = (a + w).min(a1);
                let t = std::time::Instant::now();
                let mut mi = m.clone();
                if let Some(o) = m.get("out") {
                    mi.insert("out".to_string(), format!("{}_{}_{}.json", o, a, ahi));
                }
                let (ok, line) = run_one(a, ahi, &mi);
                let mut f = std::fs::OpenOptions::new().create(true).append(true).open(&logp).unwrap();
                writeln!(f, "{}", line).unwrap();
                eprintln!("[{} , {}] complete {} ({:.0}s)", a, ahi, ok, t.elapsed().as_secs_f64());
                if ok {
                    done.push((a, ahi));
                    a = ahi;
                    w = (w * 2.0).min(wmax);
                } else {
                    w /= 2.0;
                    if w < wmin {
                        eprintln!("STOP: width below wmin at a = {}", a);
                        break;
                    }
                }
            }
            println!("sweep end at a = {}", a);
        }
        _ => eprintln!("see doc comment"),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn near_charts_map_reps_to_identity() {
        // C G* C^T = I at each representative (interval check), and a point slightly off maps to a small K
        let reps = mcc_reps(&US);
        for (ri, us) in NEAR_U.iter().enumerate() {
            let p = reps[ri];
            let (j, _) = forms(&p);
            let g = [[p[0], p[2], p[3]], [p[2], p[1], p[4]], [p[3], p[4], j[2].v]];
            for u in us.iter() {
                let cm = chart_c(u);
                for i in 0..3 {
                    for jj in 0..3 {
                        let mut s = Iv::ZERO;
                        for a in 0..3 {
                            for b in 0..3 {
                                s = s + cm[i][a] * cm[jj][b] * g[a][b];
                            }
                        }
                        let t = if i == jj { 1.0 } else { 0.0 };
                        assert!(s.lo <= t && s.hi >= t && s.width() < 1e-12, "{} {} {:?}", i, jj, s);
                    }
                }
            }
        }
    }
    #[test]
    fn near_zone_contains_mcc_box_and_not_far() {
        let mut t = S1A::new(16.0, 16.5, 0.0, 4, 1e-15, [1.1640625, 1.1640625, 0.0, 0.0, -0.890625], [1.54296875, 1.78125, 0.7734375, 0.7734375, 0.890625]);
        t.near = Some((pi() * Iv::point(10.79296875), [0.5, 0.5, 0.5, 0.5, 0.5], 0.0));
        let reps = mcc_reps(&US);
        for (ri, us) in NEAR_U.iter().enumerate() {
            for u in us.iter() {
                t.charts.push((reps[ri].map(|x| x.mid()), chart_c(u)));
            }
        }
        for p in &reps {
            let c = p.map(|x| x.mid());
            let pv = c.map(|x| Iv::ball(x, 1e-4));
            let (j, _) = forms(&pv);
            assert!(t.in_near_zone(&pv, j[2].v, &c));
            let far = [c[0] + 0.05, c[1], c[2], c[3], c[4]];
            let pf = far.map(|x| Iv::ball(x, 1e-4));
            let (jf, _) = forms(&pf);
            assert!(!t.in_near_zone(&pf, jf[2].v, &far));
        }
    }
}
