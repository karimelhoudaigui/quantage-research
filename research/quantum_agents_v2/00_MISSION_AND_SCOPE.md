# Phase 2 — mission et périmètre

Cadrage révisé le 30 novembre 2026, soumis à décision. Le [gate historique P2-RYD-00](10_GATE_DECISION.md) reste bloqué. Le [dossier P2-RYD-01](../../runs/20261130-p2-ryd-01-decision/summary.md) consigne la reprise documentaire et l'avis distinct.

## Mission

QuantAge est proposé comme couche indépendante de vérification scientifique, de diagnostic et de réparation bornée pour les artefacts Rydberg du Neutral Atom Toolkit. Parcours visé : demande archivée → contrat établi indépendamment → spécification et artefact candidats → contrôle de l'artefact effectif et de l'observable → acceptation dans le profil, rejet ou abstention. Une révision du candidat déclenche un contrôle complet. Le toolkit reste la chaîne de génération, d'émulation et de revue de référence.

La première étude concerne la conformité à un **contrat fourni**. Sa fidélité à la demande est une hypothèse de l'étude. Une étude de bout en bout devra vérifier indépendamment l'étape demande → contrat et attribuer séparément les erreurs de formulation et de réalisation. Le partage du même contrat opérationnel avec chaque bras est requis pour attribuer un effet au filtrage.

## Première tranche proposée

1 à 4 atomes, géométrie 2D fixe, état produit tout `g`, canal Rydberg global, segments constants, interactions idéales finies, trois familles d'observables finales. Version et périmètre d'intégration dans la [spécification physique](03_QUANTUM_TASK_SPECIFICATION.md) et le [contrat de vérification](05_VERIFICATION_CONTRACT.md). La taille est un choix de calcul local. Les réductions d'atomes, substitutions de mesures ou changements d'interactions exigent une modification explicite de la question et du contrat avant comparaison.

Bruit matériel calibré, EOM, modulation physique, adressage local, modèle XY, QUBO/MIS génériques, photonique, choix universel de solveurs et QPU sont hors profil. Les demandes correspondantes restent enregistrées avec leur motif d'abstention. C13 fournit un précédent de développement, les résultats C19/H19 et les échecs C23/C28 conservent leur portée historique.

Budget externe 0 €, QPU désactivé. Aucune action de publication ou de soumission. Le prototype et l'évaluation prospective exigent des décisions séparées.
