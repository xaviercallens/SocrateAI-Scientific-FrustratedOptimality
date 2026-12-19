# F34 — Bohr-torus certificate for CsCl and zinc blende (prepared 2026-12-19; frozen under tag `prereg/F34` before any run)
Producer: Claude (Sonnet 5.5). Tier B proposed for a strip only after a verifier other than the producer; nothing set here. Same method, code and controls as F33 (`../F33_torus_cert/PREREG.md`, tag `prereg/F33-a1`); only the materials differ. `E1/check_cert.py` = F33's checker plus exact coefficients for `cscl` (doubled coordinates) and `zns` (×4 coordinates), checked equal to the F32 coefficient files for n ≤ 2000 before freezing.
**Prior search** (LL-20 §4): F32 dominance gives cscl 2.363, zns 2.2065 (tier B proposed, F32 VERIFY did not re-derive these two). F31 exploration (f64, M=40, N=20000, cap 2e6 nodes): cscl undecided at σ = 2.1, 2.2, 2.3; zns undecided at 2.1 and 2.2, no zero at 2.3. No published equivalent known to us; no novelty claimed.
**Honest prior on the outcome:** failure is likely. At M=40 the f64 search was undecided at the target strips. If strips fail, report them as failed; no change of M, N, pad or cap without an addendum before the re-run.
## Plan (frozen)
cscl: M=40, N=20000, cap 6,000,000, pad 0.20, strips [2.31,2.32] … [2.35,2.36] (five strips; target Re s ≥ 2.31, gain ≥ 0.05 over 2.363).
zns: M=40, N=20000, cap 6,000,000, pad 0.20, strips [2.15,2.16] … [2.19,2.20] (target Re s ≥ 2.15, gain 0.0565 over 2.2065) plus [2.20,2.21] to reach the dominance value.
Success: all strips of a material certified ⇒ that material's zero-free half-plane (dominance beyond). Partial results reported as strips.
## Controls (as F33, same exit rules)
PI; C1 complete tree (exact Kraft); C2 tail formula ≥ exact Σ n^(-σ)r₃ on N<n≤2N at σ=2.2 (computed with the material's N); C3 planted zero (a(1) → 0 must not certify; for cscl and zns the first nonzero shell is n=3 and n=3 respectively, so the planted control sets a(1)=0 which changes nothing: the control is replaced by **a(n₁)=0 for the first nonzero shell n₁** — `--plant` zeroes that shell); C4 dropped leaf ⇒ C1 fails (the script exits 2: the control working).
Commands: `E1/run.sh` (sequential, under the shared lock).

## Addendum 1 (2026-12-19, after run 1 gave no certificate; post hoc, disclosed; tag `prereg/F34-a1`)
Run 1 (`E1/run1_output.txt`): every strip UNDECIDED at the node cap. Changes for run 2, and only these: M = 50 (15 primes; was 40), search pad 0.05 (was 0.20; the checker alone is the judge), cap 20,000,000 (was 6,000,000). N = 20000, the strips, the controls and the success criteria are unchanged. If strips are still undecided they are reported as failed; no further parameter change without a new addendum.
