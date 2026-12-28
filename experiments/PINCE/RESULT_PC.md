# RESULT_PC — lot PC de « Pince » (28 déc. 2026)

**Verdict.** 2,196 (PR 57, `h117.py`) et 2,2065 (F41, `dom_diamond_v3.py`) mesurent **la même quantité** : le seuil
de dominance de la première couche de la blende (et du diamant), avec les mêmes coefficients |a(n)| (0 écart pour
n ≤ 20 000). Ce sont deux majorants certifiés du même seuil vrai, situé dans ]2,195 ; 2,196[. **Aucun calcul n'est faux.**
L'écart tient à la borne de queue : F41 prend tout ℤ³ (densité 1), h117 prend la densité de classes 1/8. La queue de
F41 est environ 8 fois plus large (0,0265 contre 0,0032 du premier terme, à σ = 2,196).

**PC1** : tenue par sa seconde branche (« la queue est traitée autrement ») ; sa phrase « même quantité ⇒ un calcul
faux » était fausse. Détail, lignes de code et tableau : `PC.md`.

**Rejeu** (après le tag `prereg/PINCE`) : `h117.py` identique à la sortie commitée (hors `seconds`) ; `dom_diamond_v3.py`
identique à `E1/v3_run_output.txt` (k = 4413). Pont : `PC/pc_bridge.py` → `PC/pc_bridge_output.txt`.

Statut : aucun palier posé ; X/B selon les scripts d'origine. V2 (agy) due. Rien modifié dans `paper/`.
Non fait : PA, PB ; `estim_nacl.py` non exécuté.

| Fichier | sha256 |
|---|---|
| `PREREG_PINCE.md` | `ad87494ed4f984b39e06c8f254b2264d9fb824f1121164be4209fbb21911f068` |
| `estim_nacl.py` | `3407b4f0179c75240668d430bdb42d43d68f006fa20c8d0ebe7ae1f4aed6b6b8` |
| `PC/pc_bridge.py` | `f1ab495c594a95aaf3e4a9f8249907821e43b423007abc5980e02672989a6119` |
| `PC/pc_bridge_output.txt` | `e78d2a02c35e968d3984c02733b4c20135ef9d59cff4ddcd7d5f45ae86d23fc3` |
| `PC/h117_replay_output.json` | `823798057f0dc909958f0dc0fbf6d3f7bce8f0bd8c735e7c429d9c1f17234147` |
| `PC/f41_v3_replay_output.txt` | `9d3bef3c5b0c8ec1f7e5a11f64a6252a3cbc54f78381b8320e5467f3a2cd2367` |
