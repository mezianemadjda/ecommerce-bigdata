"""Inscription et connexion."""
import uuid

from fastapi import APIRouter, Depends, HTTPException

import schemas
from database import get_db
from security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["authentification"])

# utilisé quand l'email est inconnu, pour que la réponse prenne le même temps
DUMMY_HASH = hash_password("aucun-compte")


@router.post("/register", response_model=schemas.Session, status_code=201, summary="Créer un compte",
             responses={409: {"model": schemas.Error, "description": "Email déjà utilisé"}})
def register(data: schemas.Register, db=Depends(get_db)):
    user = db.execute(
        "INSERT INTO users (id, name, email, password_hash) VALUES (%s, %s, %s, %s) "
        "ON CONFLICT (email) DO NOTHING RETURNING id, name, email",
        (f"u-{uuid.uuid4().hex[:12]}", data.name, data.email, hash_password(data.password)),
    ).fetchone()
    if not user:
        raise HTTPException(409, "Un compte existe déjà avec cet email")
    db.commit()  # le compte doit exister avant que le jeton soit utilisé
    return {"user": user, "token": create_token(user["id"])}


@router.post("/login", response_model=schemas.Session, summary="Se connecter",
             responses={401: {"model": schemas.Error, "description": "Identifiants incorrects"}})
def login(data: schemas.Login, db=Depends(get_db)):
    user = db.execute("SELECT * FROM users WHERE email = %s", (data.email,)).fetchone()
    ok = verify_password(data.password, user["password_hash"] if user else DUMMY_HASH)
    if not user or not ok:
        raise HTTPException(401, "Email ou mot de passe incorrect")
    return {"user": user, "token": create_token(user["id"])}
