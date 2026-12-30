"""T14 - Journalisation des événements : une ligne JSON par vue, ajout au panier ou achat."""
import json
import threading
from datetime import datetime, timezone

from fastapi import APIRouter

import config
import schemas

router = APIRouter(tags=["événements"])
lock = threading.Lock()


@router.post("/events", status_code=201, summary="Recevoir un événement de suivi")
def add_event(event: schemas.Event) -> dict[str, bool]:
    config.INCOMING.mkdir(parents=True, exist_ok=True)
    day = datetime.now(timezone.utc).date().isoformat()
    line = json.dumps(event.model_dump(mode="json"), ensure_ascii=False) + "\n"
    # verrou : deux requêtes simultanées ne mélangent pas leurs lignes
    with lock, open(config.INCOMING / f"events-{day}.jsonl", "a", encoding="utf-8") as f:
        f.write(line)
    return {"ok": True}
