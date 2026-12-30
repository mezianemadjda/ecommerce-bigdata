"""Historique SIMULÉ pour la démo : des visiteurs inventés (identifiants « sim- »).

Sans historique, l'ALS n'a rien à apprendre. Ces données ne sont PAS de vrais
clients : ne jamais les présenter comme des résultats réels.

Usage : python tests/e2e/simulate_events.py  -> data/incoming/events-simulation.jsonl
"""
import json
import os
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

# prix par produit (même catalogue que la boutique) ; p1-p4 électronique, p5-p8 maison, etc.
PRICES = [79.9, 129, 49.5, 89, 34.9, 27, 19.9, 14.5, 29.9, 64,
          22.9, 24.5, 39, 42.5, 9.9, 7.5, 44.9, 69, 17.9, 54]


def main(users=120, seed=42):
    rng = random.Random(seed)
    now = datetime.now(timezone.utc)
    lines = []
    for n in range(users):
        favourite = rng.randrange(5)  # chaque visiteur a une catégorie préférée
        for visit in range(rng.randint(4, 8)):
            when = now - timedelta(days=rng.uniform(1, 30))
            session = f"sim-{n}-{visit}"
            for step in range(rng.randint(2, 5)):
                i = favourite * 4 + rng.randrange(4) if rng.random() < 0.8 else rng.randrange(20)
                kinds = ["view"]
                if rng.random() < 0.35:
                    kinds.append("add_to_cart")
                    if rng.random() < 0.5:
                        kinds.append("purchase")
                for k, kind in enumerate(kinds):
                    lines.append({
                        "event_type": kind, "user_id": f"sim-{n}", "session_id": session,
                        "product_id": f"p{i + 1}", "quantity": 1, "price": PRICES[i],
                        "order_id": f"sim-o-{session}" if kind == "purchase" else None,
                        "timestamp": (when + timedelta(minutes=5 * step + k)).isoformat(),
                    })
    folder = Path(os.getenv("DATA_DIR", "data")) / "incoming"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "events-simulation.jsonl"
    target.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
    print(f"{len(lines)} événements SIMULÉS écrits dans {target}")


if __name__ == "__main__":
    main()
