# Note d'intégration (producteur, 24 déc. 2026)

Rapport d'agy (seconde machine), intégré tel quel sauf trois remplacements de chaînes dans les fichiers : le nom de la machine du
swarm (`SWARM_NODE`), le répertoire personnel de la machine de relecture (`HOME`) et un disque (`NODE_DISK`). Le fichier `SHA256SUMS`
de ce dossier a été régénéré après ces remplacements ; les empreintes d'origine sont dans l'historique de la branche.

Suite donnée : les constats de ce rapport et de `../review_agy_pr67_pr78/` ont été corrigés dans les deux contributions amont le
24 déc. (voir `../pr67_cp408_409/` et `../pr78_cpt01_audit/`, copies à jour). L'étape « publication sur le bus du swarm » décrite dans
`amcp_event.json` n'a pas été exécutée par le producteur. Aucun palier promu.
