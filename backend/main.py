"""API de la boutique DataShop (T12, T14). Documentation interactive : /docs."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import config
import schemas
from database import init_db, pool
from routes import auth, catalog, events, orders, recommendations


@asynccontextmanager
async def lifespan(app):
    pool.open(wait=True, timeout=30)
    init_db()
    yield
    pool.close()


app = FastAPI(
    title="API DataShop", version="1.0.0", lifespan=lifespan,
    description="Boutique, authentification, commandes, recommandations et suivi des événements. "
                "Toutes les erreurs ont la forme {\"detail\": \"message\"}.",
    responses={422: {"model": schemas.Error, "description": "Données invalides"}},
)
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS,
                   allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])


@app.exception_handler(RequestValidationError)
async def invalid_data(request: Request, exc: RequestValidationError):
    """Le frontend affiche `detail` s'il s'agit d'un texte."""
    fields = sorted({".".join(str(p) for p in e["loc"][1:]) or "corps" for e in exc.errors()})
    return JSONResponse({"detail": "Données invalides : " + ", ".join(fields)}, status_code=422)


@app.get("/health", tags=["système"], summary="État du service")
def health() -> dict[str, str]:
    return {"status": "ok"}


for module in (catalog, auth, orders, recommendations, events):
    app.include_router(module.router)
