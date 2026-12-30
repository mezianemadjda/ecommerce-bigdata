"""Commandes (connexion obligatoire)."""
import uuid

from fastapi import APIRouter, Depends, HTTPException

import schemas
from database import get_db
from security import current_user

router = APIRouter(tags=["commandes"])


@router.post("/orders", response_model=schemas.Order, status_code=201, summary="Enregistrer une commande",
             responses={401: {"model": schemas.Error, "description": "Non connecté"},
                        404: {"model": schemas.Error, "description": "Produit introuvable"},
                        409: {"model": schemas.Error, "description": "Stock insuffisant"}})
def create_order(order: schemas.OrderIn, user_id: str = Depends(current_user), db=Depends(get_db)):
    quantities: dict[str, int] = {}
    for line in order.items:
        quantities[line.productId] = quantities.get(line.productId, 0) + line.quantity

    order_id = f"o-{uuid.uuid4().hex[:12]}"
    items = []
    # Tout se passe dans une transaction : une seule erreur annule la commande entière.
    with db.transaction():
        if not db.execute("SELECT 1 FROM users WHERE id = %s", (user_id,)).fetchone():
            raise HTTPException(401, "Compte introuvable : reconnectez-vous.")
        # ordre fixe des produits : deux commandes simultanées ne se bloquent pas
        for product_id in sorted(quantities):
            quantity = quantities[product_id]
            # le stock est vérifié et diminué en une seule instruction
            product = db.execute(
                "UPDATE products SET stock = stock - %s WHERE id = %s AND stock >= %s RETURNING name, price",
                (quantity, product_id, quantity),
            ).fetchone()
            if not product:
                found = db.execute("SELECT name, stock FROM products WHERE id = %s", (product_id,)).fetchone()
                if not found:
                    raise HTTPException(404, f"Produit introuvable : {product_id}")
                raise HTTPException(409, f"Stock insuffisant pour « {found['name']} » "
                                         f"({found['stock']} disponible(s))")
            items.append({"productId": product_id, "name": product["name"],
                          "price": product["price"], "quantity": quantity})

        total = sum(i["price"] * i["quantity"] for i in items)
        s = order.shipping
        created = db.execute(
            "INSERT INTO orders (id, user_id, total, full_name, address, city, postal_code) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING status, created_at",
            (order_id, user_id, total, s.fullName, s.address, s.city, s.postalCode),
        ).fetchone()
        for i in items:
            db.execute("INSERT INTO order_items VALUES (%s, %s, %s, %s)",
                       (order_id, i["productId"], i["quantity"], i["price"]))
    db.commit()  # enregistré avant de répondre

    return {"id": order_id, "userId": user_id, "items": items, "shipping": order.shipping,
            "total": total, "status": created["status"], "createdAt": created["created_at"]}
