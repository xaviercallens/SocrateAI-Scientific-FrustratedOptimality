# F49 — result (27 Dec 2026)

Producer: Claude Code session (written with AI assistance). Protocol: `PREREG.md` (tag `prereg/F49`) and
`ADDENDUM_1.md` (tag `prereg/F49-a1`), both committed before the runs they govern. **No tier is set by an AI. Nothing
here has been verified by another model family, and the proposition has been read by nobody else.** The tables of
the second half are printed by `summarise.py` from the output files; the verdicts above them are written by hand
from those tables.

## What was asked
Open problem 6 of the article says that no theory known to the authors predicts the supremum of the real parts of the
zeros, and that the gap between the largest zero found and the certified half-plane is open. This round uses a sum
whose supremum σ* is given by a formula, to measure what the Bohr-torus pipeline loses. The alternating sum of Z⁶ is
proposed as such a witness: σ* is the root of M(σ) = 4 (`PROPOSITION.md`, hand proof, tier C; of the Bombieri–Mueller type, **not
claimed new**, the two articles are not read).

## Verdicts
| prediction | outcome | verdict |
|---|---|---|
| P1: Arb enclosure of σ*, controls K1–K3 fail, product = closed form, coefficient formulas | σ* ∈ [3.4714099284605, 3.4714099284611]; 13 lines ok, 0 wrong; exit 0 | **held** (counter-verification of H101 of the source repository) |
| P2: the two known zeros certified, the control point not | both certified in discs of radius 10⁻⁸; control not certified; exit 0 | **held** (counter-verification of H83, H102) |
| P3 (a): at least 8 of the 12 best-aligned heights give a certified zero | 12 of 12 | **held** |
| P3 (b): largest certified real part in [3.40, 3.4714] | 3.4323626810 at t = 10188.77 (k = 1124), that is 0.0390 below σ* | **held** |
| P3 (c): no certified zero with real part ≥ 3.47141 | none; exit 0 | **held** (step 2 of the proof is not contradicted) |
| P4: σ_c ∈ {3.75, 3.80}, 3.70 undecided (M = 13, pad 0.20) | the checker certifies 3.70 and 3.65 | **MISSED** |
| P4′ (addendum, frozen after P4 was known to be wrong): σ_c ∈ {3.65, 3.70} | σ_c = 3.65, the lowest rung of the ladder; pad 0.20 sufficed at every rung | **held** |
| P5 (a) restated: probe at 3.4714 undecided with a centre value below the slack | undecided; 4.7082 < 5.4885 | **held** |
| P5 (b): no ladder certificate certifies a strip containing σ* or the real part of a certified zero | 18 cases, 18 refusals (`STRIP_CERTIFIED: FAIL`, exit 1) | **held** (weak test, as stated in advance) |
| C3: `--plant` and `drop_leaf` refused on every certificate | 12 cases, no `certified=True`; exit 0 with `certified=False` (plant) and exit 2 (drop_leaf) | **held** |
| C4: the e8 strip reproduces F44 | nodes 106543, leaves 53272, worst lower bound 0.0023981738, exit 0 | **held** |

**Why P4 missed (producer error, recorded in `ADDENDUM_1.md`).** The rough estimate behind P4 was made with a
command line that lacked the registered flags `smooth o2`. With the registered settings the slack is smaller and
the search certifies 3.70. The estimate was wrong, not the pipeline.

## The measured loss
With the settings of F42/F44 (M = 13, N = 20000, smooth + o2, strips of width 0.005, pad 0.20), search and interval
checker certify the six strips centred at 3.90, 3.85, 3.80, 3.75, 3.70, 3.65. So, **for this sum and these settings**:

    σ_c = 3.65 (lowest strip certified: [3.6475, 3.6525]),   σ* = 3.47141,   loss σ_c − σ* = 0.1786 on a grid of step 0.05.

- The cost grows fast: 94 023 search nodes at 3.70, 1 444 947 at 3.65.
- Below 3.65 (floor probes, tier X, 2·10⁵ nodes, pad 0.20): at 3.60, 3.55 and 3.50 the search meets a centre value
  below the slack, which excludes a certificate at that pad for any node budget. The three margins are tiny
  (2.8184 against 2.8205; 3.6036 against 3.6061; 4.6853 against 4.6862). **Not understood:** such a regular pattern
  may come from what the search prints rather than from the function; and at 3.60 a smaller pad could change the
  answer (the strip term needs at most 0.08). So "the floor of M = 13 is between 3.60 and 3.65" is stated for pad
  0.20 only.
