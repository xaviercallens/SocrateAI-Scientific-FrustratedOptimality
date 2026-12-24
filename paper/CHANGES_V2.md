# CHANGES_V2 — corrections after the second cross-family referee report (22 Dec 2026)

Source: `v2_gemini_2026-12-21/article_review_2/REPORT.md` (PR #15, agy / Gemini). Branch `agora/claude/article-corrections-v2`, **not merged**:
it changes the article and the companion, so it waits for Xav. No tier promoted. **Every finding was checked against code or data before any
edit; the verdict is given for each, including those that are not applied.**

| Finding | Verified how | Verdict | Action |
|---|---|---|---|
| **EN-1** protocol bullet overgeneralises the controls | `f40.py` window starts at 11.1·T₂ (no k = 1); `f37c.py` has only modes `test`, `run` (no `planted`), `f37b.py` has `planted`; PREREG2 C2 = planted zero at 2 + 4.53 i, passed (winding 1.0000 ± 2.3e-5); PREREG3 C1 = B₁ = 1 and consistency with the pilot | **confirmed** | bullet rewritten per round (pilot / extension / out-of-sample) |
| **EN-2** human review, unread † references, archive metadata | already tracked in `paper/RELEASE_CHECK.md` | a pre-submission gate, not a text defect | none |
| **EN-3(a)** abstract writes T₂ = 2π/log 2 | Theorem 3 states the rational used | cosmetic, optional | not applied |
| **EN-3(b)** "5·10⁻¹⁴" (Thm 2) vs "4·10⁻¹⁴" (l. 380) | distances between the printed points and the table centres: NaCl 0, ZnS 7.3e-15, CsCl 3.6e-14 | **not a defect**: Thm 2 covers three crystals (≤ 5e-14), l. 380 covers two (≤ 4e-14); both true | not applied |
| **EN-3(c)** `BG64` and `BST22` after `BST23` | bibliography keys listed | confirmed (cosmetic) | list sorted by key |
| **EN-3(d)** print the CsCl/ZnS Mellin identities in an appendix | — | optional addition | not applied |
| **FR-1** French translation stale (8 divergences) | known: it predates the V1 corrections (`CHANGES_V1.md`, "désynchronisé") | **confirmed, large** | **not applied here**: a section-by-section resynchronisation is its own task; the FR article stays stale until then |
| **COMP-1** "le terme 8·3^−s vaut 8/3" | 8·3^−(1+iT₂) = −2.2956 + 1.3569 i, modulus 8/3 | **confirmed** (false as written) | "est de module 8/3" |
| **COMP-2** hypotheses and the θ₂ bound missing in Ex. 8.5 | the solution uses τ^{5/2} (needs ½ ≤ Re s ≤ 5/2 and (log τ)ʲ/j! ≤ τ); the geometric-series step was skipped; both inequalities checked numerically | **confirmed** | hypotheses added to the statement, two-line derivation added to the solution |
| **COMP-3** f(1.46) printed −0.02 | f(1.46) = −0.0293162, f(1.45) = +0.0187949 | **confirmed** | −0,03 |
| **COMP-4** numbers absent from the check script | — | partly confirmed | assertions added for f(1.45), f(1.46), σ* ≈ 1.4539, 6e^{−10π} ≈ 1.4e-13, |8·3^{−s}| = 8/3 and its non-reality, the θ₂ inequalities. **Not done:** c* and |Z(1.9 + 9.4 i)| (the latter needs a zeta evaluation beyond the standard library), the exercise-number comments (5.6/6.4 vs 5.5/6.6: not checked against the compiled numbering), the note a(1) = −6 < 0, the Mellin pole remark in Ex. 5.5 |

Build: `xelatex` ×2 on both documents, 0 errors, 0 undefined references, 0 overfull boxes (article 12 pages, companion 11 pages); PDFs regenerated.
`python3 -I paper/cristaux_a_la_main_check.py` passes with the new assertions.

## Addendum (23 Dec 2026) — Table 3 and the "what was replayed" statements, after PR #17 (V2 closure of Table 3)

PR #17 (agy / Gemini, merged 22 Dec) supplies the two rows of Table 3 that were not fully confirmed by the second family. **Before changing
any statement, the producer re-ran the three independent certifiers of that report on its own machine** (cores shared, so 2–3× slower than
reported) and compared the outputs with the report:

| Certification | Producer's replay | Agrees with the report |
|---|---|---|
| F22b (NaCl zero of Thm 2 + 2 diamond zeros, 500 bits, radii 1e-8 and 1e-11) | windings 1 ± 3e-17 ×3, negative control at 1.9 + 9.4 i: 0 | every printed number |
| F39 (pent2, 7 rectangles; not in the article) | 0, 1, 0, 2, 0, 2, 0, total 5, planted control 1 ± 3e-23 | every number, and the internal counters (1549 pieces, 12438 evaluations, min 0.053554) |
| F37e (NaCl, t ≤ 11.1 T₂, 23 rectangles, 380 bits) | total 6, windings 1 in B1, B4, B5, B8, B10, B11, 0 elsewhere, planted control at t = 68: 1 ± 1e-22 | every number, and the counters (4789 pieces, 38412 evaluations, min 0.076040) |

This reproduces the **outputs** of agy's scripts; it does not re-derive the mathematics of its method (Chebyshev interpolation with a Cauchy–Hermite
remainder and an exact half-plane argument), which no one but a human reader has checked.

