# Profil physique proposé — RYD-IDEAL-1

## Conventions

- `N ∈ {1,2,3,4}`. Registre ordonné de couples `(site_id, [x,y])`, identifiants chaînes uniques, coordonnées réelles finies en µm, distances strictement positives. Toutes les paires contribuent.
- Base `ground-rydberg`, état connu `|g>^⊗N`. Dans la référence l'ordre local est `(g,r)`. Pulser utilise l'ordre matriciel `(r,g)`, mais mesure `g→0` et `r→1`. Les facteurs tensoriels et les positions de bits suivent `Register.qubit_ids`. Pour `b_0...b_{N-1}` dans cet ordre, avec `b_i=1` pour `r`, la référence utilise l'indice entier du mot binaire; le vecteur SDK utilise `(2^N−1)−index(b)` après alignement des identifiants. Appliquer la même permutation aux lignes et colonnes de la matrice, à l'état et aux opérateurs. Les bits de mesure gardent leur étiquette physique. [Conventions Pulser 1.9.0](https://pulser.readthedocs.io/en/v1.9.0/conventions.html).
- `Ω≥0` et le désaccord signé `δ` en rad/µs. Pour une fréquence ordinaire explicitement donnée en MHz, multiplier par `2π` une seule fois. `φ` en radians, prise modulo `2π` selon la tolérance de comparaison angulaire. Les durées sont représentées en ns, chaque évolution convertit en µs par `10⁻³`. Les valeurs source et leurs unités restent traçables.
- `C6_ang = C6/ℏ`, en rad·µm⁶/µs. Pour le profil local proposé `AnalogDevice` de Pulser 1.9.0, niveau Rydberg `n=60` (état `nS₁/₂, m_j=+1/2`), `interaction_coeff` est déjà angulaire. Le profil inclut la valeur exacte déclarée par la table SDK, le hash du Device et la version. Vérifier le coefficient effectif dans l'artefact avant de construire la somme, sans conversion `2π` ou division par `ℏ` supplémentaire. La valeur du profil 1.9.0 est `865723.02`, comme dans le [profil historique de C13](../../runs/20261113-c13-sdk-rydberg/results/metrics.json) sous 1.7.2. [Device Pulser 1.9.0](https://pulser.readthedocs.io/en/v1.9.0/apidoc/_autosummary/pulser.devices.Device.html).

## Temps et dynamique

Un canal déclaré `rydberg_global`. De 1 à 16 segments ordonnés, non vides, de durée entière en ns. Intervalles contigus semi-ouverts `[t_j,t_{j+1})` à partir de zéro, une amplitude, un désaccord et une phase constants par segment. Limites locales proposées pour `AnalogDevice` : durée totale ≤6000 ns, grille prévue de 4 ns, instruction ≥16 ns, Ω≤4π rad/µs, |δ|≤40π rad/µs, distances ≥5 µm, rayon ≤38 µm. Le layout exigé au backend est hors de cette portée locale. Enregistrer aussi les contrôles de layout effectivement applicables à un registre qui en déclare un. Les créneaux de libre évolution doivent être explicites (`Ω=0` et désaccord spécifié). Aucun délai ajouté, saut de phase implicite, ajout de segment, qubit cible local, post-phase non nulle, waveform interpolée, paramétrage différé, EOM, DMM, SLM ou champ magnétique. Une mesure finale explicite en `ground-rydberg`, à `T = t_K`. L'échantillonnage de référence est `modulation=False`, sans extension finale. La phase physique est comparée aux indices où Ω>0; lorsque Ω=0, la phase du créneau reste un champ déclaratif et peut être prolongée par le SDK sans effet physique. Le profil initial demande l'égalité exacte des bornes temporelles entières et des durées finales, y compris les délais liés à un changement de phase. Si le Device impose un délai, le contrôle effectif le relève et distingue une différence établie d'une extraction impossible. Une variante ultérieure autorisant un arrondi doit préciser sa direction, borne et effet cumulé avant examen des candidats. [Sampler Pulser 1.9.0](https://pulser.readthedocs.io/en/v1.9.0/apidoc/_autosummary/pulser.sampler.sample.html).

Avec `n_i=|r_i><r_i|`, le terme `(Ω/2)e^{iφ}|r_i><g_i|` excite le site et le terme adjoint le désexcite. En multipliant les opérateurs locaux par l'identité sur les autres facteurs, on obtient :

```text
H(t)/ℏ = Σ_i [(Ω(t)/2)(e^(−iφ(t)) |g_i><r_i| + e^(iφ(t)) |r_i><g_i|)
               − δ(t) n_i] + Σ_{i<j} [C6_ang / ||r_i−r_j||^6] n_i n_j
```

La phase et les commandes sont communes à chaque site. Dans la base de bits d'excitation, la diagonale vaut `−δ Σ b_i + Σ_{i<j} C6_ang b_i b_j/d_ij^6`. Hors diagonale, seul un changement d'un bit contribue, avec l'amplitude complexe du terme de transition correspondant. Cela fixe signes et facteur 1/2 sans dépendre de l'ordre matriciel choisi. À chaque segment, `ψ_{j+1}=exp(−i(t_{j+1}−t_j)(H_j/ℏ)) ψ_j`, temps en µs; le produit est ordonné chronologiquement, segment le plus ancien appliqué en premier.

## Observable déclarative à T

Pour `p(b)=|<b|ψ(T)>|²`, une formule commune donne `O = Σ_b p(b) f(b)`. Des comptes compatibles `c_b ≥ 0` et `S=Σ_b c_b >0` donnent `Ô=Σ_b c_b f(b)/S`, avec ordre de bits et nombre de sites vérifiés. Zéro shot ou bitstring invalide déclenche une erreur d'entrée. Les comparaisons de L6 utilisent des probabilités et valeurs attendues déterministes; l'estimateur sur comptes est spécifié pour les entrées et tests de conformité futurs.

| Type | Sites | `f(b)` | Domaine |
|---|---|---|---|
| Population par site | Un ID renseigné | `b_i` | [0,1] |
| Densité moyenne | Tous les `N` sites | `(Σ_i b_i)/N` | [0,1] |
| Coexcitation | Deux IDs distincts, paire non ordonnée | `b_i b_j` | [0,1] |

La population totale `Σ_i E[b_i]` appartient à [0,N] et ne remplace pas la densité. La paire n'est pas une corrélation connectée. Les observables d'ordre ne sont pas dans ce profil; `|E[m]|`, `E[|m|]` et `E[|m|²]` désignent des quantités distinctes.

## Équivalences et cas discriminants

Unités explicitement converties, ordre tensoriel aligné par IDs et changement de base unitaire explicite préservant état/observable/mesure. Une permutation des IDs eux-mêmes n'est admise que si la bijection est explicitement autorisée et appliquée au registre, aux cibles, à l'état et à l'observable. Un ajout scalaire réel `c(t) I` ne change que la phase globale en évolution cohérente fermée; cette équivalence de dynamique ne donne pas le droit de modifier un contrôle contractuel. Une translation préserve les distances mais peut changer la contrainte de rayon ou le layout; le profil par défaut exige les mêmes coordonnées. Une seule sortie égale ne prouve pas l'équivalence d'un programme.

Fixtures proposées après autorisation : Rabi analytique `sin²(ΩT/2)`, 2π absent/doublé, ns↔µs et erreur ×1000, signe de `δ` via inspection de diagonale et séquence discriminante, phase complexe via éléments de matrice et séquence à phases distinctes, paire avec interaction finie à plusieurs distances, registre asymétrique à trois IDs non lexicaux, permutation cohérente et bits seuls permutés, densité contre total, paire remplacée, arrondi et délai effectif, contrat incomplet, artefact hors profil, incident. Prévoir aussi des positifs non triviaux. Pour la phase, deux impulsions résonantes avec état tout `g` et détection de population peuvent être insensibles à l'inversion simultanée de toutes les phases; choisir des segments avec désaccord et un témoin analytique ou comparer les amplitudes alignées. Les sondes C13 restent des régressions connues.

Témoin analytique proposé pour un atome : deux impulsions résonantes d’aire π/2, phases 0 puis φ, séparées par Ω=0 et un désaccord δ durant τ. On obtient `P(r)=[1+cos(φ−δτ)]/2`. Pour `φ=δτ=π/2`, inverser le signe de l’un seul donne 0 au lieu de 1. Une inversion simultanée reste invisible; inspecter aussi les éléments complexes. Pour un témoin SDK, des pulses résonantes de 128 ns donneraient Ω≈12,272 rad/µs. Elles exigent un planning effectif identique au contrat, à vérifier indépendamment du protocole d'ajout.
