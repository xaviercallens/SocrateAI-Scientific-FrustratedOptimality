# ITP 2027 submission plan: Lean 4 formalisation of zeros of the Leech zeta function

Status: plan only (17 Dec 2026). Written by an AI agent (producer, track "itp-plan", round 1). Not verified yet.
No decision is taken here. Authorship, the AI disclosure text and the decision to submit are Xav's.
No tier is promoted here. The tier A of M1–M5, R1–R3, M3′ and F1 is Xav's decision of 17 Dec 2026 (`LL.md`, LL-14).

Source marks used below:
- **[CfP]**: official ITP 2027 call for papers, read by me on 17 Dec 2026 (see §1 for URL and hash).
- **[VF]**: verifier report on the formal-literature review, `verify_formal.md` (17 Dec 2026, accept_with_notes).
  Only items it marks confirmed are used as facts. Items it marks [abstract] are cited as "abstract only".
- **[V8]**: verifier report on the F8 literature review, `verify_F8.md` (17 Dec 2026, accept_with_notes).
- **[repo]**: a file in this repository at commit `6570d49` (I read it), or, for `repro/`, `REPRODUCE.md` and
  `lean/lake-manifest.json`, in the commit that adds them (17 Dec 2026, after `6570d49`).
- **[unread]**: not read by me or by a verified review. Must be read before it is used in the paper.

The two verifier reports are in the session scratchpad, not in the repository. The lead should decide whether to copy
them into `literature/` before this plan is cited anywhere.

---

## 1. Venue facts

Official call: <https://itp-conference-2027.github.io/call-for/papers.html> (linked from
<https://itp-conference-2027.github.io/>). Fetched 17 Dec 2026, 11:51 UTC. sha256 of the fetched HTML: call
`580a73c9988f012fc923ecf70841317a0675992543064c9486bc18285bded6e5`, home page
`5e6a4d6a5c0b87ee38602efdf1313300eb4cfd98aeb5a9550c3d3ee5f37d26ee` (copies in `/mnt/data/xdev-cache/itp-plan/dl/`). The call **exists**; we do not need the
ITP 2026 rules. The facts below match [VF] §5.

| Item | Fact | Source |
|---|---|---|
| Place, dates | University of Strathclyde, Glasgow. Event 2–7 Aug 2027; conference 3–6 Aug 2027. Co-located with the SPLV summer school | [CfP], home page |
| Abstract deadline | **8 Feb 2027 (AOE)** | [CfP] |
| Paper deadline | **15 Feb 2027 (AOE)** | [CfP] |
| Notification | 26 Apr 2027 | [CfP] |
| Camera-ready | 25 May 2027 | [CfP] |
| PC chairs | Dmitriy Traytel, Stephanie Weirich | [CfP], home page |
| Regular paper | ≤ 16 pages excluding references; **no appendix**; LIPIcs format | [CfP] |
| Short paper | ≤ 6 pages excluding references; subtitle "Short paper"; no appendix | [CfP] |
| Class | `lipics-v2021` (v2021.1.3), LaTeX, PDF via HotCRP | [CfP] |
| Review | Lightweight double-blind: `anonymous` class option; own work cited in the third person; important references not hidden; posting drafts and talks allowed | [CfP] |
| Supplementary | **Anonymised** supplementary material with verifiable evidence (for example the formal sources) is expected with every submission; cross-references from the paper encouraged | [CfP] |
| Submission limit | at most 4 ITP submissions per co-author | [CfP] |
| Publication | LIPIcs, gold open access, CC-BY-4.0 | [CfP] |
| Review process | two reviewers in round 1; two negative reviews may end it there | [CfP] |
| What counts | for formalisations: design and modelling choices, reusable results, libraries, methodology, tooling, or corrections to published arguments. Size alone is not a contribution. "Simply porting … does not yield new scientific insight by default." Proofs must be complete, but may rest on assumptions stated in the paper | [CfP] |

### 1.1 AI policy (the most important constraint)

