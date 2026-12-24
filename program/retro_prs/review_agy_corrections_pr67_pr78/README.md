# Relecture par agy des corrections de #67 et #78 (24 déc. 2026)

Troisième passage de la seconde famille (Gemini) sur nos deux contributions amont, cette fois sur les corrections poussées le 24 déc.
(têtes `c3a8a8f4` et `9dfb562e`). Verdict pour les deux : **conforme en l'état**, aucune correction demandée.

- Les 5 constats antérieurs sur #67 et les 6 sur #78 sont déclarés corrigés, chacun avec sa commande.
- Sorties rejouées à l'identique ; `assemble.sh` donne le même fichier depuis la racine, son dossier et l'extérieur.
- Nouveaux mutants Lean : deux rejetés ; un troisième (hypothèses verrouillées sur K = c = W = 1, t ≤ 2) survit, ce qui illustre la
  limite déjà écrite dans le README (témoins petits).
- Comparateur de #78 : quatre nouvelles entrées adverses détectées ; une clé `Symbol` n'est pas vue (remarque non bloquante).
- **Constat nouveau, non traité** : dans le bloc `phases` de `CP-T01/check.js`, réduire les puissances modulo `p` au lieu de `p²`
  survit (une quatrième famille d'éditions survivantes). Compatible avec « the edits are not exhaustive » ; à ajouter si l'on
  révise encore #78.

Non revérifié par le producteur (Claude) : ce rapport est versionné tel que reçu, chemins de machine remplacés par des marqueurs ;
son journal interne et son dossier de travail Lean ne sont pas versionnés. Aucun palier promu.
