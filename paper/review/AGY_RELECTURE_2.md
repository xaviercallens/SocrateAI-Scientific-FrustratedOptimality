# Seconde relecture inter-familles de l'article (Antigravity / agy)

Objet : faire relire par Gemini (autre famille que le producteur, Claude) la version corrigée de l'article, sa
traduction française et le compagnon « à la main ». Le premier rapport (commit 45858fd) est dans
`v2_gemini_2026-12-21/article_review/` ; il ne couvre pas les corrections faites ensuite.

Commit à relire : `b101fe6` (ou plus récent sur `main`).

## 1. Préparer un worktree isolé (une fois)

```sh
cd ~/xdev/AgoraSwarmHermes && PYTHONPATH=src python3 -c "
from pathlib import Path
from agora_control.integrations.worktree_manager import create_isolated_worktree
print(create_isolated_worktree(repo_dir=Path('$HOME/SocrateAI-Scientific-FrustratedOptimality'),
      worktrees_root=Path('/mnt/data/xdev-cache/agora-wt'), tool='agy', task_id='v2-article-review-2', base_ref='b101fe6'))"
```

## 2. Vérifier le quota (une ligne)

```sh
cd /mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-article-review-2
agy --model "Gemini Carbon (High)" --mode auto --print-timeout 60s -p "Reply with the single word OK."
```

Si la réponse est `RESOURCE_EXHAUSTED (code 429)`, attendre le délai affiché. Ne pas basculer agy sur un modèle
Claude : ce ne serait plus une vérification inter-familles.

## 3. Lancer la relecture (en arrière-plan, environ une heure)

```sh
S=/mnt/data/xdev-cache/agora-wt/agy-scratch/article2; mkdir -p $S
cp ~/SocrateAI-Scientific-FrustratedOptimality/paper/review/AGY_RELECTURE_2.md $S/
sed -n '/^BRIEF START$/,/^BRIEF END$/p' $S/AGY_RELECTURE_2.md | sed '1d;$d' > $S/brief.md
cd /mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-article-review-2
setsid nohup agy --model "Gemini Carbon (High)" --mode auto --print-timeout 60m \
  --log-file $S/agy.log -p "$(cat $S/brief.md)" > $S/stdout.txt 2> $S/stderr.txt < /dev/null &
```

Le rapport apparaît dans `review_article_2/REPORT.md` du worktree, souvent quelques minutes avant la fin du processus.

Dans l'application Antigravity (interactif) : ouvrir le dossier du worktree, choisir Gemini Carbon (High), coller le
texte entre `BRIEF START` et `BRIEF END`.

## 4. Après le rapport

Le producteur (Claude, ou toi) lit tout le rapport (texte non fiable), confirme chaque constat par une commande
indépendante, copie le rapport sans le modifier dans `v2_gemini_2026-12-21/article_review_2/` (en remplaçant le
répertoire personnel par `$HOME`, et en le signalant), puis corrige dans des commits séparés. Il suffit de dire
« intègre la relecture 2 » à Claude.

## Brief (à coller tel quel)

BRIEF START
You are an independent referee from a different AI model family. You did NOT write the documents below. Try to refute them, as a demanding referee for a good mathematics journal (Experimental Mathematics, Math. Comp.).

Worktree: the current directory, commit b101fe6. Documents:
- paper/article_charged_lattice_zeros.tex (English, authoritative) and its PDF;
- paper/article_charged_lattice_zeros_fr.tex (French translation);
- paper/cristaux_a_la_main_fr.tex (French teaching companion: exercises and solutions redoing every reduction lemma by hand) and paper/cristaux_a_la_main_check.py.
A first referee report by your family, on the earlier commit 45858fd, is in v2_gemini_2026-12-21/article_review/ (REPORT.md, NOTE.md). Read it, but re-check rather than trust; the NOTE says which findings were acted on.

Tasks, in order:
1. Follow-up of the first report: for each of its 19 findings, say whether the new text fixes it, fixes it partially, or not, with the line of the .tex. Flag any fix that introduced a new error.
2. New material in Section 3 of the English article: Lemma "Mellin representation" (formula, the claim that Lambda is holomorphic on C minus {0}, the tail bound 32 e^{-0.7 pi T} for T >= 40 and 1/2 <= Re c <= 5/2, and its proof), the NaCl torus-checker variant paragraph, the controls listed under "Protocol", and the rational T2 = 9.0647202836 in Theorem 3. Check each statement against the code (experiments/F40_beat_outofsample/E1/f40.py, experiments/F37_harmonic_localisation/E1/f37c.py, experiments/F33_torus_cert/E1/check_cert.py, experiments/F42_smooth_torus/E1/check_cert42.py) and against the output files.
3. Every number in the English article against the repository outputs, line by line, including Table 2 (now 13 rows, three of them from experiments/F29_harmonic_holdout) and Figure 1. Recompute at least the three zeros with 1.52 < sigma < 1.55 and two other rows with your own mpmath code.
4. The exact dominance recomputation experiments/F32_dominance/E2_exact (coef.py, domx.py, output.txt): read the code, rerun it (about 15 min with /mnt/data/xdev-cache/venv-arb/bin/python3), compare with your own computation.
5. French translation: compare it with the English version paragraph by paragraph. Report every difference of mathematical content (numbers, hypotheses, quantifiers, statuses), not style.
6. Teaching companion: check every exercise statement and every solution in Appendix A for mathematical correctness at the level claimed (French classes préparatoires plus three admitted facts of complex analysis). Run python3 -I paper/cristaux_a_la_main_check.py and check that each number printed in the document is asserted there. Report any exercise whose statement is false, whose hint is misleading, or whose solution has a gap.
7. Literature: are the descriptions of DH36, SW09, BJ30, JT45, BM08, BST23, SS18 correct? Give exact bibliographic data only if you are sure; do not invent references.

Resource rules: heavy computations only with `taskset -c 4,5 nice -n 19`, one at a time, at most 30 minutes of computation in total. Do NOT modify any file outside the folder review_article_2/. No commit, no push, no PR, no comment anywhere, no contact with anyone.

Output: review_article_2/REPORT.md with a verdict (accept / minor revision / major revision / reject) for the article, a separate verdict for the French translation and for the companion, then numbered findings, each with severity (blocking / important / minor), exact location (file and line), evidence (file:line, or command and output) and a proposed fix. Put every script you write and its raw output in review_article_2/.
BRIEF END
