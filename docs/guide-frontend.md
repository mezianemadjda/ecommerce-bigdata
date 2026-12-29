# Comprendre et présenter la partie frontend (Majda)

Ce guide explique le projet depuis zéro, puis la partie frontend, puis comment la présenter.
État vérifié sur GitHub le 29 décembre 2026 (branche `main`, commit `fc619b1`).

**Peu de temps ?** Lire la [fiche technique](fiche-technique-frontend.md), puis la partie 5 (démo).

## 1. Le projet en une minute

Nous construisons une boutique en ligne qui **apprend de ses visiteurs**.

1. Un client regarde, ajoute au panier ou achète un produit.
2. Le site note chacune de ces actions. Une action notée s'appelle un **événement**.
3. Un programme (Spark) nettoie et range ces événements, même s'il y en a des millions.
4. Des analyses en tirent des chiffres de vente, des groupes de clients et des recommandations.
5. Les recommandations reviennent dans la boutique : « Recommandé pour vous ».

La phrase à retenir : **collecter → traiter → analyser → agir**.

```mermaid
flowchart LR
    A["Boutique<br/>Majda"] -->|événements| B["API et base<br/>Tasnime"]
    B --> C["Pipeline Spark<br/>Yanis"]
    C -->|données propres| D["Analyses et ML<br/>Hiba"]
    D -->|recommandations| B
    B -->|recommandations| A
    D -->|KPI| E["Tableau de bord<br/>Celine"]
```

Ce schéma montre l'objectif. Aujourd'hui, les flèches ne sont pas encore reliées (voir partie 2).

**Pourquoi « Big Data » ?** Vingt clics tiennent dans un tableur. Des millions de clics, non.
Spark sait découper un gros calcul en morceaux traités en parallèle.
Notre petite boutique ne produit pas assez de clics, donc les analyses utilisent aussi un
jeu de données public (Kaggle), qui contient l'activité d'une vraie boutique.

## 2. Qui fait quoi, et où on en est

| Membre | Rôle | Présent sur GitHub ? |
|---|---|---|
| **Majda** | Frontend : le site et la démo | Oui : `frontend/` |
| **Hiba** | Analyses et machine learning | Oui : `analytics/` (le code, pas encore de résultats) |
| **Yanis** | Pipeline Spark et Docker | **Non.** Annoncé dans le chat, mais absent du dépôt |
| **Tasnime** | API FastAPI et base PostgreSQL | **Non** |
| **Celine** | Coordination, tableau de bord Power BI, rapport | Seul le planning est présent |

Conséquence : le site fonctionne **seul**, avec des données fictives.
La boucle complète (site → pipeline → recommandations → site) n'est pas encore démontrable.

### Les tâches de Majda dans le planning

| Tâche | Échéance | État dans le dépôt |
|---|---|---|
| T08 Maquettes des pages | 19 nov. | Pas de fichier de maquette ; les pages finales existent |
| T11 Pages sur données fictives | 3 déc. | **Fait et testé** |
| T19 Connecter le site à la vraie API | 17 déc. | Code préparé, **jamais testé** : il attend l'API de Tasnime |
| T23 Chapitre « frontend » du rapport | 24 déc. | **Fait** : sections 6.5 et 6.6 du rapport (hors dépôt) |
| T28 Diapositives et scénario de démo | 31 déc. | Pas de diapositives (démo seule) ; scénario en partie 5 |
| T29 Vidéo de démo de secours | 31 déc. | Absente |

Les dates du planning sont marquées « provisoires ».

### Le fichier `planning.html`

C'est un petit outil de gestion de projet, à ouvrir dans un navigateur.
Il contient 29 tâches, 11 phases, 3 jalons et 9 livrables, sur quatre écrans :
Aperçu, Tâches, Planning (diagramme de Gantt) et Équipe.

Attention : les modifications restent **dans le navigateur de chacun**. Pour les partager,
il faut utiliser « Données & dates », puis « Exporter JSON ». Dans le fichier d'origine,
toutes les tâches sont « À faire » : il faut les mettre à jour avant de le montrer.

