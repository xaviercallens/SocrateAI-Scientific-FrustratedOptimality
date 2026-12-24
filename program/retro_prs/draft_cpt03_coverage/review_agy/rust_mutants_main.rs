//! Copy of rust/src/main.rs in OUT with four verifier-authored mutants (101..=104) added for Task 4:
//!   101 = top_precision: perturb bl[0] by +1 mod L (tests "top precision", untouched by built-in mutants 1..3)
//!   102 = top() swaps a and b (PR #76 edit 5: survives M in {5,25} since a==b mod 25; fails 100/125 and 600/625 via exact() vs IEEE-754 1/125 and 130/625)
//!   103 = transfer monomial asymmetric sign drop: scale(x, -j) == scale(y, j) (tests "transfer monomial" in isolation)
//!   104 = transfer monomial symmetric exponent sign drop: scale(x, j) == scale(y, j) (survives everywhere since x == y already holds identically)
use std::env;

fn mul(a: i128, b: i128) -> i128 { a.checked_mul(b).expect("overflow in mul") }
fn add(a: i128, b: i128) -> i128 { a.checked_add(b).expect("overflow in add") }
fn sub(a: i128, b: i128) -> i128 { a.checked_sub(b).expect("overflow in sub") }
/// line 4: const mod=(a,n)=>((a%n)+n)%n;
fn md(a: i128, n: i128) -> i128 { add(a.checked_rem(n).expect("rem"), n).checked_rem(n).expect("rem") }
/// exact division; None when JavaScript would have produced a non-integer
fn exact(a: i128, n: i128) -> Option<i128> { if a.checked_rem(n).expect("rem") == 0 { Some(a.checked_div(n).expect("div")) } else { None } }
/// line 6: const inv=(a,n)=>{let b=mod(a,n);for(let i=1;i<n;i++)if(mod(b*i,n)===1)return i;throw Error("inverse")};
fn inv(a: i128, n: i128) -> i128 { let b = md(a, n); for i in 1..n { if md(mul(b, i), n) == 1 { return i; } } panic!("inverse") }

#[derive(Clone, Copy)]
struct P { m: i128, a: i128, b: i128, mutant: u8 }
impl P {
    /// line 18: const top=(t,N)=>[mod(t[0]+a*t[2],N),mod(t[1]+b*t[2],N)];
    fn top(&self, t: [i128; 3], n: i128) -> [i128; 2] {
        let (ca, cb) = if self.mutant == 102 { (self.b, self.a) } else { (self.a, self.b) };
        [md(add(t[0], mul(ca, t[2])), n), md(add(t[1], mul(cb, t[2])), n)]
    }
    /// line 19: function carry(t,N){let B=top(t,N);return [(t[0]+a*t[2]-B[0])/N,(t[1]+b*t[2]-B[1])/N]}
    fn carry(&self, t: [i128; 3], n: i128) -> Option<[i128; 2]> { let b = self.top(t, n);
        Some([exact(sub(add(t[0], mul(self.a, t[2])), b[0]), n)?, exact(sub(add(t[1], mul(self.b, t[2])), b[1]), n)?]) }
    /// line 20: function c(t,N){let h=carry(t,N);return [-h[0],-h[1],(M/N)*t[2]]}
    fn c(&self, t: [i128; 3], n: i128) -> Option<[i128; 3]> { let h = self.carry(t, n)?;
        let last = mul(exact(self.m, n)?, t[2]); Some([-h[0], -h[1], if self.mutant == 3 { add(last, 1) } else { last }]) }
    /// line 16: us=[e1,e2,[a,b,-M]]
    fn us(&self) -> [[i128; 3]; 3] { [[1, 0, 0], [0, 1, 0], [self.a, self.b, if self.mutant == 2 { add(-self.m, 1) } else { -self.m }]] }
    /// line 16: Ds=[10,4,2]
    fn ds(&self) -> [i128; 3] { [10, 4, if self.mutant == 1 { 3 } else { 2 }] }
}
fn scale(x: [i128; 3], k: i128) -> [i128; 3] { [mul(x[0], k), mul(x[1], k), mul(x[2], k)] }
fn add3(x: [i128; 3], y: [i128; 3]) -> [i128; 3] { [add(x[0], y[0]), add(x[1], y[1]), add(x[2], y[2])] }

