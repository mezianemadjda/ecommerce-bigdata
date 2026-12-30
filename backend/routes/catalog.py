"""Catalogue : catégories, produits (filtre et recherche), détail."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

import schemas
from database import get_db

router = APIRouter(tags=["catalogue"])


@router.get("/categories", response_model=list[schemas.Category], summary="Liste des catégories")
def categories(db=Depends(get_db)):
    return db.execute("SELECT id, name FROM categories ORDER BY name").fetchall()


@router.get("/products", response_model=list[schemas.Product], summary="Produits, filtre et recherche")
def products(category: Optional[str] = None,
             search: Optional[str] = Query(None, max_length=100), db=Depends(get_db)):
    where, params = [], []
    if category:
        where.append("category = %s")
        params.append(category)
    if search and search.strip():
        # strpos : la saisie est cherchée telle quelle (% et _ n'ont pas de sens spécial)
        where.append("(strpos(lower(name), lower(%s)) > 0 OR strpos(lower(description), lower(%s)) > 0)")
        params += [search.strip()] * 2
    query = "SELECT * FROM products"
    if where:
        query += " WHERE " + " AND ".join(where)
    # tri numérique des identifiants : p2 avant p10
    return db.execute(query + " ORDER BY length(id), id", params).fetchall()


@router.get("/products/{product_id}", response_model=schemas.Product, summary="Détail d'un produit",
            responses={404: {"model": schemas.Error, "description": "Produit introuvable"}})
def product(product_id: str, db=Depends(get_db)):
    row = db.execute("SELECT * FROM products WHERE id = %s", (product_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Produit introuvable")
    return row
