"""Génère de FAUSSES données (mêmes colonnes que le jeu public) pour tester les scripts.
Les chiffres obtenus avec ce fichier ne doivent PAS figurer dans le rapport."""
import csv, random
from datetime import datetime, timedelta

random.seed(1)
CATS = ["electronics.smartphone", "appliances.kitchen", "computers.notebook", "apparel.shoes",
        "furniture.living_room", "sport.bicycle", ""]
products = [(1000 + i, CATS[i % len(CATS)], round(random.lognormvariate(3.8, 0.9), 2)) for i in range(350)]
by_cat = {c: [p for p in products if p[1] == c] for c in CATS}
start, session = datetime(2019, 10, 1), 0

with open("test_events.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("event_time event_type product_id category_id category_code brand price user_id user_session".split())
    for user in range(1, 1501):
        favourites = random.sample(CATS, 2)
        for _ in range(random.randint(1, 8)):
            session += 1
            t = start + timedelta(seconds=random.randrange(30 * 86400))
            for _ in range(random.randint(1, 10)):
                cat = random.choice(favourites) if random.random() < 0.85 else random.choice(CATS)
                pid, code, price = random.choices(by_cat[cat], weights=[1 / (i + 1) for i in range(len(by_cat[cat]))])[0]
                steps = ["view"]
                if random.random() < 0.15:
                    steps.append("cart")
                    if random.random() < 0.45:
                        steps.append("purchase")
                for s in steps:
                    t += timedelta(seconds=random.randint(5, 90))
                    w.writerow([f"{t:%Y-%m-%d %H:%M:%S} UTC", s, pid, "", code, "", price, user, f"s{session}"])
print("test_events.csv créé")
