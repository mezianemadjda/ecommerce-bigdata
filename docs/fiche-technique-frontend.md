# DataShop : fiche technique du frontend

Réalisé par MEZIANE Khadidja Majda. Complète les sections 6.5 et 6.6 du rapport.

**En une phrase :** une application React qui affiche la boutique, enregistre l'activité des
clients sous forme d'événements et affiche des recommandations.

**Technologies :** React, react-router-dom, Vite. **Taille :** 6 pages, 20 produits, 5 catégories.

## Le schéma à retenir

```mermaid
flowchart LR
    P["1. Pages<br/>pages/"] --> C["2. État partagé<br/>context/"]
    C --> T["3. Suivi<br/>tracking.js"]
    P --> T
    T --> A["4. Accès aux données<br/>api/index.js"]
    P --> A
    A -->|"aujourd'hui"| M["mockApi.js<br/>données fictives"]
    A -.->|"prévu"| H["httpApi.js<br/>serveur FastAPI"]
```

Quatre couches, chacune avec un seul rôle.

| Couche | Rôle | À dire |
|---|---|---|
| 1. Pages | Afficher | « Une page par écran, composée de blocs réutilisables. » |
| 2. État partagé | Retenir l'utilisateur et le panier | « Toutes les pages voient le même panier grâce à React Context. » |
| 3. Suivi | Créer les événements | « Chaque action du client devient une donnée. » |
| 4. Accès aux données | Lire et envoyer les données | « Les pages ne savent pas si les données sont fictives ou réelles. » |

## Un exemple qui traverse tout : « Ajouter au panier »

Ouvrir ces fichiers dans l'ordre (dossier `frontend/src/`).

| Étape | Fichier | Ce qui se passe |
|---|---|---|
| 1 | `pages/Product.jsx`, `handleAdd` | Le clic appelle `addToCart(product, quantity)` |
| 2 | `context/CartContext.jsx:34` | Le panier est mis à jour, React réaffiche le compteur |
| 3 | `tracking.js:85` | `track` vérifie le consentement, puis `buildEvent` crée l'événement `add_to_cart` |
| 4 | `api/index.js:18` | L'événement part vers `mockApi.js` ou `httpApi.js` |

## Les quatre choix techniques à défendre

**1. Une seule porte d'accès aux données** (`api/index.js:18`)

```js
const api = API_MODE === 'http' ? httpApi : mockApi;
```

- **Problème :** le serveur n'existe pas encore, mais le site doit avancer.
- **Solution :** deux versions des mêmes fonctions, choisies par un réglage (`VITE_API_MODE`).
- **Avantage :** on branche le serveur sans modifier les pages.

**2. Un suivi qui ne bloque jamais l'achat** (`tracking.js:85`)

- **Problème :** si l'enregistrement d'un événement échoue, le client doit pouvoir acheter.
- **Solution :** l'envoi est dans un `try/catch` ; l'erreur s'affiche seulement dans la console.
- **Avantage :** l'analyse des données ne dégrade pas la vente.

**3. Un événement minimal** (`buildEvent`, 8 champs)

`event_type`, `user_id`, `session_id`, `product_id`, `quantity`, `price`, `order_id`, `timestamp`

- **Problème :** il faut assez de données pour analyser, sans collecter trop.
- **Solution :** qui, quoi, combien, quand. Ni nom, ni adresse, ni adresse IP.
- **Avantage :** respecte le principe de minimisation vu dans l'exposé (loi 18-07, RGPD).

**4. Aucun événement sans consentement** (`tracking.js:86`)

```js
if (getConsent() !== 'accepted') return;
```

- **Problème :** la loi demande l'accord du visiteur avant le suivi.
- **Solution :** un bandeau « Refuser / Accepter », et ce contrôle dans `track`, par où passent tous les événements.
- **Avantage :** aucune page ne peut l'oublier. Sans accord, on peut quand même acheter.

## Comment les recommandations changent dans la démo

1. Le site compte les événements du client par catégorie.
2. Il place d'abord les catégories les plus consultées.
3. À égalité, il place d'abord les produits les mieux notés.

C'est une **simulation** (`api/mockApi.js:137`), proche du filtrage par contenu.
La version prévue utilise le filtrage collaboratif avec l'algorithme ALS de Spark.

## Ce qui est fait, ce qui ne l'est pas

| Fait | Pas encore |
|---|---|
| 6 pages fonctionnelles | Connexion au vrai serveur (code écrit, non testé) |
| 3 événements enregistrés, après consentement | Page de confidentialité |
| Recommandations simulées | Recommandations calculées par Spark |

## Si le professeur demande…

| Question | Réponse courte |
|---|---|
| Où est le Big Data ici ? | « Le frontend est la source des données. Spark les traitera ensuite. » |
| Pourquoi React ? | « Des composants réutilisables, et l'affichage se met à jour quand les données changent. » |
| Pourquoi Context et pas Redux ? | « Deux états partagés seulement : Context suffit. » |
| Où est stocké le panier ? | « Dans le `localStorage` du navigateur : il reste après un rechargement. » |
| Est-ce sécurisé ? | « C'est une démo : le mock garde les mots de passe en clair. Le vrai serveur devra les hacher avec bcrypt. » |
| Et le consentement ? | « Rien n'est enregistré avant l'accord. Le choix se change avec « Gérer le suivi », en bas de page. Un retrait arrête le suivi, mais n'efface pas les événements déjà enregistrés. » |

Pour aller plus loin : [guide-frontend.md](guide-frontend.md), partie 8.
