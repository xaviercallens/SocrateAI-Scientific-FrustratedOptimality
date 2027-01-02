//! F11 Stage C1 property-test dump for the exp actually used by the certifier (`Iv::exp` = `exp_fast`) and for
//! interval exp of non-degenerate intervals: lines "x_lo x_hi y_lo y_hi" (hex f64 bits), y = Iv{x_lo,x_hi}.exp().
//!   cargo run --release --example dbg -- OUT N
use frustopt::interval::Iv;
use std::io::Write;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let mut f = std::fs::File::create(&a[1]).unwrap();
    let n: usize = a[2].parse().unwrap();
    let mut st = 0x5DEECE66Du64;
    let mut rnd = || {
        st ^= st << 13;
        st ^= st >> 7;
        st ^= st << 17;
        (st >> 11) as f64 / (1u64 << 53) as f64
    };
    for i in 0..n {
        let x = match i % 4 {
            0 => -730.0 + 1445.0 * rnd(),
            1 => -120.0 * rnd(),
            2 => (rnd() - 0.5) * 2.0,
            _ => -60.0 - 5.0 * rnd(),
        };
        let w = if i % 3 == 0 { 0.0 } else { rnd() * 1e-6 * x.abs().max(1.0) };
        let iv = Iv { lo: x, hi: x + w };
        let y = iv.exp();
        writeln!(f, "{:016x} {:016x} {:016x} {:016x}", iv.lo.to_bits(), iv.hi.to_bits(), y.lo.to_bits(), y.hi.to_bits()).unwrap();
    }
}
