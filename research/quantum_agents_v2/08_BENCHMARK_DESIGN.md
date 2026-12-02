# Benchmark prospectif — données requises

Le cadre couvre des demandes avec contrat fourni, et les candidats effectivement produits par une version figée du toolkit. Pour prévoir le dénominateur en usage, inscrire une demande avant la génération. Un seul candidat initial par demande dans l'analyse principale; aucun remplacement après timeout, sortie absente, contrat ambigu ou non inspection. L'unité d'appariement est la demande et son candidat initial, quand il existe. L'unité de séparation et d'échantillonnage est la famille d'intentions.

| Partition | Source et usage |
|---|---|
| Développement | Exemples publics Pasqal, C13, fixtures et mutations discriminantes. Familles connues. Chaque mutation doit toucher effectivement l'obligation visée; transformations équivalentes comme contrôles positifs. Les erreurs injectées estiment une sensibilité conditionnelle, pas leur fréquence dans des générations naturelles. |
| Pilote exploratoire | Nouvelles familles déclarées avant exécution. Étudier notamment export, taux d'observation déclarative, reproductibilité des contrôles, étiquetage et coûts. Les cas et seuils restent hors test final si utilisés pour régler un composant. |
| Test réservé | Nouvelles familles selon critères prospectifs de géométrie, structures de segments et intentions/observables. Même famille pour variantes linguistiques, permutations, paramètres et mutations apparentées. Version, composition, provenance, seeds et allocation gelées avant accès. Séparer par famille d'intentions; mesurer ou annoncer si une famille teste aussi géométrie ou opération nouvelle. |

## Annotation et arbitrage

Un rôle fixe et valide le contrat à partir des sources avant le candidat. Pour le gold, deux annotateurs distincts de l'auteur des cas, de la génération et de l'implémentation étiquettent indépendamment la catégorie puis expertisent les données du candidat à l'aveugle des décisions de bras. Un arbitre distinct résout les désaccords documentés; journaliser accord brut, matrice de désaccord et nombre restant indéterminé par catégorie. Les artefacts sans sortie sont tracés comme tels; pour les candidats existants mais non décidables, conserver les inconnus avec bornes. Aucun annotateur humain n'est engagé pour l'instant. Avant essai, vérifier accès et isolation du gold; les rôles techniques n'avaliseront pas seuls le gold final.

| Catégorie avant scoring | Décision correcte prévue |
|---|---|
| Contrat résolu, candidat fidèle et profil satisfait | Acceptation dans le profil. |
| Contrat résolu, contradiction déterminante établie | Rejet avec obligation et témoin. |
| Demande ambiguë, obligation déterminante non résolue | Abstention et clarification ciblée. |
| Contrat contradictoire de manière démontrable | Rejet avec preuve de contradiction avant toute acceptation. Si interprétation contradictoire seulement soupçonnée, abstention. |
| Demande ou artefact hors profil sans contradiction démontrée | Abstention avec motif. |
| Pas de sortie, incident ou preuve non accessible | Aucun service accepté, incident/abstention distincte. |

Une acceptation en présence d'une catégorie qui n'autorise pas l'acceptation compte comme erreur établie si le gold est déterminé. Sur gold inconnu, borne basse et haute. Le coût de préparation/arbitrage des contrats et celui du gold sont mesurés séparément. La fidélité de bout en bout nécessiterait en plus une évaluation indépendante du contrat par rapport au texte.

Aucun fichier de données pour P2 n'est gelé ou consulté dans le dossier de décision. C13 est connu, et C23 reste réservé. [Protocole](09_EXPERIMENT_PROTOCOL.md).
