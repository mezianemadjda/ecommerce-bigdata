# Comprendre et présenter la partie analyses et machine learning (Hiba)

État au 30 décembre 2026 : le code est dans `analytics/` et a tourné **sur les données réelles**
(jeu Kaggle d'octobre 2019, échantillon de 5 % des utilisateurs).

**Chiffres à retenir**

- 2 128 565 événements, 151 084 utilisateurs, 94 663 produits.
- 32 067 commandes, 17 649 acheteurs ; panier moyen 365,45 (devise à confirmer).
- Vue vers panier : 6,28 %. Panier vers achat : 51,75 %. Clients récurrents : 32,32 %.
- 3 segments (silhouette 0,54) : 2 700, 3 667 et 11 282 clients.
- ALS : rappel@10 de 6,1 %, contre 5,7 % pour la popularité.

## 1. En une phrase

Je prends l'activité des visiteurs (vues, paniers, achats) et j'en tire des chiffres de vente,
des groupes de clients et des recommandations de produits.

## 2. Les fichiers

| Fichier | Ce qu'il fait |
|---|---|
| `01_eda.py` | Découvre les données : volumes, valeurs manquantes, graphiques |
| `02_kpi.py` | Calcule les indicateurs de vente et l'entonnoir |
| `03_rfm_kmeans.py` | Regroupe les clients en segments |
| `04_als.py` | Recommande 10 produits à chaque utilisateur et mesure la qualité |
| `common.py` | Lecture, nettoyage et enregistrement, partagés par les 4 scripts |
| `make_report.py` | Génère mon chapitre du rapport (Word) |
| `make_test_data.py` | Fabrique de fausses données pour tester |

## 3. Lancer (Google Colab ou Linux)

```bash
cd analytics
pip install -r requirements.txt
python make_test_data.py            # seulement pour tester
python 01_eda.py test_events.csv    # remplacer par les vraies données
python 02_kpi.py test_events.csv
python 03_rfm_kmeans.py test_events.csv
python 04_als.py test_events.csv
python make_report.py --test        # sans --test avec les vraies données
```

Les résultats sont dans `analytics/outputs/` (CSV et graphiques), et aussi dans PostgreSQL
si la variable `PG_URL` est définie (voir `analytics/README.md`).

## 4. Les notions, simplement

**Nettoyage.** On enlève les doublons, les prix nuls ou négatifs et les lignes sans date ou
sans produit.

**KPI.** Des chiffres qui résument les ventes : chiffre d'affaires, nombre de commandes,
panier moyen (chiffre d'affaires divisé par les commandes), produits les plus vendus.

**Entonnoir.** Parmi les visites avec consultation, combien ajoutent au panier, puis achètent.
Il montre où l'on perd les clients.

**RFM.** Trois chiffres par client : **R**écence (jours depuis le dernier achat),
**F**réquence (nombre de commandes), **M**ontant (total dépensé).

**K-Means.** Un algorithme qui met ensemble les clients qui se ressemblent. On essaie de 3 à
6 groupes et on garde le meilleur **score de silhouette** (groupes bien séparés).
Avant cela, les trois chiffres sont mis à la même échelle.

**ALS.** Un algorithme de recommandation de Spark. Il apprend des goûts cachés à partir de qui
a interagi avec quoi : des utilisateurs proches aiment des produits proches. Il n'y a pas de
notes, donc on donne un poids aux actions : vue = 1, panier = 3, achat = 5.

**Évaluation.** On entraîne sur le passé et on vérifie sur la suite (70 % entraînement,
15 % validation, 15 % test). On compare ALS à une méthode simple : proposer les produits
les plus populaires.

- **Precision@10** : sur 10 produits proposés, la part que l'utilisateur a vraiment consultée.
- **Recall@10** : parmi les nouveaux produits qu'il a consultés, la part qu'on avait proposée.
- **Taux de succès** : la part des utilisateurs avec au moins une bonne proposition.

## 5. Questions possibles de la prof

**Pourquoi Spark et pas Excel ou pandas ?** Le jeu de données a des millions de lignes. Spark
découpe le calcul et le fait en parallèle. Ici il tourne sur une seule machine, mais le même
code peut tourner sur plusieurs.

**Pourquoi un découpage dans le temps ?** Pour ne pas apprendre avec des informations du futur.

**Et un nouveau visiteur ?** On ne sait rien de lui : on lui propose les produits populaires.

**Les recommandations s'affichent-elles sur le site ?** Pas encore. Il faut l'API, et les
identifiants du site (p1 à p20) ne correspondent pas à ceux du jeu Kaggle.

**Vos résultats sont-ils bons ?** ALS fait un peu mieux que la popularité (rappel 6,1 % contre
5,7 %). Le gain est modeste : la moitié des utilisateurs ont au plus 4 événements, pour près de
95 000 produits.

**C'est quoi le score de silhouette ?** Il mesure si les groupes sont bien séparés, de -1 à 1.
Avec 0,54, nos 3 groupes sont assez distincts.

## 6. Limites

- L'évaluation est faite hors ligne : on ne mesure pas l'effet réel sur les ventes.
- Les réglages essayés pour ALS sont peu nombreux, pour tourner sur un PC modeste.
- Une courte période de données rend la récence et la fréquence moins parlantes.
