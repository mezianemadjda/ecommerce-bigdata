"""T21 - Scénario de démo de bout en bout, rejoué plusieurs fois.

Navigateur réel -> boutique React -> API -> PostgreSQL et journal JSONL
-> pipeline Spark -> analyses -> recommandations affichées dans la boutique.

Pré-requis : PostgreSQL démarré, Java 17 ou 21, `npm ci` dans frontend/,
pip install -r tests/e2e/requirements.txt && playwright install chromium
Usage : python tests/e2e/run_demo.py [--runs 3]
La base ecommerce_e2e est SUPPRIMÉE puis recréée à chaque passage.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import psycopg
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PG = os.getenv("E2E_PG", "postgres:postgres@localhost:5432")
API, SHOP = "http://localhost:8000", "http://localhost:5173"
DB = "ecommerce_e2e"


def reset_database():
    with psycopg.connect(f"postgresql://{PG}/postgres", autocommit=True) as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {DB} WITH (FORCE)")
        conn.execute(f"CREATE DATABASE {DB}")


def query(sql, params=()):
    with psycopg.connect(f"postgresql://{PG}/{DB}") as conn:
        return conn.execute(sql, params).fetchall()


def wait_for(url, process):
    for _ in range(120):
        if process.poll() is not None:
            raise RuntimeError(f"Le serveur s'est arrêté ({url})")
        try:
            urllib.request.urlopen(url, timeout=2)
            return
        except OSError:
            time.sleep(0.5)
    raise RuntimeError(f"Pas de réponse : {url}")


def port_free(url):
    try:
        urllib.request.urlopen(url, timeout=1)
    except OSError:
        return
    sys.exit(f"Arrêter d'abord le serveur déjà lancé sur {url}")


def shop_journey(page, email):
    """Inscription, consultation de 3 produits, panier, paiement."""
    page.goto(f"{SHOP}/connexion")
    page.get_by_role("button", name="Accepter").click()
    page.get_by_role("tab", name="Inscription").click()
    page.get_by_label("Nom").fill("Client démo")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Mot de passe").fill("secret123")
    page.get_by_role("button", name="Créer mon compte").click()
    page.wait_for_url(f"{SHOP}/")
    for product_id in ("p1", "p2", "p4"):
        page.goto(f"{SHOP}/produit/{product_id}")
        with page.expect_response(lambda r: r.url.endswith("/events") and r.status == 201):
            page.get_by_role("button", name="Ajouter au panier").click()
    page.goto(f"{SHOP}/paiement")
    for label, value in (("Nom complet", "Client Démo"), ("Adresse", "1 rue A"), ("Code postal", "16000"),
                         ("Ville", "Alger"), ("Numéro de carte", "4242 4242 4242 4242")):
        page.get_by_label(label).fill(value)
    page.get_by_role("button", name="Payer").click()
    expect(page.get_by_text("Merci pour votre commande")).to_be_visible()
    page.wait_for_load_state("networkidle")


def spark(env, *args, cwd=ROOT):
    result = subprocess.run([sys.executable, *args], cwd=cwd, env=env, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"{args[0]} a échoué :\n{result.stdout[-2000:]}\n{result.stderr[-4000:]}")


def run_once(number):
    start = time.time()
    reset_database()
    with tempfile.TemporaryDirectory() as data:
        env = dict(os.environ, DATA_DIR=data, DATABASE_URL=f"postgresql://{PG}/{DB}",
                   PG_URL=f"jdbc:postgresql://{PG.split('@')[1]}/{DB}",
                   PG_USER=PG.split(":")[0], PG_PASSWORD=PG.split("@")[0].split(":", 1)[1],
                   VITE_API_MODE="http", VITE_API_URL=API)
        servers = []
        try:
            port_free(f"{API}/health")
            port_free(SHOP)
            servers.append(subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "main:app", "--port", "8000"],
                cwd=ROOT / "backend", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            wait_for(f"{API}/health", servers[-1])
            vite = ROOT / "frontend" / "node_modules" / "vite" / "bin" / "vite.js"
            servers.append(subprocess.Popen(
                ["node", str(vite), "--port", "5173", "--strictPort", "--host", "localhost"],
                cwd=ROOT / "frontend", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            wait_for(SHOP, servers[-1])

            spark(env, str(ROOT / "tests" / "e2e" / "simulate_events.py"))
            email = f"client{number}@demo.fr"
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                shop_journey(page, email)
                user_id = query("SELECT id FROM users WHERE email = %s", (email,))[0][0]
                assert query("SELECT count(*) FROM order_items")[0][0] == 3, "commande absente"
                logged = [json.loads(x) for f in Path(data, "incoming").glob("events-2*.jsonl")
                          for x in f.read_text().splitlines()]
                counts = {k: sum(e["event_type"] == k for e in logged) for k in ("view", "add_to_cart", "purchase")}
                assert counts == {"view": 3, "add_to_cart": 3, "purchase": 3}, counts

                spark(env, "pipeline/ingest_app.py")
                lake = str(Path(data, "lake", "events", "source=app"))
                for script in ("02_kpi.py", "03_rfm_kmeans.py", "04_als.py"):
                    spark(env, script, lake, cwd=ROOT / "analytics")

                wanted = [r[0] for r in query(
                    "SELECT p.name FROM recommendations r JOIN products p ON p.id = r.product_id "
                    "WHERE r.user_id = %s ORDER BY r.rank LIMIT 4", (user_id,))]
                assert wanted, "aucune recommandation calculée pour le client de la démo"
                page.goto(SHOP)
                cards = page.locator("section:has(h2:text('Recommandé pour vous')) .card-title")
                expect(cards).to_have_count(4)
                shown = cards.all_inner_texts()
                assert shown[:len(wanted)] == wanted, (shown, wanted)
                assert not errors, errors
                page.screenshot(path=str(Path(__file__).parent / "resultat.png"))
                browser.close()
        finally:
            for server in servers:
                server.terminate()
                server.wait(timeout=10)
    print(f"Passage {number} réussi en {time.time() - start:.0f} s : {counts}, recommandé = {shown}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=3)
    for i in range(1, parser.parse_args().runs + 1):
        run_once(i)
    print("SCÉNARIO VALIDÉ")