Quoted from [CfP], "AI Policy (Authors)":
- "all AI use must be critically reviewed and verified by humans, and any substantive use must be disclosed."
- "The AI use disclosure should be part of the paper's main text and is included in the page limit."
- "Submissions that violate this policy may be rejected without review."
- GenAI for developing formalisations is permitted, but "must be explicitly and precisely disclosed as part of the
  research methodology". Authors are encouraged to report "its role in the development, and its costs".
- "ITP papers may not include substantial passages of AI generated text." Copy-editing, typesetting, rendering code
  and feedback on a draft are allowed, if the authors review the result.
- Conflicts of interest (for example industrial funding or privileged access) must be disclosed, keeping anonymity.

LIPIcs / Dagstuhl Publishing, read on <https://submission.dagstuhl.de/series/details/LIPIcs> (17 Dec 2026):
authors are responsible for the content; GenAI tools cannot be listed as authors; substantive GenAI use must be
declared. A short "Generative AI Declaration" is placed by the publisher in the metadata on the title page of the
final PDF (FAQ entry on that page). The full Dagstuhl statement it refers to was **not read** [unread].

Consequences for this project:
1. **The paper text must be written by Xav.** All Lean proofs here were written by Claude agents (`README.md`, root,
   "Toutes les preuves ont été écrites par des agents Claude"). That is allowed, with precise disclosure. But the
   prose may not be AI text. `outline.tex` in this folder is AI-written scaffolding. It must not be pasted into the
   submission. It only fixes the structure and the facts to cover.
2. The disclosure section costs page space (budget about 1 page, §6 of the outline).
3. "Verified by humans": the kernel checks the proofs, not the statements. Xav has read the M5 ground definitions
   (LL-14). Before submission, Xav should read every headline statement listed in §3 himself (gate G4).
4. Costs must be reported. The repository does not record token counts or agent hours. Gate G3 asks Xav whether
   these can be reconstructed. If not, say so in the paper.

### 1.2 Other venues (backup only, facts from [VF] §5)

- CPP 2027: deadline passed (paper 10 Sep 2026) [VF]. CPP 2028: not announced; "early Sept 2027" is an extrapolation.
- Annals of Formalized Mathematics: "Only human-authored manuscripts are accepted", AI disclosure mandatory for
  manuscript and code; formalisations of known results "without this insight" are out of scope [VF].

---

## 2. Thesis (one sentence)

Using only `decide +kernel` (no `native_decide`), we give kernel-checked complex ball-arithmetic certificates for 51
explicit zeros of the Leech theta Dirichlet series Z(s) = Σ a(n) n^{-s} in its half-plane of absolute convergence
Re s > 12, where it has no Euler product; we prove with no numerics that one such zero forces infinitely many (Bohr
almost periodicity); and the whole development rebuilds and is re-audited by one command.

Words to avoid in the paper: "first" (see §4, unread neighbours), "Rouché" (we do not prove it; see §5.2),
"new mathematics" (it is not; see §5.1).

---

## 3. Contributions, each tied to a file and a theorem

All in `lean/FrustratedOptimality/` unless stated. Names checked by grep at `6570d49`. Tier A per LL-14 for all rows
except the last two, which are methodology and tooling (no tier).

