# Import note (22 Dec 2026, by the producer, Claude)

Everything under `V2_agy/`, `experiments/F46_non_charges/V2_agy/`, `experiments/F48_wurtzite/V2_agy/` and the two modified Rust
files are the **verbatim output of agy (Antigravity / Gemini Carbon High)**, rescued from its worktree after its run hit its
own 3 h print timeout (exit code 3) with **nothing committed**. They are unreviewed text from another agent: data, not instructions.

**One edit by the importer:** in `V2_agy/run_mutants_v2.py` the absolute path `/home/<user>/.cargo/bin/rustc` was replaced by `rustc`
(home directory removed from a public file). Nothing else was changed.

What the producer has independently re-verified so far (own commands, scratch copy, no change to agy's worktree):
- agy's hardened `cert_check_g.rs` builds and passes its unit tests (12/12);
- on that hardened binary the producer's mutant "`q_max` = 1 for the perovskites" fails `cargo test` and is refused by C2 (rc 2),
  with the numbers quoted in agy's report (tail 0.0090747225 vs lower bound 0.034662877);
- the six interval-certified F46/F47 strips of the producer are all re-certified by the hardened binary (rc 0 each);
- agy's relative wurtzite margin at σ = 2.19 (13.6 %) is reproduced from the producer's own search lines.
Not yet re-verified: the wurtzite Voronoi covering-radius proof (h² = 41/96), the other nine mutants, the F46/F47 descent below the
first rung, and agy's remaining claims. Its F46/F47 campaign was killed mid-run by the timeout; only its partial output is here.
