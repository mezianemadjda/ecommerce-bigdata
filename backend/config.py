"""Réglages lus dans les variables d'environnement."""
import os
import secrets
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ecommerce")

# Sans JWT_SECRET, une clé aléatoire est créée à chaque démarrage : aucun secret
# n'est écrit dans le dépôt, mais il faut se reconnecter après un redémarrage.
JWT_SECRET = os.getenv("JWT_SECRET") or secrets.token_hex(32)
TOKEN_HOURS = int(os.getenv("TOKEN_HOURS", "168"))

# Journal des événements (T14), lu ensuite par pipeline/ingest_app.py
INCOMING = Path(os.getenv("DATA_DIR", "data")) / "incoming"

CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173",
).split(",")

# Compte de démonstration du frontend (demo@boutique.fr / demo123)
SEED_DEMO_USER = os.getenv("SEED_DEMO_USER", "1") == "1"
