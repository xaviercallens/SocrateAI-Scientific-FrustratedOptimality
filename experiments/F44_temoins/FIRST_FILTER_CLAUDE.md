# FIRST FILTER (SAME FAMILY) — seven materials added to `cert_check_g`

**THIS IS A SAME-FAMILY FIRST FILTER, NOT A CROSS-FAMILY VERIFICATION.**
Producer and verifier are both Claude (Opus 5). A first filter of this kind shares the producer's blind
spots by construction: it can catch a slip, it cannot certify independence of judgement.
**Cross-family verification by `agy` (Gemini) is still owed** and is blocked until about **25 Dec 2026**
(Gemini quota exhausted). Nothing below promotes any tier; the seven additions stay **producer code, V2 owed**.

- Repository: `/mnt/data/xdev-cache/wt-certif/certmat`, branch `agora/claude/cert-check-materials`, commit `e9693e9`
- Code under attack: the producer's part of `b51f3d6` — `rust/frustopt/src/bin/cert_check_g.rs`
  (`Cs`, `Fcc`, `Bcc`, `Cuprite`, `PerovA`, `PerovB`, `PerovO`) and the merged `rust/frustopt/src/bin/torus_g.rs`
- Work was read-only on the repository: `git status --short` was empty before and after, except this file.
  Scratch lived in `/tmp/verif_f44_firstfilter/`.
- Date: 22 Dec 2026. Compute: `taskset -c 2 nice -n 19` only, every command < 60 s.

## Verdicts, one line per task

| # | Task | Verdict |
|---|------|---------|
| 1 | Every new material handled in every match site | **No problem found.** All 7 present in `parse`, `name`, `s_min`, `s_ref`, `exact_coefs`, `tail_upper`, `TailC2Data::build`, `lower_bound`. No wrong arm, no reachable `unreachable!()`. |
| 2 | Independent Python enumeration vs the Rust | **No disagreement.** First 8 nonzero a(n), n ≤ 200, agree exactly for all 7 materials, against both my Python and the producer's real Rust compiled out-of-tree. |
| 3 | q_max multiplies both `tail_upper` and the C2 lower bound | **Confirmed in source and numerically.** But the important consequence is the opposite of reassuring: because q_max multiplies both sides it **cancels in C2**, so *no control in the checker validates q_max at all*. See below. |
| 4 | Is \|a(n)\| ≤ q_max·r3(n) correct? | **Correct, and sharp.** Triangle inequality; equality is attained at many n (verified). No counterexample. Validity hinges on the support of q being a subset of Z³ *in the coordinates in which n is computed* — true for all 7, false for wurtzite, which the producer correctly refused to add. |
| 5 | Anything else wrong in the diff | **Four defects found, all documentation/test-strength, none a soundness break:** (a) the new unit test cannot distinguish `fcc` or `bcc` from `cs`; (b) the strong existing test `tails_exceed_direct_sums_and_c2_lower_bounds` was *not* extended to the 7 new materials, which is exactly the test that would guard q_max; (c) the test's provenance comment cites `experiments/F46_non_charges/dominance.py`, which does not exist; (d) the `usage:` line and both file headers still advertise only the six original materials. The ζ(3) literal change is **correct and verified**. |

---

## Task 1 — exhaustiveness of the match sites

Read: `cert_check_g.rs` lines 455–545 (enum, `parse`, `name`, `q_max`, `perov_offset`, `s_min`, `s_ref`),
567–698 (`exact_coefs`), 717–746 (`tail_upper`), 755–865 (`TailC2Data::build`, `lower_bound`),
1750–1766 (C0), 1813–1837 (C2), 1839–1888 (slack assembly).

```
$ grep -n "Material::" rust/frustopt/src/bin/cert_check_g.rs
```
(output inspected in full; the per-site tally is below)

| site | line | the 7 new materials |
|---|---|---|
| `enum Material` | 455–466 | all 7 declared |
| `parse` | 470–486 | all 7 (`"perovA"`, `"perovB"`, `"perovO"` are **case-sensitive**) |
| `name` | 489–504 | all 7, round-trips with `parse` |
| `q_max` | 507–513 | Cuprite → 2.0, Perov{A,B,O} → 4.0, `_ => 1.0` covers Cs/Fcc/Bcc (and the 6 old ones, none of which uses it except via the `_` arm) |
| `perov_offset` | 516–523 | 3 arms + `_ => unreachable!()`; the only call site is line 603, inside the `PerovA\|PerovB\|PerovO` arm, so the panic is unreachable in fact, not just in name |
| `s_min` | 527–533 | all 7 → 3/2 (a second arm with the same value as the NaCl arm; redundant but harmless) |
| `s_ref` | 537–543 | all 7 → 11/5 |
| `exact_coefs` | 570–610 | all 7 inside the Z³ arm, each with its own charge expression; the inner `_ => unreachable!()` at 649 is guarded by the outer match (only Cb2D/Cb2DShift/E8 could reach it, and they are in other outer arms) |
| `tail_upper` | 720–728 | all 7 in the Z³ arm, whole expression `.scale(mat.q_max())` |
| `TailC2Data::build` | 760–787 | all 7 in the Z³ arm, counts `(c as u128) * qm` |
| `lower_bound` (`beyond`) | 838–846 | all 7 in the Z³ arm, `.scale(self.mat.q_max())` |

