# Ouverture progressive de fahimta ai (lecture, correction, professeur)

Etat de départ (16/12/2026) : mode pilote réservé à UN compte (Aboubacar, Terminale C), modèle `claude-sonnet-5`,
lecture + correction + professeur validés en production sur énoncé saisi. Ce document ne change aucun code ni réglage.

## 0. Contrôle d'abonnement (implémenté le 16/12/2026)

Toute opération IA payante exige un élève actif au compte non désactivé ET un abonnement valide (`User.a_un_abonnement_actif`,
dernier jour inclus), en mode pilote comme à l'ouverture générale. Le contrôle s'applique aux portes d'entrée (lecture, correction,
professeur), à la mise en file, au worker (avant toute exécution) et dans `budget_ia.service.ouvrir`. Refus : HTTP 403, code
`abonnement_requis`, aucun appel fournisseur, aucune opération, aucun quota consommé. Consulter ce qui a déjà été produit
(tâches, reprise, séance ouverte) reste possible. En mode pilote, la liste blanche s'ajoute à l'abonnement ; un abonné hors liste
voit toujours « service indisponible ». Le palier 4 (tous les abonnés) est donc possible : liste vide + `IA_*_DEV_SEULEMENT=False`.

## 1. Vérifier le coût réel depuis l'administration

Les montants de FAHIMTA sont des ESTIMATIONS (tarif × taux 600 FCFA/USD × marge 10 %). La référence reste la console Anthropic
(Usage / Cost) : à comparer une fois par semaine.

1. Rapport mensuel : `GET https://api-pilot.myfahimta.com/api/admin/budget-ia/?mois=2026-12` (jeton d'un compte au rôle admin).
   Champs utiles : `consomme_estime_fcfa`, `reserve_en_cours_fcfa`, `restant_fcfa`, `pourcentage_seuil`,
   `par_fonctionnalite` (lecture / correction / professeur), `par_modele`, `par_eleve` (identifiants, pas de numéros),
   `exercices_traites`, `appels_anthropic`, `echecs`, `en_cours`, `a_reconcilier`,
   `depassement_estimation_fcfa` (doit rester proche de 0), `taches` (en_attente / en_cours / echouee).
2. Détail par opération : admin Django, `Budget IA > Opérations IA` (date, fonctionnalité, modèle, statut, élève, coût FCFA,
   tokens entrée/sortie, `consommation_connue`). Filtrer sur l'élève pilote pour reconstituer une séance.
3. Coût moyen par exercice = `consomme_estime_fcfa` / `exercices_traites`. Le relever par fonctionnalité avec `par_fonctionnalite`.
4. Contrôle croisé : somme des opérations du jour dans l'admin vs dépense du jour dans la console Anthropic. Un écart
   durable > 15 % impose de corriger `IA_TAUX_USD_FCFA`, `IA_MARGE_SECURITE` ou `IA_TARIFS_USD` avant toute ouverture.
5. `a_reconcilier` > 0 : opérations restées ouvertes (processus interrompu). `python manage.py reconcilier_budget_ia` les solde
   (coût réservé conservé, statut « inconnue »).

Mesure faite le 16/12 avec les vrais appels (modèle `claude-sonnet-5`, tarif 2 $ entrée / 10 $ sortie par million) :
lecture d'une photo PNG simple 3 370 entrée / 707 sortie ≈ 0,014 $ ; lecture d'un PDF d'une page 4 645 / 703 ≈ 0,016 $
(≈ 8 à 10 FCFA l'une, hors marge). Le coût de la correction et d'une séance professeur n'est PAS encore mesuré : à relever dans
le rapport après les tests du pilote.

## 2. Vérifier l'application des quotas et du budget

Valeurs en production : 3 exercices/jour/élève, 10 interactions professeur/exercice, 3 lectures, 2 corrections, 2 plans par
exercice, 3 tâches actives par élève, budget 100 000 FCFA, seuil opérationnel 90 000 FCFA (au-delà : refus avant tout appel).

Contrôle avec le compte pilote (aucune modification de réglage) :
1. Noter dans le rapport : `appels_anthropic`, `consomme_estime_fcfa`, `exercices_traites`.
2. Déposer 3 exercices distincts le même jour : le 4e doit être refusé (message de quota) ; `appels_anthropic` n'augmente pas.
3. Dans un exercice, enchaîner les interactions du professeur jusqu'à 10 : la 11e est refusée, sans nouvelle opération.
4. Redéposer deux fois un même énoncé : la 2e lecture vient du cache (`analyse_depuis_cache`), aucun nouvel appel.
5. Seuil budgétaire : ne pas l'épuiser en production. Il est couvert par les tests automatiques
   (`budget_ia/tests/test_budget.py`) ; le suivre via `pourcentage_seuil`. Alertes : `AlerteBudgetIA` dans l'admin.
6. Un élève hors liste doit voir le service désactivé (`*_disponible` à false) et ne créer aucune tâche ni opération.

## 3. Lecture des photos et des PDF

Vérifié le 16/12 : une photo PNG et un PDF d'une page ont été lus correctement (énoncé, données, formules LaTeX, matière
« mathématiques » en confiance haute) avec le même code que la production (`construire_contenu`, outil forcé, `claude-sonnet-5`).
Fichiers de test : `C:\Users\CONSULTANT\AppData\Local\Temp\claude\s\613225946315\scratchpad\fichiers_test\exercice.png` et `exercice.pdf`.

Limites en vigueur : JPEG, PNG, WebP, PDF ; 6 fichiers au plus ; 10 Mo par fichier et 20 Mo au total à l'envoi ; **5 Mo par
image à l'analyse** (une photo entre 5 et 10 Mo passe l'envoi mais est refusée à la lecture avec un message clair) ; un seul PDF,
non mélangé avec des images ; énoncé saisi 4 000 caractères au plus.

