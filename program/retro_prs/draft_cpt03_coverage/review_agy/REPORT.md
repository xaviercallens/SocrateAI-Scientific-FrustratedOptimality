# Independent Cross-Model Verification Report: `research/independent/cp-t03-sample-coverage/`

- **Verifier model family**: Gemini Carbon (High) (Google DeepMind) — distinct model family from the declared producer assistant (Claude, Anthropic).
- **Checkout audited**: `CHECKOUT` (detached `HEAD` at `a6763b32bfe1f589654d7c753b2879af7256f46c`; parent / base commit `d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e`).
- **Audited target checker**: `computations/CP-T03/check.js`, git blob `0935298812f95424d2de3211532bff439eba15a7` (verified unmodified; baseline output matches `computations/CP-T03/output.json` byte for byte).
- **Environment**: `x86_64` Linux, Node `v22.22.1`, `rustc 1.97.1 (8bab26f4f 2026-07-14)`, `cargo 1.97.1`, `Python 3.14.4`. All jobs executed serially (`one job at a time`), `taskset -c 0-3 nice -n 19`, each well under the 8-minute limit. Zero files in the repository checkout were modified or created.
- **Tier status**: Supporting verification audit only. No claim tier is promoted.

---

## Executive Verdict

**VERDICT: NUMERICAL COMPUTATIONS & REPLAYS CONFIRMED; REVISION REQUESTED ON `README.md` BEFORE UPSTREAM SUBMISSION (3 prose/documentation findings, 0 hash or replay mismatches).**

Every cryptographic digest in `SHA256SUMS`, the byte-for-byte replay of `coverage.mjs` (`34,562` bytes), every number in the `M = 125` and `M = 625` sample coverage table, the faithfulness of the five textual hooks in `coverage.mjs` and of the Rust port `rust/src/main.rs`, the byte-for-byte replay of all eight short runs in `rust_runs.txt`, and an independent pure-integer Python exhaustive enumeration of `M = 5`, `M = 25`, and `M = 125` (`1,953,125` triples across all five `t`-loop assertions) **passed without discrepancy**.

However, adversarial line-by-line inspection of `README.md` against `coverage.mjs` and `coverage.json` refuted **two factual prose statements** in `README.md` and identified **two material omissions** in `"What this does not establish"`:

1. **`[F1 — Factual error in README.md line 12]` False `"BigInt in coverage.mjs ... No floating point"` claim, masking an IEEE-754 floating-point round-off count highlighted in Control 3 (lines 55–57).**
   `README.md` line 12 states: *"Arithmetic: BigInt in `coverage.mjs`; `i128` with `checked_*` operations and `overflow-checks = true` in the Rust program. No floating point."*
   In fact, only Part A of `coverage.mjs` (`measure()` and `lcg()`) uses `BigInt`. `quadSample()` (lines 15–17) and **all of Part B (`survey()`, lines 59–76)** execute `check.js` lines 3–57 in JavaScript `Number` (**IEEE-754 binary64 floating point**). On unmutated runs all intermediate values happen to be exact integers below $2^{53}$. However, on the PR #76 mutation highlighted in `README.md` Control 3 (*"with `top()` using `a` and `b` exchanged, 'monic target' changes on 1 of the 125 distinct triples at M = 125 (130 of 625 at M = 625)"*), `carry(t, M)` divides non-multiples of $M$ using IEEE-754 `/`. Over exact $\mathbb{Q}$, `M * (-(t_0 + a t_2 - B_0)/M) + t_0 + a t_2 = B_0` cancels algebraically so `"monic target"` fails on **0 of 125** and **0 of 625** triples; under exact integer division requiring `rem == 0` (as in `rust/src/main.rs` `exact()`), `"monic target"` fails on **100 of 125** (`M = 125`) and **600 of 625** (`M = 625`) distinct triples. The reported **`1 of 125`** (specifically `t = [90, 37, 34]`, where IEEE-754 yields `76.99999999999955 !== 77`) and **`130 of 625`** (as well as `"unit precision"` / `"transfer monomial"` **`30 of 125`** and **`489 of 625`**) are **100% IEEE-754 binary64 floating-point round-off counts** of `check.js`'s `Number` runtime.
2. **`[F2 — Factual error in README.md line 58]` Comparison samples are not `"of the same size"`.**
   `README.md` Control 4 (line 58) states: *"Two comparison samples of the same size. A full-period generator (3 200 distinct triples) and a stratified grid: every assertion is true on both."*
   In `coverage.json` (lines 1505 and 1599), `stratified_grid` draws **`2,197` triples** ($13^3$) at `M = 125` and **`2,744` triples** ($14^3$) at `M = 625` — neither equal to `3,200` nor equal between the two moduli.