Rust enforces exhaustiveness on these matches, so a *missing* material would not compile; the real risk was a
material landing in the **wrong** arm, and none does. C0 (line 1752) additionally requires
`cert.material == mat.name()`, so a certificate cannot be checked under another material's arms.

Latent fragility, not a current bug: `let qm = mat.q_max() as u128;` (line 781) silently truncates. If q_max
ever became non-integral (say 1.5) the C2 lower bound would be scaled by 1 while `tail_upper` is scaled by 1.5 —
that only weakens C2, never breaks soundness, but it is a silent mismatch.

End-to-end smoke test of the new arms, which the producer never published for a charged material
(the MATERIALS_ADDED transcript only shows `cs`):

```
$ rust/frustopt/target/release/torus_g perovA 13 2000 2.6 2.6 0.1 2000000 0.35 /tmp/.../certs smooth o2
perovA sigma=2.6000 CERT_NO_ZERO(f64) nodes=7967 open=0 min|Ztrunc| centre=1.4642 slack=0.5049 certified_volume=1.000000
$ rust/frustopt/target/release/torus_g fcc    13 2000 2.6 2.6 0.1 2000000 0.35 /tmp/.../certs smooth o2
fcc    sigma=2.6000 CERT_NO_ZERO(f64) nodes=167  open=0 min|Ztrunc| centre=1.5503 slack=0.3837 certified_volume=1.000000

$ rust/frustopt/target/release/cert_check_g perovA /tmp/.../cert_perovA_2.6000.json 2.5975 2.6025
control PI: pass [3.141592653589793 +/- 4.44e-16]
control C0_cert_header: pass {'M': 13, 'N': 2000, 'material': 'perovA'}
control C1_complete_tree: pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 3984, 'exact_partition': true}
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.19664266 +/- 5.75e-15]', 'lower_2.2': '[0.16991809 +/- 1.46e-14]', 'tail_s1': '[0.0063054346 +/- 2.19e-16]', 'lower_s1': '[0.0052655741 +/- 6.33e-16]'}
perovA strip [2.5975,2.6025] M=13 N=2000 terms=247 slack=[0.1770476 +/- 2.89e-14] leaves=3984 first_order=3984 second_order=0 certified=True worst_lower_bound=[0.19114652 +/- 3.00e-13]
control STRIP_CERTIFIED: pass          rc=0

$ rust/frustopt/target/release/cert_check_g fcc /tmp/.../cert_fcc_2.6000.json 2.5975 2.6025
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.049160666 +/- 1.44e-15]', 'lower_2.2': '[0.042479523 +/- 3.66e-15]', ...}
fcc strip [2.5975,2.6025] M=13 N=2000 terms=220 slack=[0.04103249 +/- 5.02e-15] leaves=84 first_order=84 second_order=0 certified=True worst_lower_bound=[0.34347667 +/- 1.67e-13]
control STRIP_CERTIFIED: pass          rc=0
```

Note `perovA tail_2.2 = 0.19664266 = 4 × 0.049160666 = 4 × fcc tail_2.2`, and
`perovA lower_2.2 = 0.16991809 = 4 × 0.042479523 = 4 × fcc lower_2.2`: the q_max=4 scaling is live in the
shipped binary, on both sides, exactly.

Adversarial modes on the new arms (producer ran none of these on the seven):

```
$ cert_check_g perovA <cert> 2.5975 2.6025 --plant
perovA ... certified=False worst_lower_bound=[-0.76878373 +/- 2.51e-13]
control C3_planted_zero_not_certified: pass      rc=0
$ cert_check_g fcc <cert> 2.5975 2.6025 --plant
fcc ... certified=False worst_lower_bound=[-2.1633332 +/- 1.03e-13]
control C3_planted_zero_not_certified: pass      rc=0
$ cert_check_g perovA <cert> 2.5975 2.6025 drop_leaf
control C1_complete_tree_drop_leaf: FAIL {'kraft_eq_one': false, ...}   rc=2
$ cert_check_g fcc <cert> 2.5975 2.6025 drop_leaf
control C1_complete_tree_drop_leaf: FAIL {'kraft_eq_one': false, ...}   rc=2
$ cert_check_g fcc <cert> 2.5975 2.6025 --sound
control C5_bounds_below_point_values: pass {'boxes': 70, 'violations': 0}
control C6_strip_term_bounds_sigma_variation: pass {'points': 40, 'violations': 0, 'E': '[0.00694241 +/- 2.66e-16]', 'slack_decomposition': true}   rc=0
```

