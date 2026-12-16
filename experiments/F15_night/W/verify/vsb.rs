//! VERIFY: random boxes near the 7 BCC/FCC chart points; print those accepted by S1A::in_s_ball (sigma0 = num/den).
//!   cargo run --release --example vsb -- N num den OUT
use frustopt::cert::*;
use frustopt::certa::*;
use frustopt::interval::Iv;
use std::io::Write;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let n: usize = a[1].parse().unwrap();
    let sig = (Iv::point(a[2].parse().unwrap()) / Iv::point(a[3].parse().unwrap())).lo;
    let mut f = std::fs::File::create(&a[4]).unwrap();
    let mut t = S1A::new(10.744520942758754, 10.79296875, 0.0, 4, 1e-15, [1.0; 5], [2.0; 5]);
    t.scharts = cubic_charts();
    t.sigma0 = sig;
    let reps = cubic_reps();
    let mut st = 0x9E3779B97F4A7C15u64;
    let mut rnd = || {
        st ^= st << 13;
        st ^= st >> 7;
        st ^= st << 17;
        (st >> 11) as f64 / (1u64 << 53) as f64
    };
    let mut acc = 0;
    for i in 0..n {
        let p = reps[i % 7].1.map(|x| x.mid());
        let hw = 2f64.powi(-(8 + (rnd() * 8.0) as i32));
        let mut lo = [0.0; 5];
        let mut hi = [0.0; 5];
        for j in 0..5 {
            let c = p[j] + (rnd() - 0.5) * 0.016;
            lo[j] = c - hw;
            hi[j] = c + hw;
        }
        let b: Bx = (lo, hi);
        let (pv, _w, c) = box_ivs(&b);
        let (jb, _) = forms(&pv);
        if t.in_s_ball(&pv, jb[2].v, &c) {
            acc += 1;
            writeln!(f, "{} {}", lo.map(|x| format!("{:e}", x)).join(","), hi.map(|x| format!("{:e}", x)).join(",")).unwrap();
        }
    }
    eprintln!("{} of {} random boxes accepted", acc, n);
}
