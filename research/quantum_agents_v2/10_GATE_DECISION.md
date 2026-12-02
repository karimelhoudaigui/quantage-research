# Décision de gate P2-RYD-00

Date : 19 novembre 2026. Le cycle est clos comme **blocked**, non comme résultat expérimental.

## Résultat de la décision

- Le projet « agents pour atomes neutres jusqu'au QPU » n'est pas assez différencié : un workflow Pasqal de ce type est publié dans Dalyac et al., arXiv:2607.25834v1.
- Le sujet ciblé sur la préservation sémantique et matérielle d'une demande analogique Rydberg au travers de Pulser pourrait être distinct, mais la recherche effectuée n'établit pas sa nouveauté.
- L'agent indépendant de revue n'a pas rendu de rapport, échouant avant son premier tour avec `400 The requested model is not supported`. L'auto-revue documentée n'est pas indépendante.
- Les critères d'effet minimal, le résultat primaire, la taille statistique et le protocole réservé ne sont pas gelés.
- Aucun pilote, code, génération, simulation ou test réservé n'a été exécuté; aucune donnée C23 n'a été lue.

## Conséquence

Ne pas présenter l'IR ou les vérificateurs comme contribution démontrée et ne pas modifier les résultats C19/H19/C12/C13. Les exemples 101→104 ns et layout manquant restent des découvertes historiques de C13, uniquement régression de développement, jamais cas de test nouveau.

## Conditions de reprise

Reprendre une seule nouvelle étape de recherche après réception d'une relecture bibliographique/protocole indépendante et d'une décision humaine sur la question et métrique primaire. Les cas de test doivent avoir des annotations distinctes, être séparés par intention/groupe/genre et ne pas réutiliser les sondes C13 comme observations scorées. Le choix de solveur reste hors portée jusqu'à présence de méthodes admissibles et de régimes de coût comparables. C23 et C28 sont intacts et ne sont pas relancés.

## Réexamen du 30 novembre 2026

La décision ci-dessus demeure l'enregistrement historique. Le [dossier P2-RYD-01](../../runs/20261130-p2-ryd-01-decision/summary.md) fournit les trois avis distincts et une [décision proposée](../../runs/20261130-p2-ryd-01-decision/decision.md). Les sous-agents n'ont pas participé à la rédaction du socle intégré, mais partagent le contexte initial et le service de modèles. Aucun nouvel accord humain ni arbitrage scientifique externe n'a été identifié. Le prototype et l'évaluation restent bloqués.

## Reprise locale du 30 novembre

Le porteur a demandé l'exécution de la construction. L'[interprétation de cette décision](../../runs/20261130-p2-ryd-02-prototype/authorization.json) et l'[avis distinct](../../runs/20261130-p2-ryd-02-prototype/independent-gate-review.md) ouvrent le prototype sur le profil étudié. Le [cycle P2-RYD-02](../../runs/20261130-p2-ryd-02-prototype/summary.md) se clôt après qualification locale. La comparaison prospective conserve son propre gate, avec notamment voie opératoire commune et annotation indépendante.