Side observation, not a defect: `torus_g cuprite 13 2000 2.6 ... pad 0.35` did **not** finish in 55 s
(`rc=124`). Cuprite's search is expensive at that σ; see the cost remark at the end.

## Task 2 — independent enumeration

`/tmp/verif_f44_firstfilter/indep_enum.py` was written **from the charge definitions in the verifier brief
only**. `experiments/F47_cristaux_charges/facts.py` and `dominance.py` were opened only afterwards (see below).

```
$ cd /tmp/verif_f44_firstfilter && taskset -c 2 nice -n 19 python3 -I indep_enum.py
r3(1..12) = [6, 12, 8, 6, 24, 24, 0, 12, 30, 24, 24, 8]

cs       first 8 nonzero: [(1, 6), (2, 12), (3, 8), (4, 6), (5, 24), (6, 24), (8, 12), (9, 30)]
fcc      first 8 nonzero: [(2, 12), (4, 6), (6, 24), (8, 12), (10, 24), (12, 8), (14, 48), (16, 6)]
bcc      first 8 nonzero: [(3, 8), (4, 6), (8, 12), (11, 24), (12, 8), (16, 6), (19, 24), (20, 24)]
cuprite  first 8 nonzero: [(3, -4), (11, -12), (12, 16), (16, 12), (19, -12), (27, -16), (32, 24), (35, -24)]
perovA   first 8 nonzero: [(2, -24), (3, 32), (4, 12), (6, -48), (8, 24), (10, -48), (11, 96), (12, 16)]
perovB   first 8 nonzero: [(1, -12), (3, 16), (4, 24), (5, -48), (8, 48), (9, -60), (11, 48), (12, 32)]
perovO   first 8 nonzero: [(1, 8), (2, -8), (4, -12), (5, 32), (6, -16), (8, -24), (9, 40), (10, -16)]

cs       period 2, total charge in cell = 8      (uncharged lattice, not meant to be neutral)
fcc      period 2, total charge in cell = 4
bcc      period 2, total charge in cell = 2
cuprite  period 4, total charge in cell = 0      <- neutral
perovA   period 2, total charge in cell = 0      <- neutral
perovB   period 2, total charge in cell = 0      <- neutral
perovO   period 2, total charge in cell = 0      <- neutral

fcc == r3 on even n, 0 on odd n: True
cs  == r3: True
bcc nonzero only on n=0 mod 4 or n=3 mod 8: True
```

Structural cross-checks that are independent of the enumeration itself and all hold: |x|² ≡ x₁+x₂+x₃ (mod 2),
hence `fcc` must equal r3 on even n and vanish on odd n — it does; `bcc` sites are all-even (n ≡ 0 mod 4) or
all-odd (n ≡ 3 mod 8) — it vanishes everywhere else; cell neutrality is 0 for the four charged structures
(Cu₂O: 2 O + 4 Cu, 2·2 + 4·(−1) = 0; ABO₃: one s=0 at +2, one s=3 at +4, three s=2 at −2, total 0).

Then the **producer's real Rust**, compiled out-of-tree against the repository file (no transliteration):
`/tmp/verif_f44_firstfilter/rustprobe` is a scratch crate with `frustopt` as a path dependency, whose test
files `include!` `/tmp/verif_f44_firstfilter/cert_check_g_body.rs`, which is the repository source from line 17
onward (`tail -n +17`, verified byte-identical by `diff`; only the 16 `//!` header lines are dropped, because
`include!` rejects inner doc comments).

