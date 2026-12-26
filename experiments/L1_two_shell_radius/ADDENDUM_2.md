# ADDENDUM 2 à PREREG L1 — 27 déc. 2026, après le deuxième passage (encore interrompu avant les objets)

Rédigé avec l'assistance d'une IA. Sortie conservée : `out/l1_run2_failed.txt`, `.err`. Aucune grandeur des 21 objets vue.
La correction de T3 de l'addendum 1 plantait encore (e^(6000) quand l₂ − l₁ ≈ 10⁻³ : le rayon r ≤ 1/(l₂−l₁) est alors
énorme). Second défaut du même script. T3 compare désormais les **logarithmes** des deux membres ; même graine, mêmes
lois. La marge rapportée est donc log(membre gauche) − log(borne).