| # | Contribution | File | Main declarations |
|---|---|---|---|
| C1 | Rational complex ball arithmetic, sound by construction, evaluated by the kernel: balls, +, ×, ÷n, Taylor, exp, cis, log, n^{-s} | `LeechEncl.lean` (R1) | `Ball`, `Mem.add`, `Mem.mul`, `Mem.divNat`, `mem_taylor`, `mem_expBall`, `mem_logBall`, `mem_cpowOfLog`, `norm_cpow_sub_le_of_checkAuto` |
| C2 | Zero-existence criteria for holomorphic functions on a disc (minimum-modulus type, quantitative Newton type). Not Rouché | `LeechZeroExist.lean` (R3) | `ZeroExist.exists_zero_of_norm_lt_on_sphere`, `exists_unique_zero_of_deriv_approx`, `exists_zero_of_second_deriv_bound`; non-vacuity checks `nonvacuity_sq_sub_two`, `nonvacuity_sq_add_two` |
| C3 | Explicit Euler–Maclaurin remainder for ζ | `LeechEM.lean` (R2) | `riemannZeta_eq_emMain_sub`, `norm_riemannZeta_sub_emMain_le` |
| C4 | The series and its identities: a(n) explicit; 691·a(n) = 65520(σ₁₁(n) − τ(n)); Z = (65520/691)(ζ(s)ζ(s−11) − L(Δ,s)) for Re s > 12; ‖τ(n)‖ ≤ (6/5)n⁶ | `LeechCoeff.lean`, `LeechTau.lean`, `LeechZeta.lean`, `LeechHecke.lean` (M1, M1b, M1c, M2e) | `leechCoeff_small`, `leechCoeff_LSeriesSummable`, `leechCoeff_eq_sigma_sub_tau`, `leech_LSeries_eq_zeta_sub_tau`, `norm_tau_le` |
| C5 | Zero-free half-planes Re s ≥ 14, 27/2, 3353/250 (= 13.412) | `LeechCoeff.lean`, `LeechM2b.lean`, `LeechM2d.lean` (M1, M2b, M2d) | `leech_LSeries_ne_zero_of_fourteen_le_re`, `leech_LSeries_ne_zero_of_twentyseven_halves_le_re`, `leech_LSeries_ne_zero_of_3353_div_250_le_re` |
| C6 | One certified zero: 12.384 < Re s < 12.385, 23.3299 < Im s < 23.3300 | `LeechZero1.lean` (M3) | `Zero1.leech_LSeries_has_zero_beyond_abscissa` |
| C7 | A reusable certificate checker and 51 zeros in pairwise disjoint closed discs, one zero each; one with Re s > 12.6864 | `LeechZeroGen.lean`, `LeechZeroGen2.lean`, `LeechZeroGen3.lean`, `LeechZeros51*.lean` (M3′) | `ZeroGen.ZeroCert`, `ZeroGen.zero_of_cert`, `boxes_zero`, `leech_LSeries_zeros_M3p`, `leech_LSeries_zero_F6` |
| C8 | Numerics-free step from one zero to infinitely many: simultaneous recurrence on the torus, Bohr almost period of an absolutely convergent L-series, zeros of arbitrarily large height | `LeechM4.lean` (M4) | `M4.exists_pow_near_one`, `M4.LSeries_almost_period`, `M4.LSeries_zeros_unbounded`, `leech_LSeries_zeros_near_M3_unbounded`, `leech_LSeries_zeros_infinite` |
| C9 | Frozen human-validated statements proved as corollaries | `LeechZeros.lean` (F1) | `a_small`, `leech_zeta_has_zero_beyond_abscissa`, `leech_zeta_infinitely_many_zeros_beyond_abscissa` |
| C10 | Bridge to the lattice: a(m) = number of Leech vectors of norm 2m (m ≥ 1) | `lean-m5/LeechM5/Bridge.lean`, `BridgeZero.lean` (M5) | `leechCoeff_eq_representationNumber`, `leechLattice_LSeries_has_zero_beyond_abscissa`. Trust item: TauCeti `d91980bd`, Lean 4.36.0 |
| C11 | Method (no tier): numeric dry run with an error budget before proving; producer ≠ verifier; fresh-clone rebuild; mutants that must fail; `leanchecker` replay; axiom audit | `lean/LEECH_*_LOG.md`, `lean/LEECH_*_VERIFY.md`, `lean/LEECH_KERNEL_REPLAY.md`, `lean-m5/BRIDGE_VERIFY.md` | — |
| C12 | One-command reproduction with axiom check and kernel replay | `repro/lean.sh` (`repro/lean.sh m3p` adds the 51 zeros), `repro/Axioms.lean`, `repro/AxiomsM3p.lean`, `repro/check_axioms.py` | — |

