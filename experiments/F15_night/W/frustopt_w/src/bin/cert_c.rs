//! F11 Stage C driver.  Usage (key=value arguments):
//!   cert_c phistar
//!   cert_c local k=16 s=0                       local boxes around the 3 mcc representatives (Hess PD, true function)
//!   cert_c s1 out=PATH [k=16 s=0 delta=0 fault=0 cut=1e-15 R=4 qp=1 iso=1 threads=2 maxdepth=80 maxboxes=..
//!            maxsec=.. ckpt=PATH root=lo0,..,lo4,hi0,..,hi4 nolocal=1 sample=5000]
//!   cert_c phi3 out=PATH [t_num=3 t_den=10000 fault=0 qp=0 ...]   cross-check of F8 cert2.py (Phi_3 > 3e-4)
//!   cert_c ivdump n=20000 out=PATH              random exp/ln/mul/div enclosures for the external Arb property test
use frustopt::cert::*;
use frustopt::interval::{exp_point, ln_point, Iv};
use std::collections::HashMap;
use std::io::Write;

const S1_LO: [f64; 5] = [1.1640625, 1.1640625, 0.0, 0.0, -0.890625];
const S1_HI: [f64; 5] = [1.54296875, 1.78125, 0.7734375, 0.7734375, 0.890625];
const P3_LO: [f64; 5] = [0.65625, 0.65625, 0.0, 0.0, -1.1875];
const P3_HI: [f64; 5] = [1.54296875, 2.375, 0.7734375, 0.7734375, 1.1875];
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
fn root(m: &HashMap<String, String>, lo: [f64; 5], hi: [f64; 5]) -> Bx {
    if let Some(r) = m.get("root") {
        let v: Vec<f64> = r.split(',').map(|x| x.parse().unwrap()).collect();
        let b = ([v[0], v[1], v[2], v[3], v[4]], [v[5], v[6], v[7], v[8], v[9]]);
        for x in v {
            assert!((x * 1048576.0).fract() == 0.0, "root coordinates must be multiples of 2^-20");
        }
        b
    } else {
        (lo, hi)
    }
}

