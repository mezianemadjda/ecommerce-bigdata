"""T15 - Les événements de la boutique (JSON Lines) rejoignent le lac Parquet.

Lit tous les fichiers data/incoming/*.jsonl et reconstruit source=app en entier :
relancer le script ne crée donc pas de doublons. Ne pas supprimer les .jsonl.
Les lignes invalides sont copiées dans data/rejects/ avec la raison.

Usage : python pipeline/ingest_app.py
"""
from pyspark.sql import functions as F

from spark_common import COLUMNS, DATA, get_spark, reject_reason, save_stats, write_partition

files = sorted(str(p) for p in (DATA / "incoming").glob("*.jsonl"))
if not files:
    print("Aucun fichier dans data/incoming : rien à ingérer.")
    raise SystemExit(0)

SCHEMA = ("event_type string, user_id string, session_id string, product_id string, "
          "quantity string, price string, order_id string, timestamp string")

spark = get_spark("ingest_app")
lines = spark.read.text(files).where(F.trim("value") != "")
e = lines.select("value", F.from_json("value", SCHEMA).alias("e"))


def text(name):
    value = F.trim(F.col(f"e.{name}"))
    return F.when(value != "", value)


typed = e.select(
    "value",
    F.try_to_timestamp(text("timestamp")).alias("event_time"),
    F.when(text("event_type") == "add_to_cart", "cart").otherwise(text("event_type")).alias("event_type"),
    text("product_id").alias("product_id"),
    F.lit(None).cast("string").alias("category_code"),
    F.lit(None).cast("string").alias("brand"),
    text("price").try_cast("double").alias("price"),
    text("quantity").try_cast("int").alias("quantity"),
    text("user_id").alias("user_id"),
    text("session_id").alias("user_session"),
    text("order_id").alias("order_id"),
).withColumn(
    "reason",
    F.coalesce(
        reject_reason(),
        F.when(F.col("user_session").isNull(), "session_manquante"),
        F.when((F.col("event_type") == "purchase") & F.col("order_id").isNull(), "commande_manquante"),
    ),
).cache()

total = typed.count()
bad = typed.where("reason is not null")
rejected = {r["reason"]: r["count"] for r in bad.groupBy("reason").count().collect()}
bad.select("reason", "value").coalesce(1).write.mode("overwrite").json(str(DATA / "rejects"))

valid = typed.where("reason is null").select(COLUMNS)
valid_count = valid.count()
clean = valid.dropDuplicates().cache()
clean_count = clean.count()
if clean_count:
    write_partition(clean, "app")

save_stats("ingest_app", {
    "fichiers": len(files),
    "lignes_lues": total,
    "rejets": rejected,
    "doublons_retires": valid_count - clean_count,
    "lignes_ecrites": clean_count,
})
