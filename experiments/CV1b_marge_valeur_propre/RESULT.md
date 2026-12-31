# CV1b — résultat

Rédigé avec l'assistance d'une IA (Claude). Palier X. Aucun palier posé.

Pré-enregistrement : `PREREG.md` (sha256 87e7f33a…, figé avant le calcul). Commande :
`python3 check_marge.py > run_output.json` (numpy, scipy, SCS ; 6,5 s sur un cœur). Code de sortie 0.

| Prédiction | Mesure | Verdict |
|---|---|---|
| P1 graphes : SDP exact ⟺ L_viol ⪯ L_sat | 303 graphes gardés (129 exacts, 174 inexacts), 0 désaccord | tenue |
| P2 borne nécessaire sur les exacts | jamais violée | tenue |
| P3 borne suffisante | vraie sur 90 graphes, tous exacts | tenue |
| P4 cycles, accord à trois | 319 cycles gardés (63 exacts, 256 inexacts), 0 désaccord | tenue |
| P5 témoin négatif littéral (a·Σw ≤ 1) | 67 désaccords sur 319 (21 %) | tenue |
| P6 non-vacuité | au moins 63 instances par classe | tenue |

Mises de côté : 7 graphes par la marge (|μ| < 10⁻⁴), 1 graphe et 1 cycle par l'écart du SDP.

**Mutant sans la marge** (garde désactivée, même graine) : 310 graphes gardés, toujours 0 désaccord. Sur ce
tirage, la marge ne change donc pas le verdict ; elle protège contre le cas limite trouvé par la relecture de
CV1, qui ne s'est pas présenté ici. Nous ne prétendons pas qu'elle ait été nécessaire.

Ce tour ne dit rien des familles WP5 (aucune instance ±J Erdős–Rényi ni J gaussien).
