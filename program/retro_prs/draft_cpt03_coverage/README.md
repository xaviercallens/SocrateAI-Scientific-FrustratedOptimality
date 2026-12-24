# CP-T03: coverage and diversity of the sample used for M = 125 and M = 625

Supporting verification, not a theorem. It measures which triples `t` the loop of
`computations/CP-T03/check.js` visits, and adds a complete enumeration of that loop as a separate program.
`check.js` and `output.json` are not modified, and nothing here runs in CI.

- Base commit: `d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e`.
  Audited file: `computations/CP-T03/check.js`, git blob `0935298812f95424d2de3211532bff439eba15a7`
  (`coverage.mjs` stops if the blob differs).
- Author: Xavier Callens (SocrateAI Lab). AI assistance: Claude (Anthropic) wrote the scripts and this note.
- Licence: CC BY 4.0.
- Arithmetic: the coverage measures (part A of `coverage.mjs`) use BigInt. The assertion counts (part B) execute the
  lines of `check.js` themselves, hence in JavaScript `Number` as `check.js` does; without edits every value is an
  exact integer. The Rust program uses `i128` with `checked_*` operations, exact division and `overflow-checks = true`.

## What was measured

For M in {5, 25} `check.js` enumerates all M³ triples. For M in {125, 625} line 23 draws

    t_j = (17j² + 3j + 1, 13j² + 9j + 2, 31j + 7) mod M,   j = 0 .. 3199.

The three polynomials have integer coefficients, so `t_j` depends only on `j mod M`. `coverage.mjs` confirms
`t_j = t_{j mod M}` for all 3200 draws. The 3200 draws are therefore M distinct triples, each repeated.

| | M = 125 | M = 625 |
|---|---|---|
| draws | 3 200 | 3 200 |
| distinct triples | 125 of 1 953 125 | 625 of 244 140 625 |
| repetitions of each triple | 25 or 26 | 5 or 6 |
| distinct residues per coordinate | 53, 53, 125 | 261, 261, 625 |
| distinct values of `top(t, M)` | 125 of 15 625 | 625 of 390 625 |
| second coordinate divisible by 5 | never | never |
| triple (0, 0, 0) drawn | no | no |

The second coordinate is never divisible by 5 because 13j² + 9j + 2 = 3j² + 4j + 2 mod 5 has no root mod 5.
The 5-adic valuations of the first and third coordinates take every possible value, including zero residues
(`coverage.json`, key `valuation5_of_coordinates`).

Each assertion of the loop over `t` ("monic target", "grade", "top precision", "unit precision",
"transfer monomial") is called 3 200 to 64 000 times for M in {125, 625}, on 125 and 625 distinct triples
respectively. Every call returns true, as in the original run.

## Controls

All of these come from `coverage.json`, which `coverage.mjs` writes.

1. **Same sample at M = 25, where the full answer is known.** The quadratic sample gives 25 distinct triples; every
   assertion is true. Two assertions are reached only by the enumeration branch ("fiber component count",
   "exact top branch fiber") and one only by the sample branch ("fiber lift").
2. **3 200 copies of the triple (0, 0, 0).** Every assertion is true and the call counts are identical to those of
   the original run, with one distinct case per modulus. The call counts alone therefore do not distinguish the
   two samples; the distinct-case counts above do.
3. **Sensitivity to the single edits of the CP-T03 mutation audit** (`research/independent/cp-t03-mutation-and-exactness-audit`).
   Eight of the fifteen edits are in the sampled block (lines 3–57); the other seven concern assertions that do not
   depend on the sample. Of the eight, two change the valuation relation, which is tested once and not per triple,
   and one is in the branch `M <= 25`, not reached at M = 125 or 625. For the remaining five `coverage.json` gives the
   number of distinct triples on which an assertion changes. Four are seen on 124 or 125 of the 125 triples at M = 125.
   The fifth, `top()` with `a` and `b` exchanged, needs care: "grade" changes on 100 of 125 triples, but
   "monic target" changes on 1 of 125 (130 of 625 at M = 625), and that figure is a rounding effect. With this
   edit `carry()` divides numbers that are not multiples of M (on 100 of 125 triples, 600 of 625); the left side of
   "monic target" then equals the right side in exact arithmetic whatever `top()` returns, and differs only where
   the `Number` division rounds. So "monic target" does not test `top()`; with exact integer division it would
   instead stop on those 100 (600) triples.
4. **Two comparison samples.** A full-period generator (3 200 distinct triples) and a stratified grid (13³ = 2 197
   triples at M = 125, 14³ = 2 744 at M = 625): every assertion is true on both.

## Complete enumeration of the loop over `t` (Rust)

`rust/src/main.rs` is a port of lines 15–40 of `check.js` (the loop over `t` and what it needs). It has no
dependency. It was validated before use:

- on M = 5 and M = 25 (complete) and on the sample for M = 125 and 625, its call counts per assertion and the
  constants `a`, `b` equal those of `check.js` as recorded by `coverage.mjs`;
- three declared edits of the port (argument 4) are detected on M = 25: 15 000, 15 000 and 15 625 triples fail,
  the same counts as for the corresponding edits of `check.js`. The program exits with status 1 in that case.

| run | triples | failed calls | time |
|---|---|---|---|
| complete, M = 125 | 1 953 125 | 0 | about 20 s on 1 thread |
| complete, M = 625 | 244 140 625 | 0 | about 28 min on 2 threads |

Raw outputs: `rust_runs.txt`. Toolchain: rustc 1.97.1, x86_64 Linux.

## What this does not establish

- It says nothing about the mathematics that `check.js` supports. It only describes which inputs the loop sees and
  what the same assertions return on all inputs.
- The Rust program is a second implementation of five assertions, not of the whole of `check.js`. The fibre
  assertions and everything after line 57 are outside it.
- "monic target" holds for every integer triple by the definition of `carry()`, and "grade" is a linear congruence
  given the relation of line 17. The cross-family review argues that the three other assertions also hold for every
  triple when L divides M. The complete enumeration is therefore a check of the implementation on every input, not
  new mathematical information. The same review notes that "transfer monomial" multiplies both sides of
  "unit precision" by the same factor, so an edit of that factor alone is not seen (its own edit of this kind
  passes in the Rust port).
- The sensitivity counts concern eight particular edits. They are not a measure of all possible changes.
- Both programs were written with AI assistance. A model of another family (Gemini) replayed the outputs, recomputed
  the table and the M = 125 enumeration with its own Python code, and found four inaccuracies in an earlier version
  of this note, corrected here. No person has reviewed them.

## Proposal

If a wider sample is wanted for M in {125, 625}, line 23 could draw 3 200 distinct triples (a full-period generator
does this at the same cost), or the note above could be cited for the complete enumeration; this directory
changes nothing in `check.js`.

## Reproduce

    node research/independent/cp-t03-sample-coverage/coverage.mjs > research/independent/cp-t03-sample-coverage/coverage.json

Node v22.22.1, about one minute on one core, exit status 0 when every expected outcome holds. Then
`sha256sum -c SHA256SUMS` in this directory. For the enumeration:

    cd research/independent/cp-t03-sample-coverage/rust && cargo build --release
    ./target/release/cpt03_tloop full 125 1        # full|sample  M  threads  [edit 1..3]
