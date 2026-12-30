# Contrat d'API (T04)

Contrat complet au format OpenAPI : [openapi.json](openapi.json), généré depuis le code par
`python backend/export_openapi.py`. API démarrée : http://localhost:8000/docs

| Méthode | Route | Entrée | Réponse | Erreurs |
|---|---|---|---|---|
| GET | `/health` | | `{status}` | |
| GET | `/categories` | | `[{id, name}]` | |
| GET | `/products` | `?category=&search=` | liste de produits | 422 |
| GET | `/products/{id}` | | produit | 404 |
| POST | `/auth/register` | `{name, email, password}` (6 caractères min.) | 201 `{user, token}` | 409, 422 |
| POST | `/auth/login` | `{email, password}` | `{user, token}` | 401, 422 |
| POST | `/orders` | jeton ; `{items: [{productId, quantity}], shipping: {fullName, address, city, postalCode}}` | 201 commande | 401, 404, 409, 422 |
| GET | `/recommendations` | `?user_id=&product_id=&limit=` (1 à 20) | liste de produits | 422 |
| POST | `/events` | événement ([schéma](../schemas/EVENTS.md)) | 201 `{ok: true}` | 422 |

- **Produit :** `{id, name, category, price, rating, stock, emoji, description}`.
- **Commande :** `{id, userId, items: [{productId, name, price, quantity}], shipping, total, status, createdAt}`.
- **Jeton :** en-tête `Authorization: Bearer <token>`, valable 7 jours.
- **Erreurs :** toujours `{"detail": "message"}`.
- Le prix, le nom et l'utilisateur d'une commande viennent du serveur, jamais de la requête.
- Les recommandations personnelles ne sont données qu'au propriétaire du jeton.