Changes to `article_charged_lattice_zeros.tex` (all in the direction of *more* verification, none promotes a tier):
1. Abstract: the last sentences no longer say that the Theorem-2 zero was not replayed and the in-sample alignment only partly.
2. Theorem 2, status: the NaCl certificate is now also covered by the second family (independent certifier, winding at two radii, refused negative control).
3. Theorem 3, status: the in-sample window is recounted on all 23 rectangles by an independent certifier, total 6, planted control at t = 68.
4. Table 3: two rows change ("not replayed" → confirmed; "partially confirmed" → confirmed); the caption cites the closure report and states what
   "confirmed" means (replayed or recomputed with the same result, **not** reviewed by a human).

Untouched on purpose: "No human has yet reviewed them", "Human review" in the limits, the F40 provenance caveat, and every tier statement.
The article builds (xelatex ×2, 0 errors, 0 undefined references, 0 overfull, 12 pages). **These are statements about the article's claims:
they wait for Xav.**

## Addendum 2 (23 Dec 2026) — French translation resynchronised (finding FR-1), PR #27 and #15 merged on Xav's instruction

`paper/article_charged_lattice_zeros_fr.tex` now follows the English text block by block: all the V1 corrections (abstract and framing,
Mellin lemma meromorphic with residue −1, c₂ > 0, Rouché remark, "Quel poids de preuve ?" with its three reservations and the F40
provenance caveat, related work with the seven references, search limits, version/DOI) and the V2 changes (protocol bullet per round,
statuses of Theorems 2 and 3, Table 3, meaning of « confirmé »). Bibliography sorted, seven entries added.
Parity check EN/FR by script: identical multisets of `\cite` keys (27), `\ref` (47), `\label` (22), identical counts of theorems, lemmas,
proofs, tables, figures and lists; no long decimal present in one language only. Both documents: xelatex ×2, 0 errors, 0 undefined
references, 0 overfull boxes (EN 12 pages, FR 13 pages). Both dated 23 December 2026. The English text remains authoritative.
Still open for the article: human reading of the proofs and of the † references, the reference version/DOI (`RELEASE_CHECK.md`),
and the remaining items of COMP-4 in the companion.

## Addendum 3 (23 Dec 2026) — polish, no new claim
EN-3(a): the abstract now notes that the certificates use a rational approximation of T₂. EN-3(d): the CsCl and ZnS theta series, their Jacobi
inversions and the Mellin formula are printed after Lemma 6 (EN and FR) instead of being referenced by directory name only; the two inversions
were rechecked numerically (differences ≤ 3e-31). COMP-4: assertion added for c* ≈ −0.825. Both articles rebuilt, 0 errors, 0 overfull.

