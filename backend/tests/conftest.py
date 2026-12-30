"""Les tests utilisent une base PostgreSQL à part (TEST_DATABASE_URL), vidée à chaque test."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ecommerce_test")
os.environ["DATA_DIR"] = tempfile.mkdtemp()
os.environ["JWT_SECRET"] = "cle-de-test-uniquement-0123456789abcdef"

import psycopg
import pytest
from fastapi.testclient import TestClient

import config
import database
from main import app

# sécurité : ces tests effacent tout, ils refusent une base dont le nom ne finit pas par _test
if not config.DATABASE_URL.split("?")[0].endswith("_test"):
    raise RuntimeError("TEST_DATABASE_URL doit désigner une base dont le nom finit par _test")


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def fresh_database(client):
    with psycopg.connect(config.DATABASE_URL) as conn:
        conn.execute("TRUNCATE order_items, orders, users, products, categories, "
                     "recommendations, popular_products CASCADE")
    database.init_db()
    for f in config.INCOMING.glob("*.jsonl"):
        f.unlink()


@pytest.fixture
def sql():
    def run(query, params=()):
        with psycopg.connect(config.DATABASE_URL) as conn:
            cur = conn.execute(query, params)
            return cur.fetchall() if cur.description else None
    return run


@pytest.fixture
def account(client):
    session = client.post("/auth/login", json={"email": "demo@boutique.fr", "password": "demo123"}).json()
    return session["user"], {"Authorization": f"Bearer {session['token']}"}