## 3. Ce que fait le site

Le site s'appelle **DataShop**. Il présente 20 produits dans 5 catégories.

| Page | Adresse | Ce qu'on y fait |
|---|---|---|
| Accueil | `/` | Voir ses recommandations et les catégories |
| Catalogue | `/catalogue` | Chercher et filtrer par catégorie |
| Fiche produit | `/produit/p9` | Voir un produit, l'ajouter, voir des produits proches |
| Panier | `/panier` | Changer les quantités, voir le total |
| Paiement | `/paiement` | Commander (paiement **fictif**, connexion obligatoire) |
| Connexion | `/connexion` | Se connecter ou créer un compte |

Technologies : **React** (construit la page avec des blocs réutilisables), **Vite** (lance et
compile le projet) et **react-router-dom** (passe d'une page à l'autre sans recharger).

## 4. Comment ça marche

Trois idées suffisent pour expliquer le code.

### Idée 1 : noter ce que fait le client

C'est le lien entre le site et le Big Data. Tout est dans `frontend/src/tracking.js`.

| Événement | Quand il est envoyé |
|---|---|
| `view` | Une fiche produit s'affiche |
| `add_to_cart` | Un produit est ajouté au panier |
| `purchase` | Une commande est validée (un événement par produit différent) |

Exemple réel, obtenu en testant le site :

```json
{
  "event_type": "purchase",
  "user_id": "u1",
  "session_id": "46669dfb-c56a-4147-a143-5a7789d7233c",
  "product_id": "p9",
  "quantity": 1,
  "price": 29.9,
  "order_id": "o1798539758277",
  "timestamp": "2026-12-29T10:22:38.480Z"
}
```

En français : « l'utilisateur u1 a acheté un tapis de yoga (p9) à 29,90 €, à telle heure ».
`user_id` vaut `null` si le visiteur n'est pas connecté.
Rien n'est enregistré tant que le visiteur n'a pas cliqué sur « Accepter » dans le bandeau.
Si l'envoi échoue, l'achat continue : le suivi ne doit jamais gêner le client.

### Idée 2 : une prise interchangeable pour les données

Le site devait avancer sans attendre l'API. Il existe donc deux versions des mêmes fonctions :