Notes for the paper:
- C8 uses no numerics for the step "one zero ⇒ infinitely many". The Leech instance still starts from the zero of C6.
- `native_decide`: grep at `6570d49` finds it only in comments ("No `native_decide`") in the Leech files.
  The verifier reports check this per milestone. Say "no `native_decide`" and cite the audit, not the grep.
- Size: `wc -l` gives 7795 lines for `lean/FrustratedOptimality/Leech*.lean` and 138 for `lean-m5/LeechM5/*.lean`.
  Per [CfP], size is not a contribution; report it only as cost.

What tier A does **not** cover (LL-14), and the paper must say so: completeness of the 51-zero list below height 985;
the "one zero per square" form of the Arb certificates; any upper bound on sup Re ρ other than 13.412 (M2d); the F8
bracket of sup Re ρ (tier B; width 4.26·10⁻³¹, may be rounded to 4·10⁻³¹ [V8]). F8 is not formalised and should be at
most one sentence in this paper, labelled tier B.

---

## 4. Related work (honest version)

Only items confirmed in [VF] or [V8] are stated as facts. Everything else is marked.

**Mathematics we formalise (known).**
- Infinitely many zeros of ζ(s; L24) in σ > 12: Nakamura–Pańkowski, *J. Math. Anal. Appl.* 433 (2016) 566–577,
  Cor. 1.6 (re-read in the F8 review, confirmed [V8]; recorded in LL-13).
- About 3.2·10⁶ zeros computed, real parts in [11.13, 12.85], not certified: Proskurin 2012 (*Zap. POMI* 404) / *J. Math.
  Sci.* 193 (2013). Second-hand: from the F4 review (LL-13). Not re-read in the F8 verification [V8]. Cite with care.
- Dominance-type zero-free half-plane: method known; cite Banks, arXiv 2607.20758 v2, Prop. 4.1 [V8 confirmed].
  Do **not** cite Nakamura 2022 Lemma 2.9 as an instance (refuted [V8]: existence only, no explicit abscissa).
- Bohr almost periodicity of Dirichlet series: classical. Bohr's original papers were **not read** by any verified
  review [unread]. Cite a textbook or paper only after reading it.
- Bombieri–Ghosh 2011 (method for sup Re ρ): only relevant if F8 is mentioned. σ* = 2.3822861089… is in
  Bombieri–Ghosh 2011, §6, p. 41, not in Righetti's thesis [V8].

**Lean / Mathlib.**
- Loeffler–Stoll, "Formalizing zeta and L-functions in Lean", arXiv 2503.00959, AFM vol. 1 (2025) [VF confirmed].
- Mathlib has ζ non-vanishing on Re s ≥ 1, zero discreteness, Δ = η²⁴, `ModularForms/LFunction.lean`, and a big-O
  Hecke bound only [VF]. No Rouché, argument principle, residue theorem, Euler–Maclaurin or almost periodic functions
  on master `e445949` [VF]. Mathlib **master** has simultaneous Dirichlet approximation
  (`Real.exists_pi_nat_abs_mul_sub_lt`); our pinned `85e3a25` does not; simultaneous Kronecker is absent [VF].
  So `exists_pow_near_one` is a light corollary of a lemma now on master. Say so.
- **Math Inc, Sphere-Packing-Lean, `Dim24`** (main `1e98fb4`) [VF]: defines the Leech lattice, proves covolume 1, the
  minimal shell 196560, and that the Leech theta series is a level-1 weight-12 modular form
  (`thetaSeries_is_modularForm_weight12`). Inside the proof of
  `qExpansion_coeff_two_thetaSeries_of_even_unimodular_rootless` it shows θ = E₄³ − 720Δ = E₁₂ − (65520/691)Δ.
  So the all-shell count of M5 is a short corollary of Dim24 plus Mathlib. Claim distinctness **only** for the
  Dirichlet-series bridge. Cite the independent audit: Hariharan–Birkbeck–Lee, Zenodo 23289868 (180,649 lines at
  `1e98fb4`) [VF, abstract only]. "Over 200,000 lines in two weeks" is EPFL news, 11 Mar 2026, about the
  dimension-24 case [VF].
