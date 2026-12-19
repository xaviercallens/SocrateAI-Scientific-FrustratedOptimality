# Proposal (2026-12-19): certified compute for the zero programme — Rust, exact certificates, RunuX
Status: proposal only. Only `rust/frustopt/src/bin/torus.rs` exists (f64, tier X). I read the READMEs of `SocrateAI-Scientific-Agora-Physique-Cinetique` (public) and `SocrateAI-Numerica` (private, planning only, public name Veridials). RunuX is known to me only from its repository description (a `#[no_std]` Rust kernel with Lean 4). Nothing there was run or verified.

## F31 redone in Rust for col (N=20000, M=40, f64 branch and bound)
sigma 2.3 and 2.4: undecided (node cap); 2.5, 2.6, 2.7: no zero. Dominance (F32) gives 2.531; largest observed col zero is Re 2.268. The torus method only tightens the col bound to somewhere in (2.4, 2.5]. NaCl: 2.2 against 2.29; blende and CsCl: no gain. The truncation slack, not the search, limits the method. Output: `experiments/F31_existence/torus_col_output.txt`.

## Improvements, modest to bold
1. Certificate instead of verdict: `torus` emits the box tree (centres, half-widths, lower bounds) as JSON; a separate small checker (python-flint, Arb, exact coefficients, Z^3 tail) re-evaluates every leaf with intervals. The Rust code becomes untrusted (Numerica Solve/Certify split; Agora ladder: exact Q, independent code, Lean).
2. Exact coefficients: integer counts for the integer orders, Q(sqrt5) for pent/pent2; remove the 1e-9 cut and the +1e-8 sign slip found by the F32 verifier.
3. Tighter slack: shell bounds in place of absolute sums on M<n<=N, adaptive M per box, a tail sharper than the Z^3 majorant. This is where the gain is.
4. Negative controls by construction: a planted-zero material must stay UNDECIDED; a stronger tail mutant (the F32 verifier found none of C1-C5 flags tail x1e-3).
5. Lean-checked leaves: single-box lemma (triangle inequality plus variation bound) in Lean, then check the JSON tree on a small case.
6. RunuX as attested runner: untrusted solver and checker in a deterministic sandbox with input/binary hashes and a replayable receipt. Depends on what RunuX really provides: first read its code and decide with Xav. No claim that it already does this.
7. Provenance: `RESULTS_LOG.md` (exists) plus a `RETRACTIONS.md` as in Agora (withdrawn: F22c-cert first run, F29 window, col hold-out P1 failure).
8. MCP tools for verifier agents (Agora docs/MCP.md): `torus`, `dominance`, `certify_zero` as shared entry points.
Next step, needs Xav's go: F33 preregistration of items 1-3 for col and NaCl; success = certified sigma_B bound at least 0.05 below the F32 dominance value, controls C1-C5.

## Addendum: what rust-linux-mini-kernel (RunuX) can and cannot give us (2026-12-19, README read only)
Read: README and root listing of `xaviercallens/rust-linux-mini-kernel` (a `#[no_std]` kernel, boots on x86_64/RISC-V/AArch64 under QEMU per its README; I booted nothing and verified none of its claims).
- **Not directly useful as a runtime**: our solver and checkers are userspace Rust and Python on Linux; a bare-metal kernel adds nothing to numerical correctness. A "receipt" claim for RunuX (item 6 above) is therefore downgraded to optional and unproven.
- **Useful by transfer, to copy as practice**: (a) CI workflows `verify-specs.yml` (Lean build in CI), `security_audit.yml`, `metrics-ratchet.yml` (a baseline JSON that numbers may only improve against): we can add a `lean.yml` that runs `repro/lean_certify.sh` and a ratchet on certified sigma bounds (a worse bound fails CI); (b) `agent-ready` / `good first issue` labels and `CONTRIBUTING.md`/`AGENTS.md` for human and agent reviewers: align `VERIFICATION_REQUESTS.md` with issues carrying that label; (c) published checksums for reproducible artefacts (`SHA256SUMS`, Zenodo DOI): we already have `repro/sha256.py`; (d) its honesty section ("Measured Status" generated from the tree) as a model for a README block generated from `RESULTS_LOG.md`.
- **Cross-repo plan (nothing pushed to other repos without Xav's go)**: `Agora-Physique-Cinetique` (exact Q, MCP tools, RETRACTIONS) ← exact coefficients and `RETRACTIONS.md`; `Numerica/Veridials` (Solve/Certify/Audit) ← the F33 split untrusted solver / Arb checker as a first real use case; `FrustratedMatter` ← sigma bounds and the Fisher reading; `rust-linux-mini-kernel` ← CI ratchet patterns only; `frustopt` ← shared crate for lattice sums.