3. **`[F3 — Imprecision in README.md Control 3, lines 54–56]` In-block edit counts at `M = 125`.**
   `README.md` states: *"Eight of the fifteen edits are in the sampled block (lines 3–57)... For each in-block edit `coverage.json` gives the number of distinct triples on which an assertion changes. Most edits are seen on 124 or 125 of the 125 triples."*
   In `coverage.json` (`sensitivity_of_the_PR76_edits`, lines 818–980), **three** of the eight in-block edits do **not** report a per-triple count (`valuation relation 10->11` and `-2->-3` report `"fails (not per triple)"` before `ts` is used, and `fiber count M*M*L -> M*M*L+1` lies inside `if (M <= 25)` so it is never reached at `M = 125` or `M = 625`). Only **5** of the 8 in-block edits have per-triple counts at `M = 125`, and **4 of 8** (half of the eight in-block edits, or 4 of the 5 per-triple edits) are seen on 124 or 125 of the 125 triples.
4. **`[F4 — Incomplete limitation in README.md lines 87–88]` All five `t`-loop assertions (not only `"monic target"` and `"grade"`) are universal identities in `t`, and `"transfer monomial"` is blind to symmetric exponent edits.**
   `README.md` `"What this does not establish"` bullet 3 states: *"Given the valuation relation of line 17, 'monic target' and 'grade' are polynomial identities in `t`. For them the complete enumeration is mainly a check of the implementation on every input, not new information."*
   In fact: (i) `"monic target"` holds identically for all $t \in \mathbb{Z}^3$ by Euclidean division *without* line 17 (and involves $\bmod M$ and $\lfloor \cdot / M \rfloor$, so over $\mathbb{Z}$ it is a Euclidean-division identity rather than a polynomial identity, while `"grade"` is a linear congruence modulo $M$ given line 17); (ii) **`"top precision"`, `"unit precision"`, and `"transfer monomial"` also hold identically for all $t \in \mathbb{Z}^3$ whenever $L \mid M$** (again by Euclidean division, independent of line 17), so complete enumeration gives no new mathematical information on *any* of the five assertions — it checks the implementation on all five alike; and (iii) `"transfer monomial"` in both `check.js` and `main.rs` merely tests `scale(X, -j) == scale(Y, -j)` immediately after `"unit precision"` tests `X == Y`, so any symmetric mutation of the exponent `-j` (confirmed by our surviving Mutant `104`, `-j -> +j` on both sides) is undetectable on every input.

---

## Verdict Table