- **LeanCert**: has trust modes `native` (default, `native_decide`), `kernel` (`decide +kernel`, kernel only) and
  `auto` (README, since Jul 2026) [VF]. So "kernel-only" is **not** our distinguishing point by itself. Ours is
  narrower: kernel-only complex ball arithmetic that certifies zeros of a Dirichlet series.
- Colbrook, `epstein-transition-lean`: 3D Epstein ζ, FCC–BCC, uses LeanCert modules, Lean 4.35; no zero statements
  [VF]. Qiu–Cheng–Hao, arXiv 2612.01679: 3D Epstein, computer-assisted, not formal [VF, abstract only].
- Alpöge–Furman, arXiv 2608.13637: > 2/3 of ζ zeros simple and on the line, "formally verified in Lean 4" [VF,
  abstract]. Whether its enclosures are kernel-checked is **unsupported** — do not claim it.
- RH/GRH in Lean (Alpöge with Claude, Nov 2026): Wikipedia says it was "endorsed" by the Lean FRO and the Mathlib
  Initiative [VF: secondary source only]. Cite a primary source (for example Banks, arXiv 2612.09198) after reading it,
  or leave it out.
- Ising torus, arXiv 2611.04165, App. A.4: Rouché zero-count proofs pass a comparator; private code [VF].
- `girving/interval`; Wang–Mischaikow–Gameiro arXiv 2610.02335 (radii polynomials in Lean 4) [VF].

**Isabelle/HOL.** Residue theorem, argument principle and Rouché in HOL-Complex_Analysis (Li–Paulson) [VF].
`Kronecker_Approximation_Theorem` contains the full simultaneous Kronecker theorem (`Kronecker_thm_1`, `_2`; Paulson,
3 Nov 2023) [VF]. AFP: Euler_MacLaurin (Eberl 2017), Modular_Forms (Eberl, Bordg, Paulson, Li, 4 Jul 2026: τ, Δ),
Dirichlet_Series (2017), PNT_with_Remainder (2024), Count_Complex_Roots (Li 2017), Interval_Analysis (2024) [VF].
No AFP entry on almost periodic functions, Bohr, Epstein or Leech [VF].

**Coq/Rocq, HOL Light.** Mahboubi–Melquiond–Sibut-Pinote, ITP 2016 / JAR 62 (2019) 281–300; Bréhard–Mahboubi–Pous,
ITP 2019 (LIPIcs 141, paper 8); Harrison, JAR 43 (2009) 243–261 [VF]. Irrationality of ζ(3), arXiv 1912.06611:
authors are **Mahboubi and Sibut-Pinote**, LMCS 17(1) 2021 [VF]. Flyspeck *Forum Math. Pi* citation: not confirmed
[VF]; check the DOI first.

**Close neighbours that must be read before any priority sentence** [VF §6, abstracts only]:
1. Dekel, Zenodo 25041548 — certified off-line zeros of Weng zeta for E7/E8, ball arithmetic + argument principle +
   Lean. Kernel status of the enclosures unknown. Closest neighbour.
2. Murphy, Zenodo 23352050 — winding-number zero counts, Davenport–Heilbronn off-line zeros; Arb enclosures **not**
   kernel-checked.
3. Kim, Zenodo 24772211 — Rouché on rectangles, Lean numerical witnesses, combinations of L-functions.
4. Nyam-Osor, Zenodo 24726085 — Lean proof of kissing number 24 = 196560, no `native_decide`.
5. Kapitonets, arXiv 2612.00547; Knausgård, arXiv 2609.33043, 2610.08965 — ζ zeros in Lean, conditional or with
   unchecked search runs.

**Remove or keep out** (unverified per [VF]): Utrecht Conway thesis, `MeanFourier`, "strongpnt 25k lines",
"CPP 2026 distinguished paper", "CPP gold OA from 2026", "RamanujanFormula upstreamed from sphere packing",
the LeanCert author's full name.

