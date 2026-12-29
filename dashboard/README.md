# Tableau de bord Power BI (T20)

Responsable : Celine. Il affiche les tables produites par [`analytics/`](../analytics/README.md) sur trois pages : Ventes, Entonnoir, Segments.

**État :** les requêtes, les mesures et le thème sont prêts. Le fichier `.pbix` n'existe pas encore : il se monte dans Power BI Desktop (Windows) avec ce guide.

| Fichier | Contenu |
|---|---|
| `requetes.pq` | 7 requêtes Power Query |
| `mesures.dax` | 15 mesures |
| `theme.json` | Couleurs et polices |

## 1. Obtenir les données

Lancer au moins `02_kpi.py` et `03_rfm_kmeans.py` (voir le README d'`analytics/`). Il faut six fichiers dans `analytics/outputs/` : `kpi_global.csv`, `kpi_funnel.csv`, `kpi_daily.csv`, `kpi_top_products.csv`, `customer_segments.csv`, `segment_profiles.csv`.

## 2. Créer les deux paramètres

1. Ouvrir Power BI Desktop, puis **Accueil > Transformer les données**.
2. **Gérer les paramètres > Nouveau paramètre** :

| Nom exact | Type | Valeur |
|---|---|---|
| `DossierOutputs` | Texte | Chemin complet du dossier `outputs`, sans `\` à la fin |
| `TypeDonnees` | Texte | `test` ou `reel` |

## 3. Créer les sept requêtes

Pour chaque bloc de `requetes.pq` :

1. **Nouvelle source > Requête vide**.
2. **Éditeur avancé** : effacer le contenu, puis coller le bloc, de `let` à la ligne qui suit `in`.
3. Renommer la requête avec le nom écrit entre les `=====`.

À la fin : **Fermer et appliquer**.

## 4. Vérifier le modèle

Dans la **vue Modèle**, garder une seule relation : `customer_segments[segment]` vers `segment_profiles[segment]` (plusieurs à un). Supprimer les autres si Power BI en a créé.

Dans la **vue Table**, sélectionner `kpi_funnel[etape]`, puis **Trier par colonne > step**. Sans cela, l'ordre serait alphabétique.

## 5. Créer les mesures et charger le thème

1. Pour chaque mesure de `mesures.dax` : **Nouvelle mesure**, puis coller une seule mesure, sans les lignes `//`.
2. Formats : 2 décimales pour les montants et les taux `(%)` ; **Pourcentage** seulement pour `Part des clients`.
3. **Affichage > Thèmes > Rechercher des thèmes**, puis choisir `theme.json`.

## 6. Monter les trois pages

Sur **chaque page**, ajouter en haut une carte avec `Mention données`.

**Ventes**

| Visuel | Champs |
|---|---|
| 5 cartes | `CA total`, `Commandes`, `Acheteurs`, `Panier moyen`, `Clients récurrents (%)` |
| Courbe | Axe X : `kpi_daily[day]` (la date, pas la hiérarchie) ; Y : `CA du jour` |
| Barres horizontales | Axe Y : `kpi_top_products[product_id]` ; X : `CA produit` ; filtre : 10 premiers |

**Entonnoir**

| Visuel | Champs |
|---|---|
| Entonnoir | Catégorie : `kpi_funnel[etape]` ; valeurs : `Sessions` |
| 3 cartes | `Vue vers panier (%)`, `Panier vers achat (%)`, `Conversion par session (%)` |

**Segments**

| Visuel | Champs |
|---|---|
| Barres | Axe : `segment_profiles[segment]` ; valeurs : `Clients` |
| Barres | Axe : `segment_profiles[segment]` ; valeurs : `CA du segment` |
| Tableau | `segment_profiles` : `segment`, `description`, `customers`, `recency`, `frequency`, `monetary` |

Dans le tableau, choisir **Ne pas résumer** pour les quatre colonnes de chiffres. Utiliser `segment` sur les axes : deux segments peuvent avoir la même `description`.

## 7. Contrôler, puis enregistrer

- Comparer les cartes avec les valeurs de `kpi_global.csv` : elles doivent être identiques.
- La somme des `Clients` doit être égale à `Acheteurs`.
- Enregistrer sous `dashboard/datashop.pbix` et exporter une image de chaque page.
- Un `.pbix` contient les données chargées : ne pas publier de données personnelles.

## Limites

- Les cartes portent sur toute la période : un filtre de date ne les modifie pas.
- Les achats des clients qui refusent le suivi ne sont pas comptés.
- La devise du jeu analysé est à confirmer : aucun symbole n'est affiché.
