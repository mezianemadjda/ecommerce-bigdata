"""Recommandations : lit les tables calculées par Spark (analytics/04_als.py)."""
from typing import Optional

from fastapi import APIRouter, Depends, Query

import schemas
from database import get_db
from security import optional_user

router = APIRouter(tags=["recommandations"])


@router.get("/recommendations", response_model=list[schemas.Product], summary="Produits recommandés")
def recommendations(user_id: Optional[str] = None, product_id: Optional[str] = None,
                    limit: int = Query(4, ge=1, le=20),
                    logged_user: Optional[str] = Depends(optional_user), db=Depends(get_db)):
    """Fiche produit : même catégorie, les mieux notés.
    Sinon : recommandations ALS de l'utilisateur connecté, complétées par les
    produits populaires puis par les mieux notés. Les recommandations
    personnelles ne sont données qu'à leur propriétaire (jeton)."""
    if product_id:
        return db.execute(
            "SELECT p.* FROM products p JOIN products c ON c.category = p.category "
            "WHERE c.id = %s AND p.id <> c.id ORDER BY p.rating DESC, p.id LIMIT %s",
            (product_id, limit),
        ).fetchall()

    personal = user_id if user_id and user_id == logged_user else None
    return db.execute(
        """
        SELECT p.* FROM products p
        LEFT JOIN (SELECT product_id, min(rank) AS rank FROM recommendations
                   WHERE user_id = %s GROUP BY product_id) r ON r.product_id = p.id
        LEFT JOIN (SELECT product_id, max(score) AS score FROM popular_products
                   GROUP BY product_id) pop ON pop.product_id = p.id
        ORDER BY r.rank NULLS LAST, pop.score DESC NULLS LAST, p.rating DESC, p.id
        LIMIT %s
        """,
        (personal, limit),
    ).fetchall()