- `mockApi.js` : répond avec des données fictives, dans le navigateur (utilisée aujourd'hui) ;
- `httpApi.js` : interroge la vraie API de Tasnime (prête, mais pas testée).

Le fichier `api/index.js` choisit l'une ou l'autre selon un réglage, `VITE_API_MODE`.
Les pages ne savent pas laquelle répond. C'est comme une prise électrique : l'appareil ne
change pas, quelle que soit la centrale.

Si l'API utilise d'autres adresses ou d'autres noms de champs, on corrige `httpApi.js`, pas les pages.

### Idée 3 : les recommandations sont simulées pour l'instant

- **Sur une fiche produit** : les produits de la même catégorie, les mieux notés d'abord.
- **Sur l'accueil** : le site compte les événements par catégorie. Les catégories les plus
  consultées passent devant ; à égalité, les mieux notés d'abord.

C'est une règle simple, **pas du machine learning**. Le vrai calcul est celui de Hiba (ALS).

### Où trouver quoi

| Dossier ou fichier (dans `frontend/src/`) | Contenu |
|---|---|
| `pages/` | Une page du site par fichier |
| `components/` | Blocs réutilisés : en-tête, carte produit, recommandations |
| `context/` | Informations partagées par toutes les pages : utilisateur et panier |
| `api/` | Accès aux données, fictives ou réelles |
| `tracking.js` | Envoi des événements |
| `styles.css` | Apparence |

## 5. La démo, étape par étape

### Préparer

Installer [Node.js](https://nodejs.org) (testé avec la version 24). Docker n'est pas nécessaire.
Dans un terminal ouvert dans le dossier du projet :

```powershell
cd frontend
```

```powershell
npm install
```

```powershell
npm run dev
```

Ouvrir `http://localhost:5173`. Pour repartir de zéro avant chaque démo, appuyer sur F12,
ouvrir l'onglet « Console », taper `localStorage.clear()`, puis recharger la page.

### Dérouler (environ 3 minutes)

Ce scénario a été testé et donne bien ces résultats.

1. **Accepter le suivi** dans le bandeau. Sans cela, aucun événement n'est enregistré et les
   recommandations ne changent pas.
2. **Se connecter ensuite** : `demo@boutique.fr` / `demo123`.
   Les produits vus avant la connexion ne comptent pas pour le compte.
3. **Montrer l'accueil.** Les recommandations sont variées :
   Introduction au Big Data, Clavier mécanique, Sac à dos, Cafetière italienne.
4. **Ouvrir deux produits de sport** depuis le catalogue : Tapis de yoga, puis Ballon de football.
5. **Revenir à l'accueil.** Les quatre recommandations sont maintenant des produits de sport :
   Gourde isotherme, Haltères réglables, Tapis de yoga, Ballon de football.
   **C'est le moment fort de la démo.**
6. **Acheter le tapis** : ajouter au panier, puis payer avec le numéro inventé
   `4242 4242 4242 4242`. Ne jamais saisir une vraie carte.
7. **Montrer les événements** : F12, onglet « Console ». Chaque action y apparaît.

## 6. Texte pour l'oral (environ 2 minutes)

> Notre projet est une boutique en ligne qui apprend de ses visiteurs. Chaque action d'un
> client devient une donnée. Ces données sont traitées, analysées, puis elles reviennent
> dans la boutique sous forme de recommandations.
>
> J'ai réalisé le frontend, c'est-à-dire le site que le client utilise. Il a deux rôles
> dans la chaîne : il est au **début**, car il collecte les données, et à la **fin**, car il
> affiche les recommandations.
>
> Le site permet de chercher un produit, de l'ajouter au panier et de passer une commande
> fictive. Trois actions sont enregistrées : voir, ajouter au panier et acheter. Pour chacune,
> on note qui, quel produit, à quel prix et quand.
>
> Pour travailler en parallèle, nous avons séparé les pages de la source des données. Le site
> fonctionne aujourd'hui avec des données fictives. Pour passer à la vraie API, on change un
> réglage et, si besoin, un seul fichier.
>
> Je vais vous le montrer : je consulte deux articles de sport, je reviens à l'accueil, et les
> recommandations ont changé. Ici, c'est une règle simple qui simule le résultat. Dans la
> version complète, elle est remplacée par le modèle de machine learning de Hiba.

Adapter la dernière phrase et celle sur les données fictives si l'API est connectée d'ici là.

## 7. Questions probables du jury

**Où est le Big Data dans votre partie ?**
Le site est la source des données. Le traitement à grande échelle se fait dans le pipeline
Spark et les analyses. Sans événements bien structurés, il n'y a rien à analyser.

**Les recommandations viennent-elles d'une intelligence artificielle ?**
Pas dans la démo actuelle : c'est une règle basée sur les catégories consultées.
Le modèle prévu est ALS, déjà codé dans `analytics/04_als.py`.

**Comment fonctionne ALS ?**
Il repère les clients aux comportements proches, puis recommande à l'un ce qui a plu aux autres.
Un achat compte plus qu'un ajout au panier, et un ajout plus qu'une simple vue (poids 5, 3 et 1).

**Comment savoir si ces recommandations sont bonnes ?**
On entraîne le modèle sur le début de la période, puis on vérifie sur la suite s'il avait prévu
les produits consultés. On le compare aussi à une méthode simple : recommander les plus populaires.

**Que voit un nouveau visiteur ?**
Les produits les mieux notés. Côté analyses, Hiba a prévu une liste des produits populaires.

**Pourquoi des données fictives ?**
Pour avancer sans attendre l'API. Les mêmes fonctions existent en version réelle.

**Le paiement est-il réel ? Est-ce sécurisé ?**
Non, il est simulé. Le numéro de carte n'est ni envoyé ni enregistré. En mode fictif, les mots
de passe sont stockés en clair dans le navigateur : acceptable pour une démo, pas pour un vrai
site. Avec l'API, c'est le backend qui doit les protéger.

**Pourquoi React ?**
Une carte produit est écrite une fois et réutilisée dans le catalogue et les recommandations.
Le panier est partagé facilement entre toutes les pages.

**Quelles sont les limites ?**
La vraie API n'est pas encore connectée, le format des événements est provisoire, et il n'y a
pas de tests automatiques du site.

**Avez-vous utilisé une IA pour coder ?**
Répondre honnêtement, selon les règles du cours, et montrer que l'on sait expliquer le code.

## 8. Explication technique (code)

Les chemins partent de `frontend/src/`. Le nombre après « : » est le numéro de ligne.

### Architecture

C'est une **SPA** (*Single Page Application*) : le navigateur charge une seule page HTML, puis
React change le contenu sans rechargement. Il n'y a que trois dépendances d'exécution :
`react`, `react-dom` et `react-router-dom`.

```text
main.jsx                    monte <App /> dans la page, active le routeur
└─ App.jsx                  AuthProvider > CartProvider > Header + Routes
   ├─ pages/                une page par route
   │   └─ components/       ProductCard, QuantityPicker, Recommendations
   ├─ context/              état partagé : session et panier
   ├─ tracking.js           construit et envoie les événements
   └─ api/index.js          choisit mockApi.js ou httpApi.js
```

`CartProvider` est placé **dans** `AuthProvider` (`App.jsx:51`), car le panier a besoin de
l'identifiant de l'utilisateur pour l'événement `add_to_cart`.

### Parcours d'un clic, du bouton à l'API

Exemple avec « Ajouter au panier ». C'est le meilleur chemin à suivre dans le code devant le professeur.

1. `pages/Product.jsx` : le bouton appelle `handleAdd`, qui appelle `addToCart(product, quantity)`.
2. `context/CartContext.jsx:34` : `addToCart` met l'état à jour avec `setItems`. React réaffiche
   les composants concernés, dont le compteur de l'en-tête.
3. `context/CartContext.jsx:30` : un `useEffect` enregistre le panier dans le `localStorage`.
4. `context/CartContext.jsx:46` : `trackAddToCart` est appelé.
5. `tracking.js:85` : `track` s'arrête si le visiteur n'a pas accepté le suivi. Sinon,
   `buildEvent` (ligne 66) crée l'objet, envoyé dans un `try/catch`.
6. `api/index.js:18` : `sendEvent` est celui du mock ou celui de l'API, selon la configuration.
7. En mode `http` (`api/httpApi.js:111`) : `POST /events` avec l'événement en JSON.

### Les cinq extraits à savoir expliquer

**1. Choisir la source de données** (`api/index.js:16`)

```js
export const API_MODE = import.meta.env.VITE_API_MODE === 'http' ? 'http' : 'mock';
const api = API_MODE === 'http' ? httpApi : mockApi;
```

Les deux modules exportent les mêmes fonctions, avec les mêmes paramètres et les mêmes retours.
C'est l'idée du patron **Strategy** : une interface, deux implémentations. Vite fixe la variable
au lancement ou à la compilation : il faut donc relancer après un changement.

**2. Éviter les réponses en retard** (`pages/Product.jsx:26`)

```js
useEffect(() => {
  let cancelled = false;
  getProduct(id).then((p) => {
    if (cancelled) return;
    setProduct(p);
    trackView(p, user?.id);
  });
  return () => { cancelled = true; };
}, [id]);
```

(Extrait simplifié.) L'effet se relance quand `id` change. Si l'on passe vite du produit A au
produit B, la réponse de A peut arriver après celle de B : c'est une ***race condition***.
La fonction de nettoyage met `cancelled` à `true`, donc la réponse de A est ignorée.
Cela évite aussi un double événement `view` en développement, où `StrictMode` lance les effets deux fois.

**3. Mettre à jour le panier** (`context/CartContext.jsx:34`)

```js
setItems((current) => {
  const existing = current.find((line) => line.product.id === product.id);
  if (existing) {
    return current.map((line) =>
      line.product.id === product.id ? { ...line, quantity: line.quantity + quantity } : line,
    );
  }
  return [...current, { product, quantity }];
});
trackAddToCart(product, quantity, user?.id);
```

- On crée un **nouveau tableau** au lieu de modifier l'ancien : React compare les références pour
  détecter un changement.
- `setItems` reçoit une **fonction**, pour partir de la dernière valeur même si deux ajouts se suivent.
- L'événement part **en dehors** de `setItems`, car React peut exécuter cette fonction deux fois en développement.

**4. Calculer les recommandations simulées** (`api/mockApi.js:137`)

```js
const byRating = [...products].sort((a, b) => b.rating - a.rating);
// categoryScore : nombre d'événements par catégorie
const personalized = [...byRating].sort(
  (a, b) => (categoryScore[b.category] ?? 0) - (categoryScore[a.category] ?? 0),
);
```

On trie par note, puis par score de catégorie. Le tri JavaScript est **stable** : à score égal,
l'ordre par note est conservé. Vue, ajout et achat comptent chacun pour 1.
Complexité : O(n log n) pour le tri de n produits, et O(e × n) pour compter e événements, car
chaque événement cherche son produit avec `find`. Avec 20 produits et 500 événements au maximum,
c'est négligeable. Une `Map` ramènerait le comptage à O(e + n).

**5. Centraliser les appels HTTP** (`api/httpApi.js:36`)

La fonction `request` construit l'URL, ajoute `Authorization: Bearer <jeton>` et transforme les
erreurs en exceptions. Ce dernier point est nécessaire : `fetch` **n'échoue pas** sur une réponse
404 ou 500, il faut tester `response.ok`.

### Où sont stockées les données

| Donnée | Stockage | Durée |
|---|---|---|
| Panier (`cart`) et session (`auth`) | `localStorage` | Reste après fermeture |
| Comptes, commandes, événements (`mock_*`) | `localStorage`, mode mock seulement | Reste ; 500 derniers événements |
| Choix du visiteur (`consent`) | `localStorage` | Reste ; modifiable avec « Gérer le suivi » |
| `session_id` | `sessionStorage`, après accord seulement | Jusqu'à la fermeture de l'onglet |
| Filtres du catalogue | URL (`?categorie=sport&q=ballon`) | Lien partageable |

### Routes attendues de l'API

Ce sont des **hypothèses** à valider avec Tasnime (`api/httpApi.js:13`).

| Méthode et route | Usage |
|---|---|
| `GET /categories` | Liste des catégories |
| `GET /products?category=&search=` | Catalogue filtré |
| `GET /products/{id}` | Une fiche |
| `POST /auth/login`, `POST /auth/register` | Renvoient `{ user, token }` |
| `POST /orders` | Crée une commande |
| `GET /recommendations?user_id=&product_id=&limit=` | Liste de produits |
| `POST /events` | Enregistre un événement |

### Questions techniques probables

**Pourquoi Context et pas Redux ?**
Il n'y a que deux états partagés, la session et le panier. Context est intégré à React et suffit.
Redux serait utile avec un état plus gros et beaucoup de mises à jour.

**Différence entre `useState` et `useEffect` ?**
`useState` garde une valeur et réaffiche le composant quand elle change. `useEffect` exécute du
code après l'affichage, par exemple un appel réseau, quand une de ses dépendances change.

**Pourquoi le total du panier n'est-il pas dans un `useState` ?**
Il se calcule à partir des lignes (`CartContext.jsx:66`). Le stocker à part créerait un risque
d'incohérence.

**À quoi sert `keepalive: true` ?** (`httpApi.js:116`)
La requête continue même si l'utilisateur quitte la page juste après son clic.

**Que se passe-t-il si l'API est en panne ?**
L'erreur d'un événement est attrapée et affichée dans la console, sans bloquer l'achat. Les
recommandations disparaissent, et le catalogue affiche un message d'erreur. L'événement est
perdu : il n'y a pas de nouvel essai.

**Pourquoi un événement `purchase` par produit ?**
Chaque ligne concerne un seul produit, comme dans le jeu Kaggle. `order_id` permet de regrouper
les lignes d'une même commande.

**Le site gère-t-il la sécurité ?**
Les contrôles côté navigateur aident l'utilisateur mais se contournent : le backend doit tout
revérifier, surtout les prix. La redirection après connexion n'accepte que des chemins internes
(`Login.jsx:12`), ce qui évite une *open redirect*. React échappe le texte affiché, ce qui limite les failles XSS.

**Quelles faiblesses voyez-vous dans votre code ?**
- Le jeton est dans le `localStorage`, donc lisible par un script en cas de faille XSS. Un cookie `HttpOnly` serait plus sûr.
- `POST /events` est envoyé sans jeton : on pourrait falsifier un `user_id`. Le backend devrait le déduire du jeton.
- `purchase` part du navigateur et peut se perdre. Le backend pourrait le créer lui-même avec la commande.
- En ajoutant plusieurs fois le même produit, on peut dépasser le stock : `addToCart` ne le vérifie pas.
- La recherche lance une requête à chaque lettre tapée. Un *debounce* (court délai) la limiterait.
- Il n'y a pas de tests automatiques.

**Que faut-il côté backend pour brancher le site ?**
Les routes ci-dessus et l'autorisation **CORS** pour `http://localhost:5173`, car le site et l'API
n'ont pas le même port, donc pas la même origine.

## 9. Ce qui reste à régler avec l'équipe

1. **Yanis : le push n'est pas arrivé.** `main` est la seule branche et ne contient ni
   `pipeline/`, ni `backend/`, ni `docs/schemas/`. À relancer en priorité.
2. **Tasnime et Majda : les identifiants des produits.** Le site utilise `p1` à `p20`, le jeu
   Kaggle utilise d'autres numéros. Une recommandation pour un numéro inconnu du site ne peut pas
   s'afficher. Solution la plus simple : l'API fournit un catalogue tiré du jeu Kaggle.
3. **Tous : le format des événements.** Celui du site est provisoire. Une fois `EVENTS.md`
   disponible, seul `tracking.js` est à adapter. D'après son code, les scripts de Hiba lisent déjà le format actuel (non testé ensemble).
4. **Majda : tester la vraie API** dès qu'elle existe. Copier `frontend/.env.example` en
   `frontend/.env`, mettre `VITE_API_MODE=http`, puis relancer `npm run dev`.

### Différences entre le rapport et le reste du projet

Le professeur a lu le rapport : l'équipe doit donner la même réponse sur ces points.

| Sujet | Rapport ou diapositives | Planning ou code |
|---|---|---|
| Base de données | SQLite | PostgreSQL |
| Données analysées | Synthétiques (générées) | Jeu public Kaggle |
| Tableau de bord | Page d'administration | Power BI |

## 10. Lexique

| Mot | Sens |
|---|---|
| **Frontend** | Ce que l'utilisateur voit dans son navigateur |
| **Backend** | Le programme côté serveur, invisible pour l'utilisateur |
| **API** | La liste des demandes que le site peut faire au backend |
| **Mock** | Fausses données qui remplacent provisoirement les vraies |
| **Événement** | Une action de client enregistrée |
| **Pipeline / ETL** | Suite d'étapes : extraire, nettoyer et ranger les données |
| **Spark** | Outil de calcul pour de très gros volumes de données |
| **Parquet / data lake** | Format de fichier compact / l'endroit où l'on range ces fichiers |
| **Docker** | Lance les outils du projet de la même façon sur tous les ordinateurs |
| **KPI** | Chiffre clé, par exemple le chiffre d'affaires |
| **Entonnoir** | Part des visites qui passent de la vue au panier, puis à l'achat |
| **RFM + K-Means** | Regroupe les clients selon la date du dernier achat, la fréquence et le montant |
| **ALS** | Algorithme de recommandation utilisé par Hiba |