fn local_boxes(s1: &S1, k: i32, s: u32, verbose: bool) -> (Vec<Bx>, bool, f64) {
    let reps = mcc_reps(&US);
    let mut boxes = vec![];
    let mut all_ok = true;
    let mut mumin = f64::INFINITY;
    for p in reps {
        let mut lo = [0.0; 5];
        let mut hi = [0.0; 5];
        let mut inner = true;
        for j in 0..5 {
            let wj = s1.root_hi[j] - s1.root_lo[j];
            let hj = wj / 2f64.powi(k);
            let v = s1.root_lo[j] + ((p[j].mid() - s1.root_lo[j]) / hj).round() * hj;
            lo[j] = v - hj;
            hi[j] = v + hj;
            // p* inside with margin hj/4 (interval comparison)
            if !(p[j].lo > lo[j] + hj / 4.0 && p[j].hi < hi[j] - hj / 4.0) {
                inner = false;
            }
        }
        let mu = s1.local_test_sub(&(lo, hi), s);
        if verbose {
            println!(
                "rep p*~{:?}  box half-widths {:?}  interior {}  Hess PD (sub 2^{} per axis): {:?}",
                p.map(|x| x.mid()),
                [0, 1, 2, 3, 4].map(|j| (hi[j] - lo[j]) / 2.0),
                inner,
                s,
                mu
            );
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

fn fmt_box(b: &Bx) -> String {
    format!("[{:?},{:?}]", b.0, b.1)
}

fn write_out(path: &str, head: &str, out: &RunOut, extra: &str) {
    let mut f = std::fs::File::create(path).unwrap();
    writeln!(f, "{{").unwrap();
    writeln!(f, "{}", head).unwrap();
    writeln!(f, " \"complete\": {},", out.complete).unwrap();
    writeln!(f, " \"open_volume_fraction\": {:e},", out.open_fraction).unwrap();
    writeln!(f, " \"covered_numerator\": \"{}\", \"covered_denominator\": \"2^{}\",", out.covered_num, out.depth_levels).unwrap();
    writeln!(f, " \"vol_closed\": {:e}, \"vol_infeasible\": {:e}, \"vol_local\": {:e},", out.vol_closed, out.vol_infeasible, out.vol_local).unwrap();
    let s = &out.stats;
    writeln!(
        f,
        " \"stats\": {{\"closed\": {}, \"infeasible\": {}, \"local\": {}, \"evaluated\": {}, \"failed\": {}, \"min_local_mu\": {:e}}},",
        s.closed, s.infeasible, s.local, s.evaluated, s.failed, if s.min_local_mu.is_finite() { s.min_local_mu } else { -1.0 }
    )
    .unwrap();
    writeln!(f, " \"open_boxes\": {}, \"seconds\": {:.1},", out.open_boxes, out.seconds).unwrap();
    writeln!(f, "{}", extra).unwrap();
    let step = (out.frontier.len() / 2000).max(1);
    let os: Vec<String> = out.frontier.iter().step_by(step).map(fmt_box).collect();
    writeln!(f, " \"open_sample\": [{}],", os.join(",")).unwrap();
    let cs: Vec<String> = out.closed_sample.iter().map(|(b, v)| format!("[{},{:e}]", fmt_box(b), v)).collect();
    writeln!(f, " \"closed_sample\": [{}]", cs.join(",")).unwrap();
    writeln!(f, "}}").unwrap();
}

fn main() {
    let (cmd, m) = args();
    let threads = getf(&m, "threads", 2.0) as usize;
    match cmd.as_str() {
        "phistar" => {
            let p = phistar(16.0);
            println!("Phi*(16) = [{:.17e}, {:.17e}] width {:e}", p.lo, p.hi, p.width());
            let t = theta_fcc(1.327152);
            println!("theta_FCC(1.327152) = [{:.17e}, {:.17e}]", t.lo, t.hi);
        }
        "local" => {
            let k = getf(&m, "k", 16.0) as i32;
            let s = getf(&m, "s", 0.0) as u32;
            let s1 = S1::new(16.0, phistar(16.0).hi, 4, 1e-15, S1_LO, S1_HI);
            let (_, ok, mu) = local_boxes(&s1, k, s, true);
            println!("local k={} s={}: all_ok {} min mu {:e}", k, s, ok, mu);
        }
        "s1" => {
            let a = 16.0;
            let ps = phistar(a);
            let delta = getf(&m, "delta", 0.0);
            let fault = getf(&m, "fault", 0.0);
            let target = ps + Iv::point(delta) - Iv::point(fault);
            let cut = getf(&m, "cut", 1e-15);
            let r = getf(&m, "R", 4.0) as i32;
            let rt = root(&m, S1_LO, S1_HI);
            let mut s1 = S1::new(a, target.hi, r, cut, rt.0, rt.1);
            // keep the scale of the full root box for the split heuristic regardless of a sub-root
            s1.root_lo = S1_LO;
            s1.root_hi = S1_HI;
            s1.use_qp = getf(&m, "qp", 1.0) > 0.0;
            s1.use_iso = getf(&m, "iso", 1.0) > 0.0;
            s1.use_tangent = getf(&m, "tan", 1.0) > 0.0;
            s1.split_v2 = getf(&m, "split2", 1.0) > 0.0;
            let x0 = Iv::point(2.0).ln() + s1.c1 * Iv::point(rt.0[0]);
            let excl = x0.lo > target.hi;
            println!("Phi* = [{:.17e},{:.17e}] target_hi {:.17e} delta {} fault {}", ps.lo, ps.hi, target.hi, delta, fault);
            println!("analytic exclusion g11 < {}: {}", rt.0[0], excl);
            assert!(excl || m.contains_key("localroot"));
            let k = getf(&m, "k", 16.0) as i32;
            let s = getf(&m, "s", 0.0) as u32;
            s1.local_sub = s;
            let mut local_info = String::from("\"local\": null,");
            if !m.contains_key("nolocal") {
                let (lb, ok, mu) = local_boxes(&s1, k, s, true);
                assert!(ok, "local test failed");
                local_info = format!(
                    "\"local\": {{\"k\": {}, \"s\": {}, \"min_mu\": {:e}, \"boxes\": [{}]}},",
                    k,
                    s,
                    mu,
                    lb.iter().map(fmt_box).collect::<Vec<_>>().join(",")
                );
                s1.local = lb;
            }
            let tag = format!(
                "s1 a=16 delta={} fault={} cut={} R={} qp={} iso={} tan={} split2={} k={} s={} nolocal={} root={:?}",
                delta,
                fault,
                cut,
                r,
                s1.use_qp,
                s1.use_iso,
                s1.use_tangent,
                s1.split_v2,
                k,
                s,
                m.contains_key("nolocal"),
                rt
            );
            let cfg = RunCfg {
                root: rt,
                minwidth: getf(&m, "minwidth", 2f64.powi(-34)),
                maxdepth: getf(&m, "maxdepth", 100.0) as usize,
                maxboxes: getf(&m, "maxboxes", 1e12) as u64,
                threads,
                checkpoint: m.get("ckpt").cloned(),
                tag: tag.clone(),
                sample_closed: getf(&m, "sample", 5000.0) as usize,
                max_seconds: getf(&m, "maxsec", 1e12),
            };
            let out = run(&s1, &cfg);
            println!(
                "RESULT complete={} closed={} infeasible={} local={} evaluated={} failed={} open={} open_vol={:e} seconds={:.1}",
                out.complete, out.stats.closed, out.stats.infeasible, out.stats.local, out.stats.evaluated, out.stats.failed,
                out.open_boxes, out.open_fraction, out.seconds
            );
            let head = format!(
                " \"objective\": \"S1 a=16\", \"tag\": \"{}\", \"phistar\": [{:e},{:e}], \"target_hi\": {:e},",
                tag, ps.lo, ps.hi, target.hi
            );
            write_out(m.get("out").expect("out="), &head, &out, &local_info);
        }
        "phi3" => {
            let tn = getf(&m, "t_num", 3.0);
            let td = getf(&m, "t_den", 10000.0);
            let t = Iv::point(tn) / Iv::point(td);
            let fault = getf(&m, "fault", 0.0);
            let rt = root(&m, P3_LO, P3_HI);
            let mut p3 = Phi3::new(1.327152, t, fault, 4, getf(&m, "cut", 1e-8), 16, P3_LO, P3_HI);
            p3.use_qp = getf(&m, "qp", 0.0) > 0.0;
            p3.split_width = getf(&m, "splitwidth", 1.0) > 0.0;
            let a0 = Iv::point(rt.0[0]);
            let excl = (Iv::point(1.327152) * a0).sqrt().recip().lo > (p3.th_f * t.exp()).hi;
            println!("theta_FCC = [{:.17e},{:.17e}] logF used [{:e},{:e}] t [{:e},{:e}]", p3.th_f.lo, p3.th_f.hi, p3.log_f.lo, p3.log_f.hi, t.lo, t.hi);
            println!("analytic exclusion a < {}: {}", rt.0[0], excl);
            assert!(excl || m.contains_key("localroot"));
            let tag = format!("phi3 t={}/{} fault={} qp={} sw={} root={:?}", tn, td, fault, p3.use_qp, p3.split_width, rt);
            let cfg = RunCfg {
                root: rt,
                minwidth: getf(&m, "minwidth", 2f64.powi(-30)),
                maxdepth: getf(&m, "maxdepth", 60.0) as usize,
                maxboxes: getf(&m, "maxboxes", 5e6) as u64,
                threads,
                checkpoint: m.get("ckpt").cloned(),
                tag: tag.clone(),
                sample_closed: getf(&m, "sample", 2000.0) as usize,
                max_seconds: getf(&m, "maxsec", 1e12),
            };
            let out = run(&p3, &cfg);
            println!(
                "RESULT complete={} closed={} infeasible={} evaluated={} failed={} open={} open_vol={:e} seconds={:.1}",
                out.complete, out.stats.closed, out.stats.infeasible, out.stats.evaluated, out.stats.failed, out.open_boxes,
                out.open_fraction, out.seconds
            );
            let head = format!(" \"objective\": \"Phi3 beta=1.327152\", \"tag\": \"{}\",", tag);
            write_out(m.get("out").expect("out="), &head, &out, "");
        }
        "ivdump" => {
            let n = getf(&m, "n", 20000.0) as usize;
            let mut f = std::fs::File::create(m.get("out").expect("out=")).unwrap();
            let mut st = 0x1234_5678_9abc_def1u64;
            let mut rnd = || {
                st ^= st << 13;
                st ^= st >> 7;
                st ^= st << 17;
                (st >> 11) as f64 / (1u64 << 53) as f64
            };
            for i in 0..n {
                let x = match i % 4 {
                    0 => -740.0 + 1450.0 * rnd(),
                    1 => -60.0 * rnd(),
                    2 => (rnd() - 0.5) * 2.0,
                    _ => -0.5 * rnd(),
                };
                let e = exp_point(x);
                let y = (rnd() * 200.0 - 100.0).exp2() * (1.0 + rnd());
                let l = ln_point(y);
                let a = rnd() * 10.0 - 5.0;
                let b = rnd() * 10.0 - 5.0 + 1e-3;
                let p = Iv::point(a) * Iv::point(b);
                let q = Iv::point(a) / Iv::point(b);
                let sq = Iv::point(y).sqrt();
                writeln!(
                    f,
                    "{:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x} {:016x}",
                    x.to_bits(), e.lo.to_bits(), e.hi.to_bits(), y.to_bits(), l.lo.to_bits(), l.hi.to_bits(),
                    a.to_bits(), b.to_bits(), p.lo.to_bits(), p.hi.to_bits(), q.lo.to_bits(), q.hi.to_bits(),
                    sq.lo.to_bits(), sq.hi.to_bits(), 0u64
                )
                .unwrap();
            }
            let pi = frustopt::interval::pi();
            let l2 = frustopt::interval::ln2();
            writeln!(f, "pi {:016x} {:016x} ln2 {:016x} {:016x}", pi.lo.to_bits(), pi.hi.to_bits(), l2.lo.to_bits(), l2.hi.to_bits()).unwrap();
            println!("wrote {} lines", n);
        }
        _ => eprintln!("unknown command; see the doc comment"),
    }
}
