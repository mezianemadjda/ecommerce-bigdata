"""T04 - Écrit le contrat d'API (OpenAPI) dans docs/api/openapi.json."""
import json
from pathlib import Path

from main import app

target = Path(__file__).resolve().parent.parent / "docs" / "api" / "openapi.json"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("Contrat écrit :", target)
