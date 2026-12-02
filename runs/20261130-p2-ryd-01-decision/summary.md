# P2-RYD-01 — dossier de décision livré, prototype bloqué

Le 30 novembre 2026. Cette étape documentaire traite la question `many_body` du backlog. L'étape suivante requiert une décision humaine identifiée. Aucun candidat P2, code vérificateur, pilote, benchmark, preuve Lean, inférence expérimentale ou résultat Rydberg nouveau n'a été produit.

## Dossier

| Pièce | Résultat |
|---|---|
| [Inventaire](inventory.md) | HEAD propre au départ, issue 1 agenda, issue 2 revue en lecture seule. Aucune autorisation ultérieure repérée. Dépendances et limites réellement observées. |
| [Audit Pasqal](pasqal-audit.md) | Toolkit 1.2.0 à `ee644ccf3cd2d854a354695291efc5228b4b4ccb`, CI Pulser 1.9.0. Des contrôles natifs existent au niveau de la spécification, du Device, des tests d'observable et de l'émulation. L'audit statique décrit les différences entre consignes et code, et le point d'intégration par fichiers. |
| [Revue bibliographique](literature-audit.md) | Antériorités proches en vérification/synthèse analogique et contrôle d'artefacts. Dalyac distingue recensés et classés. L'effet incrémental en usage et la nouveauté restent ouverts. |
| [Profil](../../research/quantum_agents_v2/03_QUANTUM_TASK_SPECIFICATION.md) et [contrat](../../research/quantum_agents_v2/05_VERIFICATION_CONTRACT.md) | 1–4 sites, évolution idéale, comparaison du contrat indépendant aux commandes Pulser effectives et au chemin de calcul de l'observable. Préconditions d'export, obligations, diagnostics, abstention et réparation bornée spécifiés. |
| [Protocole proposé](../../research/quantum_agents_v2/09_EXPERIMENT_PROTOCOL.md) | P vs P + filtre sur octets communs. Baisse appariée de `E/N` primaire, perte correcte et plancher absolu, analyse d'inconnus et sensibilité d'effectif. Aucun effectif confirmatoire décidé. |
| [Revue adverse](adverse-review.md) et [décision](decision.md) | Processus distincts du rédacteur, contexte initial et service de modèles communs, aucune revue humaine externe. Objections intégrées à la conception et prérequis encore ouverts. |

## Limites déterminantes

La version locale de Pulser est 1.7.2. Le pin 1.9.0 reste à qualifier. Le chemin natif peut exécuter un constructeur et un callback Python. L'export sûr, l'évaluateur partagé, la règle de verdict natif idéal, les tolérances, l'isolation réelle, les ressources et les annotateurs prospectifs restent à établir. Un test des seules mutations ne mesure pas la fréquence des erreurs du toolkit. C13 sert de régression et C19/H19 de contexte historique. C23 et C28 sont exclus de toute exécution.

Le [protocole de reprise](protocol.md) et le [journal de validation](validation.json) tracent les contrôles effectués et leur portée. Les contrôles de structure et tests ciblés existants n'établissent aucun résultat de l'étude. Le manuscrit Markdown et TeX ajoutent une note de transition au texte C19. La [tentative de compilation hors ligne](paper-build.json) échoue sur l'absence de `fontspec.sty` dans le cache local. Le PDF du 19 novembre reste disponible.

Action attendue : consigner la revue scientifique indépendante ou son acceptation pour cette étape, valider la question et `ΔE`, puis décider du prototype local déterministe. Le pilote nécessite une décision autonome.
