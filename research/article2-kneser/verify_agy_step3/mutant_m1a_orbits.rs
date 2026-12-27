// Article 2, step 3: orbits of a matrix group on the 2^24 classes of L/2L. Written with AI assistance.
// Input (stdin): one line "d u_0 ... u_23" (masks of the quadratic form: d = set of i with G_ii/2 odd, u_i = set of j > i with
// G_ij odd), then one line per generator: 24 masks, the j-th being the image of the j-th basis class.
// Output: "isotropic <count>" then one line "<representative> <orbit size>" per orbit of non-zero isotropic classes.
use std::io::{self, BufRead, Write};
fn find(p: &mut [u32], mut x: u32) -> u32 {
    while p[x as usize] != x { let g = p[p[x as usize] as usize]; p[x as usize] = g; x = g; }
    x
}
fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines().map(|l| l.unwrap()).filter(|l| !l.trim().is_empty());
    let q: Vec<u32> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    assert!(q.len() == 25);
    let gens: Vec<Vec<u32>> = lines.map(|l| l.split_whitespace().map(|x| x.parse().unwrap()).collect()).collect();
    let n: usize = 1 << 24;
    let mut tabs: Vec<[[u32; 256]; 3]> = Vec::new();
    for g in &gens {
        assert!(g.len() == 24);
        let mut t = [[0u32; 256]; 3];
        for b in 0..3 { for v in 0..256usize { let mut acc = 0u32; for k in 0..8 { if v >> k & 1 == 1 { acc ^= g[b * 8 + k]; } } t[b][v] = acc; } }
        tabs.push(t);
    }
    let iso = |c: u32| -> bool {
        let mut h = (c & q[0]).count_ones();
        let mut m = c;
        while m != 0 { let i = m.trailing_zeros() as usize; h += (c & q[1 + i]).count_ones(); m &= m - 1; }
        h % 2 == 1
    };
    let mut p: Vec<u32> = (0..n as u32).collect();
    for v in 0..n as u32 {
        for t in &tabs {
            let w = t[0][(v & 255) as usize] ^ t[1][(v >> 8 & 255) as usize] ^ t[2][(v >> 16) as usize];
            let (a, b) = (find(&mut p, v), find(&mut p, w));
            if a != b { if a < b { p[b as usize] = a; } else { p[a as usize] = b; } }
        }
    }
    let mut size = vec![0u32; n];
    let mut total: u64 = 0;
    for v in 1..n as u32 { if iso(v) { let r = find(&mut p, v); size[r as usize] += 1; total += 1; } }
    let out = io::stdout(); let mut o = out.lock();
    writeln!(o, "isotropic {}", total).unwrap();
    for v in 1..n { if size[v] > 0 { assert!(iso(v as u32)); writeln!(o, "{} {}", v, size[v]).unwrap(); } }
}