## Addendum 4 (23 Dec 2026) — one caption corrected; state for the final reading
The third cross-family pass (report `V3_agy/ARTICLE_V3_REVIEW.md`, PR #34) re-read every passage changed since 21 December and found one
factual slip, now corrected in both languages: the caption of Table 3 said that the closure report "supplies the last two rows", while it
supplies rows 5 and 7 (Theorem 2 for NaCl, Theorem 3 for t ≤ 11.1 T₂); row 8 (Lean) comes from the report of 20 December. The caption now names
the two rows. The same pass agreed that EN-3(b) is not a defect (both printed bounds hold; the exact distances are 6.64e-15 for ZnS and
3.76e-14 for CsCl, where the table above quoted the float subtractions 7.3e-15 and 3.6e-14). No claim, number or status changes.
Both articles rebuilt: xelatex, 0 errors, 0 undefined references, 0 overfull boxes, EN 12 pages, FR 13 pages; identical counts in both languages (`\cite{` 25, `\ref{` 50,
`\label{` 22).

What the final human reading still has to settle (nothing here can be closed by a model):
1. the proofs of Lemmas and Theorems 1–4 as written;
2. the references marked † (cited from bibliographic data, not read);
3. the reference version and DOI in "Data, code and disclosure" (`RELEASE_CHECK.md`): a release that contains the article must be published first;
4. whether anything from F44–F48 (witnesses, further crystals, the fine alignment count) enters this article or a later one: none of it is in;
5. the tiers: every result is still "proposed".

## Addendum 5 (24 Dec 2026) — article completed on Xav's instruction ("complete l'article")
1. **Limits, new item 7, "Computations made after this article, not among its claims"** (EN and FR). Three follow-ups are reported in a
   few lines each, as pointers and not as theorems: (a) F45, the alignment test on CsCl and zinc blende (11 of 11 for zinc blende; 6 of 9
   for CsCl, which fails the preregistered threshold, and the wrong-period control failed too), so the article now says that the alignment
   is not a general property; (b) F46–F48, one certified strip per further structure, isolated strips only; (c) F44, the witnesses.
   Who replayed what is stated, including that two CsCl sub-rectangles were run by the producer with the verifier's program.
2. **Version of reference**: the bracket is replaced by "release 3.16.0 (git tag v3.16.0)", with the statement that this release has no
   DOI of its own yet. No Zenodo version is published by this change.
3. Date: 24 December 2026. Both articles rebuilt: 0 errors, 0 undefined references, 0 overfull boxes, EN 13 pages, FR 14 pages; identical
   counts of `\cite{`, `\ref{`, `\label{` in both languages.
No theorem, number or status of Sections 1–7 changes. **Item 7 brings F44–F48 into the text for the first time: it waits for Xav's
reading**, like the proofs, the † references and the tiers.

## Addendum 6 (24 Dec 2026) — "improve and finish the article" (Xav)
The article said in one place only (Limits, item 7) that the alignment fails for CsCl, while the abstract, the discussion of the evidence
and the title still read as if it might be general. Four places now say it, with the same numbers (checked against
`experiments/F45_alignement_cscl_zns/RESULT.md`: zinc blende 11 of 11, CsCl 6 of 9).
1. **Abstract, item (iii)**: one sentence on the later count and its consequence.
2. **"How much evidence is this?"**: a fourth reservation, "other crystals do not all behave alike"; "three reservations" becomes "four".
3. **Limits, item 2** (zinc blende to 2.17): the margin rule asked for there now exists for other structures and has not been run on
   these six strips.
4. **Limits, item 3** (power of the test): the test on new crystals asked for there was run and does not support a general alignment.
5. Title page: "submitted for human review".
EN and FR rebuilt: 0 errors, 0 undefined references, 0 overfull boxes, 13 and 14 pages; `\cite{` 25, `\ref{` 52, `\label{` 22 in both.
No theorem, number or status changes. Left to Xav: the title still says "beat-aligned zeros of charged lattice sums", which now
overstates (the alignment is certified for rock salt, observed for zinc blende, refuted for CsCl); a title naming rock salt would be
more exact. Also still open: human reading of the proofs, the † references, tiers, a DOI for the cited release.

## Addendum 7 (24 Dec 2026) — title, on Xav's decision ("change le titre pour nommer le sel gemme")
Title: "Zero-free half-planes of charged lattice sums and beat-aligned zeros of rock salt" (FR: « Demi-plans sans zéro des sommes de
réseau chargées et zéros du sel gemme alignés sur les battements »). The half-planes concern the three crystals; the alignment is
certified for rock salt only. The companion `cristaux_a_la_main_fr.tex` and the README quote the new title. The three PDFs were rebuilt
(0 errors; 13, 14 and 11 pages). The PDFs attached to the GitHub release v3.16.0 keep the old title: the tag is not moved.

## Addendum 8 (24 Dec 2026) — release 3.16.1
The article, README, CITATION.cff and .zenodo.json name release 3.16.1 (tag v3.16.1), the first release that carries the new title and
addenda 6 and 7. Release 3.16.0 is left as it was. No Zenodo version is published by this change.

## Addendum 9 (24 Dec 2026): author's review

Xav stated on 24 Dec 2026 that he has reviewed and approves the article and is responsible for it. Title page, abstract, reservation list, status-table caption, limitation on human review, disclosure and the dagger note now say: read and approved by the author; no mathematician other than the author has read the proofs; no tier set; dagger references cited from bibliographic data. No result, number or tier changed. Wording chosen by the producer (Claude) from that statement.

Release 3.16.2 (tag v3.16.2) is the first that carries this wording; article, README, CITATION.cff and .zenodo.json name it.

## Addendum 10 (25 Dec 2026): Zenodo

On Xav's request, release 3.16.3 is deposited on Zenodo (DOI 10.5281/zenodo.25485659); the article cites it and the alphaXiv preprint. No result or number changed.
