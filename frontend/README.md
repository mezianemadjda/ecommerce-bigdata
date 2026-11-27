# ecommerce-bigdata — frontend

Boutique en ligne du projet « Commerce Électronique dans le Big Data ».
L'activité des utilisateurs (vues, panier, achats) est envoyée au backend sous
forme d'événements. Le pipeline Spark s'en sert pour calculer les
recommandations, que la boutique affiche ensuite.

Stack : **Vite + React (JavaScript)** et **react-router-dom**. Aucune autre dépendance.

## Lancer le projet

```bash
npm install
npm run dev        # http://localhost:5173
npm run build      # version de production dans dist/
```

Compte de démo (mode mock) : `demo@boutique.fr` / `demo123`

## Données fictives et API réelle

Les pages importent **uniquement** `src/api/index.js`. Ce fichier choisit l'implémentation :

| Fichier | Rôle |
|---|---|
| `src/api/mockData.js` | produits, catégories, compte de démo |
| `src/api/mockApi.js` | fonctions qui lisent les données fictives (+ localStorage) |
| `src/api/httpApi.js` | les mêmes fonctions, qui appellent FastAPI |

Pour passer sur l'API réelle, copier `.env.example` en `.env`, puis :

```
VITE_API_MODE=http
VITE_API_URL=http://localhost:8000
```

Les routes supposées du backend sont regroupées en haut de `httpApi.js` (objet `ROUTES`).

## Suivi des événements

Tout est dans **`src/tracking.js`** : le nom de l'endpoint (`EVENTS_ENDPOINT`) et la
forme de l'événement (`buildEvent`). Le schéma actuel est **provisoire**, en attendant
le schéma figé.

| Événement | Envoyé depuis |
|---|---|
| `view` | `pages/Product.jsx`, à l'affichage d'une fiche |
| `add_to_cart` | `context/CartContext.jsx`, à chaque ajout |
| `purchase` | `pages/Checkout.jsx`, un événement par produit après la commande |

En mode mock, chaque événement est affiché dans la console du navigateur (F12) et
gardé dans le localStorage, sous la clé `mock_events`.
Pour le relire, taper dans la console :

```js
JSON.parse(localStorage.getItem('mock_events'))
```