```
$ cd /tmp/verif_f44_firstfilter/rustprobe && taskset -c 2 nice -n 19 cargo test --release --offline --jobs 2 --test probe -- --nocapture
RUST cs       q_max=1 first8=[(1, 6), (2, 12), (3, 8), (4, 6), (5, 24), (6, 24), (8, 12), (9, 30)]
RUST fcc      q_max=1 first8=[(2, 12), (4, 6), (6, 24), (8, 12), (10, 24), (12, 8), (14, 48), (16, 6)]
RUST bcc      q_max=1 first8=[(3, 8), (4, 6), (8, 12), (11, 24), (12, 8), (16, 6), (19, 24), (20, 24)]
RUST cuprite  q_max=2 first8=[(3, -4), (11, -12), (12, 16), (16, 12), (19, -12), (27, -16), (32, 24), (35, -24)]
RUST perovA   q_max=4 first8=[(2, -24), (3, 32), (4, 12), (6, -48), (8, 24), (10, -48), (11, 96), (12, 16)]
RUST perovB   q_max=4 first8=[(1, -12), (3, 16), (4, 24), (5, -48), (8, 48), (9, -60), (11, 48), (12, 32)]
RUST perovO   q_max=4 first8=[(1, 8), (2, -8), (4, -12), (5, 32), (6, -16), (8, -24), (9, 40), (10, -16)]
```

**Identical, material by material, index by index, to my Python.** No disagreement to state.
The producer's own unit test asserts a subset of these (4 per material) and passes:

```
$ cd rust/frustopt && taskset -c 2 nice -n 19 cargo test --release --offline --jobs 1 --bin cert_check_g -- --nocapture coefficients_first_terms
test tests::coefficients_first_terms_all_materials ... ok
test tests::coefficients_first_terms_f46_f47_materials ... ok
test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 8 filtered out
```

Provenance check, done after writing my own: `experiments/F47_cristaux_charges/facts.py` (lines 7–16) and
`dominance.py` (lines 7–15) define `cup` and `per` exactly as the Rust does, including `{0:2, 3:4, 2:-2}.get(s,0)`
for s=1. So Python and Rust agree — but they are the **same author's two copies**, which is why my
from-the-brief enumeration was the load-bearing check here.

## Task 3 — q_max on both sides, and what it does and does not buy

Source confirmation (exact text):

- `tail_upper`, line 727: `(factor * pi.scale(4.0) * pwr / (two_s - Iv::point(3.0))).scale(mat.q_max())` — the
  whole closed form, scaled once, outward-rounded (`Iv::scale` uses `dn`/`up`; and 1.0/2.0/4.0 are exact in f64).
- `TailC2Data::build`, lines 781–785: `let qm = mat.q_max() as u128; ... counts.push((n_max + 1 + i, (c as u128) * qm));`
- `lower_bound`, line 845: `(pi.scale(4.0) * (t1 - t2 + t3)).scale(self.mat.q_max())`
- `lower_bound` consumes those counts at line 834, so **both** halves of the C2 lower bound (the exact part on
  N < n ≤ 2N and the integral `beyond` 2N) carry the factor.

So q_max appears in exactly three places, and `grep -n q_max` finds no fourth. That is the whole of its reach.

**What would go wrong with only one side scaled.** C2 is `t_ref.lo > l_ref.hi && t_s1.lo > l_s1.hi`
(line 1821): a self-consistency test asserting that the closed-form tail is not *below* a rigorously computed
lower bound of the very quantity Σ_{n>N} B(n)n^{-σ} it is supposed to over-estimate, with B(n) = q_max·r3(n).

- *q_max on `tail_upper` only.* The certificate stays **sound** — `tail_upper` is the only thing that enters
  `slack` (line 1888) — but C2 is **blinded by a factor q_max**: a closed form under-estimating the Z³ shell sum
  by up to 4× would sail through. C2 would survive as a formula-shape test and die as a formula-constant test.
- *q_max on the C2 lower bound only.* C2 **fails loudly**, so this error is self-detecting. Measured:

```
$ taskset -c 2 nice -n 19 cargo test --release --offline --jobs 2 --test probe2 -- --nocapture      (N=200, sigma=2.2)
cs       ... C2_ok=true C2_ok_if_both_unscaled=true C2_ok_if_only_lower_scaled=true
cuprite  ... C2_ok=true C2_ok_if_both_unscaled=true C2_ok_if_only_lower_scaled=false
perovA   ... C2_ok=true C2_ok_if_both_unscaled=true C2_ok_if_only_lower_scaled=false
perovB   ... C2_ok=true C2_ok_if_both_unscaled=true C2_ok_if_only_lower_scaled=false
perovO   ... C2_ok=true C2_ok_if_both_unscaled=true C2_ok_if_only_lower_scaled=false
```

- *q_max on neither* — the error the producer actually had to avoid. Then the certificate is **unsound**, and
  **C2 does not notice**, because with both sides unscaled C2 is literally the old Z³ test
  (`C2_ok_if_both_unscaled=true` above, for every material).

So the honest reading of "q_max multiplies both, so the C2 control keeps its strength" is: q_max **cancels** in
C2, hence C2 is exactly as strong as before and **tests nothing about q_max**. The correctness of
q_max = max|q| is, in the shipped checker, an unverified human assertion. My independent check of it is in
Task 4; an automated one is in the recommendation at the end.