**Novelty statement we can defend today:** "In the searches listed in [VF] §6 and [V8] (zbMATH, OpenAlex, arXiv,
GitHub, AFP), we found no formal proof of zeros of the Leech zeta function." Nothing stronger until items 1–3 above
are read.

---

## 5. What reviewers will attack, and the answer

### 5.1 "This is known mathematics."
Yes. Existence and infinitude are Nakamura–Pańkowski 2016; numerics are Proskurin 2012; methods are classical. Say it
in the introduction. Our claim is about the formalisation, which [CfP] accepts: design choices (exact rational balls
decided by the kernel; a certificate record checked by one generic theorem), reusable lemmas (C1–C3, C8), and a method
for trusting AI-written proofs (C11). Offer the upstream PR list (formal review §2, corrected by [VF]) as evidence of
reuse, and drop "high value" for `exists_pow_near_one`.

### 5.2 "AI wrote the proofs." / "AI wrote the paper."
Proofs: disclose precisely, as [CfP] demands — which models, which roles (producer, verifier), what the humans did
(statement decisions, tier verdicts, ground-definition review: LL-14), what failed (hosted provers gave no usable proof:
`lean/LEECH_M4_SCOUT.md`), and the cost (gate G3). Paper: Xav writes it (gate G2). AI may only copy-edit, typeset and
give feedback, and that must be disclosed.
Known text issue to fix before submission: the docstring of F1.2 in `lean/FrustratedOptimality/LeechZeros.lean` says
"plus Rouché", but the proof uses the minimum-modulus criterion (C2), not Rouché. The file is frozen (statements);
a comment-only fix needs Xav's approval.

### 5.3 "What do I have to trust?"
Lean kernel (including its GMP-backed natural-number arithmetic, which `decide +kernel` uses — say so) and the three
standard axioms (`propext`, `Classical.choice`, `Quot.sound`); pinned Mathlib `85e3a25`; the statements. For M5 only:
TauCeti `d91980bd` (AI-written, second toolchain 4.36.0), reduced to about 20 lines of `lean-m5/verify/Ground.lean`
that Xav read (LL-14). Options, Xav's choice: (a) keep M5 with the trust item stated; (b) derive M5 from Dim24 instead
(Dim24 already proves θ = E₄³ − 720Δ [VF]), removing TauCeti — new work, needs Lean and Mathlib alignment, not
estimated; (c) leave M5 out of the paper.
`leanchecker` is "not an external verifier" by its own docstring (`lean/LEECH_KERNEL_REPLAY.md`); say so.
An independent kernel (for example nanoda or lean4lean) would answer this better. Not done, not estimated.

### 5.4 "It is too heavy to check."
Numbers we have, measured on 17 Dec 2026 by `repro/lean.sh m3p` from a fresh clone (2 cores of an i7-4930MX, one
file at a time, `lake`, Mathlib cache downloaded): the 12 modules of level 2 (M1–M4 and F1) build in 642 s and replay
through `leanchecker` in 276 s; all 39 modules (with M3′) take 3 h 27 in total, peak RSS 12.2 GB (`REPRODUCE.md`). The
producers' route (`lean/lc_leech.sh`, without `lake`) gave about 10.5 GB peak for the split M3′ files
(`lean/LEECH_M3P_LOG.md`). The earlier README claim "`lake build` in about 7 minutes" was untested and wrong at the
time (LL-15).

### 5.5 "Old toolchain, two toolchains."
Lean `v4.34.0-rc2` + Mathlib `85e3a25` (Aug 2026); `lean-m5/` uses Lean 4.36.0 + its own Mathlib. State it. A port to
current Mathlib is not planned in this timeline.

### 5.6 "Why not Rouché / the argument principle?"
Mathlib lacks both [VF]. C2 avoids them. The cost: we get "a zero in this disc" and "exactly one" only where
`exists_unique_zero_of_deriv_approx` applies; no zero counting; the list of 51 is not proved complete.

---

## 6. Required artifact and anonymity

