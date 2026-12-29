# Cadrage du projet (T01)

Responsable : Celine. Version du 29 décembre 2026. Ce qui n'est pas encore confirmé est marqué **à confirmer**.

| Élément | Valeur | Statut |
|---|---|---|
| Sujet | Le commerce électronique à l'ère du Big Data | Titre du rapport |
| Module | Économie numérique et veille stratégique | Confirmé par le rapport |
| Rendu final | Lors de la présentation, première semaine de janvier 2027 (31 décembre 2026 dans le planning) | Jour exact à préciser |
| Présentation | 30 minutes, première semaine de janvier 2027 | Jour exact à préciser |
| Éléments attendus | Application, rapport, présentation | Liste à confirmer |
| Réalisation de l'application | Montrée pendant la présentation | Confirmé par l'équipe |
| Notation | Inconnue | À confirmer |

## Objectif

Montrer, avec une boutique en ligne, comment l'activité des clients devient des recommandations et des décisions : collecter → traiter → analyser → agir.

## Périmètre

**Prévu :** boutique, suivi des événements avec consentement, pipeline Spark, KPI, segmentation, recommandations, tableau de bord.

**Hors périmètre :** paiement réel, livraison, mise en production, page de confidentialité (à ajouter si l'équipe a le temps).

## Hypothèses

1. La boutique ne produit pas assez d'événements pour une analyse à grande échelle : un jeu de données plus grand est nécessaire. Sa nature (Kaggle ou synthétique) est à confirmer.
2. Le projet doit fonctionner sur des ordinateurs de 8 Go, donc avec un échantillon.
3. Les prix sont affichés en euros dans la boutique. La devise du jeu analysé est à confirmer.

## Risques au 29 décembre 2026

| Risque | Effet | Réponse proposée |
|---|---|---|
| Backend et pipeline absents du dépôt | La boucle complète ne peut pas être montrée | Présenter le site en mode fictif et annoncer clairement ce qui est simulé |
| Aucun résultat d'analyse sur données réelles | Tableau de bord et chapitre d'analyse sans chiffres définitifs | Obtenir l'échantillon et lancer `analytics/` en priorité |
| Rapport et code en désaccord (base, données, tableau de bord) | Réponses contradictoires à l'oral | Décision commune avant l'assemblage du rapport |