That this matters is not hypothetical. Comparing the closed form against a rigorous *partial* lower bound of
the true tail Σ|a(n)|n^{-σ} (exact coefficients, 2.2 as σ):

```
$ taskset -c 2 nice -n 19 cargo test --release --offline --jobs 2 --test probe3 -- --nocapture
--- N = 200, direct sum over 201 < n <= 4000 , sigma = 2.2 ---
cs       tu(q_max)=0.317349  tu(q_max=1)=0.317349  partial_true_tail>=0.193047  sound_with_q_max=true  sound_without_q_max=true
cuprite  tu(q_max)=0.634698  tu(q_max=1)=0.317349  partial_true_tail>=0.024698  sound_with_q_max=true  sound_without_q_max=true
perovA   tu(q_max)=1.269395  tu(q_max=1)=0.317349  partial_true_tail>=0.288795  sound_with_q_max=true  sound_without_q_max=true
perovB   tu(q_max)=1.269395  tu(q_max=1)=0.317349  partial_true_tail>=0.289844  sound_with_q_max=true  sound_without_q_max=true
perovO   tu(q_max)=1.269395  tu(q_max=1)=0.317349  partial_true_tail>=0.193055  sound_with_q_max=true  sound_without_q_max=true
--- N = 2000, direct sum over 2001 < n <= 40000 , sigma = 2.2 ---
cs       tu(q_max)=0.049161  tu(q_max=1)=0.049161  partial_true_tail>=0.038496  sound_with_q_max=true  sound_without_q_max=true
cuprite  tu(q_max)=0.098321  tu(q_max=1)=0.049161  partial_true_tail>=0.004803  sound_with_q_max=true  sound_without_q_max=true
perovA   tu(q_max)=0.196643  tu(q_max=1)=0.049161  partial_true_tail>=0.057722  sound_with_q_max=true  sound_without_q_max=false
perovB   tu(q_max)=0.196643  tu(q_max=1)=0.049161  partial_true_tail>=0.057753  sound_with_q_max=true  sound_without_q_max=false
perovO   tu(q_max)=0.196643  tu(q_max=1)=0.049161  partial_true_tail>=0.038499  sound_with_q_max=true  sound_without_q_max=true
```

At N = 200 an unscaled tail happens to survive, only because the closed form is itself loose there by the
factor (r/(r−h))^{2σ} ≈ 1.8. That factor → 1 as N grows, while the true Σ|a(n)| for perovA/B sits at about
1.5× the Z³ shell sum. By **N = 2000 the unscaled tail is already strictly below a rigorous lower bound of the
true tail** for perovA and perovB — and the real runs use **N = 20000**. q_max is load-bearing, not decorative,
and the only thing standing behind it is review.

## Task 4 — is |a(n)| ≤ q_max·r3(n) correct?

Yes. Argument: `exact_coefs` enumerates x ∈ Z³ and accumulates a(n) = Σ_{x∈Z³, |x|²=n} q(x). Hence
|a(n)| ≤ Σ_{|x|²=n} |q(x)| ≤ (max_x |q(x)|) · #{x ∈ Z³ : |x|² = n} = q_max · r3(n). The brief's worry — several
points of the same norm adding up past q_max × (number of points) — cannot happen: the triangle inequality is
not a heuristic here, and q_max·r3(n) is a bound on a sum of at most r3(n) terms each of modulus ≤ q_max.

Two things make this more than a formality:

1. **The bound is sharp, not slack.** Verified over n ≤ 200 in both the Rust and my Python: zero violations,
   and equality attained at many n (`first_tight` from the probe): cs at n=1,2,3,4,5; fcc at 2,4,6,8,10;
   bcc at 3,4,8,11,12; cuprite at 12,16,32,44,48; perovA at 3,11,19,27,35; perovB at 4,8,12,16,20; perovO at
   none ≤ 200. Example: n = 192 has the 8 points (±8,±8,±8), all ≡ (0,0,0) mod 4, all +2, so a(192) = 16 = 2·r3(192).
   The producer could not have used a smaller constant.
2. **The hypothesis that could fail is the coordinate one.** `tail_upper` bounds Σ_{n>N} r3(n)n^{-σ} by a
   shell-volume argument with the covering radius √3/2 **of Z³**. That is legitimate for all seven only because
   the support of q is a *subset of Z³ in the very coordinates in which n = |x|² is formed* (cuprite ×4,
   perovskites ×2 — the scaling is absorbed into n, which is a positive-power rescaling of the Dirichlet series
   and moves no zero). A material whose sites are not a subset of Z³ — wurtzite, with its 4-point hexagonal
   basis — would silently break this arm. The producer refused to add wurtzite to the checker for exactly that
   reason (`MATERIALS_ADDED.md` lines 18–20). That refusal is correct and is the strongest single judgement in
   the diff.

