# PB, porte 0 — le théorème d'équivalence de Bohr, lu à la source

Lu le 28 déc. 2026 dans le source TeX de M. Righetti, « On Bohr's equivalence theorem », arXiv:1601.05212v3 (30 nov. 2016),
fichier `intro.tex`, lignes 21-47. Bohr, Math. Ann. 79 (1918), Satz 3 et 4, n'a **pas** été lu : l'énoncé ci-dessous est celui de Righetti.

## Énoncés (traduits, notation de Righetti)
- Séries de Dirichlet générales f(s) = Σ a(n) e^{−λ(n)s}. Une base B de Λ = {λ(n)} : famille Q-libre qui engendre Λ, avec Λ = R B.
- **Équivalence** : f ∼ g s'il existe une suite réelle Y avec b(n) = a(n) e^{i(RY)_n} pour tout n.
- **Théorème A** (Bohr, Satz 4) : si f₁ ∼ f₂ convergent absolument pour σ > α, elles prennent le même ensemble de valeurs dans
  tout demi-plan ouvert σ > σ₀ ≥ α. Remarque de Righetti : vrai aussi pour les bandes verticales ouvertes.
- **Théorème B** : S_f(σ₁, σ₂), valeurs de f dans la bande α ≤ σ₁ < σ < σ₂, vaut {g(σ) : σ ∈ ]σ₁, σ₂[, g ∼ f}. Si Λ a une base
  entière (cas des séries ordinaires, λ(n) = log n, base {log p}), l'**adhérence** de V_f(σ₀) (valeurs sur la droite σ = σ₀)
  vaut {g(σ₀) : g ∼ f}. Le TeX écrit `\conj{V_f(\sigma_0)}` : il s'agit bien de l'adhérence (la conversion PDF perd la barre).

## Ce que PB utilise
Pour une série ordinaire Z(s) = Σ b(n) n^{−s} absolument convergente pour σ > 3/2, et χ complètement multiplicative avec |χ(p)| = 1,
F_χ(s) = Σ b(n) χ(n) n^{−s} est équivalente à Z : prendre y_p = arg χ(p), alors (RY)_n = Σ_p v_p(n) y_p.
Si F_χ(s₀) = 0 avec Re s₀ = σ₀ > 3/2, alors F_χ'(σ₀) = 0 pour χ'(p) = χ(p) p^{−i Im s₀}, encore équivalente. Le théorème B donne 0 ∈ S_Z(σ₀ − ε, σ₀ + ε)
pour tout ε > 0 : **Z a des zéros de partie réelle aussi proche de σ₀ qu'on veut. Donc σ*(Z) ≥ σ₀.** La porte est franchie.
Aucune simplicité du zéro n'est requise ; une configuration réelle (χ = ±1) avec un changement de signe certifié de F_χ sur l'axe réel suffit.

## Remarques
- Cohérence avec PA : pour Leech, l'adhérence de V_Z(σ*) contient 0 (configuration θ*) sans que 0 soit une valeur prise sur la droite.
  Le théorème B ne dit rien de plus. Cela ne contredit pas la non-atteinte proposée dans `PA.md`.
- Bombieri–Mueller (2008, lemme 1) et Bombieri–Ghosh (2011, p. 240) donnent des versions particulières (cités par Righetti, non lus).