Tests à faire sur le téléphone d'Aboubacar (aucun réglage à changer) :
1. Photo nette d'un exercice de manuel (1 page) ; 2. photo de cahier manuscrit ; 3. photo de 2 pages (ordre respecté) ;
4. PDF d'une page ; 5. PDF de plusieurs pages ; 6. photo floue ou trop sombre (doit répondre « illisible » sans inventer) ;
7. photo > 5 Mo (message de taille attendu). Pour chacun noter : énoncé lu fidèle ? formules justes ? coût dans l'admin ?
Tant qu'une photo de téléphone dépasse souvent 5 Mo, vérifier que le frontend la réduit avant l'envoi.

Point d'attention : le message « Ce document n'a pas pu être lu (format, taille ou dimensions…) » est renvoyé pour TOUTE
erreur 400 d'Anthropic (voir incident du modèle `claude-sonnet-5-5`). Pour diagnostiquer, lire le journal du worker
(« lecture exercice : requête refusée par Anthropic (400) : … »).

## 4. Procédure d'ouverture progressive

Changement de la liste (identique à chaque palier) : modifier `IA_COMPTES_AUTORISES` (numéros `+227XXXXXXXX` séparés par des
virgules, sans espace) sur le **backend ET le worker**, puis redéployer le **worker puis le backend**. Un numéro absent du
worker fait clore la tâche en `ia_non_autorisee`. Retour arrière immédiat : `IA_INTERRUPTEUR_GLOBAL=False`.

| Palier | Comptes | Durée minimale | Passage au palier suivant si |
|---|---|---|---|
| 0 | Aboubacar | en cours | coûts de correction et de séance professeur mesurés ; tests photos/PDF (§3) et quotas (§2) faits |
| 1 | 3 à 5 élèves abonnés, de confiance, plusieurs séries | 3 jours | `echecs` < 5 % ; `a_reconcilier` = 0 ; `depassement_estimation_fcfa` ≈ 0 ; aucune tâche bloquée ; retours d'élèves lus |
| 2 | 15 à 20 élèves abonnés | 7 jours | `pourcentage_seuil` < 40 % en fin de semaine ; coût moyen par exercice stable ; écart console Anthropic < 15 % |
| 3 | 50 élèves abonnés | 7 jours | idem, projection du mois sous le seuil (§ ci-dessous) |
| 4 | tous les abonnés | | liste vide : le contrôle d'abonnement (§0) reste obligatoire |

Projection de budget : capacité mensuelle ≈ 90 000 FCFA ÷ (coût moyen par exercice en FCFA × exercices par élève et par mois).
Exemple : à 100 FCFA par exercice complet (lecture + correction + séance), 90 000 FCFA couvrent 900 exercices, soit 30 élèves à
1 exercice par jour. Remplacer 100 par le coût mesuré au palier 1 ; le pire cas est 3 exercices par jour et par élève.

À chaque palier : prévenir les élèves que c'est un essai ; relever chaque jour le rapport (§1) ; retirer de la liste tout élève
dont l'abonnement expire ; ne jamais élargir deux paliers en même temps.

## 5. Choisir les élèves du palier (lecture seule, base `fahimta_prod_final`)

```sql
select id, telephone, abonnement_actif_jusqu_au
from comptes_user
where role = 'eleve' and statut = 'actif' and is_active
  and abonnement_actif_jusqu_au >= current_date + 14   -- au moins 14 jours devant eux
order by abonnement_actif_jusqu_au desc;
```
(Les noms de colonnes d'identité sont à vérifier ; ne jamais copier les numéros dans un message ou un journal.)