No counterexample found.

One remark the producer may want: q_max·r3(n) is sharp as a *uniform* bound but 2× to 4× pessimistic for most n,
and it is paid for in search cost (`run_certify.sh` needs pads up to 0.25 for perovB, and cuprite at σ=2.6 did
not finish in 55 s here). A rigorous sharpening is available for free, because |q| = 4 only on the s=3 parity
class, which is the all-odd class in the A frame: three odd squares sum to 3 mod 8, so for perovA the factor 4
is only needed when n ≡ 3 (mod 8), for perovB (offset (1,1,1)) only when n ≡ 0 (mod 4), and for perovO
(offset (1,1,0)) only when n is odd — elsewhere |a(n)| ≤ 2·r3(n). That is consistent with perovO showing no
tight n at all up to 200. Not a defect; an optimisation that would roughly halve the perovskite tails.

## Task 5 — the rest of the diff

**(a) The new unit test cannot distinguish `fcc` or `bcc` from `cs`.** This is the one finding I would press.
The test checks four (n, a(n)) pairs per material. For fcc it checks n = 2,4,6,8; for bcc n = 3,4,8,11. Every
one of those values coincides with r3(n), i.e. with the **cs** coefficient:

```
fcc unit-test indices [2, 4, 6, 8]  -> [12, 6, 24, 12] ; cs(=r3) at same indices -> [12, 6, 24, 12] ; equal: True
bcc unit-test indices [3, 4, 8, 11] -> [8, 6, 12, 24]  ; cs(=r3) at same indices -> [8, 6, 12, 24]  ; equal: True
```

So if the `Fcc` or `Bcc` arm of `exact_coefs` were replaced by `1` (the `Cs` arm), **all four assertions would
still pass**, and so would the accompanying `a.iter().all(|&c| c >= 0)` check. That second check is in any case
vacuous: q ∈ {0,1} for those three materials, so non-negativity of a(n) is true by construction and tests
nothing. The sign-change check on the charged four is nearly as weak. The missing assertions are the cheap,
discriminating ones: `a[1] == 0` and `a[3] == 0` for fcc (they distinguish D₃ from Z³ immediately), `a[1] == 0`,
`a[2] == 0`, `a[5] == 0` for bcc, and `a[1] == a[2] == 0` for cuprite.

**(b) The strong test was not extended.** `tails_exceed_direct_sums_and_c2_lower_bounds` (line 2313) still lists
only the six original materials (lines 2319–2326). That test asserts `tu.lo > direct.hi` against the **true**
coefficients summed to n_big — which is precisely the assertion that fails when q_max is forgotten (my probe3
run above: `sound_without_q_max=false` for perovA/perovB at N = 2000). Adding the seven materials to that
existing test, with n_cut = 2000 / n_big = 40000 rather than 200/4000, would convert "q_max is correct because
the producer says so" into an automated guard, and I have measured that all seven **pass** it with the correct
q_max. This is the single highest-value follow-up in this report, and it costs about six lines.

**(c) False provenance in the test comment.** Lines 2256–2257 say the expected values were "independently
produced by the Python enumerations of F46/F47 (`experiments/F46_non_charges/dominance.py`,
`experiments/F47_cristaux_charges/facts.py`)". `experiments/F46_non_charges/dominance.py` **does not exist** —
on the working branch `F46_non_charges/` contains only `X/certs/`, and the only `dominance.py` is
`F47_cristaux_charges/dominance.py`, which covers cuprite and the three perovskites and **not** cs/fcc/bcc. So
the cs/fcc/bcc expected values have no cited source. (They are correct — see Task 2 — but a V2 reviewer
following the citation finds nothing, and on *this* branch neither file is present at all.)

Related, and worth saying plainly: `cert_check_g.rs`'s header claims it "does not share computation code with
`torus.rs` or `torus_g.rs`; recomputes coefficients ... from scratch". For the six original materials that
independence was real (different author, reference being the F42 Python). For the seven new ones the same
author wrote the `torus_g.rs` charge expressions and the `cert_check_g.rs` charge expressions in the same
commit, and they are textually the same expressions. The checker's re-derivation is therefore **nominally**
independent and **actually** a copy for these seven. That does not make any certificate wrong; it means the
checker no longer provides a second opinion on the charge definition, and the brief's instruction to enumerate
independently was the right call.

