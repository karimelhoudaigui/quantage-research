# Baselines et attribution

Définitions historiques A–F conservées comme correspondances. Les scores C19/H19 concernent une autre tâche et n'entrent dans aucun contraste.

| Variante | Rôle | Correspondance |
|---|---|---|
| Compilateur déterministe spécialisé | Même contrat, grammaire annoncée, production du profil Pulser et évaluateur déclaratif sans LLM. Abstention explicite hors grammaire. Comparer réussite et coût de couverture sur son domaine et sur l'ensemble. | A |
| Génération directe | Même modèle et contrat sans instructions du toolkit. | B |
| Toolkit Pasqal seul (P) | Référence principale : mêmes contrôles natifs applicables, tests et procédure de revue. Fixer la décision d'acceptation locale à l'avance. | Ajout P, remplace B comme comparateur primaire. |
| P + contrôle structurel (S) | Même candidat et mêmes contrôles natifs, ajouter L1 seulement. | C, appliqué au toolkit. |
| P + critique par un second agent | Critique générale, identités/informations/budget tracés. | Ajout, étude de comparaison de critiques. |
| P + autorévision | Second essai générique apparié en budget avec la réparation. | D |
| P + QuantAge sans réparation (Q) | Mêmes candidats, verdict natif et veto spécialisé fixé. | F |
| P + QuantAge avec réparation | Même état initial, diagnostic local, au plus une révision, contrôle intégral, budgets comparables. | E |

## Premier contraste

P vs Q constitue l'unique contraste primaire avec candidats communs et décisions indépendamment évaluées. S est une ablation secondaire, à inclure ou écarter lors du gel sur la base des essais de développement et de son coût. La collecte réservée ne décide pas de son inclusion. Un petit corpus peut exercer le compilateur déterministe pour vérifier la force de cette référence sans fusionner ses sorties dans le test de filtrage. Enregistrer sa couverture formelle et ses échecs. Si le compilateur résout déjà correctement le besoin de construction à partir du contrat, restreindre la question à l'audit d'artefacts externes ou reconsidérer l'intérêt du volet agentique.

Conserver les contrôles natifs par version et application. Le signal de GO matériel du script de scan est lié à un protocole avec bruit et à ses objectifs. Conserver le signal et documenter son statut pour ce profil idéal. La règle de verdict d'acceptation locale est fixée avant tout résultat avec revue distincte. Elle indique quelles sorties natives s'appliquent, quelles décisions humaines sont requises et comment les règles hors profil s'enregistrent. Elle ne doit ni désactiver des vérifications natives pertinentes ni convertir automatiquement un GO/NO-GO matériel en verdict de fidélité au contrat. Si aucun verdict natif local crédible et reproductible ne peut être défini, arrêter ce contraste et proposer un autre scénario.

Réparation et pipelines complets : partir des mêmes demandes et, pour comparer les réparateurs, des mêmes candidats. Conserver modèle, appels/révision, plafond de tokens, outils, temps et information comparable. Documenter les différences intrinsèques du contexte et du calcul et chaque coût réel. Le même évaluateur aveugle tranche tous les bras. Mesurer séparément l'effet d'une clarification ou d'un chemin d'observable partagé ajouté à l'intégration, avant d'en généraliser les résultats au toolkit natif. [Audit Pasqal](../../runs/20261130-p2-ryd-01-decision/pasqal-audit.md).
