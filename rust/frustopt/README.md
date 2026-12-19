# frustopt — Rust solver for global minimisation of lattice energies
Tests: `cargo test`. Rule: floating-point output is tier X; certification goes through Arb/Lean in the parent repo.

## Directions (proposals, 2026-12-19; see RESEARCH_DIRECTIONS.md section 7)
1. Use the solver to scan charged orders for candidate zero positions of Z(s) = sum a(n) n^(-s), then hand each candidate to the Arb/Rouche scripts (F22c-cert, F30); the solver never certifies.
2. Fisher-zero reading (physics repo `docs/FISHER_ZEROS.md`): locate zeros of Z in complex inverse temperature; add a complex-plane grid mode and a free-energy singularity finder.
3. Bohr-torus minimiser (F31 `bohr.py`) as a Rust kernel: minimum of |Z| over the torus, multi-start, for sigma_B.
4. Reproducibility: deterministic seeds, output hashes in SHA256SUMS, one command per experiment.
