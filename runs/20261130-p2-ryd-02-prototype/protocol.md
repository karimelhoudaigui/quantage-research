# P2-RYD-02 — qualification du prototype RYD-IDEAL-1

30 novembre 2026, avant le code et les calculs. Base Git `20b57d31402812cea173693c02d74d5d17615126`, arbre portant déjà le dossier P2-RYD-01. Question `many_body` : peut-on réaliser un contrôle local, reproductible et discriminant des obligations L1–L6 d'un artefact exporté, à contrat fourni ? Ce cycle qualifie le système qui pourra être évalué au regard de ΔE. Il ne mesure pas ΔE pour des candidats d'agent.

## Assertion finie à tester

Sous Pulser 1.9.0, sur les données de développement ci-dessous (1–4 atomes, registre 2D, AnalogDevice (n=60), 1–16 pulses constants, ≤6 µs, état tout g et mesure finale), le prototype rend le verdict annoncé pour chaque cas et identifie les écarts requis. Pour les positifs, confronter une référence dense dans l'ordre d'excitation du contrat à une voie indépendante issue des commandes idéales échantillonnées dans l'ordre SDK; vérifier Hamiltoniens, états à phase globale près, probabilités, observable. Comparer séparément plusieurs témoins analytiques à l'émulateur natif Pulser/QuTiP sans bruit/modulation, qui possède sa propre discrétisation. Son résultat ne décide pas l'égalité de calendrier. Si une voie requise est indécidable, verdict d'abstention et état visible. L7 désactivé.

Unités et temps issus du contrat revu (ns/us, rad/us/MHz; conversion angulaire (2π), coefficient angulaire direct, phase en rad), comparaison exacte des temps entiers et du registre nommé. Tolérances de développement fixées ici : `1e-9` absolu + `1e-10` relatif pour les commandes et coordonnées, phase circulaire `1e-9` rad lorsque Ω>0. Pour les deux chemins d'évolution idéale, défaut relatif hermiticité ≤`1e-12`, écart relatif d'opérateur ≤`1e-9`, norme, état aligné en norme 2, probabilité max et observable ≤`1e-8`. La voie effective reconstruit une évolution à maintien constant par ns; la voie analytique/dense définit des segments. Ces seuils visent des résidus de double précision sur un maximum de 16 dimensions et restent indépendants de l'incertitude matérielle. Comparaison native d'émulation rapportée par écart brut et options ODE, sans transférer un seuil historique ni agrandir une tolérance après résultat.

| Famille de fixture de développement | Résultat attendu |
|---|---|
| Rabi un site, ΩT=π; équivalence MHz/rad et µs/ns | Acceptation, population 1; conversion exacte au contrat dans les tolérances. |
| Ramsey un atome, deux demi-rotations et désaccord pendant attente | Acceptation, population 1. Signes de phase et de désaccord inversés isolément : rejet, témoin analytique 0. |
| Géométrie asymétrique 3 sites, coexcitation; sol de quatre sites à Ω=0 | Acceptations, coexcitation et densité dans [0,1]; quatre sites à probabilité d'excitation 0. |
| Permutation de l'ordre du registre par IDs et même observable nommée | Acceptation, même valeur et probabilités alignées. |
| Coefficient d'interaction faux dans la déclaration; mauvaise unité angulaire | Rejet localisé avant acceptation. |
| Durée fausse en déclaration ou normalisée par SDK à durée différente du contrat | Rejet avec témoin temporel. Sondes d'arrondi déjà publiques, régression seulement. |
| Paire remplacée ou densité changée en population totale | Rejet d'observable, ou abstention hors grammaire explicite selon l'objet. Réparation déterministe d'une paire déclarative valide si la séquence et la déclaration concordent. |
| Contrat incomplet; artefact Python opaque ou motif Pulser hors liste positive | Abstention motivée. Un incident SDK n'est jamais une erreur scientifique. |

La comparaison déterministe de construction se limite au compilateur de la grammaire ci-dessus; aucun appel de modèle, candidat du toolkit natif, script candidat exécuté, gold, pilote, QPU ou cloud. Aucune fixture présentée comme observation d'un benchmark. Toute différence du code ou de l'environnement après gel de l'entrée est consignée; reprise bornée si défaut technique, sans modifier attentes et tolérances pour faire passer un résultat.

## Budgets et provenance

Politique 0 €, QPU désactivé, max quatre agents, temps de cycle 1800 s. Jusqu'à trois roues Python publiques épinglées par SHA-256 dans un chemin temporaire, avec réseau permis uniquement pour cette récupération publique; exécution et installation locale hors ligne à partir des roues. Qualification finale : 20 cas au plus, tests ciblés en plus, aucun appel d'inférence, un thread numérique, une tentative bornée par sous-commande, au plus deux reprises motivées du harnais sur incident, 300 s par commande maximum, plafond RAM proposé 1 Gio observé (watchdog) pour le calcul local, limite 1 Mio par rapport. Aucune dépendance globale modifiée. Sources, commandes, durées, version du Device, révision Git/diff, versions, empreintes et résultats bruts conservés. Rapporter les échecs hors des cas positifs. Les données du corpus réservé C23 et C28 restent hors cycle.
