//! C4 out-of-sample test driver (Tier X). Same method as F11's phase_e.rs `family`
//! subcommand (same Potential::family(a, w) with w = u * a^(-3/2), same multistart_stats,
//! same JSON record shape), applied to a NEW list of (a, u) pairs given on argv, not the
//! hardcoded F11 list. Independent small program; does not modify rust/frustopt.
//! Usage: c4_test OUT NRAND SEED a1,u1 a2,u2 ...
use frustopt::phase::*;
use std::io::Write;

fn arr(v: &[f64]) -> String {
    format!("[{}]", v.iter().map(|x| format!("{:.17e}", x)).collect::<Vec<_>>().join(","))
}
fn gram_flat(x: &M3) -> Vec<f64> {
    gram(x).iter().flatten().cloned().collect()
}
fn phases_json(ph: &[Phase]) -> String {
    let items: Vec<String> = ph
        .iter()
        .map(|p| {
            format!(
                "{{\"name\":\"{}\",\"aut\":{},\"V\":{:.17e},\"E\":{:.17e},\"hits\":{},\"grad_rel\":{:.3e},\"hess_over_V\":{},\"gram\":{},\"norms\":{}}}",
                p.name, p.aut, p.best.v, p.best.v + p.best.c, p.hits, p.best.grad_rel, arr(&p.best.hess_eig), arr(&gram_flat(&p.best.x)),
                arr(&norm_list(&p.best.x, 12))
            )
        })
        .collect();
    format!("[{}]", items.join(","))
}
fn failed_json(f: &[(f64, f64)]) -> String {
    format!("[{}]", f.iter().map(|(g, v)| format!("[{:.3e},{:.17e}]", g, v)).collect::<Vec<_>>().join(","))
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let path = &args[1];
    let nrand: usize = args[2].parse().unwrap();
    let seed: u64 = args[3].parse().unwrap();
    let mut f = std::fs::OpenOptions::new().create(true).append(true).open(path).unwrap();
    for (k, pair) in args[4..].iter().enumerate() {
        let mut it = pair.split(',');
        let a: f64 = it.next().unwrap().parse().unwrap();
        let u: f64 = it.next().unwrap().parse().unwrap();
        let w = u * f64::powf(a, -1.5);
        let t0 = std::time::Instant::now();
        let pot = Potential::family(a, w);
        let (ph, failed) = multistart_stats(&pot, nrand, seed + k as u64);
        let refv: Vec<String> = [("FCC", gram_fcc1()), ("BCC", gram_bcc1()), ("mcc", gram_mcc())]
            .iter()
            .map(|(n, g)| format!("\"{n}\":{:.17e}", value(&basis_of(g), &pot)))
            .collect();
        writeln!(
            f,
            "{{\"kind\":\"c4\",\"a\":{a},\"u\":{u},\"w\":{w:.17e},\"nrand\":{nrand},\"seed\":{},\"secs\":{:.2},\"refV\":{{{}}},\"failed\":{},\"phases\":{}}}",
            seed + k as u64, t0.elapsed().as_secs_f64(), refv.join(","), failed_json(&failed), phases_json(&ph)
        ).unwrap();
        eprintln!("done a={a} u={u} in {:.2}s", t0.elapsed().as_secs_f64());
    }
}
