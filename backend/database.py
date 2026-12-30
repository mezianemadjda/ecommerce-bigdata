"""Connexions PostgreSQL et création du schéma au démarrage."""
from pathlib import Path

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

import config
from security import hash_password

SQL = Path(__file__).parent / "sql"

pool = ConnectionPool(config.DATABASE_URL, open=False, kwargs={"row_factory": dict_row})


def init_db():
    with pool.connection() as conn:
        # verrou : deux processus API ne créent pas le schéma en même temps
        conn.execute("SELECT pg_advisory_xact_lock(4242)")
        conn.execute((SQL / "schema.sql").read_text(encoding="utf-8"))
        conn.execute((SQL / "seed.sql").read_text(encoding="utf-8"))
        if config.SEED_DEMO_USER:
            conn.execute(
                "INSERT INTO users (id, name, email, password_hash) VALUES (%s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                ("u1", "Compte démo", "demo@boutique.fr", hash_password("demo123")),
            )


def get_db():
    """Une connexion par requête : validée si tout réussit, annulée sinon."""
    with pool.connection() as conn:
        yield conn
