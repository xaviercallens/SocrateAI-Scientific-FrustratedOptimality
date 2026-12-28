# XCHECK — counter-verification from round 10 of the Ramanujan autoresearch loop (27 Dec 2026; NO TIER set)

Five exact-arithmetic scripts written in another repository of the lab (the Ramanujan autoresearch loop, round 10,
hypotheses H110 to H143) that recompute quantities of this repository by other arithmetic and another tail bound.
They are copied here unchanged, with the frozen statements, and replayed here. Producer: Claude (Claude Code).
**Same model family as the producer of F32, F41 and F47**: this is a first filter, not a cross-family verification,
and the producer of these scripts had read `F32_dominance/RESULT.md` and `F41_diamond_dominance/RESULT.md` before
writing them. No tier is proposed for anything new; nothing in this repository is edited outside this folder
(except `SHA256SUMS`, regenerated).

## Replay

`bash run_all.sh` (Python 3 standard library only: `fractions` and integers; about one minute; no numpy, no Arb).
Outputs: `outputs/h*_output.json`, one JSON line each, with the controls inside. `TABLE.md` is generated from them
by `make_table.py`. The enclosures, the verdicts and the counts below are in `TABLE.md` or in an output file; the
formulas, the constants of the method and the perovskite coefficients are in the scripts' sources, and the values
quoted from F32 and F41 are in those folders (corrected after the cross-family review, finding D2).

## What was fixed before the runs

The statements `hypotheses/H*.md` were frozen in the other repository before any of these scripts ran; their sha256
are in `hypotheses/frozen_sha256.tsv`. The tag convention of this repository (`prereg/<id>`) was **not** used: the
freeze is a hash table in another repository, not a tag here. In the git history of that repository
the statements, the hash table, the scripts and the results arrive in one commit (2113f69), so the order cannot be
checked there. Float estimates made before the freeze are disclosed
in each hypothesis file. `SOURCE_SHA256.txt` lists the hashes of the copied scripts.

## What the scripts show

Notation: S(sigma) = (sum over the other shells of |a(n)| n^(-sigma)) / (first-shell term), n the squared norm in
the coordinates given in each script's docstring. S(sigma) < 1 is the first-shell dominance of F32 at sigma; S(sigma) > 1 says that the
dominance inequality is false at sigma (a statement about the method, not about zeros).

1. **F32, NaCl and col: confirmed** (`h116.py`). S_nacl(2.290) < 1 < S_nacl(2.289) and
   S_col(2.531) < 1 < S_col(2.530), by rational intervals (128 fractional bits) with a two-sided tail. The lower
   sides are new information of a modest kind: for these two materials the first-shell method cannot give a
   half-plane starting at 2.289 or at 2.530, whatever the tail bound.