**(d) Stale documentation.** `cert_check_g.rs` line 1677 still prints
`usage: cert_check_g <nacl|cscl|zns|cb2d|cb2dshift|e8> ...`, and the file header (lines 3–4) still says "the six
materials of F44". `torus_g.rs` header (lines 2–5) lists neither the seven nor wurtzite. For a tool whose entire
purpose is replay by a third party, the usage line omitting seven of thirteen accepted materials — including
three that are **case-sensitive** (`perovA`, not `perova`; a lower-case spelling exits 2 with `invalid material`)
— is a real obstacle, if a cheap one to fix.

**The ζ(3) literal: correct, and the change was necessary.** `torus_g.rs` line 58 went from
`1.2020569031595942` to `1.2020569031595944` with the comment "zeta(3) rounded UP (V2 finding, agy)".

```
$ taskset -c 2 nice -n 19 python3 -I -c "from decimal import Decimal ... "
1.2020569031595942 -> hex 0x1.33ba004f00621p+0 exact 1.2020569031595942366408280577161349356174468994140625 ge_zeta3 False
1.2020569031595943 -> hex 0x1.33ba004f00621p+0 exact 1.2020569031595942366408280577161349356174468994140625 ge_zeta3 False
1.2020569031595944 -> hex 0x1.33ba004f00622p+0 exact 1.202056903159594458685432982747443020343780517578125 ge_zeta3 True
nextafter check: distinct doubles? 2
```

ζ(3) = 1.20205690315959428539973816151…, so the old literal (which is the same double as the `…943` spelling)
is strictly **below** ζ(3) by 4.9e-17, and the new one is the next double up and is ≥ ζ(3). Rounding up enlarges
the E8 tail, i.e. errs safe. The practical effect is nil — `torus_g` is f64 and already adds `+1e-7` of fudge to
the slack (line 121) — but the direction is right and `cert_check_g`'s own `zeta3_iv()` (lines 700–715, exact
partial sum to K = 10000 plus the 1/(2K²) integral brackets) is a genuine rigorous enclosure, checked by
`zeta3_enclosure_accuracy`.

**The merged `torus_g.rs` materials.** `coefs` ends with `_ => panic!("material")`, so an unknown name cannot
fall through to a wrong charge — good. `tail` ends with `_ => tail_z3(sig, n)`, i.e. q_max = 1, which is correct
for everything that reaches it (`cs`, `fcc`, `bcc`, `nacl`, `cscl`, `zns`, `col`, `tri3`, `pent`, `pent2` — all
with |q| ≤ 1), while `cuprite` gets 2× and the perovskites 4×, matching `cert_check_g`. The seven charge
expressions are character-for-character the ones in the checker (see (c)).

The **wurtzite** addition rides along in the same commit. Its enumeration is right: with a = 1 and
c = √(8/3), |u·a₁ + v·a₂ + w·c|² = (d₁² − d₁d₂ + d₂²)/9 + d₃²/24 for d₁ = 3u, d₂ = 3v, d₃ = 8w, so
72·|x|² = 8(d₁² − d₁d₂ + d₂²) + 3d₃², the stated integer norm; the four offsets (0,0,0), (1,2,4), (0,0,3),
(1,2,7) are Zn at (0,0,0), (1/3,2/3,1/2) and S at (0,0,3/8), (1/3,2/3,7/8), i.e. u = 3/8 as advertised; and the
loop bounds r1 = √n/2 + 3, r3 = √(n/3)/8 + 3 are generous (the form has least eigenvalue 1/2, so
|d₁|, |d₂| ≤ √n/2, hence |m| ≤ (√n/2 + 2)/3), so no point is missed. Its `tail`, however, writes
r = √(n/72) − 1 with a **hard-coded 1** standing in for a covering radius that is nowhere derived — which is
precisely the gap `MATERIALS_ADDED.md` names. Harmless where it lives (f64, tier X search), and the decision to
keep wurtzite **out** of `cert_check_g` is the correct one; it should stay out until that radius is proved.

**Reproducibility of the headline claim.** `MATERIALS_ADDED.md` lines 21–27 quote a certified cs strip
[2.2395, 2.2405] with `leaves=2390 first_order=2306 worst_lower_bound=[8.7576542e-4]` from a search with
pad 0.02 written to an unnamed `<dir>`. That certificate is in no committed directory:
`experiments/F46_F47_certify/certs/` is empty on this branch, and the committed
`experiments/F46_non_charges/X/certs/cert_cs_2.2400.json` is the pad-0 one (2300 leaves). Running the checker
on the committed artifact reproduces the slack exactly and confirms the document's own warning:

