# Schéma des événements (T05)

Version 1. À valider par l'équipe au jalon M1.
La définition formelle est dans `event.schema.json`. Le format est celui que le
frontend envoie déjà (`frontend/src/tracking.js`) : aucun code à changer.

## Format envoyé par la boutique (`POST /events`, une ligne JSON par événement)

```json
{"event_type":"purchase","user_id":"u1","session_id":"9f1c","product_id":"p3","quantity":2,"price":49.5,"order_id":"o1795","timestamp":"2026-12-28T15:04:05.000Z"}
```

## Format du lac (`data/lake/events`), commun au jeu public et à la boutique

| Colonne du lac | Jeu public | Boutique | Type |
|---|---|---|---|
| `event_time` | `event_time` | `timestamp` | timestamp UTC |
| `event_type` | `view`, `cart`, `purchase` | `add_to_cart` devient `cart` | texte |
| `product_id` | `product_id` | `product_id` | texte |
| `category_code` | `category_code` | absent (null) | texte |
| `brand` | `brand` | absent (null) | texte |
| `price` | `price` | `price` | décimal |
| `quantity` | absent (1) | `quantity` | entier |
| `user_id` | `user_id` | `user_id` | texte, null possible |
| `user_session` | `user_session` | `session_id` | texte |
| `order_id` | absent (null) | `order_id` | texte |
| `source` | `public` | `app` | partition |
| `event_date` | dérivée de `event_time` | dérivée de `event_time` | partition |

`remove_from_cart` et les autres types ne sont pas conservés.