#[derive(Default, Clone)]
struct Cnt { monic: u64, grading: u64, top_precision: u64, precision: u64, trace: u64,
             f_monic: u64, f_grading: u64, f_top_precision: u64, f_precision: u64, f_trace: u64, first_fail: Option<([i128; 3], &'static str)> }
impl Cnt {
    fn fail(&mut self, t: [i128; 3], what: &'static str) { if self.first_fail.is_none() { self.first_fail = Some((t, what)); } }
    fn merge(&mut self, o: &Cnt) { self.monic += o.monic; self.grading += o.grading; self.top_precision += o.top_precision; self.precision += o.precision; self.trace += o.trace;
        self.f_monic += o.f_monic; self.f_grading += o.f_grading; self.f_top_precision += o.f_top_precision; self.f_precision += o.f_precision; self.f_trace += o.f_trace;
        if self.first_fail.is_none() { self.first_fail = o.first_fail; } }
}

fn one(p: &P, t: [i128; 3], k: &mut Cnt) {
    let (m, us, ds) = (p.m, p.us(), p.ds());
    // lines 24-27
    let b = p.top(t, m);
    let lhs = p.c(t, m).map(|c| add3(add3(add3(scale(c, m), scale(us[0], t[0])), scale(us[1], t[1])), scale(us[2], t[2])));
    k.monic += 1; if lhs != Some([b[0], b[1], 0]) { k.f_monic += 1; k.fail(t, "monic target"); }                       // line 26
    let gr = sub(sub(add(add(mul(ds[0], t[0]), mul(ds[1], t[1])), mul(ds[2], t[2])), mul(ds[0], b[0])), mul(ds[1], b[1]));
    k.grading += 1; if md(gr, m) != 0 { k.f_grading += 1; k.fail(t, "grade"); }                                         // line 27
    // lines 29-40
    let mut l: i128 = 1;
    while l <= m {
        let g = exact(m, l).expect("L divides M");
        let s = [md(t[0], l), md(t[1], l), md(t[2], l)];                                                                // line 32
        let h = [exact(sub(t[0], s[0]), l).unwrap(), exact(sub(t[1], s[1]), l).unwrap(), exact(sub(t[2], s[2]), l).unwrap()];
        let bl_raw = p.top(s, l);
        let bl = if p.mutant == 101 { [md(add(bl_raw[0], 1), l), bl_raw[1]] } else { bl_raw };
        let u = match (exact(sub(b[0], bl[0]), l), exact(sub(b[1], bl[1]), l)) { (Some(x), Some(y)) => Some([x, y, 0]), _ => None };
        k.top_precision += 1; if [md(b[0], l), md(b[1], l)] != bl { k.f_top_precision += 1; k.fail(t, "top precision"); } // line 33
        let x = p.c(t, m).map(|c| add3(add3(add3(scale(c, g), scale(us[0], h[0])), scale(us[1], h[1])), scale(us[2], h[2])));
        let y = match (p.c(s, l), u) { (Some(c), Some(u)) => Some(add3(c, u)), _ => None };
        k.precision += 1; if x.is_none() || x != y { k.f_precision += 1; k.fail(t, "unit precision"); }                 // line 34
        for j in [0, (l - 1).min(1), (l - 1).min(2), l - 1] {                                                           // lines 36-39
            let ok = match (x, y) {
                (Some(x), Some(y)) => {
                    if p.mutant == 103 {
                        scale(x, -j) == scale(y, j)
                    } else if p.mutant == 104 {
                        scale(x, j) == scale(y, j)
                    } else {
                        scale(x, -j) == scale(y, -j)
                    }
                }
                _ => false,
            };
            k.trace += 1; if !ok { k.f_trace += 1; k.fail(t, "transfer monomial"); }
        }
        l = mul(l, 5);
    }
}

fn main() {
    let a: Vec<String> = env::args().collect();
    let (mode, m): (&str, i128) = (&a[1], a[2].parse().unwrap());
    let threads: usize = a.get(3).map(|s| s.parse().unwrap()).unwrap_or(1);
    let mutant: u8 = a.get(4).map(|s| s.parse().unwrap()).unwrap_or(0);
    // line 15: const a=mod(-502*inv(286,M),M), b=mod(-477*inv(286,M),M);
    let p = P { m, a: md(mul(-502, inv(286, m)), m), b: md(mul(-477, inv(286, m)), m), mutant };
    assert!(md(sub(add(mul(10, p.a), mul(4, p.b)), 2), m) == 0, "actual valuation relation (line 17)");
    let mut tot = Cnt::default();
    if mode == "sample" {
        for j in 0..3200i128 { // line 23
            let t = [md(add(add(mul(17, mul(j, j)), mul(3, j)), 1), m), md(add(add(mul(13, mul(j, j)), mul(9, j)), 2), m), md(add(mul(31, j), 7), m)];
            one(&p, t, &mut tot);
        }
    } else {
        let parts: Vec<Cnt> = std::thread::scope(|sc| {
            let hs: Vec<_> = (0..threads).map(|w| sc.spawn(move || { let mut k = Cnt::default();
                let mut x = w as i128; while x < m { for y in 0..m { for z in 0..m { one(&p, [x, y, z], &mut k); } } x += threads as i128; } k })).collect();
            hs.into_iter().map(|h| h.join().expect("worker panicked (overflow?)")).collect() });
        for k in &parts { tot.merge(k); }
    }
    let ff = match tot.first_fail { Some((t, w)) => format!("{{\"t\":[{},{},{}],\"assertion\":\"{}\"}}", t[0], t[1], t[2], w), None => "null".to_string() };
    println!("{{\"mode\":\"{}\",\"M\":{},\"a\":{},\"b\":{},\"mutant\":{},\"threads\":{},\"calls\":{{\"monic target\":{},\"grade\":{},\"top precision\":{},\"unit precision\":{},\"transfer monomial\":{}}},\"failed\":{{\"monic target\":{},\"grade\":{},\"top precision\":{},\"unit precision\":{},\"transfer monomial\":{}}},\"first_failure\":{}}}",
        mode, m, p.a, p.b, mutant, threads, tot.monic, tot.grading, tot.top_precision, tot.precision, tot.trace, tot.f_monic, tot.f_grading, tot.f_top_precision, tot.f_precision, tot.f_trace, ff);
    // exit status 1 as soon as one assertion failed (for a mutant, 1 therefore means "detected")
    if tot.f_monic + tot.f_grading + tot.f_top_precision + tot.f_precision + tot.f_trace > 0 { std::process::exit(1); }
}
