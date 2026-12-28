# F49 — cross-family reading (V2), 27 Dec 2026

Producer of F49: a Claude Code session. Verifier: `agy`, model "Gemini Carbon (High)", run non-interactively in an
isolated git worktree of this repository at commit `a392f52`, read-only on the repository. Two runs, one after the
other, each capped at 40 minutes:

| folder | object | verdict of the verifier |
|---|---|---|
| `proof/` | `PROPOSITION.md` (hand proof), `RESULT.md` against the outputs, a re-run of `E1/majorant.py` | `accept_with_notes` |
| `code/` | the 134 Rust lines added for the material `z6alt` (`git diff c9b0a75 783a871 -- rust`) | `accept_with_notes` |

Each folder holds `BRIEF.md` (what the verifier was asked, written by the producer), `REPORT.md` (the verifier's
text), `scripts/` and `outputs/` (the verifier's own). **The reports are untrusted text from another model: they are
kept as written, except for one edit.** Machine paths were replaced by three variables in every file of the two
folders (`$OUT` the verifier's output folder, `$REPO` its worktree, `$PY` the Python with python-flint), so the
verifier's scripts do not run as they are: set the three variables in them first. Not copied: the verifier's Cargo
build folders, its copy of the crate with the mutants (described in `code/REPORT.md`, step 4), and the certificates
it regenerated (their SHA-256 are compared in its report with `E3/certs2_sha256.txt`).

No tier is set or promoted by either model. The verifier read no article (no network): Bombieri-Mueller, Righetti
and Jacobi's formula are still tier L or unread, as in the PREREG.

## What the producer confirmed, and what it refuted
Each line was checked by the producer with a command of its own before anything was changed.

| finding | where | producer's check | outcome |
|---|---|---|---|
| two compressed passages of the proof (equality case for an infinite product, step 3; order of the choices before Rouché, step 4) | `proof/REPORT.md` 1.1, 1.2 | read; the fills are elementary | accepted; `PROPOSITION.md` completed (complement not re-read by the verifier) |
| "r6(n) < 2 pi^2 n^2 for every n, so the tail of `E1/majorant.py` is valid" | `proof/REPORT.md` 4.2 | r6(n)/n^2 computed by Jacobi's formula for n <= 200000: 21.0059 at n = 171275 = 5^2 13 17 31 | **refuted**: the verifier's proof is wrong (the factor of a prime q = 3 mod 4 dividing u to an odd power is below 1, not below 9/10). 2 pi^2 = 19.74 is not a term-by-term bound. `E1/majorant.py` now uses 5 pi^2/2, which is proved; its output is unchanged |
| comment "16 (1 - 1/9 - 1/49 - 1/121 - 1/44) > 13.4" | `code/REPORT.md` F1 | exact: 715028/53361 = 13.39982 | confirmed; comment corrected (the bound 8 n^2 holds: 13.3998 - 4.9349 = 8.465) |
| the comment on the second divisor sum skips the case of even n | `code/REPORT.md` F2 | read | accepted; comment completed |
| four mutants of the added lines survive `cargo test` (lower constant 8 -> 14; N -> N + 1 in the upper tail; C2 emptied; `s_min` 3 -> 2) | `code/REPORT.md` F3 | the verifier's raw output read; the counterexample for N -> N + 1 recomputed (0.0203 < 0.0244) | accepted; one test added, the four mutants re-applied by the producer (see `../LOG.md`) |
| the strip term E is summed over the M-smooth n only, the prose says "n <= 20000" | `code/REPORT.md` F4 | the loop of `cert_check_g.rs` read (`if m == 1`) | confirmed; recorded in `../RESULT.md`, section "After the cross-family reading". The frozen PREREG and ADDENDUM are not edited |
| usage string and "14 materials" do not know `z6alt` | `code/REPORT.md` F5 | grep | confirmed; corrected |
| wording of `RESULT.md` (radius 10^-8 not printed; "heights up to 1.7e4"; two slacks) | `proof/REPORT.md` 4.1 | read | recorded in `../RESULT.md`, same section |
| fragile disc radii in `E2/zeros.py` | `proof/REPORT.md` 5.1 | not checked by the producer | left as a note |

## Not covered by this reading
The 12 zeros of `E2/search_output.txt` (not re-certified); the full search and check at 3.65 (1 444 947 nodes, over
the verifier's time cap; its slacks and C2 bounds were recomputed); the centre values of the floor probes; the
literature. Everything changed after this reading (the complements of `PROPOSITION.md`, the new Rust test) is
producer text and code again: it has not been read by another family.