At submission ([CfP]: anonymised supplementary material expected):
- An anonymised archive of `lean/` (Leech files, `lakefile.lean`, `lean-toolchain`, `lake-manifest.json`),
  `lean-m5/` (if M5 is kept), `repro/lean.sh`, `repro/Axioms*.lean`, `repro/check_axioms.py`, and a short README
  with the one command and the measured times.
- Strip identifying strings. Grep at `6570d49` finds "Xav"/"Socrate"/"Callens" in
  `LeechZeros.lean`, `LeechZeros51.lean`, most `lean/LEECH_*.md`, `lean-m5/README.md`, `lean-m5/BRIDGE_*.md`,
  `lean-m5/verify/vrun.py`. Simplest: ship only `.lean` files and scripts, with comments edited, no git history,
  no Zenodo DOI, no GitHub URL.
- Changing comments in frozen files only in the **copy** for the archive, never in the repository.
- Do not cite the project's Zenodo records or GitHub repository by name in the submitted PDF; cite them in the third
  person or add them at camera-ready. Lightweight double-blind allows the public repo to stay public ([CfP]).

After acceptance (camera-ready 25 May 2027): de-anonymise; cite a tagged repository commit and a Zenodo record.
A Zenodo DOI is minted only on Xav's explicit decision (`CLAUDE.md`). Add the LIPIcs GenAI declaration.

---

## 7. Timeline to 15 Feb 2027 (today: Thu 17 Dec 2026, about 8.5 weeks)

Human gates (all Xav's):
- **G1 — go/no-go and format** (regular 16 pp. or short 6 pp.), by **23 Dec 2026**.
- **G2 — authorship and who writes the text.** ITP forbids substantial AI-generated text. The author list must be
  humans only (LIPIcs). By **23 Dec 2026**. If Xav cannot write about 16 pages by 1 Feb, choose the short paper or
  skip ITP 2027.
- **G3 — AI disclosure content**: models, roles, costs (can costs be reconstructed?), conflicts of interest. By
  **15 Jan 2027**.
- **G4 — Xav reads every headline statement of §3** (pp-form) and the related-work claims. By **1 Feb 2027**.
- **G5 — M5 decision** (keep with trust item, rederive from Dim24, or drop). By **8 Jan 2027**.
- **G6 — final decision to submit** and the abstract registration on HotCRP. By **8 Feb 2027 AOE**.

Agent tasks (producer ≠ verifier for each; none edits frozen statements):

| When | Task |
|---|---|
| 18 Dec – 8 Jan | T1 read Dekel, Murphy, Kim in full; write a comparison note; a second agent verifies it |
| 18 Dec – 8 Jan | T2 read Nyam-Osor and the Dim24 theta files; feasibility note for option (b) of §5.3 |
| by 8 Jan | T3 read a primary source for Bohr almost periodicity, or drop the citation |
| by 15 Jan | T4 build the anonymised artifact; rebuild it from a fresh unpack with `repro/lean.sh` and `m3p` |
| by 15 Jan | T5 measure peak memory and wall time per file on the fresh unpack |
| by 15 Jan | T6 draft the upstream-PR list (corrected) as reuse evidence (not submitted to Mathlib without Xav) |
| 15 Jan – 1 Feb | Xav writes the paper from `outline.tex` structure; agents may only check facts, numbers and names |
| 1 – 7 Feb | Fact check by a verifier agent: every number and name in the PDF against the repo and sources |
| 8 Feb | Abstract on HotCRP (Xav) |
| 8 – 15 Feb | Final read by Xav; upload PDF + anonymised archive (Xav) |

Workshop proposals (14 Jan 2027) are not relevant here.

---

## 8. Open points (not done in this plan)

- I did not read Dekel, Murphy, Kim, Nyam-Osor, Kapitonets, Knausgård, de Camargo 2025 or Bombieri–Mueller 2008.
- I did not read the full Dagstuhl GenAI statement, only the LIPIcs series page that summarises it.
- I did not download the `lipics-v2021` class; it is not installed here, so `outline.tex` uses `article`.
- No compile-time or memory measurement was run by me.
- Proskurin's figures are second-hand.