2. **F32, tri3: the certified value can be lowered** (`h116.py`). S_tri3(1.955) < 1 < S_tri3(1.945). F32 certifies
   1.9635; here the exact absolute values of the coefficients are used
   (a_tri3 = (3 r'(n) - r_3(n))/2 with r' the representation numbers of the sublattice x + y + z = 0 mod 3) with a
   two-sided tail from class counts in balls.
3. **F32 and F41, CsCl, ZnS, diamond: certified values can be lowered** (`h117.py`). S_cscl(2.362) < 1 < S_cscl(2.361)
   and S_zns(2.196) < 1 < S_zns(2.195). F32/E2_exact has margins positive at 2.363 and 2.2065 and negative one grid
   step lower *with the cube-comparison tail*; the tail here is tighter. The value 2.196 agrees with the abscissa
   2.19553 that the cross-family verifier of F41 had found (`F41_diamond_dominance/RESULT.md`, addendum).
   ZnS and diamond have the same |a(n)|, so the same bound serves both.
4. **Leech, 13.412: confirmed** (`h130.py`). D(13.412) < 1 < D(13.411), with N(2m) = (65520/691)(sigma_11(m) - tau(m))
   and Deligne's bound |tau(m)| <= d(m) m^(11/2) <= 2 m^6 in the tail (a cited theorem, tier L, not re-proved).
5. **F47, ideal perovskite: the three site sums are combinations of two functions already studied** (`h115.py`).
   For n <= 400, in doubled coordinates: b_A = 6 a_col - 2 a_nacl, b_B = 12 a_col + 4 a_nacl,
   b_O = 2 a_col + 2 a_nacl (the same from the second oxygen site), and sum b_O(n) q^n = 4 theta_4(q)^2 theta_3(q^4) - 4.
   With charges (1, 5, -2) the relations fail (control). Reason: parity classes; elementary, and possibly in the
   Madelung literature (one web query, snippets only).
6. **The two-layer rule on exactly solvable sums** (`h123.py`). The rule tested is **rule A of F29** (first two
   non-zero shells, half-period shift when their signs are equal), not rule B (first shell and first later shell
   of opposite sign). On the kagome q = 0 order rule B takes the shells 1 and 4 and gives the right set; on the
   other two differing cases rule B was not evaluated (finding D4 of the review). Eleven sums whose Dirichlet series is
   N(p^(-s)) times a plain Euler product (identity checked for n <= 4096). The rule gives the exact set of heights
   of the zeros of the factor N for 8 of them and a different set for 3: the kagome q = 0 order (layers 1 and 3,
   factor at the prime 2), the order cos(2 pi (x + 2y)/5) of Z^2 (layers 1 and 2, factor at the prime 5), and the
   uncharged D4 (the sign of the second coefficient is not the sign of the factor). The table is in `TABLE.md`.
   This says when the rule is exact on solvable cases; it says nothing about NaCl, CsCl or the other functions
   where the rule is a heuristic.

## Not done, not shown

- **Coefficient formulas.** `h116.py` and `h117.py` do not enumerate charged points: they take |a(n)| from r_3(n)
  by closed formulas (parity classes; residues modulo 3). Those formulas are elementary, but they were compared
  with a direct enumeration only for n <= 400 (NaCl, col, tri3) and n <= 1200 (CsCl, ZnS), by other scripts of the
  same round (H110, H111, H114) that are not copied here. A verifier should re-derive them or enumerate.
- **The tail bound** (class counts in balls and partial summation, `round10_lib.tail3`) is producer code and has
  only the consistency check between two cut-offs printed in the outputs.
- **Definitions.** The charge functions were re-typed from this repository's definitions; that they are the same
  functions as `F32_dominance/E2_exact/coef.py` was not checked coefficient by coefficient by a script.
- **No zero is located or excluded** below the abscissas above; nothing here bears on sup Re rho.
- **No tier**, no article edit, no change to `RESULTS_LOG.md`, `VERIFICATION_REQUESTS.md` or any existing result.
  Whether F32 and F41 should quote the lower values is the owner's decision.
- One cross-family pass is done (section below); a re-check of the corrections made after it is owed.

## Cross-family verification (27 Dec 2026, after the first commit)

`verification_agy/REPORT.md`: Gemini (agy), verdict **accept_with_notes**. The verifier replayed the scripts,
re-enumerated the coefficients with its own code (python-flint) for n <= 160000 with no disagreement with the
closed formulas, confirmed the six `> 1` claims by partial sums alone and the six `< 1` claims with the tail, wrote
four mutants, and recomputed the perovskite sums and three rows of `h123.py`. Its four findings, each confirmed by
the producer with one command:

- **D1 (medium, open).** `h130.py` has no check of its tail at two cut-offs: a copy without the tail term exits 0
  with all controls passing. In `h116.py` and `h117.py` the consistency check calls the tail directly and not the
  final quantity. The scripts are kept as copied (their hashes are those of the other repository); the gap is not
  closed here. For this run the verifier's own partial sums and upper bounds cover it.
- **D2 (low).** The README said that every number was in `TABLE.md` or an output file; false for the formulas,
  the method constants and the perovskite coefficients. Sentence corrected above. `h117.py` does not test
  |a_diamond| = |a_zns|; the verifier did (n <= 160000).
- **D3 (low).** `TABLE.md` rounded enclosures to nearest. `make_table.py` now rounds outward.
- **D4 (information).** Rule A against rule B: item 6 corrected above.

The report is committed as written, except that the absolute path of the verifier's worktree is replaced by
`$WORKTREE` (the mutants need it restored to run) and the path of its Python interpreter by `$ARB_PYTHON`. The corrections above were made after the report and are
**not covered by it**. The report names its model "Gemini 4 Carbon (High)"; the command line asked for
"Gemini Carbon (High)".

## Files

`h115.py`, `h116.py`, `h117.py`, `h123.py`, `h130.py`: the scripts. `round5_lib.py`, `round6_lib.py`,
`round10_lib.py`: their libraries (series arithmetic, rational intervals, lattice helpers). `hypotheses/`: the frozen
statements with their result sections. `outputs/`: the replay of 27 Dec 2026 on this machine. `TABLE.md`,
`make_table.py`, `run_all.sh`, `SOURCE_SHA256.txt`. `verification_agy/`: the verifier's report, scripts, outputs and mutants.
