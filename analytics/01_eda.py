"""T10 - Analyse exploratoire : distributions, entonnoir, valeurs manquantes."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pyspark.sql import functions as F
from common import OUT, get_spark, load_events, clean, save, record

spark = get_spark("eda")
raw = load_events(spark).cache()
total = raw.count()

# Valeurs manquantes (avant nettoyage)
nulls = raw.select([F.round(100 * F.avg(F.col(c).isNull().cast("int")), 2).alias(c)
                    for c in raw.columns if c not in ("order_id", "quantity")]).first().asDict()

df = clean(raw).cache()
kept = df.count()
if kept == 0:
    raise SystemExit("Aucune ligne valide : vérifier le fichier d'entrée.")

types = df.groupBy("event_type").count().orderBy(F.desc("count"))
save(types, "eda_event_types")
daily = df.groupBy(F.to_date("event_time").alias("day")).count().orderBy("day")
save(daily, "eda_daily_events")
cats = (df.groupBy(F.coalesce(F.split("category", r"\.")[0], F.lit("inconnue")).alias("category"))
        .count().orderBy(F.desc("count")).limit(10))
save(cats, "eda_top_categories")

price = df.select("product_id", "price").dropDuplicates(["product_id"])
q = price.approxQuantile("price", [0.25, 0.5, 0.75, 0.99], 0.001)
per_user = df.where("user_id is not null").groupBy("user_id").count()
uq = per_user.approxQuantile("count", [0.5, 0.9, 0.99], 0.001)
s = df.agg(F.countDistinct("user_id").alias("users"), F.countDistinct("product_id").alias("products"),
           F.countDistinct("session_id").alias("sessions"), F.min("event_time").alias("start"),
           F.max("event_time").alias("end")).first().asDict()


def bar(pdf, x, y, title, name, line=False):
    plt.figure(figsize=(8, 4))
    (plt.plot if line else plt.bar)(pdf[x].astype(str), pdf[y], color="#157f3b")
    step = max(1, len(pdf) // 10)
    plt.xticks(range(0, len(pdf), step), pdf[x].astype(str).iloc[::step], rotation=35, ha="right")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(OUT / name, dpi=150)
    plt.close()


bar(types.toPandas(), "event_type", "count", "Événements par type", "fig_types.png")
bar(daily.toPandas(), "day", "count", "Événements par jour", "fig_daily.png", line=True)
bar(cats.toPandas(), "category", "count", "Catégories les plus actives", "fig_categories.png")

record("eda", dict(rows_raw=total, rows_clean=kept, nulls_pct=nulls, **s,
                   types={r["event_type"]: r["count"] for r in types.collect()},
                   price_quantiles=q, events_per_user_quantiles=uq))
print(f"EDA terminée : {kept}/{total} lignes gardées.")
