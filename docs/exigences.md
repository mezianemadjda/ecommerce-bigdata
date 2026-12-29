# Spécification des exigences (T03, livrable D1)

Responsable : Celine. État du dépôt vérifié le 29 décembre 2026 (commit `c25622e`).

Ce document décrit ce que le système doit faire, puis ce qui existe réellement.
Les points marqués **à confirmer** attendent une décision de l'équipe ou de l'enseignante.

## 1. Le besoin

DataShop est une boutique en ligne qui utilise l'activité de ses visiteurs pour :

1. proposer des produits adaptés à chaque client ;
2. donner au gestionnaire des chiffres pour décider.

Le principe : **collecter → traiter → analyser → agir**.

## 2. Les acteurs

| Acteur | Qui est-ce ? | Ce qu'il attend |
|---|---|---|
| **Visiteur** | Une personne non connectée | Trouver un produit et préparer son panier |
| **Client connecté** | Un visiteur qui s'est identifié | Commander et recevoir des recommandations |
| **Gestionnaire** | La personne qui gère la boutique | Suivre les ventes et comprendre les clients |

Un client connecté peut faire tout ce que fait un visiteur.

## 3. User stories

États : **Fait** = fonctionne dans le site avec les données fictives ; **Partiel** = une partie manque ; **Absent** = rien dans le dépôt.

| N° | User story | Critères d'acceptation | État |
|---|---|---|---|
| US01 | En tant que visiteur, je veux parcourir et filtrer le catalogue pour trouver un produit. | Le filtre par catégorie et la recherche se combinent. Le nombre de résultats est affiché. Un message apparaît s'il n'y en a aucun. | Fait |
| US02 | En tant que visiteur, je veux consulter une fiche pour décider d'acheter. | La fiche affiche le nom, le prix, la note, le stock et la description. Un produit inconnu affiche « Produit introuvable ». | Fait |
| US03 | En tant que visiteur, je veux gérer mon panier pour préparer ma commande. | Je peux ajouter, retirer et changer une quantité. Le total se met à jour. Le panier reste après un rechargement. La quantité ne dépasse pas le stock. | Partiel : plusieurs ajouts successifs peuvent dépasser le stock |
| US04 | En tant que visiteur, je veux créer un compte ou me connecter pour commander. | L'adresse et le mot de passe (6 caractères au minimum) sont vérifiés. Une erreur est affichée si la connexion échoue. | Fait |
| US05 | En tant que client connecté, je veux payer mon panier pour recevoir mes produits. | La connexion est obligatoire. Tous les champs de livraison sont vérifiés. Un numéro de commande est affiché et le panier est vidé. | Fait (paiement fictif) |
| US06 | En tant que visiteur, je veux accepter ou refuser le suivi pour garder le contrôle de mes données. | Aucun événement n'est enregistré avant mon accord. Refuser n'empêche pas d'acheter. Je peux changer d'avis en bas de page. | Fait |
| US07 | En tant que client connecté, je veux des recommandations pour découvrir des produits. | L'accueil affiche jusqu'à 4 produits. Ils changent selon mes consultations enregistrées. Une fiche propose des produits de la même catégorie. | Partiel : simulé par le site, non calculé par Spark |
| US08 | En tant que gestionnaire, je veux suivre les ventes pour piloter la boutique. | Je vois le chiffre d'affaires, les commandes, le panier moyen, l'évolution par jour et les meilleurs produits. | Partiel : calculs écrits, tableau de bord à monter |
| US09 | En tant que gestionnaire, je veux voir où les clients abandonnent pour améliorer le site. | Je vois le nombre de sessions à chaque étape (vue, panier, achat) et les taux de passage. | Partiel : même raison |
| US10 | En tant que gestionnaire, je veux connaître mes groupes de clients pour adapter mes actions. | Je vois le nombre de clients et le profil (récence, fréquence, montant) de chaque segment. | Partiel : même raison |

## 4. Cas d'utilisation

```mermaid
flowchart LR
    V(["Visiteur"])
    C(["Client connecté"])
    R(["Gestionnaire"])

    subgraph S["DataShop"]
        UC1("CU1 Consulter les produits")
        UC2("Gérer le panier")
        UC3("Choisir le suivi")
        UC4("S'inscrire ou se connecter")
        UC5("CU2 Acheter")
        UC6("CU3 Recevoir des recommandations")
        UC7("CU4 Consulter le tableau de bord")
    end

    V --- UC1
    V --- UC2
    V --- UC3
    V --- UC4
    V --- UC6
    C -->|"est aussi un"| V
    C --- UC5
    UC5 -.->|"« include »"| UC4
    R --- UC7
```