```
$ cert_check_g cs .../F46_non_charges/X/certs/cert_cs_2.2400.json 2.2395 2.2405
control C1_complete_tree: pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 2300, 'exact_partition': true}
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.0090747225 +/- 3.12e-16]', 'lower_2.2': '[0.0086657192 +/- 5.45e-15]', 'tail_s1': '[0.0058146559 +/- 1.93e-16]', 'lower_s1': '[0.0055461543 +/- 3.85e-15]'}
cs strip [2.2395,2.2405] M=13 N=20000 terms=852 slack=[0.5661846 +/- 1.74e-12] leaves=2300 first_order=105 second_order=0 certified=False worst_lower_bound=[-0.30253406 +/- 2.68e-12]
control STRIP_CERTIFIED: FAIL        rc=1
```

`slack=[0.5661846]` and `terms=852` match the quoted transcript to the last digit, so the quoted run is
credible; but **the certificate behind the one certified strip the producer advertises is not in the
repository**, so that claim cannot be replayed by a V2 reviewer. It should be committed (it is 2390 short
integer paths) or re-produced by `experiments/F46_F47_certify/run_certify.sh`.

## Summary of what should change before V2

1. Extend `tails_exceed_direct_sums_and_c2_lower_bounds` to the seven new materials at n_cut = 2000,
   n_big = 40000. Measured: all seven pass with the correct q_max, perovA/perovB fail without it. This is the
   only automated guard on q_max that exists or can cheaply exist.
2. Add discriminating indices to `coefficients_first_terms_f46_f47_materials` (`a[1] == 0`, `a[3] == 0` for fcc;
   `a[1] == a[2] == a[5] == 0` for bcc; `a[1] == a[2] == 0` for cuprite) and drop the vacuous
   `all(c >= 0)` assertion.
3. Fix the provenance comment (no `F46_non_charges/dominance.py` exists) and the `usage:` line / file headers.
4. Commit the pad-0.02 cs certificate behind the advertised strip, or regenerate it.
5. Optional: the parity-class sharpening of the perovskite tails (factor 2 instead of 4 off the s=3 residue class).

## Commands run (full list)

```
git log --oneline -5 ; git status --short ; git show b51f3d6 -- rust/frustopt/src/bin/{cert_check_g,torus_g}.rs
grep -n "Material::" rust/frustopt/src/bin/cert_check_g.rs
grep -n "lower_bound\|tail_upper\|TailC2Data\|C2" rust/frustopt/src/bin/cert_check_g.rs
grep -n "usage\|unknown material\|eprintln" rust/frustopt/src/bin/cert_check_g.rs
grep -n "fn scale" -A 14 rust/frustopt/src/interval.rs
cd /tmp/verif_f44_firstfilter && taskset -c 2 nice -n 19 python3 -I indep_enum.py
taskset -c 2 nice -n 19 python3 -I -c "<zeta(3) double comparison, Decimal>"
cd rust/frustopt && taskset -c 2 nice -n 19 cargo test --release --offline --jobs 1 --bin cert_check_g -- --nocapture coefficients_first_terms
cd /tmp/verif_f44_firstfilter/rustprobe && taskset -c 2 nice -n 19 cargo test --release --offline --jobs 2 --test probe  -- --nocapture
cd /tmp/verif_f44_firstfilter/rustprobe && taskset -c 2 nice -n 19 cargo test --release --offline --jobs 2 --test probe2 -- --nocapture
cd /tmp/verif_f44_firstfilter/rustprobe && taskset -c 2 nice -n 19 cargo test --release --offline --jobs 2 --test probe3 -- --nocapture
timeout 50 taskset -c 2 nice -n 19 rust/frustopt/target/release/torus_g {perovA,cuprite,fcc} 13 2000 2.6 2.6 0.1 2000000 0.35 /tmp/verif_f44_firstfilter/certs smooth o2
timeout 55 taskset -c 2 nice -n 19 rust/frustopt/target/release/cert_check_g {perovA,fcc} /tmp/.../cert_*_2.6000.json 2.5975 2.6025 [--plant | drop_leaf | --sound]
timeout 55 taskset -c 2 nice -n 19 rust/frustopt/target/release/cert_check_g cs /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F46_non_charges/X/certs/cert_cs_2.2400.json 2.2395 2.2405
```

Scratch kept at `/tmp/verif_f44_firstfilter/` (`indep_enum.py`, `rustprobe/tests/probe{,2,3}.rs`,
`cert_check_g_body.rs`, `certs/`). The repository was not modified: no build was triggered in it (both release
binaries predate this session), and `git status --short` is empty apart from this file.

**No tier is promoted by this report.** The seven materials remain producer code pending V2 by `agy`.