- The zeros found by alignment reach 3.4324, so the true abscissa is approached from below to 0.039 with heights
  up to 1.7·10⁴, and from above the pipeline stops 0.18 higher.

## Not done, and deviations from the frozen protocol
1. **The M = 19 floor probes were not run.** The first one had used 2 min 16 s of processor in 16 min 29 s
   (the machine was loaded by other jobs and the probes run at `nice 19`); the producer stopped the script there.
   `torus_output_run2.txt` therefore ends with the line `-- probe M=19` and has no `ALLDONE`.
2. `E3/certs2_sha256.txt` was written by hand with the command of the script, after the stop.
3. Run 1 (`torus_output_run1.txt`) gave no checker verdict for the ladder (locale fault) and was stopped; kept as is.
4. The certificates (45 MB) are not committed; their hashes are.

## What this does not show
- That σ* is the supremum: step 4 of the proof (Kronecker and Rouché) is untested; P3 only exhibits zeros below σ*.
- Anything about NaCl, CsCl or ZnS. Their sums are not quotients of two Euler products. A loss of 0.18 for Z⁶
  (dimension 6, coefficients growing like n²) is **not** an estimate of their gap.
- Tier B for the pipeline numbers: the `z6alt` code in `torus_g` and `cert_check_g` (coefficients, tail, C2 bound)
  is producer code. The tail constant has a known blind spot (see the unit test and the PREREG).

## Owed
1. V2 by another model family: the proof in `PROPOSITION.md`, the `z6alt` additions to the two binaries, a re-run.
2. Reading Bombieri–Mueller (Forum Math. 20, 2008) and Righetti (arXiv:1506.05716) before any wording on novelty.
3. Owner's decision on the article. **The article is not edited.** Proposed wording for open problem 6, if the
   verification holds: "A witness with a known abscissa exists outside the ionic family: for the alternating sum
   of Z⁶, σ* is the root of an explicit equation, σ* = 3.47141… (method of Bombieri–Mueller; hand proof, not
   formalised). With the settings of Section 5 the pipeline certifies down to 3.65, a loss of 0.18. Whether a
   witness exists among the ionic sums is open."
4. The M = 19 floor probes, on a quiet machine.

## Tables (printed by `summarise.py`)

### E1 (P1)

    M(3.46) = [4.12483238724820 +/- 4.99e-15]   M(3.48) = [3.91120879347484 +/- 6.65e-16]
    sigma* in [3.4714099284605, 3.4714099284611]  (35 bisection steps; M(lo) > 4 > M(hi) certified at the two ends)
    dominance threshold sigma_dom in [3.8837527645, 3.8837527651]
    E1: ALL OK
    E1 exit 0

Lines `ok`: 13; lines `WRONG`: 0.

### E2 known (P2)

- H83: 3.314864430569252 + 8.953504442999017 i, CERTIFIED
- H102: 3.387732633313452 + 208.4799769618222 i, CERTIFIED
- control (not a zero, 1/2 higher): correctly not certified
- E2 known: OK
- E2 known exit 0

### E2 search (P3)

| k | score | real part | imaginary part | verdict | σ* − real part |
|---|---|---|---|---|---|
| 1124 | 1.28653 | 3.432362680966756 | 10188.77220782041 | CERTIFIED | 0.0390 |
| 994 | 1.26310 | 3.415297210332223 | 9010.356448174137 | CERTIFIED | 0.0561 |
| 1825 | 1.26010 | 3.414636205568841 | 16543.09817136398 | CERTIFIED | 0.0568 |
| 724 | 1.24692 | 3.406426377105132 | 6562.809559947436 | CERTIFIED | 0.0650 |
| 1736 | 1.24636 | 3.407602260652278 | 15736.32648228715 | CERTIFIED | 0.0638 |
| 1777 | 1.24583 | 3.414933147366707 | 16107.99765109161 | CERTIFIED | 0.0565 |
| 247 | 1.24264 | 3.409190129553672 | 2239.053345274262 | CERTIFIED | 0.0622 |
| 1871 | 1.24081 | 3.415575245730327 | 16960.08352487541 | CERTIFIED | 0.0558 |
| 1466 | 1.23843 | 3.407054271017328 | 13288.78938734728 | CERTIFIED | 0.0644 |
| 454 | 1.23642 | 3.403782481218196 | 4115.272820309351 | CERTIFIED | 0.0676 |
| 1083 | 1.23569 | 3.402512325407491 | 9817.104444653825 | CERTIFIED | 0.0689 |
| 989 | 1.23267 | 3.399558451125912 | 8965.003818032374 | CERTIFIED | 0.0719 |

    maximal possible score: 1.33299; certified: 12 of 12 heights
    largest certified real part: 3.4323626810
    E2 search: OK
    E2 search exit 0

