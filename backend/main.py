"""API PROVISOIRE : uniquement /health et /events, pour tester le pipeline.
Tasnime la remplacera par la vraie API (T12, T14) en gardant le même format de fichier."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, model_validator

INCOMING = Path(os.getenv("DATA_DIR", "data")) / "incoming"

app = FastAPI(title="API provisoire")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_type: Literal["view", "add_to_cart", "purchase"]
    user_id: Optional[str] = None
    session_id: str = Field(min_length=1)
    product_id: str = Field(min_length=1)
    quantity: int = Field(ge=1)
    price: float = Field(gt=0)
    order_id: Optional[str] = None
    timestamp: datetime

    @model_validator(mode="after")
    def purchase_has_order(self):
        if self.event_type == "purchase" and not self.order_id:
            raise ValueError("order_id obligatoire pour purchase")
        return self


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/events", status_code=201)
def add_event(event: Event):
    INCOMING.mkdir(parents=True, exist_ok=True)
    day = datetime.now(timezone.utc).date().isoformat()
    with open(INCOMING / f"events-{day}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(event.model_dump(mode="json"), ensure_ascii=False) + "\n")
    return {"ok": True}
