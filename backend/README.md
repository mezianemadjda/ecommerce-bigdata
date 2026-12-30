# Backend (Tasnime)

FastAPI + PostgreSQL 16. Contrat : [docs/api](../docs/api/README.md).

## Lancer toute la pile

```bash
docker compose up -d --build            # PostgreSQL, Spark, API (http://localhost:8000/docs)
cp frontend/.env.example frontend/.env  # puis mettre VITE_API_MODE=http
cd frontend && npm ci && npm run dev
```

Le schéma ([sql/schema.sql](sql/schema.sql)) et le catalogue ([sql/seed.sql](sql/seed.sql)) sont
créés au démarrage de l'API. Compte de démo : `demo@boutique.fr` / `demo123`
(désactivable avec `SEED_DEMO_USER=0`).

Variables : `DATABASE_URL`, `JWT_SECRET` (sinon clé aléatoire à chaque démarrage),
`DATA_DIR`, `CORS_ORIGINS`, `TOKEN_HOURS`.

## Obtenir des recommandations dans la boutique

```bash
# 1. facultatif : historique SIMULÉ, nécessaire s'il y a peu de visiteurs
docker compose exec spark python tests/e2e/simulate_events.py
# 2. après la navigation et un achat dans la boutique (avec consentement accepté)
docker compose exec spark python pipeline/ingest_app.py
docker compose exec -w /work/analytics spark python 04_als.py /work/data/lake/events/source=app
```

Un client doit avoir consulté au moins 3 produits différents pour avoir des recommandations ALS.

**Attention :** lancer `analytics/` sur `source=public` remplace les mêmes tables avec des
identifiants du jeu public. Pour la démo, relancer `04_als.py` sur `source=app` en dernier.

## Tests

```bash
createdb ecommerce_test                 # ou : docker compose exec postgres createdb -U postgres ecommerce_test
pip install -r backend/requirements-dev.txt
cd backend && python -m pytest
```

Scénario de bout en bout : voir [tests/e2e/run_demo.py](../tests/e2e/run_demo.py).