| Item / Task | Scope Checked | Result | Evidence in `OUT` |
|---|---|---|---|
| **git isolation & diff** | Commit `a6763b32` vs base `d743baab`; `check.js` blob `09352988...a15a7` untouched | **PASS** | `env_and_git.log`, `git_diff_audit.log`, `check_js_baseline.json` |
| **Task 1a: `SHA256SUMS`** | All 8 listed files in `research/independent/cp-t03-sample-coverage/` (covers every file except `SHA256SUMS` itself) | **PASS** (8/8 `OK`) | `sha256sums_check.log` |
| **Task 1b: `coverage.mjs` replay** | `node coverage.mjs > OUT/coverage_replay.json` (`50.89 s` real, exit `0`) compared byte-for-byte against `coverage.json` | **PASS** (`34,562` B, identical SHA-256 `ea2df700...298a`) | `coverage_replay.json`, `coverage_compare.log` |
| **Task 2: Independent Python sample recomputation** | Pure-`int` Python (AST-checked zero floats / zero `/`), written before reading `coverage.mjs` or `main.rs`, for `M = 125` and `M = 625` (plus `M = 25` control) | **PASS** (every table entry, multiplicity, residue count, `top(t,M)` count, periodicity, `(0,0,0)` absence, `5 ∤ t_1`, and $v_5$ histogram matches) | `independent_verify.py`, `independent_verify.json` |
| **Task 3a: `coverage.mjs` 5 textual hooks** | Anchor counts `(1, 1, 2, 3, 1)`, variable hygiene, control flow, and comparison of summed call counts with `computations/CP-T03/output.json` | **PASS** (hooks do not alter what `check.js` computes; `REC` replaces `throw` intentionally for failure counting) | `coverage.mjs`, `audit_readme_and_ieee754.json` |
| **Task 3b: Count artefacts & arithmetic** | Audit of `distinct_cases` keying (`CTX.t` only) and `top() swaps a and b` sensitivity counts | **NOTE / FINDING F1** (counts faithfully reflect `check.js` in JS `Number`, refuting README's `"BigInt ... No floating point"` claim) | `audit_readme_and_ieee754.py`, `audit_readme_and_ieee754.json` |
| **Task 4a: Rust port faithfulness (`main.rs`)** | Line-by-line audit vs `check.js` lines 4, 6, 15–40 (`i128`, `checked_*`, `overflow-checks = true`) | **PASS** (identical on all valid integer divisions; stricter via `exact() -> Option` when division is non-integral) | `rust_build.log` |
| **Task 4b: Rust build & 8 short runs** | `cargo build --release --locked --offline` and all 8 runs of `rust_runs.txt` except `full 625` | **PASS** (byte-for-byte identical to lines 1–24 of `rust_runs.txt`; `full 125 1` took `21.62 s` at `nice -n 19`) | `rust_short_runs_replay.txt`, `rust_short_runs_compare.log`, `rust_short_runs_timing.log` |
| **Task 4c: Verifier-authored Rust mutants** | 4 new mutants (`101..104`) in `OUT/rust_mutants/src/main.rs` | **PASS (with 2 structural survivals explained)** (`101` & `103` detected on `M=25`; `102` survives `M<=25` since `a==b mod 25` and detected on `M=125,625`; `104` survives everywhere due to symmetric `scale(_, -j)` in `check.js`) | `rust_mutants/src/main.rs`, `rust_custom_mutants.log` |
| **Task 4d: Independent Python full enumeration** | Pure-`int` Python exhaustive enumeration of `M = 5` (`125`), `M = 25` (`15,625`), and **`M = 125` (`1,953,125` triples)** across **all 5** `t`-loop assertions (+ fibre assertions for `M <= 25`) | **PASS** (`0` failures across all `50,781,250` assertion calls at `M = 125` in `79.5 s`) | `independent_verify.py`, `independent_verify.json` |
| **Task 5: `README.md` line-by-line & completeness** | Every sentence describing an output checked against `coverage.json` / `rust_runs.txt`; tone & `"What this does not establish"` audited | **FAIL / REVISION NEEDED** (tone is properly measured, all table numbers match, but **F1, F2, F3, F4** require prose fixes) | Section 5 below, `audit_readme_and_ieee754.json` |
| **Task 6: Unverified scope disclosure** | Explicit enumeration of what this verification pass did **not** check | **DOCUMENTED** | Section 6 below |

---

## Detailed Task Results

### Task 1: `SHA256SUMS` and Byte-for-Byte Replay of `coverage.mjs`

1. **File inventory & SHA-256 verification**:
   `find research/independent/cp-t03-sample-coverage -type f` lists exactly 9 files: `SHA256SUMS` plus the 8 files recorded in `SHA256SUMS` (`.gitignore`, `README.md`, `coverage.json`, `coverage.mjs`, `rust/Cargo.lock`, `rust/Cargo.toml`, `rust/src/main.rs`, `rust_runs.txt`). Running `sha256sum -c SHA256SUMS` verified all 8 entries (`OK`; log: `OUT/sha256sums_check.log`).
2. **Git isolation check**:
   `git diff --name-status d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e..a6763b32bfe1f589654d7c753b2879af7256f46c` confirms commit `a6763b32` adds only those 9 files and modifies zero existing repository files. Running `node computations/CP-T03/check.js` matches `computations/CP-T03/output.json` identically (`OUT/check_js_baseline.json`).
3. **Byte-for-byte replay**:
   Running `taskset -c 0-3 nice -n 19 node research/independent/cp-t03-sample-coverage/coverage.mjs > OUT/coverage_replay.json` completed in `50.89 s` wall time (`74.88 s` user, `1.45 s` sys), exited with code `0`, and produced `34,562` bytes with SHA-256 `ea2df700756e8ff75ad8cdd00dc039bbcbc6ee8021be52b29407a257ab5c298a` — **byte-for-byte identical** (`cmp -s`) to `coverage.json` (`OUT/coverage_compare.log`).

---

### Task 2: Independent Pure-Integer Python Recomputation of the Line-23 Sample

Before reading `coverage.mjs` or `rust/src/main.rs`, we wrote `OUT/independent_verify.py` directly from `computations/CP-T03/check.js` lines 3–41. The script includes an AST self-audit (`assert_no_floats_in_self()`) confirming that its source contains zero `float` constants, zero `float()` calls, and zero `/` (`ast.Div`) operators, and uses `time.monotonic_ns()` so no float is instantiated even for timing.

For `j = 0 .. 3199` and `t_j = ((17 j^2 + 3 j + 1) mod M, (13 j^2 + 9 j + 2) mod M, (31 j + 7) mod M)`:

| Metric | `M = 125` (Independent Python) | `M = 125` (`README.md`) | `M = 625` (Independent Python) | `M = 625` (`README.md`) | Match? |
|---|---|---|---|---|---|
| Constants `(a, b)` | `(118, 18)` | `coverage.json`: `"118", "18"` | `(243, 18)` | `coverage.json`: `"243", "18"` | **Exact** |
| Total draws | `3,200` | `3 200` | `3,200` | `3 200` | **Exact** |
| Distinct triples (of $M^3$) | `125` of `1,953,125` | `125 of 1 953 125` | `625` of `244,140,625` | `625 of 244 140 625` | **Exact** |
| Multiplicities (exact histogram) | `25` ($\times 50$), `26` ($\times 75$) | `25 or 26` | `5` ($\times 550$), `6` ($\times 75$) | `5 or 6` | **Exact** |
| Distinct residues per coordinate | `[53, 53, 125]` | `53, 53, 125` | `[261, 261, 625]` | `261, 261, 625` | **Exact** |
| Distinct values of `top(t, M)` (of $M^2$) | `125` of `15,625` | `125 of 15 625` | `625` of `390,625` | `625 of 390 625` | **Exact** |
| Periodicity `t_j == t_{j mod M}` ($\forall j < 3200$) | `True` (minimal period `125`) | confirmed | `True` (minimal period `625`) | confirmed | **Exact** |
| Second coordinate divisible by 5 | `0` draws (`never`; $\bmod 5 \in \{1,2,4\}$) | `never` | `0` draws (`never`; $\bmod 5 \in \{1,2,4\}$) | `never` | **Exact** |
| Triple `(0, 0, 0)` drawn | `False` (`no`) | `no` | `False` (`no`) | `no` | **Exact** |

The 5-adic valuation distributions on distinct triples also matched `coverage.json` (`valuation5_of_coordinates`) identically:
- `M = 125`: coord 0 has `{v5=0: 75, v5=1: 40, v5=2: 8, zero: 2}`; coord 1 has `{v5=0: 125}`; coord 2 has `{v5=0: 100, v5=1: 20, v5=2: 4, zero: 1}`.
- `M = 625`: coord 0 has `{v5=0: 375, v5=1: 200, v5=2: 40, v5=3: 8, zero: 2}`; coord 1 has `{v5=0: 625}`; coord 2 has `{v5=0: 500, v5=1: 100, v5=2: 20, v5=3: 4, zero: 1}`.

---

### Task 3: Audit of `coverage.mjs` Hooks, Instrumentation, and Arithmetic

#### 3.1 Faithfulness of the five textual hooks (`coverage.mjs` lines 59–76)

`survey(MS, FULL, SAMPLE, edit)` extracts lines 3–57 of `check.js` (`src.slice(2, 57)`) after verifying the SHA-1 git blob of `check.js` and boundary markers on lines 3, 14, 23, and 58, then applies five exact-count-checked textual substitutions:

1. `const ok=(x,m)=>{if(!x)throw Error(m||"check")};` $\to$ `const ok=(x,m)=>REC(x,m);` (count `1`, line 3):
   - On passing runs (`base`, `pos`, `zero`, `lcg`, `strat`), `x` is always `true`; `check.js` never uses `ok()`'s return value, so execution and computed values are **100% identical** to `check.js`. Summing `assertions_original_run` call counts across `M in {5, 25, 125, 625}` reproduces `computations/CP-T03/output.json` to the exact integer (`relation = 4`, `monic = 22,150`, `grading = 22,150`, `precision = 75,925`, `trace = 303,700`, `branchCounts = 94,485`).
   - On mutated runs (`edit != null`), `REC` intentionally records failures instead of throwing on the first failure (documented in `coverage.mjs` line 5) so that all failing triples across `M` can be counted. Because none of the 8 in-block edits mutates cross-iteration state, continuing past a failed assertion does not corrupt subsequent iterations.
2. `for(const M of [5,25,125,625]){` $\to$ `for(const M of MS){CTX.M=M;` (count `1`, line 14): faithful when `MS = [5, 25, 125, 625]`; no identifier collision.
3. `for(const t of ts){` $\to$ `for(const t of ts){CTX.t=t;` (count `2`, lines 24 and 31): captures the active triple `t` in both `t`-loops. After line 41, `CTX.t` retains the last element of `ts`, which does not leak into non-`t`-loop assertions because `REC` checks `T_LOOP.includes(m)` before reading `CTX.t`.
4. `if(M<=25)` $\to$ `if(FULL(M))` (count `3`, lines 22, 40, 42): faithful when `FULL = asChecker` (`M <= 25`); cleanly switches all three branch points in Control 1 (`FULL = () => false` at `M = 25`).
5. `LINE23` $\to$ `else ts=SAMPLE(M);` (count `1`, line 23): when `SAMPLE = quadSample`, `quadSample` executes a verified literal copy of line 23 with `modN` identical to line 4 and returns a fresh array `ts` (which `check.js` never mutates).

**Conclusion on hooks**: All five hooks are faithful; on the unmutated run (`base`) they do not alter anything `check.js` computes.

#### 3.2 Granularity and IEEE-754 floating-point behaviour in reported counts

Two subtleties in `coverage.mjs`'s reported counts must be noted:

1. **`distinct_cases` records distinct outer triples `t`, not distinct `(t, L)` or `(t, L, j)` assertion inputs.**
   In `REC` (line 69), `key = String(CTX.t)` ignores the inner loop variables `L` and `j`. Consequently, in `assertions_original_run`, `"top precision"` (`12,800` calls at `M = 125`), `"unit precision"` (`12,800` calls), and `"transfer monomial"` (`51,200` calls) all report `"distinct_cases": 125` (the count of distinct `t`, which `README.md` accurately describes as *"on 125 and 625 distinct triples respectively"*). Note also that in `check.js` line 36, `j` ranges over `[0, min(L-1,1), min(L-1,2), L-1]`, which is `[0, 0, 0, 0]` at `L = 1` and starts with `0` at every `L >= 5`; thus `7/16` (`43.75%`) of `"transfer monomial"` calls at `M = 125` and `8/20` (`40%`) at `M = 625` multiply both sides by `-0`, collapsing to `[-0, -0, -0] === [-0, -0, -0]`.
2. **Part B executes in IEEE-754 binary64 `Number`, not `BigInt` (`Finding F1`).**
   As verified computationally by `OUT/audit_readme_and_ieee754.py` (`OUT/audit_readme_and_ieee754.json`), when `top()` swaps `a` and `b` (`EDITS[4]`), `carry(t, N)` in `check.js` line 19 still uses unswapped `(a, b)` and computes `(t[0] + a*t[2] - B[0]) / N` in IEEE-754 binary64 floating point. Because `"monic target"` multiplies `c(t, M)` back by `M` (`-h[0] * M + t[0] + a*t[2]`), and `"unit precision"` multiplies `c(t, M)` by `g = M / L`, the unswapped `t[0] + a*t[2]` terms **cancel identically over exact $\mathbb{Q}$**:
   - Over exact $\mathbb{Q}$: `"monic target"` fails on **`0 / 125`** (`M = 125`) and **`0 / 625`** (`M = 625`) distinct triples; `"unit precision"` fails on **`0 / 125`** and **`0 / 625`**.
   - Under exact integer division requiring `rem == 0` (`rust/src/main.rs` Mutant `102`): `"monic target"` and `"unit precision"` fail on **`100 / 125`** (`M = 125`) and **`600 / 625`** (`M = 625`) distinct triples (every triple with $(a - b) t_2 \not\equiv 0 \pmod M$).
   - Under IEEE-754 binary64 (`check.js` / `coverage.mjs` Part B): `"monic target"` fails on **`1 / 125`** (`t = [90, 37, 34]`, where `lhs[0] = 76.99999999999955 != 77`) and **`130 / 625`**, while `"unit precision"` and `"transfer monomial"` fail on **`30 / 125`** and **`489 / 625`** — matching `coverage.json` lines 912–923 to the exact integer.
   Thus, those counts are **not** an artefact of the *hooks* (uninstrumented `check.js` uses the same IEEE-754 `Number` operations), **but** they are pure IEEE-754 round-off counts, refuting `README.md` line 12's statement *"BigInt in `coverage.mjs` ... No floating point"*.

---

### Task 4: Audit of `rust/src/main.rs`, Short-Run Replay, Custom Mutants, and Independent Python Enumeration

#### 4.1 Faithfulness of `rust/src/main.rs` vs `check.js` lines 15–40

Line-by-line comparison confirms that `rust/src/main.rs` is an accurate port of `check.js` lines 4, 6, and 15–40:
- Every arithmetic operation uses `i128::checked_{add,sub,mul,div,rem}` with `expect`/`unwrap`, and `Cargo.toml` sets `overflow-checks = true` in `[profile.release]`. Maximum intermediate magnitude at `M = 625` is bounded by $< 10^9 \ll 2^{127} - 1$.
- `md(a, n)` matches `((a % n) + n) % n` for all $n > 0$; `inv(286, m)` and line 17's valuation relation `(10*a + 4*b - 2) mod M == 0` match lines 6, 15, and 17.
- All five assertions in `one()` (lines 48–74) and the `sample` generator (lines 83–86) match `check.js` lines 18–40.
- **Intentional strengthening**: `exact(a, n)` returns `Option<i128>` (`None` when `a % n != 0`), so any mutation that produces a non-integer quotient in `carry` or `u` is caught deterministically as `None` instead of silently passing via floating-point cancellation. (Minor CLI note: `mode != "sample"` defaults to `full` without rejecting unknown mode strings, and `threads = 0` would spawn 0 workers and exit `0`; all documented invocations use `full|sample` and `threads >= 1`.)

#### 4.2 Build and replay of the 8 short runs of `rust_runs.txt`

Built with `CARGO_TARGET_DIR=$OUT/rust_target cargo build --release --locked --offline` (`3.20 s`, zero files touched in checkout) and re-ran all 8 short commands in `rust_runs.txt` (`full 5 1`, `full 25 1`, `sample 125 1`, `sample 625 1`, `full 125 1`, `full 25 1 1`, `full 25 1 2`, `full 25 1 3`; skipping `full 625 2` as instructed).
- `cmp -s` against lines 1–24 of `rust_runs.txt`: **`IDENTICAL_BYTE_FOR_BYTE`** (`OUT/rust_short_runs_compare.log`).
- `cpt03_tloop full 125 1` completed in `21.62 s` wall time at `nice -n 19` (`README.md`: *"about 20 s on 1 thread"*).

#### 4.3 Four verifier-authored mutants in `OUT/rust_mutants/src/main.rs`

We copied `rust/` to `OUT/rust_mutants/` and added four new mutants (`101..104`; raw log in `OUT/rust_custom_mutants.log`):

| Mutant ID | Modification in `OUT/rust_mutants/src/main.rs` | Run(s) | Detected? | Exact Result & Explanation |
|---|---|---|---|---|
| **`101`** | Perturb `bl = top(s, L)` first entry by `+1 mod L` (tests `"top precision"`, which built-in mutants `1..3` never fail) | `full 25 1 101` | **YES (`exit=1`)** | `"top precision"` fails `31,250 / 46,875` calls (all `15,625` triples at `L = 5, 25`; `L = 1` has `+1 mod 1 == 0`); `"unit precision"` fails `31,250`; `"transfer monomial"` fails `125,000`. |
| **`102`** | `top()` swaps `self.a` and `self.b` (ports PR #76 edit 5 to Rust) | `full 25 1 102` | **NO at `M=25` (`exit=0`)** | **Mathematically equivalent mutant at `M | 25`**: `-502 ≡ -477 (mod 25)` implies `a = b = 3` at `M = 5` and `a = b = 18` at `M = 25`, so swapping `a, b` is a no-op for `M <= 25`. |
| **`102`** | Same (`top()` swaps `self.a` and `self.b`) | `sample 125 1 102`, `sample 625 1 102` | **YES at `M=125, 625` (`exit=1`)** | At `M = 125` (`a=118, b=18`), `"monic target"` fails `2,560 / 3,200` draws (**`100 / 125` distinct triples**, vs `1 / 125` in IEEE-754 JS); at `M = 625` (`a=243, b=18`), fails `3,072 / 3,200` draws (**`600 / 625` distinct triples**, vs `130 / 625` in IEEE-754 JS). |
| **`103`** | Asymmetric sign drop in `"transfer monomial"`: `scale(x, -j) == scale(y, j)` | `full 25 1 103` | **YES (`exit=1`)** | `"monic target"`, `"grade"`, `"top precision"`, `"unit precision"` all have `0` failures; `"transfer monomial"` alone fails `91,500 / 187,500` calls, proving isolated `"transfer monomial"` failures trigger `exit=1`. |
| **`104`** | Symmetric exponent sign drop in `"transfer monomial"`: `scale(x, j) == scale(y, j)` (replaces `-j` by `+j` on both sides, analogous to `check.js` lines 36–37) | `full 25 1 104`, `sample 125 1 104`, `sample 625 1 104` | **NO — SURVIVES ALL `M` (`exit=0`)** | **Inherent limitation of `check.js` lines 36–38 (faithfully ported)**: `"unit precision"` already checks `x == y` (which holds identically for all $t$). Applying *any* function symmetrically to `x` and `y` (`j * x == j * y`) always holds whenever `x == y`. |

#### 4.4 Independent pure-integer Python full enumeration (`M = 5`, `M = 25`, and `M = 125`)

`OUT/independent_verify.py` exhaustively enumerated **all five** `t`-loop assertions (`"monic target"`, `"grade"`, `"top precision"`, `"unit precision"`, `"transfer monomial"`) in pure Python `int` arithmetic (plus `"fiber component count"` and `"exact top branch fiber"` for `M <= 25`):
- **`M = 5`** (`125` triples, `2 ms`): `125 / 125 / 250 / 250 / 1,000` calls, **`0` failures**; fibre component counts `25` (`L=1`) and `125` (`L=5`), `0` bad fibres.
- **`M = 25`** (`15,625` triples, `558 ms`): `15,625 / 15,625 / 46,875 / 46,875 / 187,500` calls, **`0` failures**; fibre component counts `625` (`L=1`), `3,125` (`L=5`), `15,625` (`L=25`), `0` bad fibres.
- **`M = 125`** (`1,953,125` triples, `79.5 s`): `1,953,125 / 1,953,125 / 7,812,500 / 7,812,500 / 31,250,000` calls (`50,781,250` total assertion checks), **`0` failures** — independently confirming `cpt03_tloop full 125 1` from a second language and runtime.

---

### Task 5: Line-by-Line Audit of `README.md` Against Outputs

Every output-describing statement in `README.md` was checked against `coverage.json`, `rust_runs.txt`, `coverage.mjs`, `rust/src/main.rs`, and git metadata:

- **Lines 3–11 (Framing, base commit, blob hash, attribution, licence)**: Accurate and appropriately measured (*"Supporting verification, not a theorem"*). Base commit `d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e` and `check.js` blob `0935298812f95424d2de3211532bff439eba15a7` match git exactly.
- **Lines 12–13 (Arithmetic claim)**: **REFUTED (`Finding F1`)** — `coverage.mjs` uses `BigInt` only in Part A (`measure()`, `lcg()`); `quadSample()` and all of Part B (`survey()`) run in JavaScript IEEE-754 `Number` floating point.
- **Lines 17–41 (`What was measured`, sample formula, periodicity, 7-row table, `mod 5` quadratic proof, `valuation5_of_coordinates`, call-count range `3 200 to 64 000`)**: **ALL VERIFIED** line by line against `coverage.json` and independent Python recomputation. (Minor mathematical remark on lines 21–22: integer coefficients imply period *dividing* $M$, hence $\le M$ distinct triples; exact equality to $M$ follows because the third coordinate $31 j + 7 \bmod M$ has $\gcd(31, 5) = 1$, which `coverage.json` confirms.)
- **Lines 47–49 (Control 1, `M = 25` quadratic sample)**: **VERIFIED** (`25` distinct triples, `all_true: true`, `"fiber component count"` and `"exact top branch fiber"` only in full enumeration, `"fiber lift"` only in sample branch).
- **Lines 50–52 (Control 2, `3 200` copies of `(0, 0, 0)`)**: **VERIFIED** (`all_true: true`, `calls_identical_to_original_run: true`, `distinct_cases_M125_M625: [1, 1]`; minor note: `"one distinct case per modulus"` applies to the two sampled moduli `M = 125, 625`, whereas `M = 5, 25` retain full enumeration of `125` and `15,625` cases).
- **Lines 53–57 (Control 3, PR #76 edits sensitivity)**: **PARTIALLY INACCURATE (`Findings F1 & F3`)**:
  - `8` in-block and `7` out-of-block edits (`15` total) matches `coverage.json`.
  - However (`F3`), 3 of the 8 in-block edits do **not** have per-triple counts in `coverage.json` (2 fail line 17 `"not per triple"`; 1 is inside `if (M <= 25)` and never runs at `M = 125, 625`), so only `4` of the `8` in-block edits (`4` of the `5` per-triple edits) report `124` or `125` of `125` triples.
  - The quoted counts for `top() swaps a and b` (`1 of 125` at `M = 125`, `130 of 625` at `M = 625` for `"monic target"`, and `100 of 125` for `"grade"`) match `coverage.json` verbatim, but (`F1`) the `"monic target"` counts `1/125` and `130/625` are IEEE-754 floating-point round-off artefacts in `check.js`, left unexplained in `README.md`.
- **Lines 58–59 (Control 4, two comparison samples)**: **REFUTED (`Finding F2`)** — `full_period_lcg_A39596_C12347_seed2026` has `3,200` draws, whereas `stratified_grid` has **`2,197` draws** at `M = 125` and **`2,744` draws** at `M = 625`, not *"the same size"*. (`all_assertions_true: true` on both is verified.)
- **Lines 64–80 (Rust port validation, mutant counts `15 000, 15 000 and 15 625`, `M = 125` and `M = 625` table, toolchain)**: **VERIFIED** against `rust_runs.txt` and `coverage.json` (except `full 625 2` runtime/execution, which was not re-run per instructions; minor note: `rust_runs.txt` prints failed *call* counts per assertion rather than failed *triple* counts, which coincide on `"grade"` and `"monic target"` where 1 call = 1 triple on `full 25`).
- **Lines 82–92 (`What this does not establish`)**: Properly disclaimers mathematical truth, coverage outside the 5 assertions, limited 8-edit mutation scope, and lack of second-person human review, **but incomplete (`Finding F4`)**:
  1. Bullet 3 singles out `"monic target"` and `"grade"` as identities in `t` (calling both polynomial identities depending on line 17, whereas `"monic target"` is a Euclidean-division identity independent of line 17), while omitting that **`"top precision"`, `"unit precision"`, and `"transfer monomial"` are also unconditional Euclidean-division identities in `t` for all $L \mid M$** — meaning exhaustive enumeration is purely an implementation check across **all five** assertions, not just the first two.
  2. It omits that `"transfer monomial"` is structurally incapable of detecting any symmetric error in the monomial exponent `-j` (Mutant `104`), and omits the IEEE-754 `Number` vs exact-division (`Option`) semantic difference between `coverage.mjs` Part B (`check.js`) and `rust/src/main.rs`.

---

### Task 6: What Is NOT Verified by This Pass

1. **Re-execution of `cpt03_tloop full 625 2` (`244,140,625` triples, ~28–30 minutes)**: Explicitly excluded by the verification brief (*"everything except 'full 625', which takes 30 minutes: do NOT run it"*). Only internal consistency of line 26 of `rust_runs.txt` (`a = 243, b = 18`, call ratios $1 : 1 : 5 : 5 : 20$ matching $5^3 = 244,140,625$ and 5 levels $L \in \{1, 5, 25, 125, 625\}$) and `sample 625` were checked empirically, alongside the algebraic proof that all five `t`-loop assertions hold identically over $\mathbb{Z}$ without `i128` overflow.
2. **Exhaustive fibre checks at $M \in \{125, 625\}$ and independent port of `"fiber lift"` (lines 42–55 of `check.js`)**: Our independent Python script verified `"fiber component count"` and `"exact top branch fiber"` exhaustively for $M \in \{5, 25\}$, and all five `t`-loop assertions exhaustively for $M \in \{5, 25, 125\}$, but did not re-implement `"fiber lift"` or enumerate fibres at $M \in \{125, 625\}$.
3. **Lines 58–144 of `computations/CP-T03/check.js`**: Determinant/trace norms (Bareiss), cotangent morphism orders, cubical diagonal Hodge root-depth/Bockstein/boundary checks, AHE54 Hodge `(2,3)` routing and weighted Bézout digits, and dyadic square-family checks were only run unchanged against `computations/CP-T03/output.json`, not independently re-implemented or audited.
4. **Mathematical adequacy and provenance of CP-T03 / AKS23 ($p = 5$)**: We did not verify how the pinned constants `-502`, `-477`, `286` (noting $-5020 - 1908 - 572 = -7500 = -12 \times 5^4$, so $10a + 4b - 2 \equiv 0 \pmod{5^k}$ holds for $k \le 4$ and fails at $k = 5$, $M = 3125$) or the grading vector `Ds = [10, 4, 2]` derive from the AKS23 manuscript mathematics, nor whether `check.js` proves any mathematical claim in `manuscript/STATUS.md`.
5. **Cross-platform / multi-version portability and human peer review**: Only the local `x86_64` Linux environment (`Node v22.22.1`, `rustc 1.97.1`, `Python 3.14.4`) was tested, and this pass is an automated cross-model audit rather than a human mathematical review.

---

## Artifacts and Reproduction Commands in `OUT`

All outputs, scripts, mutant sources, and raw logs reside in `OUT/`:

- `REPORT.md` — this verification report.
- `independent_verify.py`, `independent_verify.json`, `independent_verify.stderr.log` — pure-integer Python verifier (Task 2 sample recomputation + Task 4 exhaustive enumeration of `M = 5, 25, 125`).
  Reproduce: `taskset -c 0-3 nice -n 19 python3 OUT/independent_verify.py`
- `audit_readme_and_ieee754.py`, `audit_readme_and_ieee754.json` — exact $\mathbb{Q}$ vs exact $\mathbb{Z}$ vs IEEE-754 `float64` proof for `top() swaps a and b` (`F1`) and comparison-sample draw counts (`F2`).
  Reproduce: `taskset -c 0-3 nice -n 19 python3 OUT/audit_readme_and_ieee754.py`
- `sha256sums_check.log`, `coverage_replay.json`, `coverage_replay.stderr.log`, `coverage_compare.log` — Task 1 `SHA256SUMS` check and byte-for-byte `coverage.mjs` replay.
- `rust_build.log`, `rust_short_runs_replay.txt`, `rust_runs_expected_short.txt`, `rust_short_runs_compare.log`, `rust_short_runs_timing.log` — Task 4 release build and byte-for-byte replay of the 8 short runs.
- `rust_mutants/` (`Cargo.toml`, `Cargo.lock`, `src/main.rs`), `rust_mutants_build.log`, `rust_custom_mutants.log` — Task 4 copy of `main.rs` with verifier-authored mutants `101..104` and raw outputs.
- `env_and_git.log`, `git_diff_audit.log`, `check_js_baseline.json` — git state, toolchain versions, commit diff audit, and unmodified `check.js` baseline run.
