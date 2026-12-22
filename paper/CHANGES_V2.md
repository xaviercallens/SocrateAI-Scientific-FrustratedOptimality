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