Largest real part in the table: 3.4323626810; smallest: 3.3995584511; rows: 12.

### torus_output_run1.txt

| section | material | M | σ | pad | search | nodes | smallest centre value | slack | checker | leaves | worst lower bound | rc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | e8 | 13 | 4.6000 | 0.25 | CERT(f64) | 106543 | 5.1856 | 1.9549 |  |  |  |  |
| P4 ladder, M = 13 | z6alt | 13 | 3.9000 | 0.20 | CERT(f64) | 1919 | 4.5189 | 0.8534 |  |  |  |  |
| P4 ladder, M = 13 | z6alt | 13 | 3.8500 | 0.20 | CERT(f64) | 3751 | 4.1700 | 1.0103 |  |  |  |  |
| P4 ladder, M = 13 | z6alt | 13 | 3.8000 | 0.20 | CERT(f64) | 11447 | 3.8054 | 1.2102 |  |  |  |  |
| P4 ladder, M = 13 | z6alt | 13 | 3.7500 | 0.20 | CERT(f64) | 34551 | 3.2920 | 1.4672 |  |  |  |  |
| P4 ladder, M = 13 | z6alt | 13 | 3.7000 | 0.20 | CERT(f64) | 94023 | 2.8286 | 1.8008 |  |  |  |  |

- C3 mutants: 10 cases; lines with `certified=True`: 0; exit codes seen: 0, 2.
- lines `ALLDONE`: 0; lines with `printf: ` errors: 6; `ladder stops` lines: [].

### torus_output_run2.txt

| section | material | M | σ | pad | search | nodes | smallest centre value | slack | checker | leaves | worst lower bound | rc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | e8 | 13 | 4.6000 | 0.25 | CERT(f64) | 106543 | 5.1856 | 1.9549 | certified | 53272 | 0.0023981738 | 0 |
| P4 ladder, M = 13 | z6alt | 13 | 3.9000 | 0.20 | CERT(f64) | 1919 | 4.5189 | 0.8534 | certified | 960 | 9.7419822e-4 | 0 |
| P4 ladder, M = 13 | z6alt | 13 | 3.8500 | 0.20 | CERT(f64) | 3751 | 4.1700 | 1.0103 | certified | 1876 | 0.0051470248 | 0 |
| P4 ladder, M = 13 | z6alt | 13 | 3.8000 | 0.20 | CERT(f64) | 11447 | 3.8054 | 1.2102 | certified | 5724 | 0.0041428392 | 0 |
| P4 ladder, M = 13 | z6alt | 13 | 3.7500 | 0.20 | CERT(f64) | 34551 | 3.2920 | 1.4672 | certified | 17276 | 1.3975975e-4 | 0 |
| P4 ladder, M = 13 | z6alt | 13 | 3.7000 | 0.20 | CERT(f64) | 94023 | 2.8286 | 1.8008 | certified | 47012 | 1.2876596e-4 | 0 |
| P4 ladder, M = 13 | z6alt | 13 | 3.6500 | 0.20 | CERT(f64) | 1444947 | 2.2931 | 2.2385 | certified | 722474 | 9.1937967e-5 | 0 |
| P5 | z6alt | 13 | 3.4714 | 0.20 | UNDECIDED, centre < slack | 200001 | 4.7082 | 5.4885 |  |  |  |  |
| floor probes | z6alt | 13 | 3.6500 | 0.20 | UNDECIDED | 200001 | 2.2931 | 2.2385 |  |  |  |  |
| floor probes | z6alt | 13 | 3.6000 | 0.20 | UNDECIDED, centre < slack | 200001 | 2.8184 | 2.8205 |  |  |  |  |
| floor probes | z6alt | 13 | 3.5500 | 0.20 | UNDECIDED, centre < slack | 200001 | 3.6036 | 3.6061 |  |  |  |  |
| floor probes | z6alt | 13 | 3.5000 | 0.20 | UNDECIDED, centre < slack | 200001 | 4.6853 | 4.6862 |  |  |  |  |
| floor probes |  | 19 |  | 0.20 |  |  |  |  |  |  |  |  |