### CU1 : consulter les produits

- **Acteur :** visiteur ou client connecté.
- **Précondition :** aucune.
- **Scénario principal :**
  1. L'acteur ouvre le catalogue.
  2. Le système affiche les produits.
  3. L'acteur filtre par catégorie ou lance une recherche.
  4. L'acteur ouvre une fiche.
  5. Le système affiche la fiche et, si le suivi est accepté, enregistre un événement `view`.
- **Alternatives :** aucun résultat (message affiché) ; produit inconnu (lien vers le catalogue) ; suivi refusé (la fiche s'affiche, sans événement).

### CU2 : acheter

- **Acteur :** client connecté.
- **Précondition :** le panier contient au moins un produit.
- **Scénario principal :**
  1. L'acteur ouvre le panier et choisit « Passer au paiement ».
  2. Le système vérifie que l'acteur est connecté.
  3. L'acteur remplit l'adresse et un numéro de carte fictif.
  4. Le système vérifie les champs et crée la commande.
  5. Le système affiche le numéro de commande et vide le panier.
  6. Si le suivi est accepté, il enregistre un événement `purchase` par produit.
- **Alternatives :** acteur non connecté (envoyé vers la connexion, puis retour au paiement ; le panier est conservé) ; champ invalide (message d'erreur) ; enregistrement d'un événement impossible (la commande reste valable).

### CU3 : recevoir des recommandations

- **Acteur :** visiteur ou client connecté.
- **Précondition :** aucune. Sans historique, le système propose un choix général.
- **Scénario prévu :**
  1. L'acteur ouvre l'accueil.
  2. Le site demande les recommandations à l'API.
  3. L'API lit la table `recommendations`, calculée par l'algorithme ALS de Spark.
  4. Le site affiche jusqu'à 4 produits.
- **Alternatives :** client sans historique (table `popular_products`) ; erreur ou liste vide (le bloc est masqué et la page reste utilisable).
- **Situation actuelle :** le site simule ce résultat. Il place d'abord les catégories les plus consultées, puis les produits les mieux notés. L'API n'existe pas dans le dépôt.

### CU4 : consulter le tableau de bord

- **Acteur :** gestionnaire.
- **Précondition :** les scripts de `analytics/` ont été exécutés.
- **Scénario prévu :**
  1. L'acteur ouvre le rapport et l'actualise.
  2. Le système charge les tables d'analyse.
  3. L'acteur consulte les pages Ventes, Entonnoir et Segments.
- **Alternatives :** fichiers absents (erreur d'actualisation) ; données de test (mention « DONNÉES DE TEST » sur chaque page).
- **À confirmer :** Power BI (planning) ou page d'administration (rapport).

## 5. Exigences non fonctionnelles

| N° | Exigence | Comment la vérifier | État |
|---|---|---|---|
| ENF1 Consentement | Aucun événement n'est enregistré sans accord. | Refuser, naviguer, puis vérifier que `mock_events` ne change pas. | Fait (`track` dans `tracking.js`) |
| ENF2 Minimisation | Un événement contient 8 champs, sans nom, adresse postale ni adresse IP. | Lire un événement dans la console. | Fait |
| ENF3 Carte | Le numéro de carte n'est jamais envoyé. | Lire `handleSubmit` dans `Checkout.jsx`. | Fait |
| ENF4 Mots de passe | Les mots de passe sont hachés côté serveur. | Contrôler la table des utilisateurs. | Absent : en mode fictif, ils sont en clair dans le navigateur |
| ENF5 Pseudonymisation | `user_id` est remplacé par une empreinte HMAC-SHA256 avant l'analyse (rapport, section 6.8). | Lire les identifiants dans les tables d'analyse. | Absent du code |
| ENF6 Robustesse | Une erreur de suivi ne bloque jamais un achat. | Rendre `POST /events` indisponible, puis passer une commande. | Code présent (`try/catch`), à tester avec la vraie API |
| ENF7 Volume | Les analyses doivent traiter un mois de données échantillonné sur un ordinateur de 8 Go. | Lancer `analytics/` sur l'échantillon. | À tester : échantillon absent du dépôt |
| ENF8 Rapidité | Cible proposée : une page du site s'affiche en moins de 2 secondes. | Mesurer dans les outils du navigateur. | Non mesuré, cible à confirmer |

Le consentement et la minimisation répondent aux principes de la loi algérienne 18-07 et du RGPD.

**Limite :** un refus arrête le suivi, mais n'efface pas les événements déjà enregistrés.

## 6. Indicateurs clés (KPI)

Les formules sont celles de `analytics/02_kpi.py`. Trois règles s'appliquent partout :

- **Montant** = prix × quantité, sur les événements `purchase` seulement.
- **Commande** = un `order_id`. S'il est absent (jeu public), une session avec achat compte pour une commande.
- **Taux de l'entonnoir** = calculés en nombre de **sessions**, pas en nombre de clics.

| KPI | Nom dans la table | Formule | Table | Intérêt |
|---|---|---|---|---|
| Chiffre d'affaires | `revenue` | Somme des montants | `kpi_global` | Mesurer l'activité |
| Commandes | `orders` | Nombre de commandes distinctes | `kpi_global` | Mesurer le volume |
| Acheteurs | `buyers` | Nombre d'utilisateurs distincts ayant acheté | `kpi_global` | Mesurer la clientèle |
| Articles vendus | `items` | Somme des quantités achetées | `kpi_global` | Prévoir les stocks |
| Panier moyen | `avg_order_value` | Chiffre d'affaires ÷ commandes | `kpi_global` | Voir si les clients achètent plus à chaque commande |
| Vue → panier | `view_to_cart_pct` | Sessions avec vue et panier ÷ sessions avec vue × 100 | `kpi_global` | Juger les fiches et les prix |
| Panier → achat | `cart_to_purchase_pct` | Sessions avec vue, panier et achat ÷ sessions avec vue et panier × 100 | `kpi_global` | Repérer les abandons de panier |
| Conversion par session | `session_conversion_pct` | Sessions avec vue et achat ÷ sessions avec vue × 100 | `kpi_global` | Mesurer l'efficacité du site |
| Clients récurrents | `repeat_buyer_pct` | Acheteurs avec plus d'une commande ÷ acheteurs × 100 | `kpi_global` | Mesurer la fidélité |
| Entonnoir | `sessions`, `pct_of_views` | Sessions à chaque étape, puis part des sessions avec vue | `kpi_funnel` | Situer la plus grande perte |
| Ventes par jour | `revenue`, `orders` | Montants et commandes par jour | `kpi_daily` | Suivre l'évolution |
| Meilleurs produits | `units`, `revenue` | 20 produits au plus fort chiffre d'affaires | `kpi_top_products` | Choisir les produits à mettre en avant |

**Deux pièges à connaître**

- La conversion par session et la dernière étape de l'entonnoir peuvent différer. La première accepte un achat sans ajout au panier enregistré ; l'entonnoir exige les trois étapes.
- Ces KPI viennent des événements. Les achats des clients qui refusent le suivi n'y figurent pas : le chiffre d'affaires réel de la boutique peut donc être plus élevé.

## 7. Suivi des exigences

| Exigence | Tâche | Fichier | État réel |
|---|---|---|---|
| US01, US02, US05 | T11 | `frontend/src/pages/` | Fait, sur données fictives |
| US03 | T11 | `frontend/src/context/CartContext.jsx` | Partiel : contrôle du stock |
| US04 | T11, T12 | `frontend/src/pages/Login.jsx` | Interface faite, API absente |
| US06, ENF1, ENF2 | T11, T14 | `frontend/src/tracking.js` | Fait côté site ; journalisation serveur absente |
| US07 | T18, T19 | `analytics/04_als.py`, `frontend/src/api/httpApi.js` | Partiel : code écrit des deux côtés, API absente |
| US08, US09 | T16, T20 | `analytics/02_kpi.py`, `dashboard/` | Partiel : pas de résultats sur données réelles |
| US10 | T17, T20 | `analytics/03_rfm_kmeans.py`, `dashboard/` | Partiel : pas de résultats sur données réelles |
| ENF3 | T11 | `frontend/src/pages/Checkout.jsx` | Fait |
| ENF4 | T12 | Aucun | Absent |
| ENF5 | T13 | Aucun | Absent |
| ENF6 | T11, T21 | `frontend/src/tracking.js` | À tester avec l'API |
| ENF7 | T09, T13 | Aucun | Pipeline et échantillon absents |
| ENF8 | T21 | Aucun | Non mesuré |

## 8. Points à confirmer

Le rapport annonce aussi trois éléments absents du code actuel : les ventes par catégorie, les produits achetés ensemble (co-occurrence) et la pseudonymisation.

| Sujet | Rapport ou diapositives | Planning ou code |
|---|---|---|
| Base de données | SQLite | PostgreSQL |
| Données analysées | Synthétiques | Jeu public Kaggle |
| Tableau de bord | Page d'administration | Power BI |