- C3 mutants: 12 cases; lines with `certified=True`: 0; exit codes seen: 0, 2.
- P5(b): 18 cases; lines with `certified=True`: 0; exit codes seen: 1.
- lines `ALLDONE`: 0; lines with `printf: ` errors: 0; `ladder stops` lines: [].


## After the cross-family reading (27 Dec 2026)
Two runs of `agy` (Gemini Carbon, High) on commit `a392f52`, one on the proof and the texts, one on the Rust lines:
both `accept_with_notes`. Reports, briefs and what the producer confirmed or refuted: `V2_agy/README.md`. The text
above is left as it was; what it gets wrong is listed here. Nothing below changes a verdict of the table, and no tier
is set or promoted.

- **Proof.** No error found. Two compressed passages (the equality case for an infinite product in step 3, the
  order of the choices before Rouché in step 4) are filled in `PROPOSITION.md`, in a section added at its end. That
  section is producer text and has not been re-read.
- **A claim of the verifier that is false.** Its report says r₆(n) < 2π² n² for every n. It is not: r₆(n)/n² =
  21.0059 at n = 171275 (Jacobi's formula, n ≤ 200000, producer's computation). So the constant 2π² that
  `E1/majorant.py` used in its last check was not a term-by-term bound. It is replaced by 5π²/2, which is proved;
  `E1/majorant_output.txt` is unchanged by this (same 20 lines).
- **Rust, comments.** "> 13.4" was false (the value is 715028/53361 = 13.39982); the bound r₆(n) ≥ 8n² holds
  (13.3998 − 4.9349 = 8.465). The step for even n in the bound of the second divisor sum was missing. The usage
  string and a count of materials did not know `z6alt`. All corrected; no computed value changes.
- **Rust, tests.** Four mutants of the added lines passed the 13 tests (N replaced by N + 1 in the upper tail, which
  is unsound at small N; the lower constant 8 replaced by 14; the C2 data emptied; `s_min` 3 replaced by 2). One
  test is added and the two constants are named; the four mutants, and a fifth (a literal 14 typed at the use
  site), are now refused (`LOG.md`). 14 tests pass. The corrected checker gives the same verdict line, digit for
  digit, on the stored certificates at 3.90 and 3.70. **The source files have changed, so the hashes printed in
  `E3/torus_output_run1.txt` and `E3/torus_output_run2.txt` are those of commit `783a871`, not of the present files.**
- **Strip term.** The PREREG (line 56), the ADDENDUM and this file say "strip term E (Σ |a| n^{−s₁} ln n · 0.0025,
  n ≤ 20000): 0.046 to 0.077" and "at most 0.08". The checker sums E over the 13-smooth n only (`if m == 1` in its
  loop): by the verifier's recomputation, 0.039 to 0.059 on the ladder and 0.073 at 3.60; the numbers quoted were
  the sum over all n, which is 0.104 at 3.60. The remark "the pad of 0.20 is almost used up at the first rung" is
  also wrong as an explanation: at 3.90 the search slack is 0.8534 and the checker's 0.6993. These two sentences
  were explanations, not predictions; the frozen files are not edited. Not recomputed by the producer.
- **Wording.** "Discs of radius 10⁻⁸" (P2): the radius is fixed in `E2/zeros.py` and is not printed in
  `E2/known_output.txt`. "Heights up to 1.7·10⁴": the largest height of the 12 certified zeros is 16960; the scan
  itself went to about 1.81·10⁴. The column `slack` of the generated tables is the search slack, pad included.
- **Still owed.** The 12 zeros of `E2/search_output.txt` re-certified by another family; the full replay at 3.65;
  the M = 19 floor probes; the reading of Bombieri-Mueller and of Righetti; a second reading of what was added
  after this one.
